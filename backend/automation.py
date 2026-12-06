
import os
import time
import webbrowser
from pathlib import Path
from urllib.parse import urlparse

import pyautogui

from backend.core.executables import resolve_windows_app

# Safety: moving the mouse to a screen corner aborts PyAutoGUI actions.
pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.25

# Only these applications can be launched by name.
APP_ALLOWLIST = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "paint": "mspaint.exe",
    "file_explorer": "explorer.exe",
}

# File searches are restricted to these user folders.
SEARCH_ROOTS = [
    Path.home() / "Documents",
    Path.home() / "Downloads",
    Path.home() / "Desktop",
]

# Only these keyboard shortcuts are allowed.
HOTKEY_ALLOWLIST = {
    "copy": ("ctrl", "c"),
    "paste": ("ctrl", "v"),
    "select_all": ("ctrl", "a"),
    "save": ("ctrl", "s"),
    "undo": ("ctrl", "z"),
    "new_tab": ("ctrl", "t"),
    "switch_window": ("alt", "tab"),
    "volume_up": ("volumeup",),
    "volume_down": ("volumedown",),
    "volume_mute": ("volumemute",),
    "play_pause": ("playpause",),
}


def open_app(app_name: str) -> dict:
    name = app_name.strip().lower()

    if name not in APP_ALLOWLIST:
        return {
            "ok": False,
            "message": (
                f"App '{name}' is not approved. "
                f"Allowed apps: {', '.join(APP_ALLOWLIST)}"
            ),
        }

    # Launch only an existing approved executable from the Windows installation.
    executable = resolve_windows_app(APP_ALLOWLIST[name])
    if executable is None:
        return {"ok": False, "message": "Approved Windows application is unavailable."}
    os.startfile(executable)  # nosec B606

    return {"ok": True, "message": f"Opened {name}."}


def open_website(url: str) -> dict:
    url = url.strip()
    parsed = urlparse(url)

    if parsed.scheme not in {"https", "http"} or not parsed.hostname:
        return {
            "ok": False,
            "message": "Use a complete http:// or https:// website URL.",
        }

    # Reject embedded credentials such as https://user:pass@example.com.
    if parsed.username or parsed.password:
        return {"ok": False, "message": "URLs containing credentials are blocked."}

    webbrowser.open(url, new=2)
    return {"ok": True, "message": f"Requested website opening: {url}"}


def search_files(query: str, limit: int = 20) -> dict:
    query = query.strip().lower()

    if not query or len(query) > 120:
        return {"ok": False, "message": "Enter a search term of 1–120 characters."}

    limit = max(1, min(limit, 20))
    matches = []

    for root in SEARCH_ROOTS:
        if not root.is_dir():
            continue

        try:
            for path in root.rglob("*"):
                # Avoid following directory symlinks.
                if path.is_symlink():
                    continue

                if query in path.name.lower():
                    matches.append({
                        "name": path.name,
                        "path": str(path),
                        "is_directory": path.is_dir(),
                    })

                    if len(matches) >= limit:
                        return {
                            "ok": True,
                            "message": f"Found {len(matches)} matching items.",
                            "results": matches,
                        }
        except (PermissionError, OSError):
            continue

    return {
        "ok": True,
        "message": f"Found {len(matches)} matching items.",
        "results": matches,
    }


def type_text(text: str) -> dict:
    if len(text) > 1000:
        return {"ok": False, "message": "Text is limited to 1000 characters."}

    # Never interpret text as a command. It is only typed into the
    # currently focused application after the user confirms the action.
    pyautogui.write(text, interval=0.01)
    return {"ok": True, "message": "Typed the requested text."}


def press_hotkey(name: str) -> dict:
    key = name.strip().lower()

    if key not in HOTKEY_ALLOWLIST:
        return {
            "ok": False,
            "message": (
                f"Shortcut '{key}' is not approved. "
                f"Allowed: {', '.join(HOTKEY_ALLOWLIST)}"
            ),
        }

    pyautogui.hotkey(*HOTKEY_ALLOWLIST[key])
    return {"ok": True, "message": f"Pressed shortcut: {key}."}


def click_screen(x: int, y: int) -> dict:
    width, height = pyautogui.size()

    if not (0 <= x < width and 0 <= y < height):
        return {
            "ok": False,
            "message": f"Coordinates must be inside {width}x{height} screen bounds.",
        }

    pyautogui.click(x=x, y=y)
    return {"ok": True, "message": f"Clicked screen position ({x}, {y})."}


def save_screenshot() -> dict:
    from datetime import datetime
    folder = Path.home() / "Pictures" / "JARVIS"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / ("screenshot_" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".png")
    pyautogui.screenshot().save(str(path))
    return {"ok": True, "message": "Saved screenshot.", "path": str(path)}


def run_workflow(steps: list[dict]) -> dict:
    if not steps or len(steps) > 8:
        return {"ok": False, "message": "A workflow must contain 1–8 steps."}

    results = []

    for index, step in enumerate(steps, start=1):
        action = step.get("action")

        if action == "open_app":
            result = open_app(str(step.get("app", "")))
        elif action == "open_website":
            result = open_website(str(step.get("url", "")))
        elif action == "search_files":
            result = search_files(
                str(step.get("query", "")),
                int(step.get("limit", 10)),
            )
        elif action == "type_text":
            result = type_text(str(step.get("text", "")))
        elif action == "hotkey":
            result = press_hotkey(str(step.get("name", "")))
        elif action == "click":
            result = click_screen(
                int(step.get("x", -1)),
                int(step.get("y", -1)),
            )
        elif action == "screenshot":
            result = save_screenshot()
        elif action == "wait":
            seconds = float(step.get("seconds", 1))
            if not 0 <= seconds <= 5:
                result = {"ok": False, "message": "Wait must be 0–5 seconds."}
            else:
                time.sleep(seconds)
                result = {"ok": True, "message": f"Waited {seconds} seconds."}
        else:
            result = {
                "ok": False,
                "message": f"Action '{action}' is not approved.",
            }

        results.append({"step": index, **result})

        if not result.get("ok"):
            return {
                "ok": False,
                "message": f"Workflow stopped at step {index}.",
                "results": results,
            }

    return {
        "ok": True,
        "message": "Workflow completed.",
        "results": results,
    }
