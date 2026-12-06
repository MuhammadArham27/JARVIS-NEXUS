# Test JARVIS NEXUS v19 on Windows

## Prerequisites

Windows 10/11 x64, a local writable project folder, Python compatible with `requirements.txt`, Node.js 20+ and npm. Internet access is required for the initial dependencies; Ollama must be set up separately if desired. A camera, microphone, Windows Hello-capable device, and second device are only needed for their optional tests.

## 1. Install and launch in least-privilege mode

Run `SETUP_WINDOWS.bat` once. Start `START_V19_TEST_READY_WINDOWS.bat`. This explicitly enables stricter authorization and **disables desktop action execution**. Open **TEST-READY INTEGRATIONS**. Use **COMPLETE COMMAND CORE** to create an authorized local passphrase session and unlock the controls; do not enter secrets into general chat.

## 2. Run automated software checks

Run `RUN_V19_TESTS_WINDOWS.bat`. It executes new v19 security/integration tests, regression suites from v18/v17/v16, and a live full-backend route/import smoke check. Keep the console output if any command fails. The live backend import test was not runnable on the Linux build system because the hardware-related dependencies were not installed there.

## 3. Run opt-in real-device checks

Run `RUN_V19_HARDWARE_WINDOWS.bat`. It asks for explicit consent, then tests microphone capture, one webcam frame, Windows Hello consent, desktop dimensions, and local Ollama availability. It **does not save raw audio or camera frames**. Reports are written to local `data/validation/`. Missing or unsupported hardware may cause a reported failure without indicating a programming error.

## 4. Test a reviewed desktop workflow

Close confidential windows first. Run `START_V19_APPROVED_DESKTOP_WINDOWS.bat`. The startup asks for confirmation and sets the desktop-actions flag. Unlock your short-lived session and create a reviewable workflow through the v19 screen. Only use the supported allowlisted step types. Verify the proposed steps, approve the exact review digest, and execute only once. Start with a harmless task such as opening Notepad; typing/clicking in the wrong window can have irreversible real-world effects.

## 5. Test encrypted sync between two devices

Configure the existing authenticated local TLS relay and pair the two devices, following the earlier Completion integration guide. On each device run `python tools/live_encrypted_sync.py --help` and supply the separately verified relay endpoint, pin, device name and pairing secret using the tool's supported arguments. Begin with manual one-cycle sync; enable `--mode watch` only after confirming encryption and expected import/merge behavior. Never use an untrusted endpoint or share pair tokens. Test with disposable, non-sensitive memories first. Automatic import is opt-in.

## 6. Validate signed updates

The signing process requires a trusted publisher Ed25519 public key provisioned independently. Preview/stage a signed update in the v19 screen, close JARVIS, then use `python tools/apply_signed_release.py --help` for guarded manual apply/rollback options. The optional `tools/watch_signed_updates.py` only fetches/verifies/stages a trusted source update. It does not silently install unapproved software.

## 7. Build and test Windows standalone installer

Run the software checks first. Install **Inno Setup 6**. In PowerShell from the project directory run:

```powershell
powershell -ExecutionPolicy Bypass -File .\BUILD_V19_WINDOWS.ps1
```

The script performs `npm run build`, creates a PyInstaller `JarvisBackend.exe` sidecar, packages the Electron desktop app, and invokes Inno Setup to create `installer-output/JARVIS-NEXUS-v19-Windows-Setup.exe`. This build recipe has **not been executed on Windows**. Check any build errors, then test on a new Windows user account: launch, sidebar, local backend start/stop, voice model presence, privacy of install files, and uninstall without losing intentionally stored user data.

## What to report if testing fails

Share the exact failing command, complete error message, which step failed, Python/Windows versions, and relevant redacted logs or screenshots. **Do not share passwords, pairing tokens, API keys, audio recordings, camera frames, or private databases.**
