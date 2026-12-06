# JARVIS STABLE EDITION v16.0 — Validation Record

This document records what was tested in the Linux development environment. It is not an assertion of Windows hardware compatibility.

| Test | Result | Scope |
|---|---|---|
| New v16 TestClient regression suite | **PASS — 7/7** | Mission preview, SHA-256 approval, one-time execution, path restrictions, stale plan, recovery report, safe-mode interaction, offline router and dependency status. |
| Chromium UI interaction test | **PASS** | New STABLE cockpit rendering, sidebar navigation, health status, mission preview/execute with simulated API data, reduced-motion switch and command routing. |
| Original JARVIS UI smoke | **PASS** | Theme/reactor style smoke from original release (no real backend/hardware). |
| OMEGA API regression | **PASS** | Selected v4 APIs using stubbed hardware. |
| INFINITY API regression | **PASS** | Selected v5 APIs using stubbed hardware. |
| SINGULARITY API regression | **PASS** | Selected v6 APIs using stubbed hardware. |
| Advanced app integration regression | **PASS** | Selected schedule/phone/PDF workflows in temporary folders using mock hardware. |
| Python compile and Node syntax | **PASS** | New v16 modules and existing backend Python files; new UI scripts and Electron entry. |
| ZIP privacy and integrity | **Verified during packaging** | File presence, SHA-256 manifest, no runtime databases, credentials or private keys. |

## What was *not* tested here

- Actual Windows microphone, speaker, webcam, serial devices, native accessibility, GPU animation frame rate, startup persistence or Windows Hello.
- Actual Ollama model inference latency and accuracy; only loopback model discovery can be probed by the UI when running locally.
- Live remote-device sync and conflict resolution, real email accounts or robotics devices.
- Inno Setup/Windows installer execution; `STABLE_INSTALLER.iss` is a source/dependency installer recipe, not a self-contained app.
- The complete historical set of 300+ catalog entries as independent production-grade end-to-end tests.

## User-run Windows validation

Use `RUN_STABLE_VALIDATION.bat` and `RUN_WINDOWS_HARDWARE_DIAGNOSTICS.bat` on your own Windows machine. Never mark a hardware integration as verified until its corresponding **opt-in real-device test** succeeds. The dashboard labels dependency presence separately from actual usage.
