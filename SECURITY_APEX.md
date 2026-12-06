# APEX v11.0 security and privacy notes

1. **File scoping:** Workspace tools only accept paths inside JARVIS-approved roots (Documents/Desktop/Downloads or JARVIS_WORKSPACE). Source scanners skip symbolic links, large files, model directories and runtime databases; image reads are bounded.
2. **Consent:** Saving missions, analyzing chosen screenshots, sending a selected image to local Ollama and stopping the LAN phone bridge require explicit approval. Dry-run changes never write user files.
3. **Local vision:** `vision/objects` refuses configured Ollama hosts outside loopback (`127.0.0.1`, `localhost`, `::1`). It transforms the image in memory and does not store the image in APEX. This is not a guarantee against operating-system logging or local-provider retention.
4. **API surface:** The FastAPI server is intended for loopback only. Browser Origin checks are not equivalent to local OS authentication. Do not expose the API, Vite dev server, or phone bridge to untrusted networks.
5. **Phone security:** Existing phone pairing is HTTP on an opted-in LAN and uses one shared rotating token. APEX can stop the bridge and invalidate all sessions, but does not know persistent per-device identities. Do not use across untrusted Wi-Fi.
6. **Autonomy:** Plans, dependency graphs and workflow compiler output are review artifacts. APEX never executes the proposed workflow, changes arbitrary files, installs software or sends emails on its own.
7. **Third-party input:** Workspace content is treated as data for display/search; it is never converted into system instructions. Code scanning and prompt injection detection are partial defenses, not a security proof.
8. **Privacy:** Release ZIP excludes local databases, personal memory, face samples, user settings, tokens, credentials, caches, and runtime logs. Back up your existing `jarvis/data` and `jarvis.env` before replacing the installation.
9. **Test status:** Backend tests include invalid paths, forbidden writes, malformed dependencies, foreign browser origins, missing approvals, etc. No Windows security penetration test or adversarial camera test has been performed.
