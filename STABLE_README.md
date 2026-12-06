# STABLE EDITION v16.0 — Windows quick start

## Setup and launch

From the extracted `jarvis/` directory:

1. Run **`SETUP_WINDOWS.bat`** (Python 3.11/3.12 and Node.js LTS required).
2. Run **`RUN_STABLE_VALIDATION.bat`** to test the new stable local API.
3. Optionally run **`RUN_WINDOWS_HARDWARE_DIAGNOSTICS.bat`** and add `--mic`, `--camera`, `--ollama`, `--serial` or `--uia` only when you explicitly want those tests.
4. Run **`START_JARVIS.bat`**, or use **`START_STABLE_SUPERVISED_WINDOWS.bat`** if you want the optional local backend watchdog.
5. Open **STABLE COMMAND COCKPIT** in the sidebar.

### For local AI

Install and start Ollama separately. Make sure you have pulled a supported local model. The STABLE health panel probes the **local Ollama API** on 127.0.0.1:11434 but does not send it a chat prompt.

### For file missions

Optionally set `JARVIS_WORKSPACE` to the directory containing files you wish to inspect, then restart JARVIS. If unset, the project directory is the default scope. Provide **relative** file paths (for example `README.md`), never secrets or database paths. Plans are limited to read-only operations. Inspect the preview and its digest before confirming. Actions cannot be replayed; create a new plan if you need another run.

### Offline mode and privacy

The local command router works without an AI model but gives *navigation advice only*. No microphone, webcam or screen capture is started by this cockpit. Existing older integrations keep their original explicit permission gates. The v16 stability API is still a loopback service without Windows-user authentication; avoid running other untrusted software in your OS session.

### Windows installer recipe

`BUILD_STABLE_WINDOWS_INSTALLER.bat` uses Inno Setup 6 to package **source files and dependencies instructions**. It is **not a self-contained Electron+Python executable**. Test on a clean Windows machine; Python and Node are required, and Ollama remains optional.

See `FEATURE_STATUS_STABLE.md` for detailed honest status and `VALIDATION_STABLE.md` for test evidence.
