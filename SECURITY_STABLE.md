# JARVIS STABLE EDITION — Privacy and security boundaries

**Local REST authentication warning:** The JARVIS API listens on 127.0.0.1 and checks browser Origin for state-changing requests, but those measures do **not** securely authenticate other applications running under the same OS user. Do not expose the port on the LAN or internet. Local confirmations are human-in-the-loop UX controls, not a general OS-security boundary.

- No camera, microphone, screen capture, device actuator, remote action, arbitrary code execution, or file change is made by opening the new cockpit.
- Reviewed missions are restricted to read-only operations; they never open apps or execute shell scripts.
- File access is limited to `JARVIS_WORKSPACE` (or the project directory by default). Hidden files, traversal, symlinks, credentials and runtime data paths are rejected.
- Each mission is assigned a SHA-256 plan fingerprint. Execution requires explicit confirmation and happens once. Results are checkpointed locally, and failures do not retry automatically.
- Metadata-only receipt log avoids recording prompts, paths, biometrics, raw audio, screenshots and credentials.
- Legacy TITAN safe mode is read from the existing SQLite state without importing the older desktop automation subsystem.
- Reduced-motion and resource settings only affect JARVIS; they do not alter OS-wide settings.
- Device transfer remains encrypted snapshot + reviewed import rather than silent full synchronization.
- The installer recipe packages source and local model files but does not silently acquire third-party credentials or enable remote services.
- Voice similarity remains **advisory**, not authentication. Windows Hello is **not** integrated.

The release ZIP excludes local runtime SQLite databases, API keys, private TLS keys, encrypted user backups, cache files and other private machine state.
