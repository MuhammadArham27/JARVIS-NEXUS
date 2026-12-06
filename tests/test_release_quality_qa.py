"""Reviewed legacy assertions and release-security regressions.

Only synthetic files, models, peripheral mocks and isolated databases.
"""
import asyncio
import base64
import io
import json
import sqlite3
import wave
from contextlib import closing
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

import pytest

from backend import automation
from backend import nexus_quantum as quantum
from backend import nexus_services as services
from backend import nexus_singularity as singularity


def test_legacy_ultimate_workflow(client, tmp_path, monkeypatch):
    """Migrate the original v6 ULTIMATE smoke assertions without launching apps."""
    monkeypatch.setattr(services, "DATA", tmp_path)
    monkeypatch.setattr(services, "DB", tmp_path / "tasks.db")
    monkeypatch.setattr(services, "_plans", {})
    assert client.get("/health").status_code == 200
    for path in ("capabilities", "system"):
        assert client.get("/nexus/" + path).json()["ok"]
    assert isinstance(client.get("/nexus/voice-models").json()["models"], list)
    for path, body in (
        ("screen", {"question": "Hello"}),
        ("email/send", {"to": "qa@example.invalid", "body": "Synthetic"}),
        ("agent/execute", {"plan_id": "invalid"}),
        ("phone/start", {"confirmed": False}),
    ):
        assert client.post("/nexus/" + path, json=body).status_code == 403
    due = (datetime.now(UTC) + timedelta(days=2)).isoformat()
    response = client.post("/nexus/reminders", json={"title": "QA", "due_at": due})
    assert response.status_code == 200
    rows = client.get("/nexus/reminders").json()["reminders"]
    assert len(rows) == 1
    assert client.delete("/nexus/reminders/" + str(rows[0]["id"])).json()["ok"]
    assert not client.get("/nexus/reminders").json()["reminders"]
    assert not client.get("/nexus/reminders/due").json()["due"]
    assert client.post("/nexus/document", json={"path": "../outside.txt", "question": "read"}).status_code == 400
    steps = [{"action": "open_app", "app": "notepad"}, {"action": "wait", "seconds": 1}]
    model = AsyncMock(return_value=json.dumps({"steps": steps}))
    execute = Mock(return_value={"ok": True, "message": "Simulated"})
    monkeypatch.setattr(services, "generate", model)
    monkeypatch.setattr(automation, "run_workflow", execute)
    plan = client.post("/nexus/agent/plan", json={"task": "Open approved app and wait"}).json()
    assert plan["ok"] and plan["steps"] == steps and not plan["executed"]
    execute.assert_not_called()
    body = {"plan_id": plan["plan_id"], "confirmed": True}
    assert client.post("/nexus/agent/execute", json=body).status_code == 200
    execute.assert_called_once_with(steps)
    assert client.post("/nexus/agent/execute", json=body).status_code == 400
    assert execute.call_count == 1


def test_legacy_quantum_extended(client, tmp_path, monkeypatch):
    """Migrate origin, fallback, model, WAV and automatic queue assertions."""
    import vosk

    workspace = tmp_path / "workspace"
    workspace.mkdir()
    source = workspace / "sample.py"
    source.write_text('print("hello")\n', encoding="utf-8")
    monkeypatch.setenv("JARVIS_WORKSPACE", str(workspace))
    monkeypatch.setattr(quantum, "DB", tmp_path / "quantum.db")
    monkeypatch.setattr(quantum, "DATA", tmp_path)
    monkeypatch.setattr(singularity, "DB", tmp_path / "singularity.db")
    monkeypatch.setattr(quantum, "_QUEUE_WORKER", None)
    monkeypatch.setattr(quantum, "_QUEUE_ACTIVE", False)
    base = "/nexus/quantum"
    assert client.post(base + "/redact", json={"text": "qa@example.invalid"},
                       headers={"Origin": "https://untrusted.example"}).status_code == 403
    assert client.post(base + "/redact", json={"text": "qa@example.invalid"},
                       headers={"Origin": "http://127.0.0.1:5173"}).status_code == 200
    with monkeypatch.context() as patch:
        patch.setattr("httpx.AsyncClient.post", AsyncMock(side_effect=OSError("Synthetic model offline")))
        result = client.post(base + "/files/semantic", json={"folder": str(workspace), "query": "hello"})
        assert result.status_code == 200
        assert "fallback" in result.json()["mode"].lower()
    monkeypatch.setattr(quantum, "ollama_models", AsyncMock(return_value=["qa-model"]))
    monkeypatch.setattr(quantum, "local_generate", AsyncMock(return_value="Synthetic model response"))
    assert client.post(base + "/models/ask", json={"model": "wrong-model", "prompt": "hi"}).status_code == 400
    result = client.post(base + "/models/ask", json={"model": "qa-model", "prompt": "hi"})
    assert result.status_code == 200 and result.json()["answer"] == "Synthetic model response"
    result = client.post(base + "/files/test-suggestions", json={"path": str(source)})
    assert result.status_code == 200 and result.json()["suggestions"] == "Synthetic model response"

    class Recognizer:
        def __init__(self, *_):
            self.seen = 0

        def AcceptWaveform(self, block):
            self.seen += len(block)
            return False

        def FinalResult(self):
            assert self.seen == 320
            return json.dumps({"text": "Synthetic speech"})

    monkeypatch.setattr(vosk, "KaldiRecognizer", Recognizer)
    assert client.put(base + "/permissions/meeting", json={"enabled": True}).status_code == 200
    blob = io.BytesIO()
    with wave.open(blob, "wb") as stream:
        stream.setnchannels(1)
        stream.setsampwidth(2)
        stream.setframerate(16000)
        stream.writeframes(bytes(320))
    audio = base64.b64encode(blob.getvalue()).decode("ascii")
    assert client.post(base + "/meeting/wav", json={"audio": audio, "confirmed": False}).status_code == 403
    result = client.post(base + "/meeting/wav", json={"audio": audio, "confirmed": True})
    assert result.status_code == 200 and result.json()["transcript"] == "Synthetic speech"
    assert client.post(base + "/meeting/wav", json={"audio": "abc", "confirmed": True}).status_code == 422

    async def queue():
        try:
            assert (await quantum.auto_queue(True))["active"]
            await asyncio.sleep(0.02)
            assert not (await quantum.auto_queue(False))["active"]
        finally:
            worker = quantum._QUEUE_WORKER
            if worker is not None:
                worker.cancel()
                await asyncio.gather(worker, return_exceptions=True)

    asyncio.run(queue())


def test_parameterized_sqlite_schema(tmp_path, monkeypatch):
    """Odd table names remain data, not SQL syntax."""
    monkeypatch.setenv("JARVIS_WORKSPACE", str(tmp_path))
    db = tmp_path / "selected.sqlite"
    with closing(sqlite3.connect(db)) as conn, conn:
        conn.execute('CREATE TABLE "table""quoted" (value TEXT)')
        conn.execute('INSERT INTO "table""quoted" VALUES (?)', ("Synthetic",))
    result = singularity.sqlite_schema(str(db))
    assert result["schema"] == [{"table": 'table"quoted', "columns": [{"name": "value", "type": "TEXT"}]}]
    rows = singularity.sqlite_query(str(db), 'SELECT value FROM "table""quoted"')
    assert rows["rows"] == [["Synthetic"]]
    with pytest.raises(ValueError):
        singularity.sqlite_query(str(db), 'DELETE FROM "table""quoted"')


def test_container_only_scratch_flags(monkeypatch, tmp_path):
    """The Docker tmpfs is internal; no host file mounts or elevated privileges."""
    monkeypatch.setattr(quantum, "permitted", lambda *_: None)
    executable = str(tmp_path / "docker.exe")
    monkeypatch.setattr(quantum, "resolve_executable", lambda _: executable)
    run = Mock(return_value=SimpleNamespace(returncode=0, stdout="synthetic", stderr=""))
    monkeypatch.setattr(quantum.subprocess, "run", run)
    assert quantum.sandbox_run("python", "print(1)")["ok"]
    command = run.call_args_list[-1].args[0]
    assert command[0] == executable and "--pull=never" in command
    assert command[command.index("--network") + 1] == "none"
    assert "--read-only" in command and "--privileged" not in command
    assert "-v" not in command and "--volume" not in command
    assert command[command.index("--tmpfs") + 1] == "/tmp:rw,nosuid,nodev,noexec,size=8m,mode=1777"
    assert command[command.index("--user") + 1] == "65534:65534"


def test_expected_boundary_errors_are_redacted(client, monkeypatch):
    """External service errors must not disclose exception contents."""
    monkeypatch.setattr(services, "internet_search", AsyncMock(side_effect=OSError("SYNTHETIC_PRIVATE_ERROR")))
    response = client.post("/nexus/search", json={"query": "Synthetic"})
    assert response.status_code == 503
    assert "SYNTHETIC_PRIVATE_ERROR" not in response.text

def test_fixed_executable_resolution(tmp_path, monkeypatch):
    import os

    from backend.core.executables import resolve_executable

    trusted = tmp_path / "tools"
    trusted.mkdir()
    filename = "git.exe" if os.name == "nt" else "git"
    executable = trusted / filename
    executable.write_bytes(b"synthetic executable placeholder")
    executable.chmod(0o700)
    local = tmp_path / filename
    local.write_bytes(b"synthetic local shadow")
    local.chmod(0o700)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PATH", os.pathsep.join((".", str(tmp_path), str(trusted))))
    assert resolve_executable("git") == str(executable.resolve())
    monkeypatch.setenv("PATH", os.pathsep.join((".", str(tmp_path))))
    assert resolve_executable("git") is None
    with pytest.raises(ValueError):
        resolve_executable("unapproved")

def test_node_syntax_env_and_windows_app_allowlist(monkeypatch, tmp_path):
    from backend.core.executables import node_syntax_env, resolve_windows_app

    monkeypatch.setenv("NODE_OPTIONS", "--require untrusted-module")
    monkeypatch.setenv("NODE_PATH", str(tmp_path))
    monkeypatch.setenv("NODE_V8_COVERAGE", str(tmp_path))
    monkeypatch.setenv("JARVIS_SYNTHETIC_SECRET", "synthetic")
    monkeypatch.setenv("PATH", str(tmp_path))
    env = node_syntax_env()
    assert env["PATH"] == str(tmp_path)
    assert not any(key.startswith("NODE_") for key in env)
    assert "JARVIS_SYNTHETIC_SECRET" not in env
    with pytest.raises(ValueError):
        resolve_windows_app("../notepad.exe")
    with pytest.raises(ValueError):
        resolve_windows_app("powershell.exe")


def test_unavailable_approved_app_fails_without_launch(monkeypatch):
    from backend import automation, tools

    def unexpected(*_args, **_kwargs):
        pytest.fail("An unavailable application must not be launched.")

    monkeypatch.setattr(automation, "resolve_windows_app", lambda _: None)
    monkeypatch.setattr(tools, "resolve_windows_app", lambda _: None)
    monkeypatch.setattr(automation.os, "startfile", unexpected, raising=False)
    monkeypatch.setattr(tools.subprocess, "Popen", unexpected)
    assert not automation.open_app("notepad")["ok"]
    assert not tools.open_app("notepad")["ok"]
