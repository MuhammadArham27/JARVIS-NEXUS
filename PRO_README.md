# J.A.R.V.I.S. NEXUS — PRO Edition v18.0

This is an **updated source project**, not a finished production-certified operating system. The Electron + Python architecture and all earlier modules remain in the package.

## Install on Windows

1. Back up your existing `data` folder and `jarvis.env`. These private files are intentionally excluded from the distributed ZIP.
2. Extract the ZIP. Run `SETUP_WINDOWS.bat` to install Python 3.11/3.12 and Node dependencies. Install Ollama separately if you want local AI.
3. Run `START_JARVIS.bat`. In the sidebar open **PRO OPERATIONS BRIDGE**.
4. Run the readiness check and review the honest statuses. Enroll your local 12+ character passphrase in **COMPLETE COMMAND CORE** if you have not already done so. Unlock PRO with that passphrase to change its privacy settings.
5. Optional: on a supported Windows PC, run `INSTALL_PRO_WINDOWS_HELLO_OPTIONAL.bat`, configure Windows Hello in Settings and click **Request Windows Hello**. It may fail if the WinRT adapter or OS permissions are incompatible; the passphrase remains your fallback.
6. Optional tighter security: use `START_PRO_STRICT_AUTH_WINDOWS.bat` instead of normal startup. Older API write routes require a local session; some third-party integrations may need updates.
7. To inspect hardware **with explicit consent**, run `.venv\Scripts\python.exe tools\windows_hardware_selftest.py --mic --camera --ollama` and review each prompt. The dashboard never turns on a camera or microphone automatically.

## Test

- `RUN_PRO_VALIDATION_WINDOWS.bat` on a configured Windows PC, or `python tools/pro_validation.py` from this project environment.
- `python tools/pro_browser_validation.py` requires Playwright + Chromium (UI test uses simulated backend).
- Check `PRO_VALIDATION.md` and `PRO_FEATURE_MATRIX.md` before claiming features work on your hardware.

## Build a Windows source installer

Install **Inno Setup 6** on Windows and run `BUILD_PRO_WINDOWS_INSTALLER.bat`. The generated installer contains project source, scripts and bundled Vosk voice model, but **does not** bundle Python, Node, or Ollama. It is not a self-contained desktop installer. No `.exe` was built in this Linux test environment.

## Release limitations

Full automatic cross-device database sync, real-world biometric authentication, native mobile push, arbitrary AI-initiated computer control, reliable continuous vision, automatic signed installs and on-device Windows performance tests remain incomplete/unverified. All previous documented limitations remain in effect.
