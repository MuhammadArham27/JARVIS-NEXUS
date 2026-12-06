"""Additional release hardening regressions (isolated synthetic state)."""
import pytest

from backend import memory
from backend import nexus_horizon as horizon
from backend import showcase_routes as showcase
from backend.test_memory import main as memory_diagnostic


def test_memory_diagnostic_preserves_existing_history(tmp_path, monkeypatch):
    # Treat a synthetic database as the user's database. The diagnostic must
    # use another database and leave these existing records untouched.
    monkeypatch.setattr(memory, "DATA_DIR", tmp_path)
    monkeypatch.setattr(memory, "DB_PATH", tmp_path / "existing.db")
    memory.save_memory("Existing synthetic fact")
    memory.add_conversation_turn("user", "Existing synthetic conversation")
    before = (memory.list_memories(), memory.recent_conversation(10))
    memory_diagnostic()
    assert (memory.list_memories(), memory.recent_conversation(10)) == before


def test_scratch_recovery_integrity_failure(monkeypatch):
    import hashlib

    original = hashlib.sha256
    count = 0

    def digest(data=b""):
        nonlocal count
        count += 1
        return original(data if count % 2 else b"mismatched scratch data")

    from types import SimpleNamespace

    monkeypatch.setattr(horizon, "hashlib", SimpleNamespace(sha256=digest))
    with pytest.raises(RuntimeError, match="integrity check failed"):
        horizon.recovery_drill(approved=True)


def test_showcase_invalid_local_response(monkeypatch):
    monkeypatch.setattr(showcase, "get_local", lambda *args: "not-json")
    result = showcase.availability()
    assert result["checks"]["ollama"]["status"] == "unverified"
