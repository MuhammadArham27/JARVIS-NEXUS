"""Resolve fixed local tool names without implicit current-directory search.

The caller must still trust the explicitly configured PATH directories. This
does not establish the publisher, signature or integrity of an installed tool.
"""
import os
import shutil
from pathlib import Path

_TOOLS = frozenset({"node", "ffprobe", "ffmpeg", "git", "docker", "tesseract"})


def resolve_executable(name: str) -> str | None:
    """Return one existing absolute executable from explicit absolute PATH entries."""
    if name not in _TOOLS:
        raise ValueError("Unsupported executable")
    filename = name + ".exe" if os.name == "nt" else name
    current = Path.cwd().resolve()
    for entry in os.environ.get("PATH", "").split(os.pathsep):
        folder = Path(entry.strip('"'))
        if not folder.is_absolute():
            continue
        try:
            if folder.resolve() == current:
                continue
            candidate = folder / filename
            found = shutil.which(str(candidate))
            if not found:
                continue
            path = Path(found)
            if not path.is_absolute():
                continue
            resolved = path.resolve(strict=True)
            if resolved.is_file() and (os.name != "nt" or resolved.suffix.lower() == ".exe"):
                return str(resolved)
        except OSError:
            continue
    return None

def resolve_windows_app(filename: str) -> str | None:
    """Resolve only approved Windows applications from the OS installation."""
    if filename not in {"notepad.exe", "calc.exe", "mspaint.exe", "explorer.exe"}:
        raise ValueError("Unsupported Windows application")
    if os.name != "nt":
        return None
    root = Path(os.environ.get("SystemRoot", ""))
    if not root.is_absolute():
        return None
    try:
        root = root.resolve(strict=True)
        directory = root if filename == "explorer.exe" else root / "System32"
        candidate = (directory / filename).resolve(strict=True)
        if candidate.is_relative_to(root) and candidate.is_file():
            return str(candidate)
    except OSError:
        return None
    return None


def node_syntax_env() -> dict[str, str]:
    """Permit OS lookup only; do not inherit Node preload or coverage options."""
    keys = {"PATH", "PATHEXT", "SYSTEMROOT", "WINDIR", "SYSTEMDRIVE", "COMSPEC",
            "TEMP", "TMP", "TMPDIR", "HOME", "USERPROFILE", "APPDATA", "LOCALAPPDATA",
            "LANG", "LC_ALL"}
    return {key: value for key, value in os.environ.items() if key.upper() in keys}
