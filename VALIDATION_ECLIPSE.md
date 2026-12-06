# ECLIPSE v12 automated validation report

**Validation environment:** Linux test container, Python 3.13, FastAPI TestClient, Node JavaScript syntax checker, headless Chromium. Local AI responses in the browser test were **mocked** to test UI behavior, not real model inference. No camera, microphone, Windows UI Automation session, Windows app launch, or hardware device was accessed.

## Confirmed passed in this environment

- `tests/test_eclipse_smoke.py` — request schema checks, safe-mode confirmation failures, durable mission/checkpoint transitions, dependency order, collaborator notes, aliases, compartment separation, memory deletion, diagnostics, redaction, support ZIP, offline wheel ZIP, signed Ed25519 update staging, invalid signature rejection, approved-folder restrictions and hostile Origin rejection.
- `tests/test_eclipse_ui.py` — all new views/nav links, unique HTML IDs, 35 attached ECLIPSE action controls, backend route import, and syntax checks across desktop JavaScript.
- `tests/test_eclipse_browser.py` — actual Chromium rendering of the command cockpit, Canvas reactor, new/old view navigation, API mock wiring, Windows health diagnostic tiles, and Replay Theater. Two screenshots (`ECLIPSE_COMMAND_PREVIEW.png`, `ECLIPSE_GUARDIAN_PREVIEW.png`) captured with **simulated API responses**.
- Existing APEX, TITAN, PRIME, COSMOS, QUANTUM, SINGULARITY, and legacy v3–v6 regression suites passed in individual test runs. Some were initially interrupted when run together under a global execution limit, then rerun independently and passed.
- `python -m compileall -q backend tests`, `node --check` of each desktop JS file and the preload script.
- ZIP CRC integrity, release manifest hashes and private-data exclusion checks (performed during packaging).

## Not yet validated on a user's computer

- **Windows:** real Start Menu shortcuts, launched apps, Electron tray behavior, and `pywinauto` UI Automation.
- **Audio/video:** Vosk wake-word microphone capture, Windows speech synthesis, camera/face/gesture functionality.
- **AI:** real Ollama model inference, local vision model, external research/network integrations, actual specialist-agent collaboration.
- **Installer:** Windows batch files, fresh Python/Node installation, dependency compatibility on a clean Windows machine.
- **Security:** independent professional security audit, OS-enforced sandboxing, cryptographic identity authentication for all local API requests, fully offline installation, and automatic update rollback.

## Suggested manual Windows acceptance tests

1. Extract to a new folder and **back up** existing `data/` and `jarvis.env` separately. Run `SETUP_WINDOWS.bat` and `START_JARVIS.bat`.
2. Confirm the old chat, voice model, TITAN and APEX screens still open. Verify actual local AI output if Ollama is installed.
3. Create a new ECLIPSE mission, record checkpoint 1, restart the app, and confirm the state persists.
4. Test separate personal/coding memory compartments and delete a disposable note.
5. In Desktop Intelligence, discover Start Menu apps. Attempt an app launch only after reviewing the exact shortcut. Optionally install `pywinauto` and list visible window titles.
6. Toggle tray behavior and verify hiding/showing the Electron window; remember the backend and Vite servers are separate processes.
7. Use Guardian to verify refusal of an invalid signed update and generate a sanitized diagnostic ZIP. **Never share diagnostic artifacts without inspecting them first.**
8. Turn on TITAN safe mode and confirm that ECLIPSE write endpoints are blocked; switch it off via existing recovery controls.

## Scope disclaimer

A passing mock/syntax test does **not** prove the feature works on Windows hardware or that an AI task succeeds end to end. Consult `FEATURE_MATRIX_ECLIPSE.md` for each feature's exact delivery status.
