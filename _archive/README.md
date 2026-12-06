> **PRO v18:** See [PRO_README.md](PRO_README.md) and [PRO_FEATURE_MATRIX.md](PRO_FEATURE_MATRIX.md) for latest capabilities and limitations.

# JARVIS NEXUS COMPLETE v17.0 — Current source release

**Start with [COMPLETE_README.md](COMPLETE_README.md).** The project retains the previous Electron/Python features and adds the COMPLETE COMMAND CORE, reviewed file workflows with rollback, unified memory search, signed-update verification, a local passphrase session for new v17 routes, customizable holographic interface, and status diagnostics. Some requested capabilities remain incomplete or require Windows hardware testing. Read [FEATURE_MATRIX_COMPLETE.md](FEATURE_MATRIX_COMPLETE.md), [SECURITY_COMPLETE.md](SECURITY_COMPLETE.md), and [VALIDATION_COMPLETE.md](VALIDATION_COMPLETE.md). This is not a ready-to-run signed Windows EXE.

---

# JARVIS NEXUS STABLE EDITION v16.0

**Most recent stable-focused development update.** The previous Electron/Python modules are preserved.

Read `STABLE_README.md`, `FEATURE_STATUS_STABLE.md` and `VALIDATION_STABLE.md` before using the new controls or building an installer.

# JARVIS INFINITY CORE v15.3 — Integration Hardening

**Start here:** Open the existing **INTEGRATION COMPLETION** panel for encrypted memory bundle transfer, an advisory voice challenge, and supervised static-app packaging. See `FEATURE_STATUS_COMPLETION_PLUS.md` and `VALIDATION_COMPLETION_PLUS.md` for exact limitations and test coverage.

**Security reminder:** Never expose your JARVIS phone bridge to the public internet. Portable-memory backups are encrypted locally, but they include sensitive memory content once decrypted. Voice similarity does not authenticate users or authorize desktop actions.

**Windows diagnostics:** Run `RUN_WINDOWS_HARDWARE_DIAGNOSTICS.bat` for dependency detection only, or pass `--mic`, `--camera`, `--ollama`, `--serial`, or `--uia` to request specific tests. Hardware checks always ask again for consent.

---

# J.A.R.V.I.S. NEXUS — INFINITY CORE v15.2 Completion Pack

**Latest integration documentation:** [COMPLETION_INTEGRATIONS.md](COMPLETION_INTEGRATIONS.md) · [Change log](CHANGELOG_COMPLETION.md)

The new **INTEGRATION COMPLETION** screen adds opt-in speaker analysis, optional locally installed diarization and speaker similarity, a bounded encrypted short-note LAN relay, pinned HTTPS pairing support and a Raspberry Pi text-only voice satellite script. **It does not complete every feature from the historical 324-entry catalog**. Earlier features, modules and UI screens remain included. Hardware-dependent features are not automatically enabled.

# J.A.R.V.I.S. NEXUS — INFINITY CORE v15.1 Faculty Showcase

**This release preserves the v15 source** and adds an in-app complete-feature atlas for faculty review. It does **not** claim that every documented capability is independently operational. Open **ALL FEATURES • FACULTY DEMO** in the sidebar, then review the labels and local readiness diagnostics.

- **Quick guide:** [FACULTY_DEMO_GUIDE.md](FACULTY_DEMO_GUIDE.md)
- **Full 324-entry inventory:** [FACULTY_ALL_FEATURES.md](FACULTY_ALL_FEATURES.md)
- **Validation and caveats:** [VALIDATION_FACULTY_SHOWCASE.md](VALIDATION_FACULTY_SHOWCASE.md)
- **What changed:** [CHANGELOG_FACULTY_SHOWCASE.md](CHANGELOG_FACULTY_SHOWCASE.md)
- **Original user feature list:** [FEATURES_MASTER_LIST.md](FEATURES_MASTER_LIST.md)

**Setup:** Back up any prior local `data/` and `jarvis.env`. Run `SETUP_WINDOWS.bat` then `START_JARVIS.bat` on Windows with required Python and Node dependencies. Configure Ollama if you intend to demonstrate live AI. No private databases or credentials ship inside this ZIP. The hardware and service integrations must still be tested on your PC.

---

# J.A.R.V.I.S. NEXUS INFINITY CORE v15.0

**Upgraded from NEBULA v14.0**, preserving its Electron UI, Python backend, older AI tools, source code and bundled offline speech model. The new five screens are **INFINITY CORE**, **Mission Intelligence**, **Workspace Superpowers**, **Connected Universe** and **Guardian Protocol**.

The 32 requested areas are documented in **[FEATURE_MATRIX_INFINITY_CORE.md](FEATURE_MATRIX_INFINITY_CORE.md)**. This is a modular development prototype, **not a production-ready autonomous assistant**: several features are limited previews and real Windows hardware/services remain unverified. Also read **[SECURITY_INFINITY_CORE.md](SECURITY_INFINITY_CORE.md)**, **[INTEGRATIONS_INFINITY_CORE.md](INTEGRATIONS_INFINITY_CORE.md)**, **[VALIDATION_INFINITY_CORE.md](VALIDATION_INFINITY_CORE.md)** and **[CHANGELOG_INFINITY_CORE.md](CHANGELOG_INFINITY_CORE.md)**.

**Windows quick start:** Back up your previous `data/` folder and `jarvis.env`. Extract the ZIP, run `SETUP_WINDOWS.bat` once, configure optional Ollama and `JARVIS_WORKSPACE`, and launch `START_JARVIS.bat`. Open **Guardian Protocol** and check compatibility before using the advanced integrations. Never expose the local Python API to the internet.

---

# J.A.R.V.I.S. NEXUS NEBULA v14.0

**Upgraded from HORIZON v13.0.** NEBULA adds five new interface screens and local services for reviewed missions, constrained browser/Windows controls, app creation, optional localhost AI suggestions, DOCX/XLSX copy-only edits, media transcript search, smart scenes and production-readiness diagnostics. All earlier modules and the offline Vosk speech model remain in the source.

Start with **`FEATURE_MATRIX_NEBULA.md`** (all 25 feature areas and their honest statuses), **`SECURITY_NEBULA.md`** (limitations and privacy), **`INTEGRATIONS_NEBULA.md`** (optional setup) and **`VALIDATION_NEBULA.md`** (tests). Not all features are fully implemented: encrypted live sync, voice satellites, enrolled-speaker recognition, biometric voice authentication and a self-contained Windows installer remain outstanding. Do not expose your local API to a network.

To run on Windows: back up any existing `data` folder and `jarvis.env`, extract the ZIP, run `SETUP_WINDOWS.bat`, configure optional local Ollama, then run `START_JARVIS.bat`. Use `INSTALL_NEBULA_INTEGRATIONS_OPTIONAL_WINDOWS.bat` only for browser UIA/MQTT extras.

---

# J.A.R.V.I.S. NEXUS HORIZON v13.0 — Windows source project

**Current release: HORIZON v13.0.** This adds five screens and the 25 feature areas described in [FEATURE_MATRIX_HORIZON.md](FEATURE_MATRIX_HORIZON.md) on top of the existing ECLIPSE v12 and older components. This is a large **development prototype**, not a verified, signed AI operating system. See [SECURITY_HORIZON.md](SECURITY_HORIZON.md) and [VALIDATION_HORIZON.md](VALIDATION_HORIZON.md) before connecting devices or sharing files.

## Recommended Windows startup

1. Back up your existing **`data/` and `jarvis.env`** from previous versions before installing. The distributed ZIP deliberately excludes them and **will not restore your old history automatically**.
2. Extract the new ZIP into a writable location. Install Python 3.11/3.12 and Node.js LTS. Run `SETUP_WINDOWS.bat` to create the Python venv and install Electron/JS requirements. First setup requires internet.
3. To enable offline AI, install Ollama and pull a model (e.g. `ollama pull qwen2.5:3b`), then run Ollama. For offline captions, the bundled Vosk English model and `ffmpeg` must be present. Install FFmpeg separately and ensure `ffmpeg`/`ffprobe` are on your PATH.
4. Run `START_JARVIS.bat`; keep its backend and Vite windows running. The sidebar's new pages are **HORIZON Command**, **Creative Studio**, **Connected Devices**, **Memory Time Machine**, and **Evaluation Lab**.
5. In **Evaluation Lab**, click **CHECK DEPENDENCIES** before enabling optional voice, camera, gamepad or network capabilities. The wizard shows static readiness; it cannot prove real hardware functionality.
6. For files outside the standard Documents/Desktop/Downloads folders, set `JARVIS_WORKSPACE` in your private `jarvis.env` or environment to an approved project folder. HORIZON's file tools reject out-of-scope paths.

**Optional Windows source installer:** Install Inno Setup 6 and run `BUILD_HORIZON_INSTALLER_WINDOWS.bat` to compile `HORIZON_INSTALLER.iss`. This packages the source and model but *does not include Python, Node or Ollama and has not been Windows-tested or code-signed*. It is not a one-click complete-runtime installer.

**Privacy:** HORIZON stores local notification records, studies, website hashes, event metadata and model evaluation prompts in `data/horizon.db`, which is not encrypted. New exports go to `data/horizon_exports/`. None are included in the release ZIP. Camera and controller controls remain off until you actively enable them. The visual preview screenshots in this package use **simulated API responses**.

---

## Previous ECLIPSE v12 documentation (preserved)

# J.A.R.V.I.S. NEXUS ECLIPSE v12.0 — Windows desktop AI assistant

**This is the updated source project based on APEX v11.0.** It adds 25 proposed ECLIPSE feature areas with honestly documented scope: persisted checkpoints, memory compartments, specialist review board, optional native Windows app discovery, tray behavior, privacy-aware replay, plugin quarantine, signed ZIP staging, diagnostics, and a cinematic interface. **The original APEX and prior modules are retained.**

**Start here:** [FEATURE_MATRIX_ECLIPSE.md](FEATURE_MATRIX_ECLIPSE.md) (all 25 capabilities and limitations), [SECURITY_ECLIPSE.md](SECURITY_ECLIPSE.md), [VALIDATION_ECLIPSE.md](VALIDATION_ECLIPSE.md) and [CHANGELOG_ECLIPSE.md](CHANGELOG_ECLIPSE.md).

## Start on Windows

1. **Back up your previous `data/` directory and `jarvis.env`** before extracting this release over an earlier installation. This public-shareable ZIP does not contain private databases or credentials.
2. Extract the ZIP, install **Python 3.11/3.12** and **Node.js LTS**, and run `SETUP_WINDOWS.bat` in the `jarvis` directory. The voice model is included. To use Ollama AI, separately install and configure Ollama and download a compatible model.
3. Run `START_JARVIS.bat`. Keep the Python and Vite terminal windows running. Open the new ECLIPSE sidebar pages.
4. For **read-only Windows UI Automation window listing** optionally run `INSTALL_ECLIPSE_ACCESSIBILITY_OPTIONAL_WINDOWS.bat`. Do not install this dependency for the rest of the features.
5. The optional Electron **tray icon** can be enabled in **Desktop Intelligence**. It does not install an OS service or start the Python backend at login.
6. To access selected project files outside your default approved folders, set `JARVIS_WORKSPACE` in your **private** `jarvis.env` as described below in the existing documentation.

**Use the release cautiously:** ECLIPSE is a large, modular prototype, not a finished or security-audited operating system. The UI previews were rendered in Chromium using simulated API responses. Actual Windows voice, camera, Ollama, Electron tray, Start Menu, and optional accessibility integration remain untested on your hardware. No agent silently modifies files or runs broad shell commands through the new ECLIPSE routes.

---

## Previous APEX v11 documentation (preserved)

# JARVIS NEXUS APEX v11.0

**Preserved TITAN v10 project, now with 30 new requested feature areas.** APEX is an additive upgrade rather than a replacement. Refer to [FEATURE_MATRIX_APEX.md](FEATURE_MATRIX_APEX.md) for a detailed implemented/partial/visual/untested accounting and [SECURITY_APEX.md](SECURITY_APEX.md) for the safety model.

**New pages:** APEX Command, Mission Autopilot, Engineering Oracle, Vision 360, Reality Guardian. The Reality Check Dashboard separates static checks from real hardware testing.

**Windows setup:** Run `SETUP_WINDOWS.bat`, configure local Ollama only if you need AI inference, then run `START_JARVIS.bat`. You can review the source with an editor even without running the backend. **Back up prior `data/` and `jarvis.env` before replacing any existing installation.**

**Important:** APEX does not autonomously run desktop actions, automatically fix files, read your camera without consent, or claim that a model or device works merely because an integration exists. Full Windows integration and hardware testing remain outstanding.

---

# J.A.R.V.I.S. NEXUS TITAN v10.0 — Personal AI desktop assistant

**Current release: TITAN v10.0** builds on OMEGA PRIME v9 with 26 newly requested areas. The release includes real local modules, extension/CLI sources and experimental or configuration-dependent integrations. It is **source code**, not a signed or fully autonomous operating system. Read [`FEATURE_MATRIX_TITAN.md`](FEATURE_MATRIX_TITAN.md), [`VALIDATION_TITAN.md`](VALIDATION_TITAN.md), [`SECURITY_TITAN.md`](SECURITY_TITAN.md) and [`INTEGRATIONS_TITAN.md`](INTEGRATIONS_TITAN.md) before connecting hardware or sharing data.

## Windows quick start

1. Extract the archive and **back up** any existing personal `data/` directory and `jarvis.env` before changing versions. These private files are not bundled.
2. Install Python 3.11/3.12, Node.js with npm and optionally Ollama. Run `SETUP_WINDOWS.bat` to install the Python and Electron dependencies.
3. For local AI, install an Ollama model (`ollama pull qwen2.5:3b`) and ensure Ollama is running.
4. Run `START_JARVIS.bat`. Open **TITAN Command**, **Titan Intelligence**, **Titan Developer**, **Titan Devices**, or **Titan Guardian** in the sidebar. All OMEGA PRIME and older screens remain available.
5. Hardware is **optional**. Only if needed, run `INSTALL_TITAN_HARDWARE_OPTIONAL_WINDOWS.bat`, inspect `INTEGRATIONS_TITAN.md` and opt into a specific connection. No serial device or MQTT bridge is connected by default.

**Security:** `Airgap` is a conservative application-level route restriction, **not an OS firewall**. `Safe Mode` blocks app commands, **not other user-level processes**. Some integrations are scaffolds rather than completed device functionality (especially smart glasses). Real Windows microphone, camera, Electron overlays, Ollama, hardware and HTTPS access are unverified in this build.

**Actual UI previews with simulated backend responses:** `TITAN_COMMAND_PREVIEW.png` and `TITAN_DEVELOPER_PREVIEW.png`.

---

# J.A.R.V.I.S. NEXUS OMEGA PRIME v9.0 — personal AI desktop assistant

**Latest version: OMEGA PRIME v9.0**, an extension of COSMOS v8.0 with **all 25 proposed feature areas addressed at the levels explained in `FEATURE_MATRIX_OMEGA_PRIME.md`**. This is a source-code project and is *not* a signed executable or a fully autonomous AI operating system. All v3–v8 code and screens are retained. See `CHANGELOG_OMEGA_PRIME.md`, `SECURITY_OMEGA_PRIME.md`, and `VALIDATION_OMEGA_PRIME.md` for details.

## Windows setup and run

1. Extract the new ZIP somewhere writable. **Back up your existing v8 folder first.** If you want old memory/credentials, copy your personal `data/` and `jarvis.env` **locally** into the corresponding new folder. Neither is shipped in this release ZIP.
2. Install Python 3.11/3.12, Node.js LTS, and Ollama if you want local AI. Run `SETUP_WINDOWS.bat` from inside the extracted `jarvis` folder.
3. For offline chat, run `ollama pull qwen2.5:3b` and start Ollama. For v9 model debate, install at least **two** compatible models, then enter their exact names shown by `ollama list`.
4. Run `START_JARVIS.bat`. Use the left sidebar to open **OMEGA PRIME**, **Mission Intelligence**, **Developer Laboratory**, and **Prime Guardian**.
5. For additional files outside Desktop/Documents/Downloads, configure `JARVIS_WORKSPACE` in `jarvis.env` to a trusted project directory. For the optional OS secret vault, install `keyring` into your virtual environment and enable the `credentials` policy only if a secure OS vault is available. Optional code execution remains in Quantum Lab and requires Docker isolation.

## What actually works and what does not

The new services include local milestone storage and evidence checks, dependency ordering, syntax inspections, dependency-file analysis, release ZIP creation with checksums, user-controlled policies, incident history, recorded quality results, session budgets, and a cinematic UI. Model-based features require a configured local Ollama service. The animated avatar and reactor are intentionally procedural visualizations, not simulated human intelligence. Some requested advanced features have **limited or preview-only** implementations rather than full autonomous execution; the 25-row feature matrix identifies each limitation.

**Testing:** Automated v9 FastAPI and Chromium UI checks, Python/JS syntax checks and earlier v3–v8 regression tests are included. Actual Windows hardware, microphone, camera, multimonitor Electron, Docker, OS keyring and Ollama operation need testing on your own PC. No generated personal databases, credentials, access tokens or face samples are included in the ZIP.

**Release previews:** `PRIME_BRIDGE_PREVIEW.png` and `PRIME_ENGINEERING_PREVIEW.png` are captured from the actual application HTML/CSS/JavaScript in a browser using mock server status, not screenshots of a working Windows installation.

---

## Earlier COSMOS v8 documentation (preserved)

# J.A.R.V.I.S. NEXUS COSMOS v8.0 — Desktop AI Operating Environment

**Latest release:** COSMOS v8.0 upgrades the existing QUANTUM v7.0 codebase, preserving all earlier screens and Python services. It adds four new pages, local development and artifact tools, reviewable source edits, workspace/conversation state, a limited multi-agent coordinator, explicit approval/audit controls, and a more cinematic interface. **Not all 20 aspirational features are fully autonomous.** Read [FEATURE_MATRIX_COSMOS.md](FEATURE_MATRIX_COSMOS.md) for a precise status and limits list, [VALIDATION_COSMOS.md](VALIDATION_COSMOS.md) for test results, and [CHANGELOG_COSMOS.md](CHANGELOG_COSMOS.md) for implementation changes.

## COSMOS v8 quick start on Windows

1. Extract this ZIP somewhere writable. Install **Python 3.11 or 3.12**, **Node.js LTS with npm** and **Ollama**.
2. Run `SETUP_WINDOWS.bat`. It creates the Python virtual environment and installs Electron/Vite and Python dependencies. First setup needs internet access.
3. Start Ollama and install a chat model: `ollama pull qwen2.5:3b`. Optional image-to-code: install an Ollama **vision** model (for example a compatible llava or qwen-vl model) and choose it in COSMOS Workshop.
4. Run `START_JARVIS.bat`, keeping the backend and Vite terminal windows open.
5. Open **COSMOS Bridge**, **COSMOS Workshop**, **Agent Constellation**, or **Trust Center** in the left navigation. Previous QUANTUM, Singularity, Infinity, Omega and Ultimate interfaces are retained.

**Use the actual project rather than the screenshots:** `COSMOS_BRIDGE_PREVIEW.png` and `COSMOS_WORKSHOP_PREVIEW.png` are browser-rendered layout previews with simulated backend status information.

### Where results are saved

- COSMOS user metadata: local SQLite file under `data/nexus_cosmos.db` (created on first launch).
- Reviewed code rollback: `data/cosmos_snapshots/`; keep backup files private if you want to undo source edits.
- Generated Word, Excel, PowerPoint and other artifacts: `COSMOS_Artifacts/` under configured `JARVIS_WORKSPACE` (otherwise the default approved JARVIS workspace).
- Electron window state: per-user application data directory (`cosmos-session-v8.json`).
- Sensitive credentials: optional local `jarvis.env`, created from `jarvis.env.example`; **never include it in a shared ZIP**.

### Essential permissions and honesty

- All generated source patches, exports and selected tool calls must first be previewed and then explicitly confirmed. Workspace snapshots restore only JARVIS metadata, not third-party programs.
- COSMOS does not silently monitor other apps. Cross-app context is **user-selected** files/clipboard; watchers collect only explicitly enabled file metadata.
- No automatic remote desktop control. The retained phone bridge uses **unencrypted HTTP** on private Wi-Fi only; remote approval intent does **not** directly execute operations.
- FastAPI is bound to `127.0.0.1`. Its `confirmed` flags are workflow safeguards, **not strong authentication against a malicious local process**. Do not expose the API to other machines or the internet.
- Real Windows microphone, webcam, email, Ollama inference, Docker and phone tests still need to be performed on your own PC.

---

## Previous QUANTUM v7 documentation (retained)

# J.A.R.V.I.S. NEXUS QUANTUM v7.0 — Personal AI Operating Assistant

**New update:** QUANTUM v7.0 adds **29 requested advanced feature areas** to the original Electron + Python desktop app. Earlier v3–v6 modules remain present. All capabilities have real source/UI implementations where feasible, but a number are **limited, opt-in, or experimental** rather than fully autonomous. **Read `FEATURE_MATRIX_QUANTUM.md` for precise status and restrictions**.

### Launch on Windows

1. Extract the ZIP to a writable directory. Install Python 3.11/3.12, Node.js LTS, and Ollama.
2. Run `SETUP_WINDOWS.bat` (installs dependencies; internet needed on first setup).
3. For local chat: `ollama pull qwen2.5:3b` and ensure the Ollama service is running.
4. Launch `START_JARVIS.bat` and open **Quantum Nexus**, **Quantum Lab** or **Quantum Guard** from the left menu.
5. Optional semantic embeddings: `ollama pull nomic-embed-text`. Optional isolated code execution: install Docker Desktop, then manually pull `python:3.12-alpine` and `node:22-alpine`. Camera/gesture features still use the optional `INSTALL_VISION_EXTRAS_WINDOWS.bat`.

**Privacy:** Use `jarvis.env` for credentials; it is excluded from this ZIP. Quantum tool permissions (notably camera/meeting, browser, sandbox, desktop overlays and backups) are disabled until enabled in **Quantum Guard**. Every consequential action additionally requires approval. Project browsing is scoped to Documents, Desktop, Downloads, or `JARVIS_WORKSPACE`. This project does **not** run arbitrary OS commands without approval.

**Testing:** `python tests/test_quantum_smoke.py` checks v7 API permissions, queue, redaction, local search and encrypted backup. Retained tests cover v3–v6 regression. See `VALIDATION_QUANTUM.md`. Actual microphone, camera, Ollama inference, Docker, Electron desktop overlays and multi-device hardware will require hands-on Windows testing.

---

## Previous Singularity v6 documentation (retained)

# J.A.R.V.I.S. NEXUS SINGULARITY v6.0 — Personal AI Operating Assistant

This is the **full modified JARVIS Electron + Python project**, retaining the earlier v3, v4 and v5 modules and bundled Vosk model, with new v6 screens and backend. This is source code with Windows setup scripts, **not a compiled, signed installer**.

**Quick start:** Install Python 3.11/3.12, Node.js LTS and Ollama. Extract the ZIP, run `SETUP_WINDOWS.bat`, run `ollama pull qwen2.5:3b`, ensure Ollama is running, and start `START_JARVIS.bat`. In JARVIS, start at **Singularity Core**, **Project Forge**, or **Aegis Command** (older Infinity Studio and Neural Vault screens are retained). For camera gesture and face recognition, run the optional `INSTALL_VISION_EXTRAS_WINDOWS.bat` script. **Keep all private credentials in your local `jarvis.env`, never in a shared ZIP.**

### Actual screen previews (mocked status and data during browser tests)

![JARVIS INFINITY Command Center](INFINITY_DASHBOARD_PREVIEW.png)

![JARVIS INFINITY Studio](INFINITY_STUDIO_PREVIEW.png)

![JARVIS INFINITY Neural Vault](INFINITY_VAULT_PREVIEW.png)


## Singularity v6.0 — start here

**New screens:** Singularity Core (spatial HUD, boot, touch keyboard, WebXR/gesture lab), Project Forge (starter projects, AI architecture, documents, SQLite, slides, Git, study, Downloads organization), Aegis Command (privacy switches, diagnostics, recovery, analytics, camera frame and connected notes). **Read `FEATURE_MATRIX_SINGULARITY.md` before assuming a feature is autonomous or fully supported.**

To generate actual local starter project files, open **Project Forge**, enter a safe project name, click **PREVIEW FILES**, review, then **CONFIRM & CREATE**. If `JARVIS_WORKSPACE` is blank, output goes to your user Documents/JARVIS_Projects directory. To generate an editable slide outline, preview slide topics and confirm PPTX export. To sort Downloads, review proposed moves first, then separately confirm; an Undo option is offered for unmodified moved files.

**Optional AI setup:** Ollama chat model for architecture/SQL suggestions; an Ollama vision model for one-frame camera analysis; both require your own local configuration. **No automatic desktop execution or uncontrolled third-party plugins** are provided. For the safe JSON extension format see `EXTENSION_SDK.md`; for privacy read `SECURITY_SINGULARITY.md`; for test status read `VALIDATION_SINGULARITY.md`.

The v6 user interface adds `backend/nexus_singularity.py`, `backend/nexus_singularity_routes.py`, and `desktop/singularity-ui.js`/`singularity.css`. Earlier Python routes and pages remain present. It is **source**, not a signed Windows installer.

![Singularity Core](SINGULARITY_CORE_PREVIEW.png)

![Project Forge](SINGULARITY_FORGE_PREVIEW.png)

![Aegis Command](SINGULARITY_AEGIS_PREVIEW.png)

---

## Earlier Infinity v5, Omega v4 and Ultimate v3 features (retained)

## New in v5.0

| Requested advanced feature | What v5 actually implements | Limits / setup |
|---|---|---|
| Futuristic 3D holographic AI core | Procedural WebGL reactor, animated wireframe avatar, planetary globe; switch modes in Command Center | Requires Chromium/WebGL. No photo-real character/lip sync; voice activity modulates hologram |
| Floating desktop HUD | Separate transparent, always-on-top Electron companion with quick commands | Electron only; toggle from top bar or Infinity Studio |
| Vision Pro | Optional local screenshot analysis, then a separately approved plan | Needs Ollama vision model, e.g. `ollama pull llava:7b`; no automatic mouse clicking |
| Multi-agent AI | Sequential Researcher, Builder and Reviewer using the configured AI model | Models must be available. These are reasoning roles, not independent tool-using web agents |
| AI command network | A local tool hub with enable/disable switches for supported Infinity functions | Not an unrestricted OS controller; prior v4 tools still have their own approval gates |
| Workflow recorder | Record steps deliberately added in the Omega Lab builder and save them as validated blueprints | Not screen/keystroke recording or a desktop macro recorder; maximum 8 safe steps |
| Smart clipboard | Read text from OS clipboard after pressing the button; AI summarization on request | Electron main window must be focused; never polls clipboard in background |
| Personal knowledge graph | Local SQLite project/idea/task nodes and labeled links, with interactive canvas visualization | User-entered entries; not automatic extraction of all files or conversations |
| Hybrid AI router | Show the configured local/cloud mode and suggested routing; existing model generator supports local/cloud/hybrid | Routing panel is explanatory and does not silently change provider or call cloud |
| Code inspection | Python AST syntax/pattern checks and JS/TS pattern warnings | **Does not execute arbitrary code** and is **not** a secure execution sandbox |
| Live translation | Text translation, speech playback and optional captions from recognized JARVIS voice commands | Not continuous raw microphone / meeting translation; needs working speech session and model |
| Proactive intelligence | CPU, memory, API, reminders and opt-in high-CPU alert while app is open | No unattended OS automation or continuous background collection |
| Workspace time machine | SHA-256 verified manual snapshots and confirmation-gated file restoration | Individual text/code files ≤2 MB in allowed folders, not whole-disk version control |
| AI debugging console | Paste crash logs / code errors for explanation using your configured model | Does not execute debugging commands or read private logs silently |
| Skill/plugin system | User-reviewable JSON skill packs validated against an allowlisted set of actions | No arbitrary third-party Python/JS plugin loading; each run requires confirmation |
| Encrypted AI vault | Password-derived Fernet encrypted note storage, list/unlock/delete controls | `cryptography` dependency; **password is not recoverable**. Back up notes securely |
| Command timeline | Preserved Omega activity journal with timestamps, action labels and status | Metadata only; not a comprehensive OS audit log |
| Voice personality | Neutral, warm, cinematic and energetic speech-rate/pitch presets | Uses installed system speech voices, not custom neural voice cloning |
| Model benchmarking | Opt-in local Ollama response latency measurement | No cloud benchmark; not a quality, safety or reasoning evaluation |
| Offline recovery | Local API / Ollama diagnostic console and service availability feedback | Displays advice; doesn't silently restart external programs or force cloud routing |
| Cinematic interface | New Infinity hero, planet hologram, animated core, multi-panel layout, status watchtower | Existing v4 cinema, six themes, focus mode and motion preferences retained |

### New navigation

- **Command Center**: now has reactor / avatar / world neural visual modes and a floating HUD button.
- **Infinity Studio**: three-role AI team, translation and captions, AI model router and local benchmark, code inspector, recordable Omega steps, smart clipboard, proactive hardware watchtower.
- **Neural Vault**: connected knowledge graph, encrypted note storage, verified file snapshots, modular feature toggles, Vision Pro planner, local JSON skill packs, AI log-debugging console, connection diagnostics and a link to the Omega activity timeline.
- **Omega Lab and original pages**: all earlier v4 screens remain present, including Knowledge Lab, Memory Vault, Mission Control, Vision Studio, and Connected World.

### New API endpoints

All new services use FastAPI prefix `/nexus/infinity`:

- `GET /health`, `/graph`, `/vault`, `/snapshots`, `/tools`, `/skills`
- `POST /graph/nodes`, `/graph/links`, `/vault`, `/snapshots`, `/inspect-code`, `/team`, `/translate`, `/benchmark`, `/router`
- `POST /vault/{id}/open`, `/snapshots/{id}/restore`, `/skills/{id}/run`
- `DELETE /graph/nodes/{id}`, `/vault/{id}` and `PUT /tools/{id}`

Destructive actions, restorations and skill execution require an explicit `confirmed:true` body **and** a front-end confirmation. New data goes to `data/nexus_infinity.db`, while snapshots are stored in `data/file_snapshots/`. These private data stores are **not included** in this downloadable ZIP.

### Secure handling and optional dependencies

- The **encrypted vault** uses the Python `cryptography` package (added to `requirements.txt`) with Fernet and a per-note randomly salted PBKDF2 key derivation. Your vault passphrase is submitted locally for encryption/decryption but is never stored; losing it means losing access to that note.
- **File snapshots** resolve paths under Documents, Downloads, Desktop or `JARVIS_WORKSPACE`. Restores verify SHA-256 and make a best-effort backup of the existing destination first. For important work, maintain an independent external backup as well.
- **JSON skill packs** are bundled under `skills/` and validated against the Omega Lab allowlist. Do not mistake this for arbitrary executable plugins.
- The desktop **floating HUD** is an Electron overlay; `preload.cjs` is the sandboxed/preloaded bridge for the existing file picker plus HUD and explicit clipboard APIs.
- **Internet access** is required for first-time npm / pip setup, model installation, internet search, or explicitly configured cloud AI. Local inference only works with Ollama and installed models. Local Vosk speech depends on your mic driver and the bundled English voice model.
- The `jarvis.env` file, personal memory databases, face crops, vault ciphertext database, phone pairing information, snapshots, `.venv` and `node_modules` are excluded from the final ZIP.

### Verification status

**Passed here:** Python compilation, Node JS/CJS syntax checks, FastAPI v5 tests for graph linking, encryption/wrong passwords/deletion, snapshot restore, tool disable gates, safe skill validation and approval, static code checks and simulated agent answers. Legacy v4/v3 API smoke/regression tests passed. Chromium simulated UI checks passed for v5 navigation, agent-team rendering, translation, code inspector, knowledge graph, skill packs and core mode switching.

**Not tested here:** Full Electron app launch on a Windows PC, microphone/webcam/audio hardware, Ollama inference with your installed models, Windows speech voices, email/IMAP, phone bridge connectivity, WebGL driver compatibility, overlay behavior on your actual PC. Please test before relying on PC controls or backups. These additions have been coded but some require configuration and may need hardware-specific fixes.

---

## Earlier v4/v3 capabilities and setup reference

# Historical features — J.A.R.V.I.S. NEXUS OMEGA v4.0

An upgraded **personal Windows AI desktop assistant** built from your existing JARVIS NEXUS Electron + Python project. It keeps the original chat, SQLite memory, Vosk voice WebSocket, desktop automation and sci-fi dashboard. New capabilities are **implemented as local modules and working UI controls**, not just visual placeholders.

> Important: This is a **source-code project**, not a signed Windows installer. Capabilities that need Ollama models, camera/microphone hardware, SMTP accounts, or other permissions will only work after their prerequisites are configured. No hardware or external-account integration was exercised on your Windows PC here.


## New in v4.0 — OMEGA upgrade

This version **builds on the 20 feature areas from v3.0** below. It does not remove the original Electron UI, Python API, Vosk voice model, Ollama chat, SQLite memory, or the existing Knowledge Lab, Mission Control, Vision Studio, and Connected World integrations.

**Omega Laboratory** is the new ninth interface page (a tenth screen including settings):

1. **Skills Fabricator** — compose workflows of 1–8 approved actions (launch Notepad/Calculator/Paint/File Explorer, open a website, run a predefined shortcut, search files, pause up to five seconds, save a screenshot). Steps are revalidated on the Python side and saved in local SQLite. You **must review and confirm every run**, including repeated runs. No arbitrary shell commands, direct clicks or silent typing are supported by the blueprint feature.
2. **AI Model Registry** — query your locally configured Ollama `/api/tags` endpoint to see installed models and sizes. Read-only; no model installation, deletion, or switching is performed.
3. **Live Performance Scope** — CPU, RAM and disk usage visualized on a graph using readings from your existing `/nexus/system` endpoint. The in-memory chart keeps up to 45 samples, and does not upload performance data.
4. **Privacy Activity Journal** — saves **action labels, timestamps and outcomes only**, not chat text, document contents, passwords, email text, face samples, voice transcriptions or phone pairing tokens. Journal history is limited to 300 records; you can refresh, export, or permanently clear it. This is an *application activity log*, **not** a complete security audit of every OS event.
5. **Immersive HUD additions** — orbiting particle graphics around the existing JARVIS core, cinematic scanlines, focus mode, two new accent colors (Crimson and Ice), Omega status indicators and responsive feature panels. All visual modes are optional, with reduced-motion support.
6. **End Active Sessions** — one control requests closure of the current JARVIS microphone session, local camera feed, text-to-speech and opt-in phone bridge. It **does not** terminate external programs or prevent manual reactivation.

### Finding Omega Lab

Click **Omega lab** in the left sidebar or **ENTER OMEGA LAB** on Command Center. To design a blueprint, type a name, choose an approved step type and argument, press **+ ADD** for every action, then choose **SAVE BLUEPRINT**. Click **REVIEW & RUN**, inspect the exact step list, and approve only if it is correct.

### New local API endpoints

| Endpoint | Purpose |
|---|---|
| `GET /nexus/omega/blueprints` | List locally saved blueprints |
| `POST /nexus/omega/blueprints` | Validate and save a blueprint |
| `DELETE /nexus/omega/blueprints/{id}` | Delete one, with `confirmed: true` |
| `POST /nexus/omega/blueprints/{id}/run` | Run approved safe actions with `confirmed: true` |
| `GET /nexus/omega/events` | Show metadata-only action history |
| `POST /nexus/omega/events/clear` | Erase journal with `confirmed: true` |
| `GET /nexus/omega/models` | Read-only discovery of Ollama models |

Project additions: `backend/nexus_omega.py`, `backend/nexus_omega_routes.py`, `desktop/omega-ui.js` plus v4 updates to existing code. The two SQLite files created on the user's computer are separate (`data/nexus_omega.db` for blueprints/events, `data/nexus_tasks.db` for reminders); neither is included in the distributed ZIP.

**v4 validation:** Python compile checks and JavaScript syntax checks passed; backend FastAPI smoke tests passed for save/list/delete/run approval checks, blocked operations, model status, and log clearing; Chromium interface tests passed for navigation, blueprint creation, model list, theme, Focus and Cinema controls. Hardware, real Windows app automation, microphone, camera, email and local phone network were not exercised. The preview uses mocked model/system data, not your actual PC.

---

## Start on Windows

1. Install **Python 3.11 or 3.12**, **Node.js LTS**, and optionally **Ollama**.
2. Extract the complete ZIP to a writable folder, such as `Documents\JARVIS_NEXUS_ULTIMATE`.
3. Run **`SETUP_WINDOWS.bat`**. This installs Python requirements and Node packages. Internet access is required for initial installation.
4. Install and run the chat AI: `ollama pull qwen2.5:3b`, then start Ollama (from desktop app or `ollama serve`).
5. Open `jarvis.env` to review settings. **Never add actual credentials to a shared ZIP.**
6. Run **`START_JARVIS.bat`**. It opens the local Python backend (`127.0.0.1:8000`), Vite (`127.0.0.1:5173`), and Electron desktop window.
7. On Command Center, press **ACTIVATE VOICE MODE** and say **“Hey JARVIS”**. Say **“go to sleep”** to stop responding or **“stop speaking”** to interrupt a spoken response.

> If only chat fails while the interface works, confirm the selected Ollama model is installed and Ollama is running. The default `AI_MODE=local` does not need a cloud API key.

## Preserved from v3.0 — all 20 requested areas

| Requested capability | Implemented workflow and setup notes |
|---|---|
| Hey Jarvis wake word | Vosk listens for **Hey Jarvis**, **Hello Jarvis**, **Jarvis**, or legacy **Hello** after voice mode is activated. Accuracy depends on microphone/model. |
| Natural voice conversations | Continuous speech session, local Vosk transcription, conversational AI replies, Windows/browser text-to-speech, and speech-interruption control. |
| Screen awareness | **Knowledge Lab → Screen Awareness** captures one screen frame only with confirmation and queries a **local Ollama vision model**. Run `ollama pull llava:7b` first. |
| Internet search | **Knowledge Lab → Internet Intelligence**, via `ddgs` search; Wikipedia fallback is clearly labeled. “Search the web for …” also works as a chat/voice command. |
| Long-term memory | Preserves original SQLite remembered facts and chat context, with search/edit/delete in **Memory Vault**. |
| PC controls | Confirmed app launches, browser opening, text typing, allowed shortcuts, volume controls, media pause, screenshot saving, file search, and multi-step workflows. |
| AI coding assistant | **Knowledge Lab → Coding Copilot** explains pasted code and proposes fixes. It **does not silently rewrite or run arbitrary source code**. |
| File & PDF assistant | Select a local PDF/DOCX/text/code file with Electron's **BROWSE DOCUMENTS** or paste its path. Ask questions or summarize extracted text. Scanned image PDFs are not OCR'd. |
| Reminders and scheduled actions | **Mission Control → Reminders** saves reminders in SQLite. Review an AI plan and **schedule it for later**; when due, it requests new approval before executing. Alerts require the desktop to be open to poll. |
| AI agent mode | **Mission Control → AI Agent Planner** proposes up to 8 allowlisted operations. Review them and confirm before execution. No unrestricted terminal commands. |
| Animated 3D AI core | Layered animated CSS 3D HUD core that tilts on mouse movement. Not a physical 3D/WebGL model. |
| Audio visualizer | Live RMS amplitude updates from Python microphone streamed through the existing WebSocket and shown by HUD bars. |
| Holographic panels | Expanded interactive sci-fi panels and Command Palette across 9 sections. |
| System health | Live CPU, RAM, disk, battery, uptime and platform metrics powered by `psutil`. |
| Themes/customization | Four accent themes, animation preference, speech preference, glowing core strength and workspace zoom. Saved locally. |
| Face recognition | **Vision Studio** stores optional grayscale face samples and locally compares via OpenCV LBPH. Run `INSTALL_VISION_EXTRAS_WINDOWS.bat`. **Convenience only: never treat the match as secure authentication.** |
| Gesture controls | Optional MediaPipe hand recognition. Open palm stops speech; pointing navigates to chat; fist returns to Command Center. Camera is off by default. |
| Phone connectivity | **Connected World → Phone Bridge** starts a **separate opt-in HTTP server on LAN port 8765** and displays a QR code and URL. Remote chat is text-only; device-action requests queue for desktop approval. Only use on trusted Wi-Fi. |
| Email/messaging | Email send via SMTP (after explicit UI approval), read-only inbox subject/from/date via IMAP when clicked, and manual WhatsApp message draft via web browser. No automated WhatsApp sending. |
| Multi-language support | Select AI response language and speech locale; Hindi, Telugu, Spanish, French, Japanese or English. Offline speech input for other languages requires adding a matching Vosk model under `models/` and selecting it. |

## Where to find everything

**Command Center** — holographic interface, wake word, microphone, reactive waveform, quick command input.

**AI Conversation** — original local/cloud model, recent chat context, spoken replies.

**Automations** — explicit approved Windows app controls, file search, text typing, shortcuts, screenshots.

**Memory Vault** — saved facts, searchable list, edit and delete.

**Knowledge Lab** — web search, local screenshot analysis, code debugging, PDF/DOCX/text analysis.

**Mission Control** — reminders, queued scheduled workflows, reviewed agent plans and live CPU/RAM/storage/battery.

**Vision Studio** — one-time or active camera gesture recognition, local face samples and deletion.

**Connected World** — phone QR pairing, queued phone requests, email / WhatsApp drafts, language selectors.

**Omega Lab** — local AI model registry, reusable blueprints, live telemetry, action journal, and futuristic HUD presets.

**Preferences** — accent themes, animation, speech on/off, interface zoom and hologram brightness.

## Extra models and integrations

### Screen analysis: all local

```powershell
ollama pull llava:7b
```

Leave `VISION_MODEL=llava:7b` in `jarvis.env`, or select another local vision-capable model. **The screenshot is held in RAM and sent to your own `OLLAMA_URL`, not to a cloud service.** Do not configure `OLLAMA_URL` to point outside your trusted machine if you need private screen analysis.

### Face and gesture features

Run **`INSTALL_VISION_EXTRAS_WINDOWS.bat`** after the basic setup. This installs optional `opencv-contrib-python` and `mediapipe` dependencies. Accept the camera permission only when actively using Vision Studio. Enroll at least **three face samples**, check a sample or **delete stored face data** at any time. All enrolled crops stay under `data/private_faces/` and are excluded from ZIP and source control.

Gesture detection depends on camera lighting, hand visibility, and MediaPipe compatibility. Gesture controls only affect the JARVIS user interface; they do not independently control Windows applications.

### Language-aware speech input

Text replies and speech synthesis use your selected language immediately. For non-English Vosk **speech input**, download a **compatible Vosk model folder** for that language into `jarvis/models/` and then select it under Connected World. Restart the voice session. Non-English model files are not included in this ZIP.

### Email settings (optional)

Set these values in your **local, private** `jarvis.env` file:

```dotenv
SMTP_HOST=smtp.example.com
SMTP_PORT=587
SMTP_USER=your-address@example.com
SMTP_PASSWORD=YOUR_APP_PASSWORD
SMTP_FROM=your-address@example.com
IMAP_HOST=imap.example.com
IMAP_USER=your-address@example.com
IMAP_PASSWORD=YOUR_APP_PASSWORD
```

Use a dedicated app password where your provider supports it. Don't share this file or paste credentials into the chat. JARVIS **will not send anything** unless you click Review & Send Email and confirm the recipient and body. The inbox function fetches metadata (sender, subject, date), not message bodies.

WhatsApp functionality opens a **draft link** to review manually. It cannot silently send a message.

### Phone pairing (optional)

In Connected World, enable Phone Bridge, scan the QR code using your phone while both devices are on the **same trusted Wi-Fi**, and use the mobile page. The main API remains bound to `127.0.0.1`. The phone service listens on `0.0.0.0:8765` *only while you enable it*.

**Security warning:** phone access is over **unencrypted HTTP**, authenticated with a random bearer token inside the pairing link. The token should be treated like a password. Do **not** port-forward this service, use it on public Wi-Fi, or share the pairing URL. Disable the bridge when finished. Remote requests to control the PC are queued for user review and cannot execute directly from the phone.

### Document permission boundaries

The assistant accepts files in your **Documents, Downloads and Desktop** folders by default. For projects in another folder, configure `JARVIS_WORKSPACE` to the full folder path in `jarvis.env` (example: `C:\Users\You\Projects`). Files are read only, limited to 12 MB; large text is truncated, and scanned PDFs need OCR from another tool. Supported types: `.pdf`, `.docx`, `.txt`, `.md`, and common source-code formats.

## Shortcuts

| Shortcut | Action |
|---|---|
| `Ctrl + K` | Open searchable command palette |
| `Ctrl + L` | Open and focus AI conversation |
| `Ctrl + Shift + V` | Toggle local voice recognition |
| `Enter` | Send quick prompt/chat message |
| `Esc` | Close command palette |

## Original project preserved

- `backend/main.py`, `backend/agent.py`, `backend/automation.py`, `backend/memory.py` — existing API, tool router and memory with carefully added capabilities.
- `backend/nexus_services.py`, `backend/nexus_routes.py` — new local endpoints and task manager.
- `backend/nexus_vision.py` — opt-in camera and face/gesture processing.
- `backend/nexus_phone.py` — restricted optional phone bridge.
- `desktop/index.html`, `desktop/styles.css`, `desktop/renderer.js`, `desktop/hud.js` — expanded original Electron user interface.
- `desktop/nexus-ui.js` — all new feature controls and consent gates.
- `desktop/main.js`, `desktop/preload.js` — safe OS-native file picker.
- `models/vosk-model-small-en-us-0.15` — original English speech model.

## Verification and limitations

- Python backend syntax compilation: **passed**.
- JavaScript/Electron source syntax checks: **passed**.
- Browser rendering/navigation/UI-action smoke test: **passed** with mocked backend responses (no uncaught JavaScript exceptions).
- FastAPI backend smoke tests: **passed** with stubbed microphone/display dependencies, including reminder CRUD, legacy-schema migration, allowed plan execution and single-use approvals, document extraction, PDF extraction, scheduled workflow re-approval, and phone token/queue logic.
- Hardware/real account tests: **not run**. Webcam access, Windows microphone behavior, native notifications, SMTP/IMAP credentials, Ollama model inference, and phone LAN routing should be tested on your computer.

This project deliberately does not ship your old API keys, actual `jarvis.env`, private memory database, face data, `node_modules`, or `.venv`. Saved data is created anew on your PC.

## Known limitations

- This ZIP contains **implementations and configuration paths for all 20 categories**, but advanced features are not all turnkey: face and gesture features need optional packages and camera hardware; SMS/WhatsApp auto-send is intentionally not implemented; cloud-connected providers need accounts; 3D UI uses CSS perspective instead of full WebGL; audio input is English until a suitable Vosk language model is added.
- The original Instagram references could not be visually inspected because Instagram blocked access, so this remains a custom JARVIS-inspired interface rather than a verified reproduction of those specific reels.
- Multi-step AI actions are *supervised*. Only predefined safe operations are allowed, and workflows require desktop confirmation. A scheduled workflow never automatically takes over the PC while unattended.

## Troubleshooting

- **API offline:** open `http://127.0.0.1:8000/health`, inspect Python backend terminal, rerun setup if imports failed.
- **Chat unavailable:** check Ollama is running, confirm `LOCAL_MODEL` in `jarvis.env` and run `ollama list`.
- **Vision model unavailable:** install `llava:7b` (or configure another local vision model in `VISION_MODEL`).
- **Camera features unavailable:** run `INSTALL_VISION_EXTRAS_WINDOWS.bat`, check Windows camera permissions, and try Python 3.11/3.12 if MediaPipe fails to install.
- **Voice cannot hear you:** check microphone privacy permissions and whether your system supports 16 kHz mono input. Vosk listens on the Python host machine.
- **Phone pairing unavailable:** ensure both devices are on the same private network, Windows Firewall allows the *explicitly enabled* phone port 8765, and no VPN/client isolation blocks local devices.
- **Email error:** check provider SMTP/IMAP addresses, TLS support and app-password authentication. The app does not require you to expose your credentials to cloud AI.

Enjoy building with JARVIS NEXUS ULTIMATE. Keep the review/consent checkpoints enabled whenever the assistant can operate your computer or use private information.
