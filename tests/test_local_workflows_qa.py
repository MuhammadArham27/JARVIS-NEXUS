"""Isolated local workflow and phone-handler regression tests."""
import hashlib
import io
import json
import sqlite3
from contextlib import closing

import pytest

from backend import nexus_complete, nexus_infinity, nexus_phone, nexus_stable
from backend.core import emergency


@pytest.fixture
def local_workspace(tmp_path, monkeypatch):
    monkeypatch.setenv("JARVIS_WORKSPACE", str(tmp_path))
    return tmp_path


@pytest.fixture
def complete_session(client, local_workspace, monkeypatch):
    # Independent synthetic identity, no dependence on test ordering.
    monkeypatch.setattr(nexus_complete, "DB", local_workspace / "complete-qa.db")
    monkeypatch.setattr(nexus_complete, "BACKUPS", local_workspace / "backups")
    monkeypatch.setattr(nexus_complete, "TOKENS", {})
    password = "qa-local-fixture-passphrase"
    assert client.post("/nexus/complete/auth/enroll", json={"passphrase": password, "confirmed": True}).status_code == 200
    response = client.post("/nexus/complete/auth/login", json={"passphrase": password})
    assert response.status_code == 200
    headers = {"X-Jarvis-Session": response.json()["token"]}
    yield headers
    assert client.post("/nexus/complete/auth/logout", headers=headers).status_code == 200


def test_complete_mission_roundtrip(client, local_workspace, complete_session):
    target = local_workspace / "qa.txt"
    target.write_text("original", encoding="utf-8")
    base = "/nexus/complete/missions"
    response = client.post(base + "/preview", json={"steps": [
        {"kind": "write_text", "path": "qa.txt", "content": "updated"},
        {"kind": "read_excerpt", "path": "qa.txt"},
    ]})
    assert response.status_code == 200, response.text
    plan = response.json()
    endpoint = base + "/" + plan["id"]
    assert target.read_text(encoding="utf-8") == "original"
    approval = {"sha256": plan["sha256"], "confirmed": True}
    assert client.post(endpoint + "/run", json=approval).status_code == 403
    assert client.post(endpoint + "/run", json={**approval, "confirmed": False}, headers=complete_session).status_code == 403
    assert client.post(endpoint + "/run", json={**approval, "sha256": "0" * 64}, headers=complete_session).status_code == 403
    run = client.post(endpoint + "/run", json=approval, headers=complete_session)
    assert run.status_code == 200, run.text
    assert run.json()["state"] == "verified"
    assert target.read_text(encoding="utf-8") == "updated"
    assert client.post(endpoint + "/run", json=approval, headers=complete_session).status_code == 403
    assert client.post(endpoint + "/rollback", json={"confirmed": False}, headers=complete_session).status_code == 403
    rollback = client.post(endpoint + "/rollback", json={"confirmed": True}, headers=complete_session)
    assert rollback.status_code == 200 and rollback.json()["state"] == "rolled_back"
    assert target.read_text(encoding="utf-8") == "original"
    assert client.get(base).status_code == 200


def test_complete_stale_preview(client, local_workspace, complete_session):
    path = local_workspace / "stale.txt"
    path.write_text("before", encoding="utf-8")
    base = "/nexus/complete/missions"
    plan = client.post(base + "/preview", json={"steps": [
        {"kind": "write_text", "path": "stale.txt", "content": "planned"},
    ]}).json()
    path.write_text("changed outside mission", encoding="utf-8")
    response = client.post(base + "/" + plan["id"] + "/run",
                           json={"sha256": plan["sha256"], "confirmed": True}, headers=complete_session)
    assert response.status_code == 403
    assert path.read_text(encoding="utf-8") == "changed outside mission"


def test_complete_rollback_refuses_modified_file(client, local_workspace, complete_session):
    path = local_workspace / "rollback.txt"
    path.write_text("before", encoding="utf-8")
    base = "/nexus/complete/missions"
    plan = client.post(base + "/preview", json={"steps": [
        {"kind": "write_text", "path": "rollback.txt", "content": "planned"},
    ]}).json()
    endpoint = base + "/" + plan["id"]
    assert client.post(endpoint + "/run", json={"sha256": plan["sha256"], "confirmed": True},
                       headers=complete_session).json()["state"] == "verified"
    path.write_text("keep new edit", encoding="utf-8")
    assert client.post(endpoint + "/rollback", json={"confirmed": True}, headers=complete_session).status_code == 403
    assert path.read_text(encoding="utf-8") == "keep new edit"


def test_complete_preferences_notifications_activity(client, complete_session):
    base = "/nexus/complete"
    status = client.get(base + "/auth/status").json()
    assert status["enrolled"] and not status["temporarily_locked"]
    pref = {"key": "theme", "value": "purple"}
    assert client.post(base + "/preferences", json=pref).status_code == 403
    assert client.post(base + "/preferences", json={**pref, "value": "invalid"}, headers=complete_session).status_code == 400
    assert client.post(base + "/preferences", json=pref, headers=complete_session).status_code == 200
    assert client.get(base + "/preferences").json()["settings"]["theme"] == "purple"
    notice = {"title": "QA", "message": "Synthetic notification"}
    assert client.post(base + "/notifications", json=notice).status_code == 403
    result = client.post(base + "/notifications", json=notice, headers=complete_session)
    assert result.status_code == 200 and result.json()["delivery"] == "local_inbox_only"
    assert any(item["id"] == result.json()["id"] and item["message"] == notice["message"]
               for item in client.get(base + "/notifications").json()["items"])
    activity = client.get(base + "/activity").json()
    assert activity["metadata_only"] and any(item["category"] == "notification" for item in activity["events"])
    assert notice["message"] not in json.dumps(activity)


@pytest.mark.parametrize("query,hit,miss", [
    ("100%", "100% ready", "100X ready"),
    ("a_b", "a_b", "axb"),
    (r"a\b", r"a\b", "ab"),
    ("' OR 1=1 --", "literal ' OR 1=1 --", "unrelated text"),
])
def test_memory_search_literals(client, tmp_path, monkeypatch, query, hit, miss):
    data = tmp_path / "data"
    data.mkdir()
    monkeypatch.setattr(nexus_complete, "ROOT", tmp_path)
    with closing(sqlite3.connect(data / "jarvis_memory.db")) as conn, conn:
        conn.execute("CREATE TABLE memories(content TEXT)")
        conn.execute("CREATE TABLE conversation_turns(content TEXT)")
        conn.executemany("INSERT INTO memories VALUES (?)", [(hit,), (miss,)])
    response = client.post("/nexus/complete/memory/search", json={"query": query})
    assert response.status_code == 200, response.text
    assert response.json()["items"] == [{"source": "memory", "excerpt": hit}]


def test_stable_read_only_mission(client, local_workspace, monkeypatch):
    monkeypatch.setattr(nexus_stable, "DB", local_workspace / "stable-qa.db")
    path = local_workspace / "sample.txt"
    payload = "Synthetic file evidence"
    path.write_text(payload, encoding="utf-8")
    base = "/nexus/stable"
    assert client.post(base + "/missions/preview", json={"steps": [{"kind": "shell"}]}).status_code == 400
    response = client.post(base + "/missions/preview", json={"steps": [
        {"kind": "file_hash", "path": "sample.txt"}, {"kind": "read_excerpt", "path": "sample.txt"},
    ]})
    assert response.status_code == 200, response.text
    plan = response.json()
    endpoint = base + "/missions/" + plan["id"]
    approval = {"sha256": plan["sha256"], "confirmed": True}
    assert client.get(endpoint).json()["state"] == "awaiting_review"
    assert client.post(endpoint + "/execute", json={**approval, "confirmed": False}).status_code == 403
    assert client.post(endpoint + "/execute", json={**approval, "sha256": "0" * 64}).status_code == 403
    result = client.post(endpoint + "/execute", json=approval)
    assert result.status_code == 200, result.text
    assert result.json()["state"] == "verified"
    assert result.json()["results"][0]["result"]["sha256"] == hashlib.sha256(payload.encode()).hexdigest()
    assert result.json()["results"][1]["result"]["excerpt"] == payload
    assert path.read_text(encoding="utf-8") == payload
    assert client.post(endpoint + "/execute", json=approval).status_code == 403
    assert any(item["id"] == plan["id"] for item in client.get(base + "/missions").json()["items"])
    assert any(item["mission"] == plan["id"] and item["outcome"] == "verified"
               for item in client.get(base + "/receipts").json()["items"])


@pytest.mark.parametrize("query,view", [
    ("check diagnostic", "stable"), ("remember this", "memory"),
    ("schedule revision", "productivity"), ("write code", "intelligence"),
    ("camera", "vision"), ("backup", "completion"),
    ("website", "nebula-tools"), ("workflow", "omega"), ("help", "showcase"),
    ("hello there", "chat"),
])
def test_offline_router(client, query, view):
    response = client.post("/nexus/stable/command/route", json={"text": query})
    assert response.status_code == 200
    assert response.json()["view"] == view
    assert response.json()["executed"] is False
    offline = client.post("/nexus/stable/command/offline", json={"text": query}).json()
    assert offline["next_view"] == view and offline["generated_by_llm"] is False


def test_knowledge_graph_lifecycle(client, tmp_path, monkeypatch):
    monkeypatch.setattr(nexus_infinity, "DB", tmp_path / "graph.db")
    base = "/nexus/infinity"
    a = client.post(base + "/graph/nodes", json={"title": "Project", "kind": "project", "detail": "QA"}).json()["id"]
    b = client.post(base + "/graph/nodes", json={"title": "Task", "kind": "task"}).json()["id"]
    assert client.post(base + "/graph/links", json={"source": a, "target": a, "label": "invalid"}).status_code == 400
    assert client.post(base + "/graph/links", json={"source": a, "target": b, "label": "contains"}).status_code == 200
    graph = client.get(base + "/graph").json()
    assert {item["id"] for item in graph["nodes"]} == {a, b}
    assert graph["links"][0]["source"] == a and graph["links"][0]["target"] == b
    endpoint = base + "/graph/nodes/" + str(a)
    assert client.request("DELETE", endpoint, json={"confirmed": False}).status_code == 403
    assert client.request("DELETE", endpoint, json={"confirmed": True}).json()["ok"]
    graph = client.get(base + "/graph").json()
    assert {item["id"] for item in graph["nodes"]} == {b} and graph["links"] == []


@pytest.mark.parametrize("language,code,severity", [
    ("python", "eval('1+1')", "warning"), ("python", "def x(", "error"),
    ("javascript", "element.innerHTML = input;", "review"),
])
def test_static_code_inspector(client, language, code, severity):
    result = client.post("/nexus/infinity/inspect-code", json={"language": language, "code": code})
    assert result.status_code == 200
    assert any(item["severity"] == severity for item in result.json()["issues"])
    assert "No code was executed" in result.json()["notice"]


@pytest.fixture
def phone_state(monkeypatch):
    monkeypatch.setattr(nexus_phone, "_token", "synthetic-token")
    monkeypatch.setattr(nexus_phone, "_commands", [])
    monkeypatch.setattr(emergency, "suspended", lambda: False)
    return nexus_phone


def phone_request(path, payload=None, *, token="synthetic-token", content_type="application/json", raw=None):
    # Call the actual HTTP handler methods with in-memory streams; no LAN bind or real device.
    handler = object.__new__(nexus_phone.Handler)
    handler.path = path
    body = raw if raw is not None else json.dumps(payload).encode("utf-8")
    handler.headers = {"X-Jarvis-Token": token, "Content-Type": content_type, "Content-Length": str(len(body))}
    handler.rfile = io.BytesIO(body)
    handler.connection = None
    result = []
    handler._reply = lambda code, payload, html=False: result.append((code, payload))
    if payload is None and raw is None:
        handler.do_GET()
    else:
        handler.do_POST()
    assert len(result) == 1
    return result[0]


@pytest.mark.parametrize("raw", [b"{", b"[]", b'{"command":5}', b'{"command":null}', b'{"command":""}'])
def test_phone_invalid_body(phone_state, raw):
    assert phone_request("/request", raw=raw)[0] == 400
    assert phone_state.requests()["requests"] == []


def test_phone_token_queue_and_vote(client, phone_state, monkeypatch):
    def unexpected(*args, **kwargs):
        pytest.fail("Phone queue must not invoke the AI")
    monkeypatch.setattr(phone_state, "generate", unexpected)
    assert phone_request("/request", {"command": "Open Notepad"}, token="invalid")[0] == 403
    assert phone_request("/request", {"command": "Open Notepad"}, content_type="text/plain")[0] == 415
    assert phone_request("/request", raw=b"x" * 8193)[0] == 413
    assert phone_request("/request", {"command": "Open Notepad"})[0] == 200
    code, payload = phone_request("/pending")
    assert code == 200 and len(payload["requests"]) == 1
    ident = payload["requests"][0]["id"]
    assert phone_request("/vote", {"id": ident, "vote": "approved"})[0] == 200
    assert phone_request("/notifications")[0] == 403
    assert phone_request("/sync/bundle/pull")[0] == 403
    pending = client.get("/nexus/phone/requests").json()["requests"]
    assert pending[0]["remote_vote"] == "approved" and pending[0]["command"] == "Open Notepad"
    assert client.delete("/nexus/phone/requests/" + ident).json()["removed"]
    assert client.get("/nexus/phone/requests").json()["requests"] == []
    assert phone_request("/missing", {"command": "x"})[0] == 404
    monkeypatch.setattr(emergency, "suspended", lambda: True)
    assert phone_request("/request", {"command": "blocked"})[0] == 403
    assert phone_state.requests()["requests"] == []

def test_cosmos_privacy_counts(client, tmp_path, monkeypatch):
    from backend import nexus_cosmos

    monkeypatch.setattr(nexus_cosmos, "DB", tmp_path / "cosmos.db")
    with nexus_cosmos.database() as conn:
        conn.execute("INSERT INTO cosmos_branches VALUES (?,?,?,?)", ("qa", "Synthetic", None, "2026-01-01"))
    response = client.get("/nexus/cosmos/privacy")
    assert response.status_code == 200, response.text
    assert response.json()["local_data"] == {
        "cosmos_branches": 1, "cosmos_messages": 0, "cosmos_workspaces": 0,
        "cosmos_approvals": 0, "cosmos_traces": 0, "cosmos_watches": 0,
    }


def test_infinity_core_overview_counts(client, tmp_path, monkeypatch):
    from backend import nexus_infinity_core

    monkeypatch.setattr(nexus_infinity_core, "DB", tmp_path / "infinity-core.db")
    nexus_infinity_core.audit("qa_test")
    response = client.get("/nexus/infinity-core/status")
    assert response.status_code == 200, response.text
    assert response.json()["counts"] == {"goals": 0, "aliases": 0, "checks": 0, "timers": 0, "decisions": 1}
