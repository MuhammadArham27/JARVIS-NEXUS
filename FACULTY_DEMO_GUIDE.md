# J.A.R.V.I.S. Faculty Demonstration Guide

## Presentation title
**J.A.R.V.I.S. NEXUS — AI-Powered Personal Desktop Assistant (INFINITY CORE v15.1)**

## Project summary (say this)
JARVIS NEXUS is a modular Windows desktop AI assistant built using Electron, JavaScript, Python, FastAPI, WebSocket, Vosk and locally configured Ollama models. It combines voice and text conversations, document and code tools, persistent memory, approved automation, task planning, privacy controls and futuristic visualizations. The versioned project has 324 documented feature entries, including repeated enhancements and prototype-only functions; not every entry represents an independently working feature.

## Fastest demo path (5–7 minutes)
1. Run `SETUP_WINDOWS.bat` on a prepared Windows PC, then `START_JARVIS.bat`. A fresh setup needs Python, Node and internet; Ollama is optional but necessary for real local AI answers.
2. Open **ALL FEATURES • FACULTY DEMO** in the sidebar. Explain the **324 entries / 13 versions** count and their honest status labels.
3. Open **Command Center** to show the design, reactor and navigation.
4. Open **AI Conversation**. If Ollama is configured, ask a simple live question; otherwise describe the connection requirement instead of passing off a simulated response as live.
5. Open **Memory Vault** and demonstrate only if the local database works. Use an invented non-sensitive fact.
6. Open **Knowledge Lab** and show a small pre-approved text or code sample.
7. Open **Mission Intelligence** and show mission stages and evidence checks; explain that JARVIS asks approval before consequential actions.
8. Open **Guardian Protocol** for permissions, privacy and recovery checks.
9. Return to **ALL FEATURES • FACULTY DEMO**, click **CHECK LOCAL READINESS**, and point out the difference between *detected* and *untested* hardware.

## Faculty Q&A
**What problem does JARVIS solve?** It brings conversational AI, reusable desktop workflows, document handling, productivity and project tooling into one local-first application.

**Why Electron and Python?** Electron supplies the responsive desktop interface; Python provides AI, voice, file analysis and automation services. The local frontend communicates with FastAPI using HTTP and WebSocket connections.

**Where does memory live?** Several modules use local SQLite databases; some sensitive notes/exports have optional password-based encryption. The historical databases are not all encrypted by default.

**Does everything work completely?** No. The release documentation separates tested local behavior from visual concepts, optional integrations, and features that are not complete. The faculty showcase lists them transparently.

**How do you prevent unsafe automation?** Restricted tool lists, approved workspace paths, read-only previews, consent/confirmation gates, and action logs. They reduce risk but are not a guarantee against all attacks.

**What is unique about this project?** A long-lived modular architecture connecting local voice AI, persistent data, developer tooling and a futuristic interface, with explicit human review of actions.

**What are the next steps?** Real Windows microphone and camera testing, Ollama inference checks, performance tuning, more reliable voice interaction, native installer work, and focused end-to-end test coverage.

## Avoid saying
- “All 324 features work.” (They are release-feature entries, including limitations and overlap.)
- “Jarvis can control every computer or website autonomously.”
- “The AI never makes mistakes.”
- “The installed voice/camera integrations have been hardware-tested here.”

## Demo safety
Back up `data/` and `jarvis.env`. Do not use real passwords, personal files or financial accounts in a faculty demo. Use test folders and dummy data. Never expose FastAPI port 8000 to the public internet.
