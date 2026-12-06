"""Isolated relay, tool-hub and legacy OMEGA regression coverage."""
import base64
import hashlib
import io
import json
import sqlite3
from contextlib import closing
from unittest.mock import AsyncMock, Mock

import httpx
import pytest

from backend import device_crypto as notes
from backend import nexus_bundle_relay as bundles
from backend import nexus_infinity as infinity
from backend import nexus_omega as omega
from backend import nexus_phone as phone
from backend.core import emergency


def request(client, method, path, body=None, status=200):
    kwargs = {} if body is None else {"json": body}
    response = client.request(method, "/nexus/" + path, **kwargs)
    assert response.status_code == status, response.text[:300]
    return response.json()


def test_legacy_omega(client, tmp_path, monkeypatch):
    monkeypatch.setattr(omega, "DB", tmp_path / "omega.db")
    assert client.get("/health").status_code == 200
    assert request(client, "GET", "omega/blueprints")["blueprints"] == []
    for step in ({"action": "shell", "command": "whoami"}, {"action": "click", "x": 4, "y": 5}):
        request(client, "POST", "omega/blueprints", {"name": "Bad workflow", "steps": [step]}, 400)
    saved = request(client, "POST", "omega/blueprints", {"name": "Morning briefing", "steps": [
        {"action": "open_app", "app": "calculator"}, {"action": "wait", "seconds": 1}]})
    bid = saved["id"]
    assert len(request(client, "GET", "omega/blueprints")["blueprints"]) == 1
    request(client, "POST", f"omega/blueprints/{bid}/run", {"confirmed": False}, 403)
    driver = Mock(return_value={"ok": True, "results": [], "message": "Simulated success"})
    monkeypatch.setattr(omega, "run_workflow", driver)
    assert request(client, "POST", f"omega/blueprints/{bid}/run", {"confirmed": True})["ok"]
    assert driver.call_args.args[0][0]["action"] == "open_app"
    request(client, "DELETE", f"omega/blueprints/{bid}", {"confirmed": False}, 403)
    assert request(client, "DELETE", f"omega/blueprints/{bid}", {"confirmed": True})["ok"]
    assert request(client, "GET", "omega/blueprints")["blueprints"] == []
    events = request(client, "GET", "omega/events")["events"]
    assert {"blueprint_saved", "blueprint_deleted", "blueprint_executed"} <= {e["action"] for e in events}
    assert all("message" not in e for e in events)
    with closing(sqlite3.connect(omega.DB)) as conn:
        assert conn.execute("SELECT COUNT(*) FROM events").fetchone()[0] >= 3
    request(client, "POST", "omega/events/clear", {"confirmed": False}, 403)
    request(client, "POST", "omega/events/clear", {"confirmed": True})
    assert not request(client, "GET", "omega/events")["events"]
    # Actual models handler with deterministic offline transport, no provider traffic.
    real = httpx.AsyncClient
    def offline(req):
        raise httpx.ConnectError("synthetic offline", request=req)
    monkeypatch.setattr(httpx, "AsyncClient", lambda *a, **k: real(*a, **{**k, "transport": httpx.MockTransport(offline)}))
    assert request(client, "GET", "omega/models")["online"] is False


@pytest.mark.parametrize("step", [
    {"action": []}, {"action": {}}, {"action": "wait", "seconds": True},
    {"action": "wait", "seconds": "nan"}, {"action": "wait", "seconds": 6},
    {"action": "open_website", "url": "file:///outside"},
    {"action": "open_website", "url": "https://user:pass@example.invalid"},
    {"action": "hotkey", "name": "invalid"}, {"action": "search_files", "query": ""},
])
def test_blueprint_rejects_bad_steps(client, step):
    request(client, "POST", "omega/blueprints", {"name": "QA invalid", "steps": [step]}, 400)


@pytest.fixture
def relay_state():
    notes.reset()
    bundles.reset()
    yield
    notes.reset()
    bundles.reset()


def envelope():
    return {k: base64.b64encode(bytes(n)).decode() for k, n in
            (("salt", 16), ("nonce", 12), ("ciphertext", 32))}


def test_note_relay_retention(client, relay_state, monkeypatch):
    import time
    clock = time.time()
    monkeypatch.setattr(notes.time, "time", lambda: clock)
    data = envelope()
    assert notes.publish("deviceA", data)["sequence"] == 1
    assert notes.pull(0, "deviceA")["entries"] == []
    entries = notes.pull(0, "deviceB")["entries"]
    assert entries[0]["envelope"] == data
    entries[0]["envelope"]["ciphertext"] = "mutated copy"
    assert notes.pull(0, "deviceB")["entries"][0]["envelope"] == data
    assert notes.pull(1, "deviceB")["entries"] == []
    assert request(client, "GET", "completion/sync/status")["message_count"] == 1
    clock += notes.TTL_SECONDS + 2
    assert request(client, "GET", "completion/sync/status")["message_count"] == 0
    assert notes.pull(0, "deviceB")["entries"] == []


@pytest.mark.parametrize("device,data", [
    ("", envelope()), ("bad device", envelope()), ("device", {}),
    ("device", {**envelope(), "plaintext": "forbidden"}),
    ("device", {**envelope(), "nonce": "invalid!"}),
    ("device", {**envelope(), "salt": "AAAA"}),
])
def test_note_relay_rejects_bad_envelopes(relay_state, device, data):
    with pytest.raises(ValueError):
        notes.publish(device, data)
    assert notes.status()["message_count"] == 0


def test_bundle_relay_lifecycle(relay_state, monkeypatch):
    import time
    clock = time.monotonic()
    monkeypatch.setattr(bundles.time, "monotonic", lambda: clock)
    raw = b"JV-SYNC-153\0" + bytes(48)
    payload = base64.b64encode(raw).decode()
    digest = hashlib.sha256(raw).hexdigest()
    with pytest.raises(ValueError):
        bundles.publish("deviceA", payload, "0" * 64)
    with pytest.raises(ValueError):
        bundles.publish("invalid device", payload, digest)
    for _ in range(bundles.MAX_ENTRIES + 2):
        bundles.publish("deviceA", payload, digest)
    assert bundles.status()["queued_ciphertext_packages"] == bundles.MAX_ENTRIES
    assert bundles.pull(0, "deviceA")["entries"] == []
    entry = bundles.pull(0, "deviceB")["entries"][0]
    assert entry["sequence"] == 3 and entry["bundle"] == payload and entry["sha256"] == digest
    assert bundles.pull(entry["sequence"], "deviceB")["entries"][0]["sequence"] == 4
    clock += bundles.TTL + 1
    assert bundles.status()["queued_ciphertext_packages"] == 0


@pytest.mark.parametrize("token", ["é", "తెలుగు", "wrong"])
def test_phone_rejects_invalid_token(monkeypatch, token):
    monkeypatch.setattr(phone, "_token", "synthetic-token")
    monkeypatch.setattr(emergency, "suspended", lambda: False)
    handler = object.__new__(phone.Handler)
    handler.path = "/pending"
    handler.headers = {"X-Jarvis-Token": token}
    handler.connection = None
    handler.rfile = io.BytesIO()
    responses = []
    handler._reply = lambda code, data, html=False: responses.append(code)
    handler.do_GET()
    assert responses == [403]


@pytest.fixture
def inf_state(tmp_path, monkeypatch):
    monkeypatch.setattr(infinity, "DB", tmp_path / "infinity.db")
    monkeypatch.setattr(infinity, "SKILL_DIR", tmp_path / "skills")
    return tmp_path


def test_tool_permissions(client, inf_state):
    assert request(client, "GET", "infinity/health")["ok"]
    tools = request(client, "GET", "infinity/tools")["tools"]
    assert any(t["id"] == "sandbox" and t["enabled"] for t in tools)
    request(client, "PUT", "infinity/tools/sandbox", {"enabled": False})
    request(client, "POST", "infinity/inspect-code", {"code": "x=1"}, 400)
    request(client, "PUT", "infinity/tools/sandbox", {"enabled": True})
    assert request(client, "POST", "infinity/inspect-code", {"code": "x=1"})["issues"] == []
    request(client, "PUT", "infinity/tools/unknown", {"enabled": True}, 400)


def test_declarative_skills(client, inf_state, monkeypatch):
    from backend import automation
    directory = infinity.SKILL_DIR
    directory.mkdir()
    (directory / "valid.json").write_text(json.dumps({"name": "QA", "steps": [{"action": "wait", "seconds": 0}]}))
    (directory / "invalid.json").write_text(json.dumps({"name": "Bad", "steps": [{"action": "shell"}]}))
    (directory / "malformed.json").write_text("{")
    skills = request(client, "GET", "infinity/skills")["skills"]
    assert [s["id"] for s in skills] == ["valid"]
    driver = Mock(return_value={"ok": True})
    monkeypatch.setattr(automation, "run_workflow", driver)
    request(client, "POST", "infinity/skills/valid/run", {"confirmed": False}, 403)
    driver.assert_not_called()
    assert request(client, "POST", "infinity/skills/valid/run", {"confirmed": True})["ok"]
    driver.assert_called_once_with([{"action": "wait", "seconds": 0.0}])
    request(client, "POST", "infinity/skills/invalid/run", {"confirmed": True}, 400)


def test_mocked_team_translation(client, inf_state, monkeypatch):
    generate = AsyncMock(side_effect=["assumptions", "plan", "review", "hola"])
    monkeypatch.setattr(infinity, "generate", generate)
    result = request(client, "POST", "infinity/team", {"task": "Synthetic plan"})
    assert [x["role"] for x in result["agents"]] == ["Researcher", "Builder", "Reviewer"]
    assert result["executed_actions"] == 0
    assert request(client, "POST", "infinity/translate", {"text": "hello", "target": "Spanish"})["translation"] == "hola"
    assert generate.await_count == 4
    assert request(client, "POST", "infinity/router", {"task": "design"})["recommended"] == "local"


def test_legacy_infinity_api(client, inf_state, monkeypatch):
    workspace = inf_state / "workspace"
    workspace.mkdir()
    monkeypatch.setenv("JARVIS_WORKSPACE", str(workspace))
    monkeypatch.setattr(infinity, "SNAPSHOTS", inf_state / "snapshots")
    monkeypatch.setattr(omega, "DB", inf_state / "omega.db")
    assert request(client, "GET", "infinity/health")["version"] == "5.0.0"
    assert request(client, "GET", "infinity/graph")["nodes"] == []
    first = request(client, "POST", "infinity/graph/nodes", {"title": "Jarvis", "kind": "project", "detail": "Personal OS"})["id"]
    second = request(client, "POST", "infinity/graph/nodes", {"title": "Home", "kind": "idea", "detail": "Design"})["id"]
    request(client, "POST", "infinity/graph/links", {"source": first, "target": second, "label": "builds"})
    assert len(request(client, "GET", "infinity/graph")["links"]) == 1
    request(client, "DELETE", f"infinity/graph/nodes/{first}", {"confirmed": False}, 403)
    request(client, "DELETE", f"infinity/graph/nodes/{first}", {"confirmed": True})
    assert request(client, "GET", "infinity/graph")["links"] == []
    password = "test-password-123"
    private = "private sample text"
    ident = request(client, "POST", "infinity/vault", {"title": "Draft", "content": private, "password": password})["id"]
    assert private not in str(request(client, "GET", "infinity/vault"))
    request(client, "POST", f"infinity/vault/{ident}/open", {"password": "bad"}, 400)
    assert request(client, "POST", f"infinity/vault/{ident}/open", {"password": password})["content"] == private
    request(client, "DELETE", f"infinity/vault/{ident}", {"confirmed": False}, 403)
    request(client, "DELETE", f"infinity/vault/{ident}", {"confirmed": True})
    file = workspace / "notes.py"
    file.write_text("print(1)\n", encoding="utf-8")
    request(client, "POST", "infinity/snapshots", {"path": str(file), "confirmed": False}, 403)
    snapshot = request(client, "POST", "infinity/snapshots", {"path": str(file), "confirmed": True})["id"]
    file.write_text("print(2)\n", encoding="utf-8")
    request(client, "POST", f"infinity/snapshots/{snapshot}/restore", {"confirmed": False}, 403)
    request(client, "POST", f"infinity/snapshots/{snapshot}/restore", {"confirmed": True})
    assert file.read_text() == "print(1)\n"
    assert len(request(client, "GET", "infinity/snapshots")["snapshots"]) == 2
    outside = inf_state / "not-allowed.py"
    outside.write_text("print(3)")
    request(client, "POST", "infinity/snapshots", {"path": str(outside), "confirmed": True}, 400)
    assert request(client, "POST", "infinity/inspect-code", {"code": 'eval("1")', "language": "python"})["issues"][0]["line"] == 1
    assert request(client, "POST", "infinity/inspect-code", {"code": "foo(", "language": "python"})["issues"][0]["severity"] == "error"
    assert len(request(client, "GET", "infinity/tools")["tools"]) > 10
    request(client, "PUT", "infinity/tools/team", {"enabled": False})
    request(client, "POST", "infinity/team", {"task": "hello"}, 400)
    request(client, "PUT", "infinity/tools/team", {"enabled": True})
    monkeypatch.setattr(infinity, "generate", AsyncMock(side_effect=["Research", "Build", "Review"]))
    assert len(request(client, "POST", "infinity/team", {"task": "Create a software plan"})["agents"]) == 3
    directory = infinity.SKILL_DIR
    directory.mkdir()
    (directory / "okay.json").write_text(json.dumps({"name": "Allowed", "steps": [{"action": "open_app", "app": "notepad"}]}))
    (directory / "blocked.json").write_text(json.dumps({"name": "Blocked", "steps": [{"action": "shell", "command": "id"}]}))
    skills = request(client, "GET", "infinity/skills")["skills"]
    assert len(skills) == 1 and skills[0]["name"] == "Allowed"
    request(client, "POST", "infinity/skills/okay/run", {"confirmed": False}, 403)
    from backend import automation
    driver = Mock(return_value={"ok": True, "results": []})
    monkeypatch.setattr(automation, "run_workflow", driver)
    request(client, "POST", "infinity/skills/okay/run", {"confirmed": True})
    driver.assert_called_once_with([{"action": "open_app", "app": "notepad"}])


def test_skill_link_is_not_read(client, inf_state, monkeypatch):
    # Simulate the link flag to avoid Windows symlink privilege requirements.
    from pathlib import Path
    directory = infinity.SKILL_DIR
    directory.mkdir()
    candidate = directory / "linked.json"
    candidate.write_text(json.dumps({"name": "Linked", "steps": [{"action": "wait", "seconds": 0}]}))
    original = Path.is_symlink
    monkeypatch.setattr(Path, "is_symlink", lambda p: p == candidate or original(p))
    assert request(client, "GET", "infinity/skills")["skills"] == []
