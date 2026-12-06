# J.A.R.V.I.S. NEXUS TEST-READY v19.0

This source release preserves the earlier JARVIS NEXUS PRO v18.0 source modules and adds a focused integration-and-test layer for seven long-standing gaps. It is a **test-ready development build**, not a certified Windows production product.

## Start on Windows

1. Unzip this archive into a writable folder.
2. Run `SETUP_WINDOWS.bat` to install the source-mode Python and Node dependencies. Ensure Ollama is installed separately if you want local LLM inference.
3. Run `START_V19_TEST_READY_WINDOWS.bat` for the strict-auth, desktop-actions-disabled launch. Open **TEST-READY INTEGRATIONS** in the JARVIS sidebar.
4. Enroll/unlock the local short-lived passphrase session in **COMPLETE COMMAND CORE**, then use the v19 controls. On compatible Windows systems, Windows Hello consent may be available; this is not a replacement for complete account authentication.
5. Run `RUN_V19_TESTS_WINDOWS.bat` and read the console output before allowing desktop actions.
6. With hardware permission, run `RUN_V19_HARDWARE_WINDOWS.bat` and review `data/validation/` results.
7. Only for approved desktop tasks, close confidential windows and launch `START_V19_APPROVED_DESKTOP_WINDOWS.bat`; preview the actions and accept the one-time review hash before execution.

## New v19 modules

- `backend/nexus_finish.py` and `backend/nexus_finish_routes.py`: allowlisted, reviewable local desktop workflows; one-time approval, expiry, cancellation, and redacted receipts.
- `backend/nexus_release_v19.py`, `tools/apply_signed_release.py`, `tools/watch_signed_updates.py`: Ed25519/SHA-256 source-update verification, stage, stopped-process apply and rollback; no unreviewed silent installation.
- `tools/live_encrypted_sync.py`: explicitly started, pinned-TLS, AES-GCM transfer of selected memories and non-secret preferences over an already paired relay.
- `tools/windows_hardware_validation.py`: opt-in local microphone, camera, Windows Hello, desktop and Ollama diagnostics; no saved raw audio/video.
- `desktop/v19-ui.js`, `desktop/v19.css`: consolidated v19 test-readiness panel; existing v18 and earlier interfaces remain available.
- `BUILD_V19_WINDOWS.ps1` and `V19_STANDALONE_INSTALLER.iss`: reproducible Windows-only source build recipe for Python backend + Electron + bundled speech model + Inno Setup installer.

## Included documentation

See `V19_FEATURE_STATUS.md` for explicit implementation boundaries, `V19_WINDOWS_TEST_GUIDE.md` for testing commands, `V19_SECURITY_LIMITATIONS.md` for trust and approval controls, and `V19_VALIDATION.md` for executed checks versus pending Windows checks.

**Hardware, WinRT Windows Hello, packaged `.exe` installation, local Ollama inference and full Windows end-to-end user workflows must be tested on a real Windows PC.** Those checks cannot be completed on the Linux build host.
