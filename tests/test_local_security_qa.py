"""Managed migrations of local Singularity and Quantum legacy assertions.
External inference is mocked; all file mutations use synthetic fixtures.
"""
import sqlite3
from contextlib import closing
from unittest.mock import patch

import pytest

from backend import nexus_quantum as q
from backend import nexus_singularity as sg
from backend.core import loopback


@pytest.fixture
def local_case(tmp_path, monkeypatch):
    ws = tmp_path / "workspace"
    ws.mkdir()
    (tmp_path / "Downloads").mkdir()
    data = tmp_path / "data"
    data.mkdir()
    monkeypatch.setenv("JARVIS_WORKSPACE", str(ws))
    monkeypatch.setattr(sg.Path, "home", classmethod(lambda cls: tmp_path))
    for mod in (sg, q):
        monkeypatch.setattr(mod, "DATA", data)
        monkeypatch.setattr(mod, "DB", data / (mod.__name__.split(".")[-1] + ".db"))
    monkeypatch.setattr(sg, "_PROPOSALS", {})
    return ws


def call(client, method, group, path, body=None, status=200):
    kwargs = {} if body is None else {"json": body}
    response = client.request(method, "/nexus/" + group + path, **kwargs)
    assert response.status_code == status, (path, response.status_code, response.text[:400])
    return response.json()


def test_singularity_project(client, local_case):
    g = "singularity"
    assert call(client, "GET", g, "/health")["version"] == "6.0.0"
    assert len(call(client, "GET", g, "/permissions")["items"]) == 7
    body = {"name": "QA project", "template": "web"}
    call(client, "PUT", g, "/permissions/local_files", {"enabled": False})
    call(client, "POST", g, "/project/preview", body, 403)
    call(client, "PUT", g, "/permissions/local_files", {"enabled": True})
    call(client, "POST", g, "/project/preview", {"name": "../breakout"}, 400)
    token = call(client, "POST", g, "/project/preview", body)["token"]
    call(client, "POST", g, "/project/create", {"token": token}, 403)
    call(client, "POST", g, "/project/create", {"token": token, "confirmed": True})
    assert (local_case / "QA project" / "index.html").is_file()
    call(client, "POST", g, "/project/create", {"token": token, "confirmed": True}, 400)
    call(client, "POST", g, "/project/preview", body, 400)
    call(client, "POST", g, "/project/preview", {"name": "bad<>name"}, 400)
    docs = call(client, "POST", g, "/documentation/preview", {"path": str(local_case / "QA project")})
    assert call(client, "POST", g, "/documentation/create", {"token": docs["token"], "confirmed": True})["ok"]
    assert (local_case / "QA project" / "JARVIS_PROJECT_GUIDE.md").exists()
    call(client, "POST", g, "/documentation/create", {"token": docs["token"], "confirmed": True}, 400)


def test_singularity_context_and_twin(client, local_case):
    g = "singularity"
    notes = local_case / "notes.txt"
    notes.write_text("QA project notes", encoding="utf-8")
    assert "QA project notes" in call(client, "POST", g, "/context", {"path": str(notes)})["excerpt"]
    outside = local_case.parent / "outside.txt"
    outside.write_text("synthetic outside")
    call(client, "POST", g, "/context", {"path": str(outside)}, 400)
    assert not call(client, "POST", g, "/twin", {"steps": [{"action": "open_app", "app": "notepad"}]})["executed"]
    call(client, "POST", g, "/twin", {"steps": [{"action": "shell", "command": "echo unsafe"}]}, 400)
    assert any(x["name"] == "notes.txt" for x in call(client, "POST", g, "/universal-search", {"query": "notes"})["files"])


def test_singularity_database(client, local_case):
    db = local_case / "qa.sqlite"
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute("CREATE TABLE people(name TEXT,age INTEGER)")
        conn.execute("INSERT INTO people VALUES (?,?)", ("Ada", 37))
    g = "singularity"
    path = {"path": str(db)}
    assert call(client, "POST", g, "/database/schema", path)["schema"][0]["table"] == "people"
    body = {**path, "query": "SELECT * FROM people"}
    call(client, "POST", g, "/database/query", body, 403)
    call(client, "POST", g, "/database/query", {**path, "query": "UPDATE people SET age=1", "confirmed": True}, 400)
    assert call(client, "POST", g, "/database/query", {**body, "confirmed": True})["rows"] == [["Ada", 37]]
    with patch.object(sg, "generate", return_value="SELECT name FROM people"):
        assert call(client, "POST", g, "/database/suggest", {**path, "query": "List names"})["suggested_sql"] == "SELECT name FROM people"
    with patch.object(sg, "generate", return_value="DROP TABLE people"):
        call(client, "POST", g, "/database/suggest", {**path, "query": "Delete data"}, 400)
    with closing(sqlite3.connect(db)) as conn:
        assert conn.execute("SELECT * FROM people").fetchall() == [("Ada", 37)]


def test_singularity_study_and_notes(client, local_case):
    g = "singularity"
    assert len(call(client, "POST", g, "/study", {"notes": "HTML: HyperText Markup Language\nCSS: Cascading Style Sheets"})["cards"]) == 2
    assert len(call(client, "POST", g, "/study/quiz", {"notes": "HTML: HyperText Markup Language\nCSS: Cascading Style Sheets\nHTTP: Hypertext Transfer Protocol"})["questions"]) == 3
    call(client, "POST", g, "/device-notes", {"title": "phone", "body": "QA follow-up"})
    assert call(client, "GET", g, "/device-notes")["notes"][0]["body"] == "QA follow-up"
    assert call(client, "GET", g, "/diagnostics")["ok"]
    assert call(client, "GET", g, "/analytics")["ok"]
    assert call(client, "GET", g, "/history")["events"]
    call(client, "POST", g, "/video/frame", {"image": "data:image/jpeg;base64," + "A" * 700, "confirmed": False}, 403)


def test_singularity_organizer_roundtrip(client, local_case):
    src = local_case.parent / "Downloads" / "picture.png"
    src.write_bytes(b"QA image")
    g = "singularity"
    plan = call(client, "GET", g, "/organizer/preview")
    assert len(plan["items"]) == 1
    body = {"token": plan["token"]}
    call(client, "POST", g, "/organizer/apply", body, 403)
    result = call(client, "POST", g, "/organizer/apply", {**body, "confirmed": True})
    assert result["moved"] == 1
    assert not src.exists()
    assert call(client, "POST", g, "/organizer/undo", {"receipt": result["receipt"], "confirmed": True})["restored"] == 1
    assert src.read_bytes() == b"QA image"


def test_organizer_same_size_edit_not_moved(client, local_case):
    src = local_case.parent / "Downloads" / "picture.png"
    src.write_bytes(b"old")
    token = call(client, "GET", "singularity", "/organizer/preview")["token"]
    src.write_bytes(b"new")
    result = call(client, "POST", "singularity", "/organizer/apply", {"token": token, "confirmed": True})
    assert result["moved"] == 0
    assert src.read_bytes() == b"new"


def test_selected_file_rejects_symlink(client, local_case, monkeypatch):
    # Mock the link check on a synthetic regular file: no Windows elevation required.
    target = local_case / "notes.txt"
    target.write_text("synthetic")
    original = sg.Path.is_symlink
    monkeypatch.setattr(sg.Path, "is_symlink", lambda p: p == target or original(p))
    with pytest.raises(ValueError, match="Symbolic links"):
        sg.selected_file(str(target))


def test_quantum_permission_defaults(client, local_case):
    g = "quantum"
    assert call(client, "GET", g, "/health")["version"] == "7.0.0"
    assert len(call(client, "GET", g, "/permissions")["items"]) == 10
    for url in ("http://localhost", "https://127.0.0.1/"):
        call(client, "POST", g, "/browser/preview", {"url": url}, 403)
    code = {"language": "python", "source": "print(1)"}
    call(client, "POST", g, "/sandbox/run", code, 403)
    call(client, "POST", g, "/sandbox/run", {**code, "confirmed": True}, 403)


def test_quantum_local_files(client, local_case):
    g = "quantum"
    source = local_case / "project.py"
    source.write_text('API_KEY = "synthetic-secret-value"\n# python project\nprint("ok")', encoding="utf-8")
    outside = local_case.parent / "outside.py"
    outside.write_text("synthetic outside")
    assert call(client, "POST", g, "/files/search", {"folder": str(local_case), "query": "python project"})["results"][0]["title"] == "project.py"
    call(client, "POST", g, "/files/search", {"folder": str(local_case.parent), "query": "secret"}, 403)
    assert call(client, "POST", g, "/files/inspect", {"path": str(source)})["checks"]
    call(client, "POST", g, "/files/inspect", {"path": str(outside)}, 400)
    result = call(client, "POST", g, "/redact", {"text": "email test@example.com; password=syntheticsecret"})
    assert result["redactions"] >= 2 and "test@example.com" not in result["text"]


def test_quantum_task_queue(client, local_case):
    g = "quantum"
    identifier = call(client, "POST", g, "/tasks", {"kind": "diagnostics", "payload": {}})["id"]
    path = "/tasks/" + identifier + "/run"
    call(client, "POST", g, path, {"confirmed": False}, 403)
    assert call(client, "POST", g, path, {"confirmed": True})["status"] == "done"
    call(client, "POST", g, path, {"confirmed": True}, 400)
    call(client, "POST", g, "/tasks", {"kind": "shell", "payload": {"command": "echo denied"}}, 400)
    assert call(client, "GET", g, "/timeline")["events"]


def test_quantum_meeting_and_model_routing(client, local_case):
    g = "quantum"
    body = {"transcript": "Ava: I will prepare the demo by Friday.\nBen: We need tests."}
    call(client, "POST", g, "/meeting/extract", body, 403)
    call(client, "PUT", g, "/permissions/meeting", {"enabled": True})
    result = call(client, "POST", g, "/meeting/extract", body)
    assert result["utterances"] == 2 and len(result["action_candidates"]) == 1
    with patch.object(q, "ollama_models", return_value=["qwen2.5-coder:7b", "llava:7b"]):
        assert "coder" in call(client, "POST", g, "/models/route", {"task": "coding and debugging"})["model"]
    with patch.object(q, "_research_search", return_value=[{"title": "Example", "url": "https://example.com/", "snippet": "QA research fixture"}]):
        assert call(client, "POST", g, "/research", {"query": "project usefulness", "synthesis": False})["sources"]


@pytest.mark.parametrize("status,payload,valid", [(200, b"{}", True), (302, b"", False), (200, b"12345", False)])
def test_loopback_probe_boundaries(status, payload, valid):
    with patch.object(loopback, "HTTPConnection") as factory:
        conn = factory.return_value
        response = conn.getresponse.return_value.__enter__.return_value
        response.status = status
        response.read.return_value = payload
        if valid:
            assert loopback.get_local(11434, "/api/tags", .5, 4) == payload
        else:
            with pytest.raises(ValueError):
                loopback.get_local(11434, "/api/tags", .5, 4)
        factory.assert_called_once_with("127.0.0.1", 11434, timeout=.5)
        conn.close.assert_called_once()


def test_loopback_probe_invalid_path():
    with patch.object(loopback, "HTTPConnection") as factory:
        with pytest.raises(ValueError):
            loopback.get_local(11434, "https://example.com/", .5)
        factory.assert_not_called()
