# JARVIS NEXUS COMPLETE v17.0

This is the full Electron + Python source project, not a prebuilt executable.

## Setup on Windows

1. Extract the ZIP to a local folder. Do not overwrite a running v16 install.
2. If upgrading, separately back up the previous `data` directory and `jarvis.env` before replacing any files. They are not distributed in this release.
3. Install **Python 3.11/3.12**, **Node.js with npm**, and optionally **Ollama**.
4. Run `SETUP_WINDOWS.bat`, then `RUN_COMPLETE_VALIDATION_WINDOWS.bat`.
5. Run `START_JARVIS.bat`. In the sidebar, open **COMPLETE COMMAND CORE**.
6. Optional: `RUN_WINDOWS_HARDWARE_DIAGNOSTICS.bat` and `START_STABLE_SUPERVISED_WINDOWS.bat` for the existing backend watchdog.
7. For local file workflows, create a `workspace` folder inside the project or configure `JARVIS_WORKSPACE` to an approved folder. Save only non-secret text/source files there.

## Using the new cockpit

- **READINESS:** read-only. Detects dependencies and a local Ollama API response, never certifies your microphone/camera.
- **AUTH:** enroll a **unique local passphrase of 12+ characters**, then unlock a 10-minute v17 session. This is not Windows Hello and cannot secure the historical APIs.
- **WORKFLOW:** add up to six supported steps, preview the diff and SHA-256, approve once, then verify or roll back. No shell or unrestricted desktop commands.
- **MEMORY:** search current saved SQLite facts, conversation turns, and ECLIPSE compartments locally.
- **SYNC:** export an existing AES-GCM encrypted memory/preferences package, preview an import and approve the additive merge. Use a passphrase of 14+ characters.
- **SIGNED UPDATES:** supply the release ZIP, its signed JSON manifest and a separate, trusted Ed25519 `.pub` key under your configured workspace. Only verification is performed; no update is installed.
- **NOTIFICATIONS:** local inbox. For phone reading, start the optional phone bridge in HTTPS mode and pair a device; unencrypted HTTP is blocked for notification retrieval.
- **VISUALS:** choose Cyan, Violet, Amber or Ice, reduced-motion mode and mission/focus/operations layout.

## Limitations

Read `FEATURE_MATRIX_COMPLETE.md`, `SECURITY_COMPLETE.md`, and `VALIDATION_COMPLETE.md`. Full Windows Hello, all-database real-time sync, phone OS push, production installer, unrestricted agents, and actual Windows hardware tests remain unfinished.
