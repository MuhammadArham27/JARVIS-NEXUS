# INFINITY CORE v15 — optional integration setup

## Windows base setup

1. Back up your previous `data` directory and `jarvis.env` outside the unpacked source folder.
2. Unpack `jarvis/` somewhere writable. Install supported Python and Node.js versions; run `SETUP_WINDOWS.bat`, then `START_JARVIS.bat`.
3. For local AI, install [Ollama](https://ollama.com/) and pull **at least two models** to use Multi-Model Council. The models field accepts exact installed model names separated by commas. There is no cloud AI fallback in the v15 council route.
4. Set `JARVIS_WORKSPACE` to a folder you own and approve before searching a non-default project folder.
5. Open the five INFINITY CORE sidebar pages. Begin with **Guardian Protocol → Compatibility Check** and **Live Feature Health**.

## Optional local Home Assistant

Place these values only in `jarvis.env` or your private environment configuration (never in a shared ZIP):

```dotenv
JARVIS_HOMEASSISTANT_URL=http://127.0.0.1:8123
JARVIS_HOMEASSISTANT_TOKEN=
```

Use a Home Assistant long-lived access token with the minimum access needed. Home Assistant must be reachable from the same Windows machine on localhost. The v15 route refuses other hosts and requires **explicit approval** for each physical device request. Preview before sending; it cannot independently confirm a light actually changed state. Running HA in another computer/VM requires a separately designed secure integration; do not alter the code to accept arbitrary network endpoints casually.

## Optional Electron clipboard

Open the desktop Electron window, navigate to **Workspace Superpowers** and choose **CHECK CURRENT CLIPBOARD**. The preview in a normal web browser cannot read the privileged Electron clipboard. The storage is session-only; clear it before leaving the computer. The filter only catches common patterns.

## Encrypted memory export

Choose one of the existing ECLIPSE memory compartments, enter a unique passphrase of at least 12 characters, and approve export. The AES-GCM `.jv15` package is written to `data/infinity_exports/`, not included in ZIP releases. Verify it using the passphrase. An actual merge/import workflow is not included; your older plaintext memory database remains unchanged.

## Mobile and robotics

Mobile Companion links to your existing token-paired phone bridge; it does not independently implement encrypted live phone sync, a native phone app or remote execution. Robotics Studio runs a **safe state simulation**, not an Arduino sketch or serial driver. Physical motors, mains devices and safety-critical hardware require independent safety validation and emergency stop systems.

## Windows integration testing outstanding

Run manual microphone, camera, wake-word, GPU, Electron always-on-top, tray, WinUI, software installer, optional Docker, real Ollama requests, Home Assistant and paired-phone checks **on your Windows PC**. Record results in your own private integration test log. Existing source previews simulate API responses and must not be used as proof of a successful device test.
