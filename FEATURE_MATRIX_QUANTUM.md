# JARVIS NEXUS QUANTUM v7.0 — feature-by-feature truth table

All v3–v6 screens, service modules and local Vosk model are retained. v7 extends the **actual source project**, but not every aspirational feature can be fully autonomous. The table distinguishes what is executable in the repository from ideas that require external services, hardware or further development.

| # | Requested capability | Implemented in v7 | Real limitations / requirements |
|---|---|---|---|
| 1 | Autonomous Research Laboratory | `/nexus/quantum/research` queries public web search and returns real source links/snippets, with optional local Ollama synthesis that cites source numbers. | Search engine connectivity required; research uses retrieved snippets, not deep multi-page verification or autonomous crawling. |
| 2 | Intelligent AI Model Switcher | Discover installed Ollama models, recommend one heuristically for the task, **choose one and ask it** in Quantum Lab. | Choosing a model only affects the explicit v7 question; existing global AI chat is unchanged. Recommendation is not a scientifically measured quality ranking. |
| 3 | AI Software Testing Engineer | Python compilation checks, JSON validation, suspicious-pattern warnings, plus AI-generated unit-test ideas and edge cases for explicitly selected code. | Doesn't automatically rewrite source, run full repository tests, or merge fixes. See Docker sandbox for reviewed execution. |
| 4 | Semantic Project Search | User-selected, limited local folder retrieval with BM25-style lexical ranking; optional semantic vectors with `nomic-embed-text` through local Ollama `/api/embed`. | No global drive indexing. Uses excerpts from up to 40 files for optional embeddings; model must be installed; a failed embed request falls back to local lexical search, labeled. |
| 5 | Browser Copilot | User-triggered read-only HTTPS HTML title/headings/links fetch; optional AI summary of headings; manually open public site in default browser. | No scripted logins, clicks, payment/checkout, form submission or JS-rendered pages. Public-address restrictions are defense in depth, not a perfect anti-SSRF guarantee. |
| 6 | Voice Interruption | Retained v6 Vosk command interruption (`stop speaking`) and incoming user-command barge-in in the original `renderer.js`. | Voice capture still depends on Windows audio devices and Vosk speech recognition quality. |
| 7 | Visual Screen Annotation | New full-screen, transparent Electron annotation window with freehand lines, colors, stroke sizes, clear and EXIT/ESC. | User must open and close it; it doesn't capture, share or understand the underlying screen. Currently primary monitor. |
| 8 | Smart Window Manager | Electron IPC preset arranges JARVIS main window and floating HUD. | Does not move arbitrary other apps/windows; no external window automation without a separate OS-specific permissioned implementation. |
| 9 | Desktop Workflow Replay | Earlier Omega reusable allowlisted blueprints remain; new queue can preview a supported workflow through existing simulation. | Each real desktop workflow still needs explicit review and approval; no keystroke/macros replay or unattended OS actions. |
| 10 | Secure Code Sandbox | Docker-only reviewed Python/JavaScript execution: no network, read-only image, no host mounts, low privileges, PID/CPU/memory/time limits. | **Requires Docker and pre-pulled container image.** No host-interpreter fallback. Container isolation is not a formal guarantee against every kernel exploit; never run hostile code. |
| 11 | AI Error Recovery | Read-only `doctor` scans resource pressure and missing Docker and proposes remedial action. | Does not automatically change system configuration or restart services. Original v5 debug console remains. |
| 12 | Background Task Queue | SQLite local queue with one-time approved execution and optional, explicitly enabled automatic read-only worker while JARVIS is running. | No autonomous computer control. Worker stops when the app exits. Jobs do not run while the app is closed. |
| 13 | Adaptive Voice Engine | Adjustable speech rate and pitch presets passed to the existing local browser/system text-to-speech renderer. | Not a neural custom voice or automatic accent cloning; available voices depend on OS. |
| 14 | Multi-Speaker Meeting AI | Action item extraction from speaker-labeled transcripts; optional local Vosk transcription of **mono 16-bit 16kHz uncompressed WAV up to 3 MB**. | No automatic speaker diarization; WAV output is unlabeled. Verify accuracy and add speaker names manually before extracting action items. |
| 15 | Live Conversation Interpreter | Ollama local translation of entered conversation turns and on-device speech synthesis of the translated response. | Not uninterrupted simultaneous interpretation of ambient two-way audio. Previous v5 recognized-command translation is retained. |
| 16 | Noise-Resistant Listening | Opt-in browser microphone preview requesting echo cancellation, auto gain and noise suppression, with live level indicator and explicit stop. | Those WebRTC constraints apply to the **preview stream** only, not original Python `sounddevice` Vosk recognition. Hardware/provider support varies. |
| 17 | Zero-Trust Action Engine | v7 per-tool permission toggles, manual approval for Docker, desktop overlays, tasks and restore; trusted browser Origin check on v7 mutating routes. | Local same-user processes are not authenticated by a separate hardware identity; old API modules have their own permission behavior. Do not expose localhost API to untrusted networks. |
| 18 | AI Data Redaction | Local, user-triggered regex filtering of common credentials, email addresses and phone numbers; reports match count. | Not a guaranteed DLP system; sophisticated or unusual secrets may remain. Does not automatically sanitize legacy chat. |
| 19 | Explainable Agent Timeline | Local metadata-only Quantum operations history and the retained Omega/v6 history and reviewed plans. | Records outcomes and event type, **not** the model's hidden reasoning or a complete OS audit. |
| 20 | Encrypted Device Sync | Password-encrypted portable `.jv7` database backup intended for manual transfer between trusted machines. | No continuous automatic device-to-device sync, merging, cloud relay or conflict resolution. |
| 21 | Offline Disaster Recovery | SQLite online-backup API, SHA-safe portable encrypted archive with passphrase, preview, confirmation, pre-restore safety copies. | Database-only (not project files/models). Restart app after restore; never lose passphrase. Backup/restore requires local file permission. |
| 22 | Skill Permission Scanner | Scans local safe JSON extensions for declared actions, unknown action types, invalid JSON and excessive steps. | Declarative packs only; not a malware scanner or arbitrary plugin loader. Earlier v6 allowlist enforcement remains. |
| 23 | Energy-Aware AI Mode | Live battery/CPU/RAM telemetry, opt-in reduced motion/animation profile and low-battery recommendation. | Does not automatically modify GPU power profiles or change Ollama execution scheduling. |
| 24 | Accessibility Control Mode | Larger typography and stronger keyboard focus outlines; inherited keyboard navigation, captions where available, reduced-motion CSS. | Not certified for all accessibility standards or a screen-reader replacement. |
| 25 | AI Performance Laboratory | Records local model response latency, success indicator and limited preview; shows live machine diagnostics. | No reliable model-accuracy ranking or continuous benchmark suite; performance varies by hardware. |
| 26 | Immersive AI Avatar | New animated SVG neural companion reacting to speaking/listening status; retained v5 procedural WebGL avatar mode. | Stylized, not photoreal 3D facial rig or phoneme-precise lip sync. |
| 27 | 3D Neural City | Canvas perspective projection of a 3D network with depth-scaled modules, animated packets and clickable navigation. | Rendered as a 2D canvas projection of 3D coordinates; not a VR/Three.js world. |
| 28 | Desktop AR-Style Overlay | Full-screen transparent, always-on-top desktop annotation, plus original floating Electron HUD. | Screen annotations are drawn **on top of** desktop; no AR headset/world tracking. |
| 29 | Quantum Reactor Animation | Live canvas reactor with animated concentric 3D-style rings and particles driven by voice amplitude/status; reduced motion supported. | Visualization only; not an actual inference monitor. |

## New navigation

**Quantum Nexus**: cinematic reactor, neural city, speaking avatar, floating annotations, window controls, optional noise-suppressed microphone preview, adaptive voice, accessibility and energy settings.

**Quantum Lab**: research with sources, real local-model selection, lexical/embedding search, static test and AI test suggestion, read-only browser preview, isolated code runtime, task queue, translator, meeting transcripts and performance benchmark.

**Quantum Guard**: per-capability switches, secret filtering, encrypted database backup, extension scanner, error doctor, operation journal and honest capability statuses.

## Safe development commands

On Windows (after `SETUP_WINDOWS.bat`):

```powershell
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
# Optional isolated code execution, after installing Docker Desktop:
docker pull python:3.12-alpine
docker pull node:22-alpine
```

For optional embedding search, `JARVIS_EMBED_MODEL=nomic-embed-text` is read from the process environment. Optional private local project root: `JARVIS_WORKSPACE=C:\\Users\\You\\Documents\\MyProjects` in `jarvis.env`.

Only choose folders and files you own or have permission to inspect. Never expose the FastAPI service or phone-bridge port to the public internet.
