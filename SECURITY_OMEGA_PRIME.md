# OMEGA PRIME v9 — Security and privacy notes

**Not a hardened endpoint-security product.** This remains a personal prototype desktop assistant. Binding FastAPI to localhost and showing confirmation dialogs does not authenticate every local process; malware running as the same OS user could reach its API. Do not expose ports publicly and do not use JARVIS as the sole barrier for sensitive operations.

1. **Opt-in reads:** Project checks, memory reviews, screenshots and evidence inspections are initiated by a visible UI action. File paths must resolve within approved folders.
2. **Write safety:** Source ZIP creation and policy changes require user approval. Releases use one-use preview tokens and reject changed files. Code edits use the existing COSMOS preview/rollback gate. No automatic Git resets.
3. **AI boundaries:** Multi-model debate needs locally installed Ollama models. Outputs are untrusted suggestions, not certified evidence. Workflow designer doesn't execute arbitrary commands.
4. **Secret storage:** OS keyring is an optional dependency, disabled by default. It is never safe to paste secrets into chat prompts, console logs or screenshots. Prime never returns saved secrets via API.
5. **Privacy log:** v9 receipts record action names, outcomes, limited counts and durations. They never store prompts, file paths or credentials. Incident summary text and goal content are in local SQLite, so protect the `data` folder.
6. **Remote device access:** Previously released phone pairing remains a private-LAN-only feature; remote approval intent is advisory and does not authorize unattended desktop actions. Existing phone HTTP traffic is not encrypted by default.
7. **Backups:** Use your existing Quantum encrypted backup feature for data. Do not assume a new release ZIP contains personal history or secrets. Verify test restores before depending on a backup.
8. **Extensions:** Earlier JSON extension files remain untrusted until reviewed. No v9 capability loads executable third-party plugins automatically.

Test unverified capabilities on a non-critical Windows machine with a separate sample project before granting PC controls. See `FEATURE_MATRIX_OMEGA_PRIME.md` and `VALIDATION_OMEGA_PRIME.md`.
