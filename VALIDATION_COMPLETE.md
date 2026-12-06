# JARVIS COMPLETE v17 — Automated validation and outstanding tests

## Verified in the source-building environment

- **New v17 offline FastAPI tests:** eight tests passed: health truthfulness, local PIN, approved file edits and rollback, changed-file rollback refusal, malicious path rejection, stale-plan refusal, notification privacy, and signed update signature/hash failure on tampering.
- **Chromium UI simulated-backend test:** passed for new cockpit rendering, status matrix, theme switching, memory search, workflow draft and preview. Its backend responses are mocked; it is **not a test of a live Windows installation**.
- **Selected historical backend regression suites:** passed for STABLE v16, INFINITY CORE v15, NEBULA v14, HORIZON v13, ECLIPSE v12, APEX v11, TITAN v10, COSMOS v8, and QUANTUM v7. Exact machine results are recorded in `COMPLETE_REGRESSION_SUMMARY.json`.
- Syntax checked the new Python and JavaScript, and inspected the rendered Chromium screenshot.

## Not verified

- Windows Hello, hardware microphone/camera, face and gesture reliability, audio latencies, actual multi-monitor layout and native Windows installer output.
- Live Ollama inference, email and calendar account integrations, cloud search, real Windows desktop UI Automation, mobile push notifications, third-party smart-home hardware, continuous full-database sync or model download provenance.
- Entire system stress/performance benchmark and a clean-machine production installation.

## How to re-run

1. `RUN_COMPLETE_VALIDATION_WINDOWS.bat` on Windows (after installing project dependencies).
2. `RUN_WINDOWS_HARDWARE_DIAGNOSTICS.bat` with explicit flags and physical device consent.
3. `tools/complete_browser_validation.py` uses an isolated Chromium fixture and mocked API; it is not a real backend test.
4. `tools/complete_validation.py` uses isolated temporary workspaces and databases without hardware.

See `FEATURE_MATRIX_COMPLETE.md` for the exact status of all 15 requested improvements.
