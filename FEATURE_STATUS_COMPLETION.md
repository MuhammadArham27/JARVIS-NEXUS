# Current progress — source truth, not marketing

The existing JARVIS INFINITY CORE 15.1 release has **324 historical feature entries** across releases v3–v15. The count includes repeated improvements to the same systems, visualization-only features and placeholders. This v15.2 upgrade **does not magically complete all outstanding items**.

| Priority gap | v15.2 capability | Remaining limitation |
|---|---|---|
| Multi-speaker recording intelligence | Optional local anonymous diarization with pyannote adapter | Real speaker identity recognition absent; pretrained model must be obtained and configured |
| Biometric voice authentication | Optional consented voice similarity score, explicitly **not security** | No anti-spoofing, liveness or secure identity verification |
| Device synchronization | Optional pinned-HTTPS, AES-GCM encrypted short-note send/pull/poll | No full persistent memory/settings sync; manual pairing; one-hour transient message retention |
| Voice satellites | Secondary-device local Vosk WAV transcription and reviewed text hand-off | No always-on streaming or multiroom playback |
| Legacy browser security | Broader cross-origin restrictions for state-changing REST and voice WebSocket | Does not authenticate untrusted processes already on the same host |
| AI app builder / agents | Older bounded, reviewed templates, plans and patch tools retained | No unrestricted autonomous app deployment |
| Real Windows integration | Existing adapters retained and regression checks exercised in test environment | User must configure and test dependencies and devices on Windows |

This package is a **development build**, not a finished commercial desktop OS.
