# COSMOS v8.0 — validation and test coverage

Validation was performed in a Linux container with simulated voice/microphone dependencies; it **is not** a Windows end-to-end acceptance test.

| Test | Result | Coverage |
|---|---|---|
| `python tests/test_cosmos_smoke.py` | PASS | v8 API reachability, cross-origin rejection, file-scope checks, preview-only source patches, SHA-256 stale-file refusal, single-use approval, backup/rollback, decision scoring, branches, workspace capsules, DOCX/XLSX/PPTX/CSV/HTML/MD exports, unsafe HTML blocking, stable watcher and change events, tool allowlist, mock local AI role calls, missing vision-model failure, diagnostics and traces. |
| `python tests/test_cosmos_structure.py` | PASS | Distinct view/DOM IDs, 4 navigation views, action handler wiring, style/script loading, router registration, Electron UI JavaScript syntax. |
| `python tests/test_quantum_smoke.py` | PASS | v7 core permissions, task/backup/search protections. |
| `python tests/test_quantum_extended.py` | PASS | v7 optional advanced modules. |
| `python tests/test_singularity_smoke.py` | PASS | v6 modules and guarded actions. |
| `python tests/v6_reg_test_nexus_advanced.py` | PASS | Legacy v3 capabilities, PDF extraction, reminders, phone review. |
| `python tests/v6_reg_test_nexus_infinity_api.py` | PASS | v5 modules and permissions. |
| `python tests/v6_reg_test_nexus_omega.py` | PASS | v4 blueprints and telemetry. |
| `python tests/v6_reg_test_nexus_ultimate.py` | PASS | v3 chat/dashboard service routes and simulated workflows. |
| `python -m compileall -q backend` | PASS | Python bytecode compilation/syntax. |
| `node --check desktop/*.js` (separately) | PASS | JavaScript syntax including COSMOS/Electron modules. |
| Static Chromium UI preview | PASS for rendering | `COSMOS_BRIDGE_PREVIEW.png` and `COSMOS_WORKSHOP_PREVIEW.png` were rendered using local/inlined assets and simulated backend status data. It is **not** a hardware or server integration test. |

### Remaining test requirements

- Windows desktop: run `SETUP_WINDOWS.bat` and `START_JARVIS.bat`; verify all new routes, local file picker, Electron user-data folder/window restore, annotation and floating HUD.
- Connect Ollama and verify one app plan, one bounded agent-team response, code suggestion + explicit preview, and an optional vision model for design-to-code.
- Open exported DOCX/XLSX/PPTX in Office-compatible software; review generated content before distributing.
- Verify permission controls and data access under Windows user Documents/Downloads/Desktop and optional `JARVIS_WORKSPACE`.
- Optional microphone/camera, local phone bridge, email and external tools require real hardware and credentials not available here.

### Security disclaimer

This is a personal project with local-only default APIs, not a penetration-tested, production-ready system. Localhost does not authenticate the desktop user. Allowlist, explicit review and file-root checks mitigate accidental changes but cannot protect against every malicious local program or untrusted dependency. Never expose the Python API to public networks or open the unauthenticated phone bridge outside a private network.
