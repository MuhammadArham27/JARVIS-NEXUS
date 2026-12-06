# APEX v11 optional integrations

## Local vision model

Install and run [Ollama](https://ollama.com/) locally. Download a **vision-capable** model you trust (for example, the model configured in `VISION_MODEL`; the UI initially shows `llava:7b` as an example). APEX sends a user-selected, resized JPEG only to the configured loopback Ollama server. Vision analysis needs a model installed and sufficient available memory; if none is running, the request returns an error. JARVIS does not start the webcam automatically.

## Windows, Node and voice

Use `SETUP_WINDOWS.bat` after extracting. Run `START_JARVIS.bat` to launch the existing FastAPI + Vite + Electron app. The bundled Vosk English model remains included. Extra languages and voice-quality improvements require additional compatible models and manual configuration; this release does not bundle them.

## Selectable workspace roots

Use an existing folder inside Windows Documents/Desktop/Downloads, or configure `JARVIS_WORKSPACE` to an absolute folder. For APEX Engineering, choose the folder; for Vision 360, supply absolute image paths. Denied paths must not be bypassed with symlinks.

## Phone pairing

The earlier Connected World page starts the LAN phone bridge. Reality Guardian can inspect its current state or stop it to revoke all pairings. Do not expose this unencrypted phone bridge to the public internet.
