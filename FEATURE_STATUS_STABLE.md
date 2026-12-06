# JARVIS NEXUS STABLE EDITION v16.0 — Feature-status audit

This is a **development upgrade**, not a certification that all historical capabilities work on Windows. The existing JARVIS v3–v15.3 modules, UI views and bundled Vosk model are retained. The Feature Atlas records repeated upgrades and partially overlapping features.

## Requested upgrades — exact status

| Goal | v16 deliverable | Limitations / verification required |
|---|---|---|
| 1. Windows integration | Existing consent-based `tools/windows_hardware_selftest.py`, new live dependency matrix, `RUN_WINDOWS_HARDWARE_DIAGNOSTICS.bat` | Actual microphone, camera, accessibility and serial hardware remain **untested here**. |
| 2. Full feature health checker | `nexus_stable.health` probes package/module presence, loopback Ollama, models, safe-mode, resource metrics and test report. | Not every historical feature can be automatically tested; a detected library is NOT proof its feature works. |
| 3. Unified AI brain | Intent-to-screen command router (`/nexus/stable/command/route`), offline deterministic guidance and existing chat retained. | Not an autonomous model orchestrator and does not silently run desktop actions. |
| 4. Reliable agent execution | Read-only, allowlisted 8-step mission engine, SHA-256 review tokens, one-shot approval, step checkpoints, no auto-replay, metadata receipts. | Arbitrary desktop, browser or file-modifying workflows remain supervised through older tools; no cross-service transactional rollback. |
| 5. Encrypted device sync | Integration with existing encrypted v15.3 memory/preferences export, conflict preview and optional certificate-pinned HTTPS transfer. | Not a full automatic bidirectional sync of every database; conflict resolution and external accounts are excluded. |
| 6. Secure user authentication | Safe-mode checking, optional local OS keyring presence probe, previous permission receipts, no biometric unlock. | **Windows Hello / OS-backed user authentication is not implemented.** Do not use voice match for login. Local same-user processes are not fully isolated. |
| 7. Production Windows installer | `BUILD_STABLE_WINDOWS_INSTALLER.bat` plus `STABLE_INSTALLER.iss` installs source, bundled Vosk model, shortcuts and launch/setup scripts. | Requires Inno Setup and Windows; Python, Node and Ollama are not bundled. **Not a standalone EXE.** No Windows build was run here. |
| 8. Automatic crash recovery | Optional `tools/stable_backend_supervisor.py` local backend watchdog with rolling restart limit and stop controls. | Backend service only; Electron/frontend and external integration recovery not automatically managed. No failed action is replayed. |
| 9. End-to-end tests | `tools/stable_validation.py` uses temp folders, FastAPI TestClient and approval/duplicate/traversal/receipt checks. | Offline API smoke tests; hardware and external services require your PC. |
| 10. Offline AI fallback | Deterministic local help/router and previously configured local Ollama flow. | Without an installed working language model, no open-ended offline LLM answers. |
| 11. Performance optimization | Resource metrics, CPU/memory/battery advisory and reduced-motion toggle; no automatic OS changes. | No measured Windows startup, GPU or RAM improvement has been established. |
| 12. Unified command center | New `STABLE COMMAND COCKPIT`: reactor, command router, live checks, mission builder, recovery and navigation links. | Some older screens remain separate; navigation links join them. |
| 13. Cinematic interface | New CSS reactor rings, glow, HUD sections, responsive layout and accessible reduced-motion mode. | Procedural visual, not an animated human or holographic display. |

## Security characteristics

- Missions accept only six explicitly typed read-only operations, never arbitrary commands, arbitrary Python code, browser submission, or writing to user files.
- Relative workspace paths are required; traversal, hidden folders, runtime secrets and symlinks are blocked.
- A plan has an SHA-256 digest and can be executed only once after a fresh confirmation. Existing TITAN safe-mode settings are consulted read-only.
- The receipt log does not contain prompts, file paths, screenshot content, microphone recordings or credentials.
- The local Python REST service **does not authenticate arbitrary processes running as the same Windows account**. Approval flags are app-level controls, not a security boundary against malicious local software.
- Previous cross-device encryption and its retained passwords are separate from the v16 mission service.

## What to check on your Windows computer

1. Back up the existing v15.3 `data/` and `jarvis.env` separately. The release ZIP excludes them.
2. Run `SETUP_WINDOWS.bat` and then `RUN_STABLE_VALIDATION.bat`; confirm `VALIDATION_STABLE_RUNTIME.json` says `passed`.
3. Run `RUN_WINDOWS_HARDWARE_DIAGNOSTICS.bat` with no flags. Add only selected flags when you consent to real hardware testing.
4. Run `START_JARVIS.bat` or optional `START_STABLE_SUPERVISED_WINDOWS.bat`.
5. Open `STABLE COMMAND COCKPIT`, check the local status matrix, try a read-only mission, and use the legacy screens to check individual hardware or account integrations.
6. If building a setup package, install Inno Setup 6, run `BUILD_STABLE_WINDOWS_INSTALLER.bat`, and test the resulting setup on a clean Windows VM.
