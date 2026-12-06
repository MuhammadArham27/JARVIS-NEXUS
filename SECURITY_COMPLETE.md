# JARVIS COMPLETE v17 — Security boundaries

1. **Local password is not Windows Hello.** It uses `hashlib.scrypt` with a random 128-bit salt, a hashed credential in a local SQLite database, short-lived random in-memory session tokens, and a temporary lockout. The feature protects new v17 modification routes only; previous-version HTTP routes are not uniformly authenticated. Same-user processes on the desktop are not isolated.
2. **Workflow permissions are narrow.** The v17 task engine allows reviewed, workspace-scoped text and file copy operations and read/verify actions. It does not execute code, shell commands, browser submissions, or hardware operations.
3. **TOCTOU protection is partial.** Preview hashes and execution preconditions prevent ordinary stale edits. A malicious local process can still race a file write; this is not a sandbox against malware or an untrusted OS account.
4. **Rollback is cautious.** Files modified after execution are not silently overwritten, and rollback backups are checked against their stored original hashes.
5. **Signed update verification is offline.** Only Ed25519 public-key verification and SHA-256 are implemented. The trusted public key must come from an independent trusted channel. Verified ZIPs are *not* automatically executed, installed, or deployed.
6. **Encrypted memory transfer** uses the existing v15.3 AES-GCM passphrase-encrypted snapshots and review-before-import. This does not include credentials, every older database, or third-party account data. Phone access should use HTTPS with pinned certificates. LAN HTTP is not a confidential transport.
7. **Notifications are local.** The paired-phone read feed is HTTPS-only, pairing-token protected, and must be enabled by the user. The rest of the phone system retains its older security boundaries.
8. **No passive surveillance.** v17 cockpit view opening never starts a microphone, camera, screen recorder, or external service.
9. **No claim of real hardware verification.** The environment used for development was Linux/Chromium without your Windows devices. All local dependency checks distinguish `detected` from `tested`.
10. **Privacy exclusions.** Do not ship `data/`, `jarvis.env`, tokens, private keys, screenshots with personal data, backups or biometric samples with a distributed source release.
