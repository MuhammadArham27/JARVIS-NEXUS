# ECLIPSE v12 security and privacy model

- **Trust boundary:** The FastAPI server is expected to listen on `127.0.0.1` only, as in `START_JARVIS.bat`. Browser mutation requests with an external `Origin` are denied on ECLIPSE routes. This is not user authentication: a malicious same-user local client without an Origin header can still call localhost APIs. Never bind this server to `0.0.0.0` or expose port 8000 publicly.
- **Explicit approval:** Mutating mission, note, alias, quarantine, support, app-launch and update operations require `confirmed:true`, and the corresponding UI displays a confirmation dialog. A supplied `confirmed` value is a UI guard, not cryptographic authorization.
- **Sensitive input:** Support bundles exclude personal data; log analysis redacts common `password`, `token`, `secret`, API-key and `Bearer` patterns on best effort. Do not paste sensitive credentials into logs. The scanner does not catch every possible secret format.
- **Windows inspection:** Optional Windows UI Automation only lists top-level window titles and classes. Window titles may contain personal information; do not share its results without checking. The Start Menu launcher cannot execute an arbitrary path, and its target must be exactly discovered and explicitly approved. Avoid creating shortcuts to untrusted executables.
- **Extension quarantine:** Three reported failures hide a declarative extension from the existing list; this is not a code sandbox. TITAN's signed-skill verifier and the older permission checks remain relevant.
- **Signed ZIP:** Update staging requires signature verification using an Ed25519 public key provided by the user. The supplied key must itself be verified out of band with the intended publisher; any attacker can create their own key/signature pair. Only a staging copy is made; no rollback/install promise.
- **Retention:** ECLIPSE notes, mission records and event metadata are stored in cleartext in `data/eclipse.db` and are NOT included in packaged ZIPs. Legacy TITAN retention tools do not automatically purge the new ECLIPSE DB. Delete or back up that DB locally if needed. Use Neural Vault for highly confidential notes.
- **Offline packs:** Wheels are copied as-is with no automatic trust verification or installation; verify their checksums and sources independently.
- **Hardware:** The optional `pywinauto` module is not installed by default. ECLIPSE does not silently open the webcam, microphone or serial devices; earlier optional features have their own permission controls.
- **Failsafe:** TITAN safe mode prevents ECLIPSE writes; airgap mode blocks the cross-app launcher and legacy network-capable routes. This is app-level enforcement, not an OS firewall or malicious-process isolation.

## Before deploying

Test the app in a separate Windows user account first, verify the Python/Node/Electron dependencies, keep an offline backup of existing `data/` and `jarvis.env`, and check the existing scripts before giving it system privileges. Do not run it as Administrator unless you have a specific, justified reason.
