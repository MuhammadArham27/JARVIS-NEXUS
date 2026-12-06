# NEBULA v14 validation — 2026-11-14

**Test environment:** Linux container with Python/Node and Chromium used for **simulated browser UI tests**. Real Windows hardware, model inference and third-party account tests were not performed.

## Passed deterministic checks

- `tests/test_nebula_smoke.py`: FastAPI route registration, readiness, plugin manifest inspection, consent gates, starter app creation, test-only mocked-local-model app patch and reviewed creation, local file root restrictions and symlink rejection, mission step order/idempotency, transcript timestamp search, DOCX/XLSX copy exports with hash validation, MQTT wildcard rejection and approval refusal, browser private-host/origin rejection, local activity metadata.
- `tests/test_nebula_ui.py`: all five new views, links, unique IDs, 33 wired NEBULA actions, ECMAScript syntax for every prior and new frontend module, FastAPI route presence.
- `tests/test_nebula_browser.py`: Chromium rendering, page navigation, reactor canvas drawing, mission preview wiring, readiness cards, simulated status responses, screenshot capture. Test fixture stubs responses, and **does not** verify live Ollama, external websites, microphone, camera or Windows control.
- Existing backend checks passed: `test_horizon_smoke`, `test_eclipse_smoke`, `test_apex_smoke`, `test_titan_smoke`, `test_prime_smoke`, `test_cosmos_smoke`, `test_quantum_smoke`, `test_singularity_smoke`, and `v6_reg_test_nexus_ultimate`.
- Existing UI/structural checks passed: `test_horizon_ui`, `test_horizon_browser`, `test_eclipse_ui`, `test_apex_ui`, `test_titan_ui`, `test_cosmos_structure`, `test_quantum_structure`, `test_horizon_network_mock`.
- Python module compilation passed, and Node syntax checks passed for NEBULA UI, Electron main and VS Code extension.

## Externally unverified

- Playwright navigation or clicking on a live public website (requires a live public site, Chromium install, and user consent).
- `pywinauto` window discovery/invocation on a real Windows desktop.
- Ollama producing useful app code or any other model inference on the user's PC.
- Local MQTT broker connected to real smart-home equipment.
- Electron/microphone/camera/gamepad, phone pairing across a LAN, Raspberry Pi satellites and multi-speaker recognition.
- Inno Setup compilation, installation, removal, code signing and a standalone offline binary.

## Release verification

The packaging script performs ZIP CRC checks, duplicate-entry rejection, expected-file checks, Vosk model presence checks, SHA-256 file manifest verification, and exclusion of generated runtime databases, environment files, credentials and caches. Packaging only verifies the source ZIP; it does not prove Windows installation succeeds.
