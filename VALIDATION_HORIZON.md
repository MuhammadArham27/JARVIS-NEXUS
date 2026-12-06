# JARVIS HORIZON 13.0 — Validation report

**Scope:** automated source/backend tests and simulated Chromium browser checks in the build container on November 14, 2026. This is **not** a certification of Windows 11 hardware, real external-service logins, Ollama inference, or field safety.

## New HORIZON checks — PASSED

- `tests/test_horizon_smoke.py` — FastAPI routes with isolated temporary storage and explicit denial/approval checks; local notifications, briefing aggregation, comparison of text/Word/Excel/PDF files, calendar `.ics` export, learning records and templates, no-automatic-delete storage scan, accessibility inspection, static skills inspection, performance samples, scratch recovery, offline AES-GCM transfer round-trip, FFprobe/FFmpeg WAV clip, mocked Vosk caption generation, safe-mode and Origin checks. Real webcam, microphone and model inference were **not** used.
- `tests/test_horizon_ui.py` — unique DOM IDs, all five new views and navigation links, 40+ connected action names, all desktop JavaScript syntax checks, FastAPI router registration.
- `tests/test_horizon_browser.py` — Chromium rendered HORIZON Command/Studio/Lab, drew a nonempty Canvas reactor, navigated the new and old screens, and displayed simulated briefing/dependency data without page errors. These are **mock backend responses**, not a hardware test.
- `tests/test_horizon_network_mock.py` — mocked public-website digest-change detection and mocked Ollama model scoring/latency. **No real web access or model inference** occurred.

## Earlier-version regression checks — PASSED

Backend tests: `test_eclipse_smoke.py`, `test_apex_smoke.py`, `test_titan_smoke.py`, `test_prime_smoke.py`, `test_cosmos_smoke.py`, `test_quantum_smoke.py`, `test_quantum_extended.py`, `test_singularity_smoke.py`, `v6_reg_test_nexus_infinity_api.py`, `v6_reg_test_nexus_advanced.py`, `v6_reg_test_nexus_omega.py`, `v6_reg_test_nexus_ultimate.py`.

UI checks: `test_eclipse_ui.py`, `test_apex_ui.py`, `test_titan_ui.py`, `test_prime_ui.py`, `test_cosmos_structure.py`, `test_quantum_structure.py`, `test_eclipse_browser.py`, `test_apex_browser.py`, `test_titan_browser.py`. A combined browser command reached its outer time limit after TITAN logged a pass; TITAN browser test **was then run separately and exited successfully with status 0**.

Python files passed compile/syntax checks, and the Node syntax checks passed on the included JavaScript files. Browser preview images were captured from actual UI source with simulated API responses.

## Limitations and unverified areas

- **Unverified on the user’s Windows PC:** camera, gamepad, voice recognition accuracy, Vosk audio transcription quality, device controls, physical controller mappings, Vite/Electron package launch, Inno Setup compilation, notifications from external apps, Ollama inference, SMTP/calendar account integrations, and remote phone connectivity.
- **Deliberately limited:** head-position preview is not true calibrated eye tracking; encrypted file packs are transferred manually; media highlights are user-selected clips, not AI editorial decisions; website checks are manual hashes; static HTML analysis cannot certify accessibility; model checks measure literal matches, not general task quality; scratch recovery does not restore personal databases.
- **No fully autonomous agent or cloud account access is introduced** in HORIZON. Earlier versions retain their own limitations documented in their respective matrices.
- For external websites, origin/DNS checks are defensive but cannot guarantee protection from DNS rebinding. Do not expose the local API beyond localhost.

## Reproducibility

On a machine with installed required dependencies, run the Python tests individually from `jarvis/`, for example `python tests/test_horizon_smoke.py`. Browser tests require Playwright Chromium and were written to use `/usr/bin/chromium` in the build environment. The Windows launch scripts require Python, Node/npm and optionally Ollama; FFmpeg is optional for media functions.

The ZIP release manifest contains SHA-256 hashes for all included source files. The package excludes `data/` runtime databases, caches, credentials, private environment configuration, and temporary exports. The ZIP is not digitally code-signed.
