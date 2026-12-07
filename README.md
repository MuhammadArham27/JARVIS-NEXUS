<div align="center">

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/nexus-reactor-preview.png">
  <img src="docs/readme/nexus-reactor.gif" width="100%" alt="J.A.R.V.I.S. NEXUS v19 animated cyan reactor HUD">
</picture>

# J.A.R.V.I.S. NEXUS

**Personal Intelligence System · v19.0 · Stark-inspired HUD Edition**

*Local intelligence. Natural interaction. Permission-aware automation.*

[![CI](https://github.com/MuhammadArham27/JARVIS-NEXUS/actions/workflows/test.yml/badge.svg)](https://github.com/MuhammadArham27/JARVIS-NEXUS/actions/workflows/test.yml)
![Version](https://img.shields.io/badge/VERSION-19.0-12BDEB?style=flat-square)
![Platform](https://img.shields.io/badge/PLATFORM-WINDOWS%20x64-0078D4?style=flat-square)
![Local QA](https://img.shields.io/badge/LOCAL%20QA-34%2F34%20PASS-16886F?style=flat-square)
![Architecture](https://img.shields.io/badge/ARCHITECTURE-LOCAL--FIRST-245F81?style=flat-square)

[**Explore the HUD**](#02--mission-control) · [**Architecture**](#03--system-architecture) · [**Installation**](#06--installation--development) · [**QA telemetry**](#05--engineering-telemetry) · [**Security**](#04--security--control-boundaries)

</div>

---

## 01 // Project briefing

J.A.R.V.I.S. NEXUS is a personal AI assistant and Windows desktop application developed by **Mohammad Arham Waqar Ahmed**. Inspired by the futuristic interface of Iron Man, it combines a custom heads-up display (HUD), Python backend, Electron desktop shell, local language models, voice interaction, persistent memory, and permission-aware tools in a single interface.

The project evolved from a conversational prototype into a packaged desktop system with a standalone Windows installer, custom reactor-inspired branding, backend startup and recovery, and a reproducible automated diagnostic suite.

| Design objective | Engineering approach |
| :--- | :--- |
| Local-first intelligence | Ollama integration and on-device processing where supported; optional integrations require configuration. |
| Natural interaction | Text conversation, Vosk speech recognition, text-to-speech and a desktop HUD. |
| User-controlled actions | Confirmation, permission checks and local session authentication for protected operations. |
| Reliability | Startup readiness, backend recovery, isolated tests and reproducible diagnostics. |

## 02 // Mission control

<div align="center">
  <img src="docs/readme/hud-command-core.png" width="100%" alt="JARVIS Command Core: HUD with system panels, reactor, navigation and voice control">
  <p><em>Command Core · earlier isolated Chromium QA screenshot with synthetic data.</em></p>
</div>

<table width="100%">
<tr>
<td width="50%" valign="top">
<h3>01 · COMMAND CORE</h3>
<p>Central dashboard, system overview, quick actions and voice controls.</p>
<img src="https://img.shields.io/badge/HUD-DASHBOARD-1688B0?style=flat-square" alt="Dashboard">
</td>
<td width="50%" valign="top">
<h3>02 · AI BRAIN</h3>
<p>Conversation, memory, model selection and local intelligence tools.</p>
<img src="https://img.shields.io/badge/AI-INTELLIGENCE-1688B0?style=flat-square" alt="Intelligence">
</td>
</tr>
<tr>
<td width="50%" valign="top">
<h3>03 · MISSIONS</h3>
<p>Goal planning, reviewable workflows, task queues and mission tracking.</p>
<img src="https://img.shields.io/badge/WORKFLOW-MISSIONS-1688B0?style=flat-square" alt="Missions">
</td>
<td width="50%" valign="top">
<h3>04 · WORKSPACE &amp; KNOWLEDGE</h3>
<p>Local file discovery, approved workspace tools and knowledge utilities.</p>
<img src="https://img.shields.io/badge/KNOWLEDGE-WORKSPACE-1688B0?style=flat-square" alt="Workspace">
</td>
</tr>
<tr>
<td width="50%" valign="top">
<h3>05 · COMMUNICATIONS</h3>
<p>Configured messaging, mail workflows and controlled synchronization.</p>
<img src="https://img.shields.io/badge/CONNECT-COMMUNICATIONS-1688B0?style=flat-square" alt="Communications">
</td>
<td width="50%" valign="top">
<h3>06 · VISION &amp; DEVICES</h3>
<p>Vision, camera and device utilities with consent and hardware prerequisites.</p>
<img src="https://img.shields.io/badge/VISION-DEVICES-1688B0?style=flat-square" alt="Devices">
</td>
</tr>
<tr>
<td width="50%" valign="top">
<h3>07 · ANALYTICS</h3>
<p>Activity summaries, diagnostics, resource information and feature catalog.</p>
<img src="https://img.shields.io/badge/SYSTEM-ANALYTICS-1688B0?style=flat-square" alt="Analytics">
</td>
<td width="50%" valign="top">
<h3>08 · SYSTEM &amp; GUARDIAN</h3>
<p>Local access, safety settings, permissions, diagnostics and recovery tools.</p>
<img src="https://img.shields.io/badge/SECURITY-GUARDIAN-1688B0?style=flat-square" alt="Guardian">
</td>
</tr>
</table>

<details>
<summary><strong>Open AI Brain interface preview</strong></summary>
<br>
<p align="center"><img src="docs/readme/hud-ai-brain.png" width="100%" alt="JARVIS AI Brain conversation interface with sidebar and empty chat"></p>
<p align="center"><em>Earlier isolated Chromium QA screenshot; synthetic session, not a live model response.</em></p>
</details>

The HUD groups organize available tools and features; individual hardware-dependent or optional integrations may require additional setup. Catalog entries are not equivalent to independently verified features.

## 03 // System architecture

A high-level representation of the packaged application and its integration boundaries:

```mermaid
flowchart TD
    U[User: text and voice] --> HUD[Electron desktop HUD]
    HUD --> G[Local session and request handling]
    G --> API[FastAPI loopback API]
    API --> A[Agent and service modules]
    A --> L[Ollama local models]
    A --> V[Vosk and voice services]
    A --> M[SQLite local memory]
    A --> T[Permission-aware tools]
    A --> O[Optional configured integrations]
    E[Electron main process] --> S[Backend startup and health checks]
    S --> API
    classDef primary fill:#10364D,stroke:#27C7F5,color:#E5F7FF
    classDef secondary fill:#14293C,stroke:#4F819B,color:#E5F7FF
    class HUD,G,API,A primary
    class U,L,V,M,T,O,E,S secondary
```

### Intelligence request lifecycle

```mermaid
sequenceDiagram
    actor User
    participant HUD as Desktop HUD
    participant API as Local FastAPI
    participant Agent as Agent / tools
    participant Model as Local or configured model
    User->>HUD: Text or voice request
    HUD->>API: Request with session where required
    API->>API: Validate request and applicable policy
    alt Unauthorized or invalid
        API-->>HUD: Reject request
    else Allowed
        API->>Agent: Process permitted request
        opt Model inference needed
            Agent->>Model: Generate response
            Model-->>Agent: Model output
        end
        Agent-->>API: Result or action proposal
        API-->>HUD: Response
        HUD-->>User: Display result / request confirmation
    end
```

Diagrams are conceptual: individual endpoints use different service modules and confirmation requirements.

## 04 // Security & control boundaries

```mermaid
flowchart TD
    R[Incoming protected operation] --> A{Session valid where required?}
    A -->|No| D[Reject or request local login]
    A -->|Yes| P{Permissions and policy allow?}
    P -->|No| D
    P -->|Yes| C{Explicit confirmation needed?}
    C -->|Yes| U{User confirmed?}
    U -->|No| D
    U -->|Yes| X[Execute allowed operation]
    C -->|No| X
    X --> O[Return result / applicable audit metadata]
    classDef guard fill:#10364D,stroke:#27C7F5,color:#E5F7FF
    classDef denied fill:#392333,stroke:#D67888,color:#FFE9ED
    class A,P,C,U,X,O guard
    class D denied
```

- **Local authentication:** packaged launcher enables strict authentication; sessions are handled by the local backend and login UI.
- **Electron hardening:** context isolation, sandboxed renderer and disabled Node integration in the configured renderer.
- **Explicit permissions:** sensitive operations require appropriate permission and confirmation. Desktop actions are disabled by default in the packaged launcher configuration.
- **Local data:** memory and preferences are persisted locally. Optional mail, cloud and web integrations are not covered by a blanket offline or privacy guarantee.
- **Diagnostic isolation:** tests use disposable source copies, synthetic data, restricted environments and non-production ports. Browser login fixtures are test-only.
- **Sandboxing:** Docker-backed execution requires the relevant permission and available container tooling; no host-language fallback is intended for that path.

These controls reduce risk; they do not constitute a formal security certification. Review AI-generated content and sensitive actions before approval.

## 05 // Engineering telemetry

<div align="center">
  <img src="docs/readme/nexus-qa-dashboard.png" width="100%" alt="Local automated diagnostics: 34 of 34 stages, 373 backend tests, 487 HTTP operations exercised, 86.69 percent line coverage, 32 browser tests and 42 legacy originals verified">
  <p><em>Verified local automated diagnostics · 7 December 2026</em></p>
</div>

| Verification gate | Local result |
| :--- | ---: |
| Automated CI stages | **34 / 34 passed** |
| Backend pytest | **373 / 373 passed** |
| HTTP operations exercised | **487 / 487** |
| OpenAPI schema contracts | **487 / 487 passed** |
| Malformed JSON rejection checks | **314 / 314 passed** |
| Backend line coverage | **86.69%** (85% threshold) |
| Playwright — mocked API | **11 / 11 passed** |
| Playwright — isolated real API reads | **11 / 11 passed** |
| Legacy Chromium — synthetic API | **10 / 10 passed** |
| Original legacy scripts verified | **42 / 42**; 0 pending |
| Ruff, Mypy, Bandit, Vitest, ESLint | **PASS** |
| Isolated WebSocket and loopback HTTPS gate | **PASS** |

### CI recovery: from failing to passing locally

```mermaid
flowchart LR
    A[Previous hosted run: 27 of 35 stages passed] --> B[Dependency and lint fixes]
    B --> C[Authentication-aware browser fixtures]
    C --> D[Offline Docker mock and process cleanup]
    D --> E[Local rerun: 34 of 34 stages passed]
    classDef fail fill:#392333,stroke:#D67888,color:#FFE9ED
    classDef pass fill:#103C36,stroke:#55D5B0,color:#E3FFF6
    class A fail
    class E pass
```

The earlier hosted run failed eight stages; the subsequent **local** run reported `automated_ci_status: PASS` and `status: PARTIAL`. The workflow badge at the top reflects the live GitHub Actions status independently of this dated snapshot. The latest remote result is not asserted here.

<details>
<summary><strong>Verification scope and known limitations</strong></summary>

- HTTP operation coverage counts exercised routes, not complete functional coverage of every success and failure scenario.
- Schema validation and malformed JSON checks are separate from end-to-end functional testing.
- Browser verification includes synthetic authentication; the real-API project forwards selected isolated read requests rather than all live operations.
- No complete hardware or commercial production certification is implied. Physical camera, microphone, native Windows, mail, phone and local model integrations must be tested in their intended environments.
- Full Electron IPC, visual-baseline, accessibility, performance, mutation and soak/load coverage are outside the scope of this automated report.
- npm advisory checks require explicit opt-in in the diagnostic runner.
- An unsigned Windows installer was produced for personal testing. Clean-install and uninstall/reinstall validation in a separate environment remain outstanding; do not equate the local diagnostic result with a signed production release.

</details>

## 06 // Installation & development

### Windows desktop build

The project has been packaged into a Windows x64 setup executable using Electron, PyInstaller and Inno Setup. The verified personal-use installer is named `JARVIS-NEXUS-v19-Windows-Setup.exe`.

1. Check the [repository releases page](https://github.com/MuhammadArham27/JARVIS-NEXUS/releases) for an installer published by the maintainer. A public installer upload is not assumed.
2. If an installer is supplied, compare its SHA-256 against the accompanying trusted checksum. An unsigned installer requires particular care; do not disable Windows security protections to run it.
3. Launch J.A.R.V.I.S. NEXUS and follow the local enrollment or unlock screen. Keep your passphrase private.
4. Configure trusted local models or other integrations only as needed. Preserve existing application data before upgrades.

To verify the checksum of a downloaded installer in PowerShell:

```powershell
Get-FileHash .\JARVIS-NEXUS-v19-Windows-Setup.exe -Algorithm SHA256
```

### Source checkout and automated diagnostics

Prerequisites: Windows, Git, Python 3.12, Node.js 22 and npm. Optional runtime models and device services are not supplied by this README kit.

```powershell
git clone https://github.com/MuhammadArham27/JARVIS-NEXUS.git
cd JARVIS-NEXUS

py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -r requirements-test.txt

Push-Location desktop
npm install
$env:PLAYWRIGHT_BROWSERS_PATH = "$pwd\.qa-browser"
npx playwright install chromium
Pop-Location

.\.venv\Scripts\python.exe -m jarvis.selftest --ci
```

The diagnostic runner creates an isolated test environment and writes reports under `reports/` by default. Do not run legacy standalone scripts directly against personal data. To inspect current hosted verification, open [GitHub Actions](https://github.com/MuhammadArham27/JARVIS-NEXUS/actions).

### Packaging overview

```mermaid
flowchart LR
    A[Desktop UI source] --> B[Vite production assets]
    C[Python backend] --> D[PyInstaller backend bundle]
    B --> E[Electron Windows package]
    D --> E
    E --> F[Inno Setup installer]
    F --> G[Checksum and installation QA]
    classDef node fill:#10364D,stroke:#27C7F5,color:#E5F7FF
    class A,B,C,D,E,F,G node
```

The source packaging workflow uses `BUILD_V19_WINDOWS.ps1`, `JarvisBackend.spec` and `V19_STANDALONE_INSTALLER.iss` in the development project. Building a distributable requires the corresponding dependencies, trusted model files and packaging tools; consult the actual repository contents before building.

## 07 // Technology arsenal

<div align="center">

**Core intelligence & API**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![Ollama](https://img.shields.io/badge/Ollama-101820?style=for-the-badge&logo=ollama&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)
![Vosk](https://img.shields.io/badge/Vosk-0F6C92?style=for-the-badge)

**Desktop & interface**

![Electron](https://img.shields.io/badge/Electron-263548?style=for-the-badge&logo=electron&logoColor=9FEAF9)
![JavaScript](https://img.shields.io/badge/JavaScript-F7DF1E?style=for-the-badge&logo=javascript&logoColor=black)
![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)
![HTML](https://img.shields.io/badge/HTML5-E34F26?style=for-the-badge&logo=html5&logoColor=white)
![CSS](https://img.shields.io/badge/CSS-1572B6?style=for-the-badge&logo=css&logoColor=white)

**Vision & packaging**

![OpenCV](https://img.shields.io/badge/OpenCV-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-007B83?style=for-the-badge)
![PyInstaller](https://img.shields.io/badge/PyInstaller-32658A?style=for-the-badge)
![Inno Setup](https://img.shields.io/badge/Inno_Setup-145E8F?style=for-the-badge)

**Testing & delivery**

![Pytest](https://img.shields.io/badge/pytest-0A9EDC?style=for-the-badge&logo=pytest&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-257C58?style=for-the-badge)
![Vitest](https://img.shields.io/badge/Vitest-729B1B?style=for-the-badge&logo=vitest&logoColor=white)
![ESLint](https://img.shields.io/badge/ESLint-4B32C3?style=for-the-badge&logo=eslint&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub_Actions-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)

</div>

## 08 // Repository map

Core source and testing areas:

```text
JARVIS-NEXUS/
├── backend/                  # FastAPI, agent and service modules
├── desktop/                  # Electron, HUD, Vite and browser tests
│   └── qa/                   # Isolated UI fixtures and test suites
├── jarvis/                   # Diagnostic runner and supporting tools
├── tests/                    # Managed regression tests
│   └── legacy_migrated/      # Isolated legacy test migrations
├── .github/workflows/        # Hosted CI workflow
├── docs/readme/              # README artwork and synthetic QA previews
├── requirements.txt          # Python runtime dependencies
├── requirements-test.txt     # Python test dependencies
└── README.md                 # Project documentation
```

Local build output, runtime databases, user workspaces, credentials, private logs and model weights should not be committed indiscriminately.

## 09 // Developer & contact

<div align="center">

**Mohammad Arham Waqar Ahmed**

Computer Science & Engineering · AI/ML · Software development

[![GitHub](https://img.shields.io/badge/GitHub-MuhammadArham27-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/MuhammadArham27)
[![Gmail](https://img.shields.io/badge/Gmail-Contact_Me-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:muhammadarhamwaqarahmed27@gmail.com)
<!-- LinkedIn: replace YOUR-LINKEDIN-URL with the exact profile URL, then uncomment this next line:
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](YOUR-LINKEDIN-URL)
-->

For suggestions, reproducible bug reports or project discussions, visit the [repository](https://github.com/MuhammadArham27/JARVIS-NEXUS). Remove secrets and personal data before sharing diagnostics.

</div>

---

<div align="center">

**NEXUS // END OF BRIEFING**

*Build with curiosity. Verify with evidence. Keep the user in control.*

Unofficial fan-inspired personal engineering project. Not affiliated with Marvel, Disney or Stark Industries. Third-party technologies and names belong to their respective owners. Review applicable licenses before redistribution.

</div>
