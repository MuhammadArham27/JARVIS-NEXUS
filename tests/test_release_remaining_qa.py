"""Regressions for reviewed release corrections and migrated showcase smoke."""
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from backend import nexus_local_intelligence as intelligence
from backend import nexus_titan as titan
from backend import showcase_routes as showcase


def test_legacy_showcase_contract(client, sandbox, monkeypatch):
    desktop = Path(sandbox) / "desktop"
    catalog = json.loads((desktop / "feature-catalog.json").read_text(encoding="utf-8"))
    features = catalog["features"]
    assert len(features) >= 324
    assert len({item["id"] for item in features}) == len(features)
    assert {f"v{i}" for i in range(3, 16)}.issubset({item["version"] for item in features})
    statuses = {"local-tested", "requires-setup", "limited", "visual", "documented", "not-ready"}
    assert all(item["view"] and item["name"] and item["status"] in statuses for item in features)
    markup = (desktop / "index.html").read_text(encoding="utf-8")
    assert markup.count('data-view="showcase"') == 1
    for element in ("scCount", "scSearch", "scList", "scReadiness", "scDemo", "scMore", "scDetails"):
        assert f'id="{element}"' in markup
    assert "/feature-showcase.js" in markup and "/feature-showcase.css" in markup
    assert "showcase" in (desktop / "hud.js").read_text(encoding="utf-8")
    monkeypatch.setattr(titan, "setting", lambda *args: "")
    def offline(*args):
        raise OSError("synthetic offline")
    monkeypatch.setattr(showcase, "get_local", offline)
    result = client.get("/nexus/showcase/catalog-summary")
    assert result.status_code == 200
    assert result.json()["entries"] == len(features)
    result = client.get("/nexus/showcase/readiness")
    assert result.status_code == 200
    data = result.json()
    assert data["checks"]["backend"]["status"] == "detected"
    assert data["checks"]["camera"]["status"] == data["checks"]["microphone"]["status"] == "untested"
    assert data["checks"]["ollama"]["status"] == "unverified"
    assert "password" not in str(data).lower()
    response = client.post("/nexus/infinity-core/security/review", json={"text": "test"}, headers={"Origin": "https://untrusted.example"})
    assert response.status_code == 403


def test_protected_profile_requires_passphrase(tmp_path, monkeypatch):
    monkeypatch.setattr(titan, "DB", tmp_path / "profiles.db")
    monkeypatch.setattr(titan, "DATA", tmp_path)
    monkeypatch.setattr(titan, "ACTIVE_PROFILE", "default")
    monkeypatch.setattr(titan, "gate", lambda: None)
    profile = titan.profile_create("QA Profile", "synthetic-test-passphrase")
    with pytest.raises(PermissionError):
        titan.profile_switch(profile["profile"])
    with pytest.raises(PermissionError):
        titan.profile_switch(profile["profile"], "incorrect")
    assert titan.profile_switch(profile["profile"], "synthetic-test-passphrase")["ok"]


def test_nvml_unavailable_is_not_fabricated(monkeypatch):
    import sys

    class NvmlError(RuntimeError):
        """Synthetic failure from the GPU library."""

    def unavailable():
        raise NvmlError("synthetic GPU unavailable")

    monkeypatch.setitem(sys.modules, "pynvml", SimpleNamespace(nvmlInit=unavailable, NVMLError=NvmlError))
    assert intelligence.sample_telemetry()["current"]["gpu"] is None
