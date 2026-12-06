# Optional integrations

All newly registered features start disabled. Existing local passphrase login is required for
the expansion controls. Do not use real contact information or credentials in automated tests.

- Local retrieval: select files in allowed folders; leave embedding model blank for lexical
  retrieval, or supply an already installed local Ollama embedding model. Index excerpts
  remain in the local expansion SQLite database until removed.
- OCR / PDF indexing requires PyMuPDF; OCR additionally requires Tesseract on PATH.
- Optional selected-file media adapters require `requirements-media-optional.txt` and trusted
  local model assets. Whisper expects a CTranslate2 model directory in `models/`; object
  detection expects a trusted ONNX YOLO file in `models/`. Local vision questions require
  a compatible Ollama vision model. No new media adapter activates a camera or microphone.
- Messaging is off by default. Approve each exact contact in Communications, review the
  immutable preview, and re-enter the local passphrase to send. Limits: five send attempts
  per hour across providers, drafts expire in 120 seconds, each is single-use. An uncertain
  send may have reached the provider; no automatic retries.
- SMTP: `SMTP_HOST`, `SMTP_FROM`, `SMTP_USER`, `SMTP_PASSWORD`, optional
  `JARVIS_SMTP_SSL_PORT` (default 465; implicit TLS, not STARTTLS).
- Telegram: `JARVIS_TELEGRAM_BOT_TOKEN`; Slack: `JARVIS_SLACK_BOT_TOKEN`.
- Twilio SMS: `JARVIS_TWILIO_ACCOUNT_SID`, `JARVIS_TWILIO_AUTH_TOKEN`,
  `JARVIS_TWILIO_FROM` (E.164). Recipient must be approved separately.
- WhatsApp Cloud: `JARVIS_WHATSAPP_PHONE_ID`, `JARVIS_WHATSAPP_GRAPH_VERSION`,
  `JARVIS_WHATSAPP_TOKEN`. Provider account permissions and messaging windows/templates
  still apply. No WhatsApp Web automation.
- Configure credentials only in your private local environment / `jarvis.env`; do not upload.
  No actual account setup or provider tests were performed.
- Phone bridge now requires both `JARVIS_PHONE_TLS_CERT` and `JARVIS_PHONE_TLS_KEY`.
  The legacy HTTP bridge requires explicit `JARVIS_ALLOW_LEGACY_PHONE_HTTP=1` and should
  remain off. HTTPS does not itself establish certificate pinning or a full PWA.
- Emergency and privacy modes conservatively block new API actions, stop the phone
  bridge, and close the primary microphone/speech/camera UI. In-flight operations
  and other native IPC paths are not yet comprehensively cancelled; this is not OS isolation.
- VS Code selected-code companion is in `extensions/jarvis-vscode/`; no code is silently applied.
