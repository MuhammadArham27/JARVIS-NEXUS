import subprocess  # nosec B404
import webbrowser
from pathlib import Path
from urllib.parse import urlparse

from backend.core.executables import resolve_windows_app

# Only these applications may be opened by the agent.
APP_COMMANDS = {
    "notepad": ["notepad.exe"],
    "calculator": ["calc.exe"],
    "paint": ["mspaint.exe"],
    "file_explorer": ["explorer.exe"],
}

ALLOWED_ROOT = (Path.home() / "Documents").resolve()


def open_app(name: str) -> dict:
    command = APP_COMMANDS.get(name.lower())

    if command is None:
        return {"ok": False, "error": "Application not allowed"}

    executable = resolve_windows_app(command[0])
    if executable is None:
        return {"ok": False, "error": "Approved Windows application is unavailable"}
    subprocess.Popen(
        [executable],
        shell=False,  # nosec B603
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return {"ok": True, "message": f"Opened {name}"}


def open_website(url: str) -> dict:
    parsed = urlparse(url)

    if parsed.scheme != "https" or not parsed.hostname:
        return {"ok": False, "error": "Only HTTPS URLs are allowed"}

    # Never allow URLs with embedded credentials.
    if parsed.username or parsed.password:
        return {"ok": False, "error": "Credentials in URLs are forbidden"}

    webbrowser.open(url)
    return {"ok": True, "message": f"Opened {url}"}


def list_documents(folder: str = ".") -> dict:
    target = (ALLOWED_ROOT / folder).resolve()

    # Prevent access outside the approved Documents directory.
    if not target.is_relative_to(ALLOWED_ROOT):
        return {"ok": False, "error": "Path outside allowed directory"}

    if not target.exists() or not target.is_dir():
        return {"ok": False, "error": "Folder not found"}

    items = [
        {"name": p.name, "type": "folder" if p.is_dir() else "file"}
        for p in target.iterdir()
    ]

    return {"ok": True, "items": items[:100]}


def run_tool(name: str, arguments: dict) -> dict:
    if name == "open_app":
        return open_app(arguments.get("name", ""))

    if name == "open_website":
        return open_website(arguments.get("url", ""))

    if name == "list_documents":
        return list_documents(arguments.get("folder", "."))

    return {"ok": False, "error": "Unknown tool"}