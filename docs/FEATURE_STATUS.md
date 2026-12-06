# Feature status — Phase 0

Status vocabulary: PASS / FAIL / PARTIAL / MOCKED-ONLY / NOT-VERIFIABLE. PARTIAL here means source observed, behavior untested. No historical README test result is counted as a new test.

## Findings
- Source is v19: main.py includes nexus_finish_routes; index.html title is TEST-READY v19.0; nexus_release_v19.py implements release staging. Supplied README opens with v18.
- 20 included routers plus main app; 466 explicit FastAPI declarations, 11 phone HTTP branches.
- 62 static navigation buttons in index.html; desired eight main entries are not yet implemented.
- No exact duplicate method/path declarations found. Functional overlap does not establish dead code.
- Ctrl+K, Ctrl+L, Ctrl+Shift+V handlers exist in hud.js; behavior untested.
- Phone bridge generic exception response contains exception text; malformed JSON/body and secret disclosure need tests.
- Main API binding cannot be verified without startup scripts; CORS and middleware are not socket-binding proof.
- No application executed, no production data accessed, no original files edited.

## Feature status by route and control
Every explicit route is assigned PARTIAL in ROUTE_INVENTORY.md; every static control candidate is PARTIAL in FRONTEND_INVENTORY.md. Hardware/account behavior is NOT-VERIFIABLE in this environment.

| Main option | Source-level scope | Status |
|---|---|---|
| COMMAND CORE | 207 route declarations assigned provisionally | PARTIAL |
| AI BRAIN | 24 route declarations assigned provisionally | PARTIAL |
| MISSIONS | 48 route declarations assigned provisionally | PARTIAL |
| WORKSPACE & KNOWLEDGE | 53 route declarations assigned provisionally | PARTIAL |
| COMMUNICATIONS | 25 route declarations assigned provisionally | PARTIAL |
| VISION & DEVICES | 14 route declarations assigned provisionally | PARTIAL |
| ANALYTICS | 20 route declarations assigned provisionally | PARTIAL |
| SYSTEM & GUARDIAN | 75 route declarations assigned provisionally | PARTIAL |

## Proposed consolidation (approval required)
- Replace version-branded top-level navigation with eight group entries; preserve underlying views and handlers as tabs until reachability and regression tests prove equivalence.
- Consolidate command cockpits (dashboard, v19, pro, complete, stable, infinity-core, nebula, horizon, eclipse, apex, titan, prime, cosmos, singularity, quantum) under group-specific tabs. Mixed-purpose pages must be split by feature, not blindly moved.
- Consolidate mission pages (infinity-missions, nebula-missions, eclipse-missions, apex-missions, productivity, prime-brain) without removing distinct workflows.
- Consolidate engineering/workspace pages, device pages and guardian pages similarly; preserve independent service contracts.
- Move historical README to docs/HISTORY.md only when approved, preserve original.
- Exclude generated build-electron/ from future audit uploads; do not delete installed build outputs.
- Faculty showcase is a catalog/demo candidate for a documentation/help tab, not proof of functioning features.
- No backend route or source file is proposed for deletion at this point. Dead code/placeholder determinations require reachability and runtime evidence.

## Navigation mapping candidates
| View | Label | Proposed main group | Status |
|---|---|---|---|
| dashboard | ◈Command center01 | COMMAND CORE | PARTIAL |
| v19 | ⬡TEST-READY INTEGRATIONS19 | COMMAND CORE | PARTIAL |
| pro | ✦PRO OPERATIONS BRIDGE18 | COMMAND CORE | PARTIAL |
| complete | ✺COMPLETE COMMAND CORE17 | COMMAND CORE | PARTIAL |
| stable | ✧STABLE COMMAND COCKPIT16 | COMMAND CORE | PARTIAL |
| completion | ◉INTEGRATION COMPLETIONNEW | COMMAND CORE | PARTIAL |
| showcase | ✳ALL FEATURES • FACULTY DEMO★ | COMMAND CORE | PARTIAL |
| infinity-core | ✺INFINITY CORE51 | COMMAND CORE | PARTIAL |
| infinity-missions | ◈Mission Intelligence52 | MISSIONS | PARTIAL |
| infinity-workspace | ⌘Workspace Superpowers53 | WORKSPACE & KNOWLEDGE | PARTIAL |
| infinity-devices | ✧Connected Universe54 | VISION & DEVICES | PARTIAL |
| infinity-guardian | ⬡Guardian Protocol55 | SYSTEM & GUARDIAN | PARTIAL |
| nebula | ✧NEBULA Command46 | COMMAND CORE | PARTIAL |
| nebula-missions | ⬡Mission Engine47 | MISSIONS | PARTIAL |
| nebula-tools | ⌘Real-World Controls48 | COMMAND CORE | PARTIAL |
| nebula-connect | ◈NEBULA Connected49 | COMMAND CORE | PARTIAL |
| nebula-guard | ⬖Production Readiness50 | SYSTEM & GUARDIAN | PARTIAL |
| horizon | ✦HORIZON Command41 | COMMAND CORE | PARTIAL |
| horizon-studio | ◈Creative Studio42 | COMMAND CORE | PARTIAL |
| horizon-devices | ⌘Connected Devices43 | VISION & DEVICES | PARTIAL |
| horizon-archive | ◷Memory Time Machine44 | AI BRAIN | PARTIAL |
| horizon-lab | ✧Evaluation Lab45 | ANALYTICS | PARTIAL |
| eclipse | ✹ECLIPSE Command36 | COMMAND CORE | PARTIAL |
| eclipse-missions | ◉Mission Intelligence37 | MISSIONS | PARTIAL |
| eclipse-desktop | ⌘Desktop Intelligence38 | COMMAND CORE | PARTIAL |
| eclipse-theater | ◷Replay Theater39 | COMMAND CORE | PARTIAL |
| eclipse-guardian | ⬟ECLIPSE Guardian40 | SYSTEM & GUARDIAN | PARTIAL |
| apex | ✦APEX Command31 | COMMAND CORE | PARTIAL |
| apex-missions | ◇Mission Autopilot32 | MISSIONS | PARTIAL |
| apex-engineering | ⌬Engineering Oracle33 | COMMAND CORE | PARTIAL |
| apex-vision | ◉Vision 36034 | VISION & DEVICES | PARTIAL |
| apex-guardian | ⬟Reality Guardian35 | SYSTEM & GUARDIAN | PARTIAL |
| titan | ✺TITAN Command26 | COMMAND CORE | PARTIAL |
| titan-mind | ◈Titan Intelligence27 | COMMAND CORE | PARTIAL |
| titan-engineering | ⌬Titan Developer28 | COMMAND CORE | PARTIAL |
| titan-devices | ⬡Titan Devices29 | VISION & DEVICES | PARTIAL |
| titan-guardian | ⬟Titan Guardian30 | SYSTEM & GUARDIAN | PARTIAL |
| prime | ✺OMEGA PRIME22 | COMMAND CORE | PARTIAL |
| prime-brain | ♧Mission Intelligence23 | MISSIONS | PARTIAL |
| prime-engineering | ⌁Developer Laboratory24 | COMMAND CORE | PARTIAL |
| prime-guardian | ⬟Prime Guardian25 | SYSTEM & GUARDIAN | PARTIAL |
| cosmos | ✳COSMOS Bridge18 | COMMAND CORE | PARTIAL |
| cosmos-workshop | ⚙COSMOS Workshop19 | COMMAND CORE | PARTIAL |
| cosmos-agents | ⬡Agent Constellation20 | AI BRAIN | PARTIAL |
| cosmos-trust | ⬖Trust Center21 | COMMAND CORE | PARTIAL |
| chat | ▤AI conversation02 | AI BRAIN | PARTIAL |
| automation | ⌘Automations03 | COMMAND CORE | PARTIAL |
| memory | ◫Memory vault04 | SYSTEM & GUARDIAN | PARTIAL |
| intelligence | ◇Knowledge lab05 | WORKSPACE & KNOWLEDGE | PARTIAL |
| productivity | ◷Mission control06 | MISSIONS | PARTIAL |
| vision | ◉Vision studio07 | VISION & DEVICES | PARTIAL |
| connect | ⌁Connected world08 | COMMAND CORE | PARTIAL |
| omega | ✧Omega lab09 | COMMAND CORE | PARTIAL |
| infinity | ⬡Infinity studio10 | COMMAND CORE | PARTIAL |
| security | ⬖Neural vault11 | SYSTEM & GUARDIAN | PARTIAL |
| singularity | ☄Singularity core12 | COMMAND CORE | PARTIAL |
| forge | ⚒Project forge13 | WORKSPACE & KNOWLEDGE | PARTIAL |
| aegis | ⬡Aegis command14 | COMMAND CORE | PARTIAL |
| quantum | ✺Quantum Nexus15 | COMMAND CORE | PARTIAL |
| quantum-lab | ⌬Quantum Lab16 | COMMAND CORE | PARTIAL |
| quantum-guard | ◈Quantum Guard17 | SYSTEM & GUARDIAN | PARTIAL |
| settings | ⚙Preferences | SYSTEM & GUARDIAN | PARTIAL |

## NOT-VERIFIABLE without environment
- Actual Windows microphone/Vosk, camera/MediaPipe, audio playback, serial/MQTT hardware, Electron tray/overlay and Windows automation.
- Actual Ollama inference, SMTP/IMAP accounts, phone LAN/TLS pairing.
- Live OpenAPI, actual route binding, migrations, security behavior, and browser reachability remain PARTIAL pending safe isolated runtime setup; no coverage figures available.

## Audit completion blockers
- Root requirements, launch scripts, tests, configuration templates, referenced feature matrices and HUD reference were not supplied.
- Live OpenAPI reconciliation and exhaustive dynamic UI enumeration outstanding.
- Service-level dependency and authorization tracing not yet complete. This is a preliminary static audit, not Phase 0 sign-off.
## Expanded master specification: implementation gap matrix

PARTIAL denotes a requested feature with incomplete or unverified source evidence, including requests not located. No new functional tests. Absence of a keyword is not proof of absence of equivalent logic.

| Group | Requirement | Evidence / gap | Status |
|---|---|---|---|
| COMMAND CORE | Audio-reactive Three.js core | infinity-3d.js; renderer.js; existing procedural visuals, Three.js integration not established | PARTIAL |
| WORKSPACE & KNOWLEDGE | OCR scanned PDFs/screenshots | No Tesseract/OCR implementation located in backend scan; scoped extraction exists | PARTIAL |
| SYSTEM & GUARDIAN | Global kill switch | omega-ui.js endSessions; nexus_phone.py:197 stop; global outbound cancellation not established | PARTIAL |
| ANALYTICS | GPU/temperature/network history; predictive alerts | nexus_prime.py GPU references; existing system telemetry; complete trend history and alerts not established | PARTIAL |
| COMMAND CORE | Daily briefing | nexus_horizon.py:78–91 reminders and local notifications; calendar explicitly not accessed | PARTIAL |
| SYSTEM & GUARDIAN | Hash-chained audit log | nexus_pro.py:58, nexus_quantum.py:84 and other audit functions; chain verification not established | PARTIAL |
| WORKSPACE & KNOWLEDGE | Downloads organizer | nexus_singularity.py:332–369 preview, scoped moves, receipts; undo at 372+ | PARTIAL |
| COMMAND CORE | Barge-in voice | renderer.js speech cancellation; microphone-driven interruption not verified | PARTIAL |
| AI BRAIN | Neural TTS and faster-whisper | No Piper/Kokoro/whisper implementation located in backend scan | PARTIAL |
| WORKSPACE & KNOWLEDGE | Local RAG with citations | nexus_quantum.py:502 embedding_search; full citation and retrieval isolation need verification | PARTIAL |
| AI BRAIN | Planner/executor/critic and routing | nexus_services.py:264+ allowlisted planning; critic and automatic routing integration not established | PARTIAL |
| AI BRAIN | Memory summarize/dedupe/review forget | memory.py and memory routes exist; automatic reviewable lifecycle not established | PARTIAL |
| MISSIONS | Natural-language event automation and dry run | Existing plans and scheduling; event DSL and dry-run simulator not established | PARTIAL |
| COMMUNICATIONS | Unified inbox and digest | nexus_services.py:349–375 IMAP metadata; nexus_horizon.py:94+ notifications; unified triage not established | PARTIAL |
| SYSTEM & GUARDIAN | Risk scoring and prompt-injection defense | Existing approval and allowlist gates; centralized risk policy and data/control separation not established | PARTIAL |
| SYSTEM & GUARDIAN | Windows Hello/passkey | nexus_pro.py:206–222 WinRT adapter issues token for v17/v18 session scope; no global vault/email/backup unlock proof | PARTIAL |
| VISION & DEVICES | Live YOLO detection and screen context | nexus_apex.py:454 vision_objects; existing consent-driven vision; live YOLO not established | PARTIAL |
| SYSTEM & GUARDIAN | Permissioned recovery and anomaly detection | Existing diagnostics; controlled restart and outbound anomaly detection not established | PARTIAL |
| SYSTEM & GUARDIAN | MCP gateway and sandboxed plugins | nexus_quantum.py:288–315 bounded Docker code runner; no MCP or WASM gateway located | PARTIAL |
| VISION & DEVICES | Gestures and smart-home/MQTT | nexus_vision.py and nexus_titan.py; nexus_nebula.py MQTT references; actual hardware unverified | PARTIAL |
| COMMUNICATIONS | Meeting recorder and Pi satellites | nexus_completion.py speaker tools; nexus_completion_plus.py:229 satellite note; complete workflows not established | PARTIAL |
| MISSIONS | Node workflow canvas | Existing blueprints and reviewed workflows; visual node builder not established | PARTIAL |
| WORKSPACE & KNOWLEDGE | Selected-file graph and repo assistant | Existing graph/snapshot/reviewed workflow modules; automatic graph and full diff flow need trace | PARTIAL |
| COMMUNICATIONS | HTTPS PWA phone bridge | nexus_phone.py:159–194 optional TLS with HTTP fallback and token in query; PWA/pinning/push-to-talk unverified | PARTIAL |
| WORKSPACE & KNOWLEDGE | Website builder / preview / confirmed deploy | Existing project builders and constrained browser tools; complete sanitized deployment pipeline not established | PARTIAL |
| COMMUNICATIONS | Unified allowlisted messaging | nexus_services.py:330–346 SMTP; IMAP metadata; provider integrations and common send gate not established | PARTIAL |
| COMMUNICATIONS | Calling tier 1 and tier 2 | No Twilio implementation located; call/consent/DND workflow not established | PARTIAL |
| MISSIONS | Shopping checkout handoff | Existing constrained browser operations in nexus_nebula.py:99–131; shopping policy and payment boundary not established | PARTIAL |
| SYSTEM & GUARDIAN | Rate limits/spend caps/kill switch | Cross-cutting enforcement and audit coverage not established | PARTIAL |
| SYSTEM & GUARDIAN | Self-Test Center and CI | Prior uninstalled overlay contains draft; not counted as baseline feature | PARTIAL |

Real hardware, Windows Hello, local model inference, real provider accounts/calls and actual device integrations: NOT-VERIFIABLE here. No outbound actions or hardware activated. No claims of PASS or FAIL based on historical README reports.


## Integrated implementation
See `INTEGRATED_FEATURES.md` for the 16 record categories and 43 tool operations newly connected. All are PARTIAL until functional testing. No full wave is claimed complete.


## Latest implementation status

All entries below are PARTIAL: source implementation and syntax inspection only.
No PASS or MOCKED-ONLY claims are made without execution.

| Capability | Status | Evidence / limitation |
|---|---|---|
| Emergency/privacy API boundary | PARTIAL | HTTP middleware, persisted policy, voice polling and phone stop; IPC/in-flight coverage incomplete |
| HTTPS phone default | PARTIAL | TLS required unless legacy override explicitly enabled; certificate pinning/PWA incomplete |
| Digital twin trait edits | PARTIAL | Authenticated record edits, stable IDs |
| Temporal memory revisions | PARTIAL | Atomic close-old/open-new intervals |
| Local document RAG | PARTIAL | Lexical/optional embeddings and cited chunks; model accuracy unverified |
| Memory universe | PARTIAL | Bounded keyword graph and native WebGL; Three.js and performance benchmark outstanding |
| Telemetry and briefing | PARTIAL | Actual samples, bounded history and local calendar/flashcards; no weather provider |
| Quiz grading / branch comparison | PARTIAL | Exact normalized answers and text diffs |
| Selected media | PARTIAL | Local Whisper / YOLO ONNX / Ollama vision adapters; no live capture |
| Reviewed messages | PARTIAL | Exact contact allowlist, expiring single-use preview, fresh passphrase, hourly cap and official provider adapters |
| VS Code companion | PARTIAL | Selected-text review; no automatic patch application |
| Real hardware / accounts | NOT-VERIFIABLE | Requires separately configured target devices, models and test accounts |
