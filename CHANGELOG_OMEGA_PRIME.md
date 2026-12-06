# JARVIS NEXUS OMEGA PRIME v9.0 — Changelog

- Added four new pages: Omega Prime cinematic command center, Mission Intelligence, Developer Laboratory and Prime Guardian.
- Introduced a new `nexus_prime` API router and an independent SQLite store for mission plans, milestone evidence, permission rules, operational budgets, incident records, test outcomes and metadata-only receipts.
- Added goal dependency checks, verifiable milestone completion, memory review, local Ollama model comparison, project diagnostics, offline dependency review, read-only Git inspection and user-selected image comparisons.
- Added source ZIP release previews with a one-use token, mandatory confirmation, SHA-256 manifest and atomic file replacement; archive creation aborts when source files change after preview.
- Added optional OS secure-keyring credential storage with safe failure when no trusted backend is available.
- Added animated procedural reactor, stylized speaking avatar, clickable neural-universe canvas and Electron-only fullscreen/multi-monitor window controls.
- Kept the original v3–v8 Python API routes, Electron app structure, data formats and all earlier interfaces. COSMOS session file is reused for backwards compatibility.
- Added v9 backend, UI, privacy and regression testing, documentation, screenshots and Windows setup changes.

## Data migration

**Do not overwrite an existing `data` directory when upgrading in place.** Back up the old project; copy your existing user-managed data and private `jarvis.env` into the new installation locally if you want prior memories/settings restored. New v9 tables are created automatically in `data/nexus_prime.db` on first use. Release ZIPs intentionally do not contain personal databases or credentials.
