<div align="center">

# ◉ J.A.R.V.I.S. NEXUS

### J U S T &nbsp; A &nbsp; R A T H E R &nbsp; V E R Y &nbsp; I N T E L L I G E N T &nbsp; S Y S T E M

<img src="https://readme-typing-svg.demolab.com?font=Orbitron&weight=600&size=23&duration=3000&pause=1000&color=22D3EE&center=true&vCenter=true&width=760&lines=SYSTEM+ONLINE;WELCOME+TO+J.A.R.V.I.S.+NEXUS;YOUR+PERSONAL+AI+COMMAND+CENTER;AT+YOUR+SERVICE%2C+SIR." alt="JARVIS NEXUS — System online. Your personal AI command center." />

<br/>

![Release](https://img.shields.io/badge/RELEASE-v19.0-0891B2?style=for-the-badge)
![Status](https://img.shields.io/badge/SYSTEM-OPERATIONAL-16A34A?style=for-the-badge)
![Platform](https://img.shields.io/badge/PLATFORM-WINDOWS%20x64-0078D4?style=for-the-badge&logo=windows&logoColor=white)
![Scope](https://img.shields.io/badge/RELEASE-PERSONAL%20USE-475569?style=for-the-badge)

<img src="desktop/jarvis-icon.png" width="170" alt="JARVIS NEXUS custom cyan Arc Reactor icon" />

**An AI-powered personal desktop command center built for Windows.**  
Local AI · Voice interaction · Vision · Memory · Automation · Security

[Overview](#-mission-briefing) • [Features](#-command-center) • [Architecture](#-system-architecture) • [Setup](#-deployment) • [QA](#-verification-record) • [Security](#-security--privacy)

</div>

---

## ◉ Mission briefing

> **“At your service, sir.”**

J.A.R.V.I.S. NEXUS is an independently developed, Iron Man–inspired personal AI assistant that brings conversational intelligence, voice interaction, computer vision, productivity tools and a futuristic HUD into one Windows desktop application.

The goal is to build more than a chatbot: an extensible, locally hosted AI command center that connects AI models, application services and a desktop interface while keeping sensitive operations behind authentication and permission boundaries.

What began as a Python AI agent evolved into a standalone Electron application with a packaged FastAPI backend, offline speech recognition, persistent memory, custom Arc Reactor branding, automatic startup and backend recovery.

<div align="center">

| **8** | **448** | **487** | **351** |
| :---: | :---: | :---: | :---: |
| HUD modules | API paths | HTTP operations | Catalog entries |
| **2,456/2,456** | **17/17** | **285.77 MiB** | **15/16** |
| Installed files verified | Installed manual checks | Final installer | Roadmap milestones complete |

</div>

The 351 entries describe the project's feature catalog, not 351 independently proven end-to-end workflows. Registered operations describe API inventory, not exhaustive final-release coverage.

## ◉ Command center

| Module | Purpose |
| :--- | :--- |
| ⚡ **COMMAND CORE** | Central command interface, capability discovery and automation status |
| 🧠 **AI BRAIN** | AI model interaction, conversational intelligence and model management |
| 🎯 **MISSIONS** | Mission management, task tracking and automation workflows |
| 📚 **WORKSPACE & KNOWLEDGE** | Workspaces, knowledge tools and persistent memory |
| 📡 **COMMUNICATIONS** | Communication tools and integration status |
| 👁️ **VISION & DEVICES** | Computer vision, device interfaces and hardware diagnostics |
| 📊 **ANALYTICS** | System analytics and model evaluation tools |
| 🛡️ **SYSTEM & GUARDIAN** | Local authentication, permissions, recovery and system readiness |

### Core capabilities

- **AI conversation:** natural-language interaction with AI services; local Ollama model calls verified with `llama3.2:3b` and `qwen2.5:3b`.
- **Voice pipeline:** microphone input, Vosk speech recognition, the tested `Hello` wake word, AI response and audible speech output.
- **Computer vision:** OpenCV and MediaPipe integration for vision and device workflows; not all physical interactions have been tested.
- **Persistent memory:** SQLite-backed memory and saved application information.
- **Desktop experience:** eight HUD modules, native Electron window, system tray, custom Arc Reactor icon and desktop/Start menu shortcuts.
- **Startup resilience:** backend readiness checks, single-instance protection, retry/recovery flow and loopback port ownership verification.
- **Security:** passphrase authentication, session handling, restricted desktop actions and secure Electron renderer settings.

## ◉ System architecture

```mermaid
flowchart TD
    U[User] --> HUD[Electron desktop HUD / Vite]
    U --> VOICE[Microphone input]
    HUD --> IPC[Electron preload and IPC]
    HUD --> API[FastAPI backend<br/>127.0.0.1:8010]
    VOICE --> VOSK[Vosk speech recognition]
    VOSK --> API
    API --> AUTH[Authentication and permissions]
    AUTH --> SERVICES[AI and application services]
    SERVICES --> AI[Ollama and configured AI services]
    SERVICES --> CV[OpenCV / MediaPipe]
    SERVICES --> DB[(SQLite and persistent data)]
    SERVICES --> TOOLS[Workspace / Missions / Integrations]
    SERVICES --> TTS[Speech output]
    TTS --> U
    IPC --> DESKTOP[Controlled desktop functionality]
    classDef core fill:#083344,stroke:#22d3ee,color:#ecfeff;
    classDef security fill:#164e63,stroke:#67e8f9,color:#ecfeff;
    class HUD,API,AI,VOSK core;
    class AUTH,IPC security;
```

The packaged Electron launcher starts the Python backend automatically, verifies readiness and loads the local HUD. The diagram is a conceptual architecture overview, not an exhaustive call graph.

### Technology stack

<div align="center">

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Electron](https://img.shields.io/badge/Electron-191970?style=for-the-badge&logo=electron&logoColor=white)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![HTML5](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS](https://img.shields.io/badge/CSS-1572B6?style=for-the-badge&logo=css&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-111827?style=for-the-badge&logo=ollama&logoColor=white)
![Vosk](https://img.shields.io/badge/Vosk-Speech%20Recognition-0E7490?style=for-the-badge)
![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0097A7?style=for-the-badge)
![PyInstaller](https://img.shields.io/badge/PyInstaller-Packaging-334155?style=for-the-badge)
![Inno Setup](https://img.shields.io/badge/Inno%20Setup-Windows%20Installer-2563EB?style=for-the-badge)
![PowerShell](https://img.shields.io/badge/PowerShell-5391FE?style=for-the-badge&logo=powershell&logoColor=white)

</div>

### Repository map

```text
jarvis/
├── backend/                        # FastAPI, memory, AI and application services
├── desktop/                        # Electron launcher, HUD and frontend
│   ├── main.js                     # Startup, windows, tray and recovery
│   ├── preload.cjs                 # Renderer IPC bridge
│   ├── feature-catalog.json        # Capability catalog
│   ├── jarvis-icon.png             # Original Arc Reactor artwork
│   ├── jarvis-icon.ico             # Multi-resolution Windows icon
│   ├── eclipse-tray.png            # Transparent tray icon
│   └── package.json                # Frontend and Electron build configuration
├── jarvis/                         # Supporting modules and test isolation
├── tests/                          # Backend tests
├── tools/                          # Build entry point and supporting tools
├── models/                         # Local model resources (obtained separately if omitted)
├── JarvisBackend.spec               # Maintained backend packaging specification
├── BUILD_V19_WINDOWS.ps1            # Windows build workflow
├── V19_STANDALONE_INSTALLER.iss     # Inno Setup configuration
└── README.md
```

Generated build outputs, environments, local runtime data and private credentials are intentionally not part of the intended source repository.

## ◉ Deployment

### Option A — Windows desktop release

The verified personal-use build was produced as `JARVIS-NEXUS-v19-Windows-Setup.exe`. A public download is not promised by this README; use an authorized release artifact if one is available.

1. Verify the installer checksum against its trusted release record.
2. Back up any existing JARVIS installation and persistent data before upgrading.
3. Run the installer on Windows x64. Review security warnings; the current installer is unsigned.
4. Create a desktop shortcut and launch JARVIS.
5. Use your local passphrase. First-time enrollment on a fresh packaged installation is not yet verified.

For an existing installed and verified instance, the backend starts automatically. No separate Uvicorn or Vite command is required.

**Local AI:** Ollama is a separate dependency for the tested local-model workflows. Install it from its official distribution and download the desired models if you need them:

```powershell
ollama pull llama3.2:3b
ollama pull qwen2.5:3b
```

### Option B — Build from source

The verified Windows build used Python 3.12, Node.js/npm, Electron, PyInstaller and Inno Setup 6. Use the project's dependency configuration and obtain the required model assets before building. The installer compiler and bundled dependencies must be appropriately licensed for the intended use.

From the project root on Windows, once prerequisites and the `.venv` environment are prepared:

```powershell
.\BUILD_V19_WINDOWS.ps1
```

The maintained build script packages the Vite frontend, PyInstaller backend (including the catalog), Electron application and Inno Setup installer. The published source checkout may need local model assets or other prerequisites that are excluded from Git.

### Local API entry points

| Endpoint | Description |
| :--- | :--- |
| `http://127.0.0.1:8010/ui/` | Desktop HUD served by the local backend |
| `GET /health` | Backend health |
| `GET /openapi.json` | OpenAPI contract inventory |
| `GET /nexus/complete/auth/status` | Local authentication status |
| `GET /nexus/showcase/catalog-summary` | Feature catalog summary |
| `POST /chat` | Authenticated conversation endpoint |

The verified packaged backend listens on loopback only. An unauthenticated `/chat` request was rejected with HTTP 403. Do not expose this API directly to the public internet.

### Voice mode

After unlocking the installed HUD, activate voice mode using `Ctrl + Shift + V`. Say **Hello**, then ask a question. The installed microphone, wake word, transcription, AI response and spoken reply were all manually verified.

## ◉ Verification record

<div align="center">

![Integrity](https://img.shields.io/badge/Installed%20files-2456%20%2F%202456-16A34A?style=flat-square)
![Runtime](https://img.shields.io/badge/Installed%20manual%20checks-17%20%2F%2017-16A34A?style=flat-square)
![Coverage](https://img.shields.io/badge/Earlier%20backend%20coverage-86.69%25-0891B2?style=flat-square)
![Roadmap](https://img.shields.io/badge/Roadmap-15%20complete%20%7C%201%20deferred-D97706?style=flat-square)

</div>

### Final installed release — 7 December 2026

| Verification | Result |
| :--- | :--- |
| Packaged files compared with installed files | **2,456 / 2,456 match** |
| Missing / mismatched release files | **0 / 0** |
| Installed runtime manual checks | **17 / 17 passed** |
| Installed API smoke checks | **5 / 5 passed** |
| Windows shortcut checks | **2 / 2 passed** |
| Upgrade data preservation | Passed (inventoried files) |
| Installer SHA-256 and catalog integrity | Passed |
| Backend ownership and loopback binding | Passed |
| Shutdown and backend port release | Passed |
| Last observed installed backend startup | 56.47 seconds |

<details>
<summary><strong>Historical engineering QA — expand test results</strong></summary>

<br/>

| Test area | Recorded result |
| :--- | :--- |
| Backend regression | 372 / 372 passed |
| Backend line coverage | 86.69% |
| Malformed body checks | 314 |
| Visual regression | 16 / 16 passed |
| Accessibility | 18 / 18 passed |
| IPC | 12 / 12 passed |
| Soak testing | 720 / 720 passed |
| Fuzz testing | 160 / 160 passed |
| Authentication lifecycle | 15 / 15 passed |
| Simulated startup recovery | 16 / 16 passed |
| Real Windows port recovery | 11 / 11 passed |
| Standalone API smoke tests | 24 / 24 passed |
| HUD navigation | 8 / 8 passed |

These results were recorded at different stages of development and include simulated, automated and manual tests. The full historical suite was not rerun after final packaging. They are not a claim of exhaustive coverage or independent certification.

</details>

<details>
<summary><strong>Final installer checksum — SHA-256</strong></summary>

```text
fdf8ca9cda491be1234622c4ab0cd8ea4aaad454329e72e49edd4f374793a426
```

For the verified 285.77 MiB release artifact only. A rebuilt installer can have a different hash.

```powershell
Get-FileHash .\JARVIS-NEXUS-v19-Windows-Setup.exe -Algorithm SHA256
```

</details>

## ◉ Security & privacy

- Local passphrase authentication and session enforcement for protected operations.
- Loopback-only packaged backend on port `8010`.
- Electron context isolation, sandboxed renderer and disabled renderer Node integration.
- Controlled desktop action permissions; packaged desktop actions disabled by default in the verified launcher.
- Verified local backup and file-level preservation during the in-place upgrade.
- Installer excludes selected database and environment files; the final candidate's targeted private-file scan found only an approved public CA certificate bundle. This is not a comprehensive secrets audit.

> [!IMPORTANT]
> Never commit real `.env` files, credentials, passphrase records, memory databases, user profiles, private keys, TLS private material, diagnostic logs or recovery backups. Installed backend data currently lives inside the installation tree; back it up before upgrade or removal. External AI and communication integrations may transmit data when configured and used; local hosting does not imply that every workflow is offline.

## ◉ Release status & future enhancements

**Release classification: personal use — verified with limitations.**

The current roadmap has 15 completed milestones and one deferred milestone. The existing Windows installation passed its upgrade and targeted runtime checks. The following items remain open:

- [ ] Isolated uninstall/reinstall and clean packaged enrollment (Windows Sandbox unavailable on test host; no VM configured).
- [ ] Automatic session expiry in the packaged HUD.
- [ ] Faster cold startup and independent per-user persistent storage.
- [ ] Physical phone integration and remaining deferred hardware workflows.
- [ ] Full final-package regression and additional security review.
- [ ] Code signing, dependency/model licensing review and commercial distribution readiness.

No claim of production certification or unrestricted distribution rights is made.

## ◉ Developer

<div align="center">

### Muhammad Arham

**Computer Science & Engineering · AI Engineering · Software Development**

[![GitHub](https://img.shields.io/badge/GitHub-MuhammadArham27-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/MuhammadArham27)

Built through hands-on development, debugging, testing and release engineering.

</div>

## ◉ License & acknowledgements

This is an independent, fan-inspired personal software project. It is not affiliated with Marvel, Disney or their respective rights holders. J.A.R.V.I.S. and Iron Man references acknowledge the fictional inspiration; no official endorsement is implied. The Arc Reactor-style application artwork was created for this project.

No blanket open-source license or commercial distribution permission is asserted here. Review the repository's applicable license terms, third-party dependency licenses, model licenses and installer-tool terms before copying, redistributing or using the software commercially. The verified Inno Setup build reported non-commercial use.

---

<div align="center">

**END OF TRANSMISSION**

`[ SYSTEM ONLINE ]` &nbsp; ` [ NEXUS ACTIVE ] ` &nbsp; ` [ AWAITING COMMAND ] `

**Every great system starts with an idea. This one started with JARVIS.**

⭐ If you find this project interesting, consider starring the repository.

</div>
