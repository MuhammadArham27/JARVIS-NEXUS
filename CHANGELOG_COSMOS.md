# JARVIS NEXUS COSMOS v8.0 — changelog

## Added

- **COSMOS Command Bridge** with animated reactor, clickable project-universe constellation, expressive stylized avatar, speech feedback, configurable motion, focus and floating HUD shortcuts.
- **COSMOS Workshop** with AI app planning, SHA-checked pair programmer, preview/apply/rollback flows, user-selected cross-app context preview, design-to-code from a single image via local vision Ollama, true local file exports (DOCX/XLSX/PPTX/HTML/CSV/Markdown), decisions, branches and workspace capsules.
- **Agent Constellation** with bounded multi-role model suggestions, allowlisted tool hub, read-only step debugger, explicitly opt-in file metadata watches, approval inbox, phone-bridge requests for local review.
- **Trust Center** with health/availability checks, privacy report, metadata-only audit history, recovery guidance and links to the existing Quantum backup tools.
- `backend/nexus_cosmos.py` and `backend/nexus_cosmos_routes.py`, `desktop/cosmos-ui.js` and `desktop/cosmos.css`, and Electron session-save bridges.
- COSMOS smoke tests, UI structure test and documentation.

## Preserved

- Existing v3–v7 API routers, modules and all prior view screens.
- Local Vosk model, local Ollama configuration, legacy voice/chat/memory/reminder/automation/phone workflows.

## Hardening

- One-time review tokens with expiration, local patch integrity checks and restore receipts.
- Static HTML/CSV/spreadsheet export guards, source selection restricted to approved local workspace roots, read-only watcher metrics and metadata-only action history.
- Origin-header filtering on new mutating routes (loopback API only; not a same-user-process authentication boundary).
- Fixed false-positive change notifications on unchanged watched folders.

## Known limits

- v8 does not silently operate external apps, browse authenticated websites, start a remote-control server or execute arbitrary shell commands.
- Windows/hardware/account connections require user-side configuration and testing. See `FEATURE_MATRIX_COSMOS.md`.
