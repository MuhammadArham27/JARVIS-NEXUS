# JARVIS INFINITY CORE v15.3 — Integration Hardening

## Added

- Local encrypted memory and non-secret preference snapshots (`.jvpack`) with user review, checksum-pinned import, conservative conflict skipping, no auto-overwrites/deletions.
- Optional certificate-pinned HTTPS snapshot transport on the existing phone bridge, storing ciphertext only for up to 30 minutes.
- Opt-in bounded continuous Raspberry Pi/second-PC speech listener using a locally installed Vosk model, with a wake phrase and approved desktop handoff.
- Short-lived advisory spoken challenge with optional local speech transcription and comparison, explicitly not authentication.
- Supervised static-app ZIP validator and SHA-256 file manifest.
- Opt-in Windows hardware diagnostic command, avoiding automatic camera/microphone access.
- Extended Integration Completion panel and seven new Feature Atlas entries.
- Additional backend, HTTPS, UI and compatibility tests.

## Preserved

Existing v3–v15.2 source modules, the bundled Vosk speech model, original desktop routes, local AI, coding, security, vision, automation and historic interfaces.

## Still out of scope / unverified

Reliable biometric speaker authentication, automatic full-fidelity bidirectional synchronization of all historical data/accounts/settings, unrestricted agent deployment, continuous multiroom audio routing and real Windows hardware testing. See `FEATURE_STATUS_COMPLETION_PLUS.md`.
