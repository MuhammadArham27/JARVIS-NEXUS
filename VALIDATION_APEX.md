# APEX v11.0 validation record

**Scope:** Automated local API tests, previous-version regression tests, static Python/JS compilation, and a Chromium rendering/navigation check. Not a hardware acceptance certificate.

Run these commands from the extracted `jarvis/` directory, after setup:

```powershell
python tests/test_apex_smoke.py
python tests/test_titan_smoke.py
python tests/test_prime_smoke.py
python tests/test_cosmos_smoke.py
python tests/test_quantum_smoke.py
python tests/test_quantum_extended.py
python tests/test_singularity_smoke.py
python tests/v6_reg_test_nexus_omega.py
python tests/v6_reg_test_nexus_ultimate.py
python tests/v6_reg_test_nexus_advanced.py
python tests/v6_reg_test_nexus_infinity_api.py
```

The APEX test suite uses stub microphone/desktop dependencies, a temporary isolated local database, local mock files, and mocked permissions; it does not test the actual devices. Browser preview used Chromium with inline UI files and an in-memory browser storage substitute. Backend status in screenshot previews is simulated/not connected.

**Explicitly not verified:** Full Electron Windows launch, real speech recognition and interruption, microphone permissions, camera recognition, real Ollama text/vision inference, external networking, multi-monitor overlays, Docker sandbox execution, SMTP/WhatsApp, phone-network pairing on a real device, robotics hardware. Run these checks locally before depending on the corresponding features.

## Actual local test run (2026-11-14)

**Passed individually:** APEX API smoke test, APEX UI structure (31 action controls), APEX Chromium simulated interface (six screens including a preserved TITAN screen), TITAN backend/security, TITAN UI structure and simulated Chromium, OMEGA PRIME backend and Chromium, COSMOS backend and UI structure, QUANTUM backend/extended/UI structure, SINGULARITY API, and OMEGA/ULTIMATE/ADVANCED/INFINITY legacy API regressions. The four copied legacy regression scripts were corrected to import the *current extracted release* rather than the prior QUANTUM working directory.

An initial monolithic test command exceeded its execution time limit after a number of passed suites. The outstanding legacy suites were then executed separately and passed. These outcomes do not certify physical device integrations.

**Archive check:** ZIP CRC verification passed, bundled offline English Vosk model present, runtime databases and credentials excluded.
