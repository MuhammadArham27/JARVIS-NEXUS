"""Read-only, local-first faculty showcase diagnostics.

Tests availability, NOT microphone access, video devices, live system control,
model quality, authenticated provider services or unattended automation.
"""
from __future__ import annotations

import importlib.util
import json
import platform
import shutil
from pathlib import Path

from fastapi import APIRouter

from backend.core.loopback import get_local

router = APIRouter(prefix="/nexus/showcase", tags=["faculty-showcase"])
ROOT = Path(__file__).resolve().parents[1]


def module_present(name: str) -> bool:
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError, AttributeError):
        return False


def availability() -> dict:
    voice_models = list((ROOT / "models").glob("**/am/final.mdl")) if (ROOT / "models").exists() else []
    # Vosk distributions also support a model under alternate root; check for any .conf.
    if not voice_models and (ROOT / "models").exists():
        voice_models = list((ROOT / "models").glob("**/conf/model.conf"))
    ollama: dict[str, str | int] = {"status": "unverified", "reason": "Local Ollama was not contacted or is unavailable."}
    try:
        payload = json.loads(get_local(11434, "/api/tags", 0.7))
        models = payload.get("models", [])
        if isinstance(models, list):
            ollama = {"status": "detected", "count": len(models), "reason": "Local Ollama responded. Inference was not tested."}
    except (OSError, ValueError, TypeError, AttributeError):
        ollama = {"status": "unverified", "reason": "Local Ollama response unavailable or invalid."}
    return {
        "display_name": "INFINITY CORE v15.1 | faculty showcase",
        "environment": {"os": platform.system(), "python": platform.python_version(), "windows": platform.system() == "Windows"},
        "checks": {
            "backend": {"status": "detected", "detail": "This read-only FastAPI endpoint responded."},
            "offline_voice_model": {"status": "detected" if voice_models else "not-detected", "detail": "Voice model files present; microphone and recognition not tested."},
            "vosk_library": {"status": "detected" if module_present("vosk") else "not-detected", "detail": "Speech recognition dependency; no microphone test."},
            "sounddevice": {"status": "detected" if module_present("sounddevice") else "not-detected", "detail": "Audio library; no device access test."},
            "ollama": {"status": ollama["status"], "detail": ollama["reason"]},
            "ffmpeg": {"status": "detected" if shutil.which("ffmpeg") else "not-detected", "detail": "Used for optional media features."},
            "docker": {"status": "detected" if shutil.which("docker") else "not-detected", "detail": "Docker client presence only; sandbox engine not tested."},
            "node": {"status": "detected" if shutil.which("node") else "not-detected", "detail": "Node runtime presence only."},
            "electron_package": {"status": "detected" if (ROOT / "desktop/node_modules/electron").exists() else "not-detected", "detail": "Electron package on disk. Window launch not tested."},
            "camera": {"status": "untested", "detail": "Camera access intentionally requires user permission and actual hardware testing."},
            "microphone": {"status": "untested", "detail": "Audio capture intentionally requires explicit live hardware test."},
            "windows_ui_control": {"status": "untested", "detail": "Windows UI Automation is not exercised by this endpoint."},
            "email_messaging": {"status": "untested", "detail": "Account credentials and providers are never contacted by this endpoint."},
            "smart_home_robotics": {"status": "untested", "detail": "No physical device commands are sent."},
        },
        "notice": "Detected means the component exists or responds, not that a feature works end to end. No new permissions are granted."
    }


@router.get("/readiness")
def readiness() -> dict:
    return availability()


@router.get("/catalog-summary")
def catalog_summary() -> dict:
    path = ROOT / "desktop/feature-catalog.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return {"entries": data["counts"]["entries"], "versions": data["counts"]["versions"], "status": data["counts"]["status"], "note": data["scope"]}
