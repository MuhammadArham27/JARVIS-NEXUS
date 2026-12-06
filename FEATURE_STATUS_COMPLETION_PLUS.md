# JARVIS INFINITY CORE v15.3 — Feature completion status

This release builds on v15.2 and **does not claim all 331 historical feature entries are fully working**. The feature catalog contains repeated version improvements, UI visuals, and experimental integrations. All v3–v15.2 source modules remain included.

| Remaining gap | New v15.3 implementation | What still requires work |
|---|---|---|
| Synchronize saved memories and settings across PCs | Encrypted `.jvpack` containing up to 500 legacy saved facts, compartment records, and six explicitly allowlisted non-secret preferences. Import previews record counts and SHA-256, requires approval, adds new facts and skips conflicting IDs. An optional TLS-pinned LAN relay transfers ciphertext. | Sync is manual/reviewed, not fully automatic. Conversation history, external app accounts, permission settings, secrets, deletions, and all legacy database tables are deliberately excluded. No account-level identity or automatic multiwriter conflict resolution. |
| Secure voice authentication | A short-lived random spoken challenge with an optional local voice similarity score. No templates retained. | **NOT an authentication mechanism**. Lacks anti-spoofing, independent liveness, enrollment and security calibration. Does not unlock desktop actions. Use OS authentication or a trusted second factor instead. |
| Multiroom voice satellites | `tools/continuous_voice_satellite.py` performs local Vosk recognition from an explicitly enabled second-device microphone, requires a “Hey Jarvis” prefix, bounds listening time to 120 minutes (15 by default), uses pinned HTTPS, and queues text for desktop approval. | Requires actual Raspberry Pi/Windows hardware tests, model, permissions, latency measurements and environmental consent. No centralized multiroom audio routing, synchronized speaker identification or remote execution. |
| Fully autonomous application creation | `app_release_verify` validates files and optional JavaScript syntax under `JARVIS_WORKSPACE`, then creates a ZIP with checksums. Existing NEBULA app templates and reviewed AI patches remain. | Does not generate and deploy arbitrary production apps autonomously; behavior, tests and deployment must be reviewed separately. |
| Windows microphone, camera and robotics operations | `tools/windows_hardware_selftest.py` supports optional consent-gated local probes. Default checks packages only and never records media. | **Hardware was not accessible in this Linux build environment.** Windows services, real audio, webcam, serial robotics, GPU, Ollama inference, SMTP and smart-home devices require setup and test on the user's machine. |

## What the memory sync actually does

1. On PC A, set your strong password in **INTEGRATION COMPLETION → Encrypted Memory Export** and export a new `.jvpack` bundle.
2. Move the encrypted file via USB or through the optional HTTPS relay (below).
3. On PC B, choose the received `.jvpack`, enter the same password, and click **PREVIEW CHANGES**. Review the imported record counts and fingerprint.
4. Click **IMPORT APPROVED**. Existing facts are not deleted or overwritten. Existing compartment UUIDs with different content are treated as conflicts and left unchanged. Only selected non-secret preferences are imported if you separately opt in.
5. Store encryption passwords separately. **Do not copy a `.jvpack` into a public folder.**

This is an opt-in, reviewable data-transfer mechanism and **not continuously active background synchronization**. Sensitive information *inside saved memories* remains encrypted in the portable bundle but becomes locally available after authorized import. Treat the backup itself as sensitive.

### Optional pinned-HTTPS bundle relay

Start the existing JARVIS phone pairing bridge with `JARVIS_PHONE_TLS_CERT` and `JARVIS_PHONE_TLS_KEY` configured. Pin the actual server certificate fingerprint through a trusted channel. On the sending PC:

```powershell
python tools/secure_bundle_sync.py send --url https://192.168.1.50:8765 --cert-sha256 YOUR_VERIFIED_SHA256 --device pc-a --input C:\\path\\to\\sync_file.jvpack
```

On the receiving PC:

```powershell
python tools/secure_bundle_sync.py receive --url https://192.168.1.50:8765 --cert-sha256 YOUR_VERIFIED_SHA256 --device pc-b --outdir received-jarvis-backups
```

The relay keeps **encrypted bytes only**, maximum 10 MB per snapshot, four stored packages, 30-minute TTL. It requires HTTPS and a JARVIS phone pairing token. The CLI does not decrypt or auto-import the received backup. Its shared token is not equivalent to per-device identities. **Never forward the relay port to the internet**; do not use it on untrusted Wi-Fi. Restarting the bridge clears the queue.

## Optional continuous satellite listener

On a second PC or Raspberry Pi, install `vosk` and `sounddevice`, use a local 16 kHz Vosk model and a trusted microphone with appropriate consent. The following command does **not** begin listening until you also type `YES` at the prompt:

```powershell
python tools/continuous_voice_satellite.py --model PATH_TO_LOCAL_VOSK_MODEL --url https://192.168.1.50:8765 --cert-sha256 YOUR_VERIFIED_SHA256 --enable-mic --ack-consent --max-minutes 15
```

Say “Hey Jarvis open Notepad” after granting consent. Only recognized text is queued. JARVIS still requests separate desktop approval, and the satellite cannot remotely execute actions. Stop with Ctrl+C.

## Windows diagnostics

In Windows PowerShell or CMD, from the `jarvis` folder:

```bat
RUN_WINDOWS_HARDWARE_DIAGNOSTICS.bat
RUN_WINDOWS_HARDWARE_DIAGNOSTICS.bat --mic --camera --ollama --serial --uia
```

The first command checks installed packages without touching the camera or microphone. The second prompts separately before *each* opted-in probe. Outputs are not automatically uploaded; a report is saved only with `--report FILE.json`.

## Security boundaries and candid limitations

- Passphrases never intentionally enter logs or the created ZIP, but they are provided over loopback to the JARVIS backend. Untrusted local processes running as the same OS account are not fully isolated.
- Changes are additive; partial disk failures during a multi-DB import can leave earlier additions in place. Back up existing databases before merging large packages.
- The optional mic and speaker models need external model files. No prerecorded speech is included or imported.
- The confidence/similarity signal may be inaccurate, biased by noise or spoofed. **No biometric identity decision is made.**
- The verified static-app ZIP checks structure and JS syntax, **not browser correctness or safe deployment**.
- The in-app Atlas now has seven extra v15.3 entries (331 historical entries total), including setup-only features.
- No guarantee of stable real-device Windows behavior without actual Windows testing.
