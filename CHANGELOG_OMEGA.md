# J.A.R.V.I.S. NEXUS OMEGA 4.0

## New
- Futuristic Omega Lab navigation screen, 2 new color themes, cinematic HUD, focus mode, animated neural particle field and dashboard status ribbon.
- Persistent, reviewable automation blueprint studio with strict safe-action validation and explicit per-execution consent.
- Read-only local Ollama model discovery; accurate offline indicators rather than pretend online status.
- Metadata-only local action journal, export, clear and retention limit of 300 events.
- Live CPU, memory and disk graph using the original backend's system measurements.
- One-tap stop request for voice, camera, speech and optional LAN phone bridge.
- Updated setup scripts, documentation and preview images.

## Preserved
- Existing FastAPI app routes, Ollama AI chat, Vosk wake word/microphone, voice synthesis, SQLite memory, desktop automation, Knowledge Lab, PDF/DOCX/code assistance, reminders, reviewed AI plans, opt-in vision and face/gesture functions, phone bridge, mail and multilingual options.

## Required setup / limitations
- Source project for Windows, not an executable installer.
- Running voice, camera, Windows app control, email, WhatsApp drafts, OCR, internet search and Ollama require their existing dependencies, hardware, models and account permissions.
- Face matching remains convenience-only, not trustworthy authentication. Phone bridge uses plain HTTP on a trusted LAN; do not port-forward.
- Internet search, messaging, vision, language options and scheduled actions remain subject to the limitations described in README.md.
- Particle core is a CSS/Canvas holographic visual, not a physically simulated WebGL model.
- Real Windows and external account end-to-end testing still needs to be performed on the user's own machine.

## Safety
- No user API keys, local chats, memory databases or face samples are bundled.
- Desktop execution in saved blueprints is allowlisted and requires an explicit confirmation each time.
- The local activity journal never stores private payloads.
