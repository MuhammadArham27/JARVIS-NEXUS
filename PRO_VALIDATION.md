# JARVIS PRO v18 — Validation report (2026-11-14)

## Tests run in this environment

- **12 PRO backend and security tests: PASSED** — feature readiness classification, default backward compatibility, consent/session checks, file & microphone block flags, authorized workspace text search, device enumeration without microphone capture, quality-report access controls, non-Windows Windows-Hello refusal, API timing privacy and sync transparency.
- **v17 COMPLETE regression suite: 8 PASSED** — local session, file changes, plan hash, stale preview, rollback, signature verification and sandbox rules.
- **v16 STABLE regression suite: 7 PASSED.**
- **Older backend smoke suites: PASSED** — Infinity Core v15, Nebula v14, Horizon v13, Eclipse v12, APEX v11, TITAN v10, COSMOS v8, QUANTUM v7 and SINGULARITY v6.
- **PRO Chromium fragment UI: PASSED** with **simulated backend responses** — readiness, search, login, permission updates and rendering.
- **PRO full-page navigation: PASSED** — PRO → COMPLETE → PRO, no JavaScript page errors in test.
- `python -m compileall -q backend tools` and `node --check desktop/main.js desktop/pro-ui.js desktop/complete-ui.js`: PASSED.

## NOT tested and NOT certified

- This container is Linux and has no real Windows desktop, Windows Hello identity store, microphone, camera, robot, configured paired phone, or native Windows installer builder.
- Windows Hello adapter import and actual consent prompt are **unverified**. The optional library may require Windows-specific troubleshooting.
- No self-contained installer was built. The Inno Setup recipe distributes source and a dependency setup script.
- No live speech recognition, model inference, or Windows automation was executed as part of PRO acceptance.
- Device synchronization is **encrypted, previewable and manual/explicitly approved**; continuous replication of every database is not implemented.
- Signed updates are **verified**, never silently installed or rolled back.
- Strict authentication is **opt-in**; default legacy endpoints retain their historical scopes. Additional security review is needed before running on untrusted networks or multi-user machines.
- Historical screenshots/release notes from prior versions are supporting documentation, not evidence that integrations run on this device.

## Suggested Windows acceptance steps

1. Run `RUN_PRO_VALIDATION_WINDOWS.bat` and inspect test output.
2. Run hardware self-tests with *individual permission prompts* using `tools/windows_hardware_selftest.py`.
3. Verify actual Ollama chat response with an installed model; separately verify microphone and TTS.
4. Test `INSTALL_PRO_WINDOWS_HELLO_OPTIONAL.bat` only if Windows Hello is configured; expect graceful denial if unavailable.
5. On a test workspace, preview a v17 file edit, approve it, verify its contents, and test rollback.
6. Test startup, clean-install and uninstall behavior on a clean Windows VM before distributing installers.
7. Test the optional strict-mode launch after unlocking PRO; older custom scripts may require `X-Jarvis-Session`.
