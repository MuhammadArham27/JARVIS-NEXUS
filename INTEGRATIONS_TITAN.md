# TITAN optional integrations

### VS Code

Source: `integrations/vscode-jarvis/`.

Open the folder in VS Code, press `F5` to run the Extension Development Host and choose `JARVIS: Local service status`, `JARVIS: Inspect selected code (local)` or `JARVIS: Condense selected text (local)` from the Command Palette. Start the Python backend first. Editor text is only submitted after a per-command consent prompt, and requests go to `127.0.0.1` on port `8000` or `8001`; no cloud connection is made by the extension itself. This is an extension source project, not a compiled `.vsix`.

### Terminal CLI

`python integrations/cli/jarvis_titan_cli.py status`

Other supported subcommands: `profiles`, `skills`, `widgets`, `activity`, `scan "text"`, `compress "text"`, `uncertainty "text"`. Avoid putting passwords in command-line arguments (shell history may save them).

### Optional hardware

Run `INSTALL_TITAN_HARDWARE_OPTIONAL_WINDOWS.bat` to install optional `pyserial` and `paho-mqtt` into the existing virtual environment. Connect only safe low-voltage equipment and follow device vendor safety guidelines. Serial firmware needs line-oriented responses for `PING`, `STATUS`, `STOP`, `LED_ON`, `LED_OFF` at 9600 baud. MQTT requires a **local** broker and `JARVIS_MQTT_HOST=127.0.0.1` in the backend environment; available topics are listed in `FEATURE_MATRIX_TITAN.md`. Bridges must be explicitly enabled in TITAN Devices and require approval for each send.

### Smart glasses

The wearables feature is currently a local opt-in notification queue with read-only history. Delivering to a real headset/glasses requires writing and installing a vendor-specific companion that reads only an authenticated, secure bridge. No public unauthenticated network endpoint is provided.

### Safe developer APIs

The API playground can fetch **public JSON or plain text** over HTTPS with strict limits and explicit consent; it does not send API keys, cookies, headers or writes. Use existing JARVIS extensions for authenticated integration workflows after examining their permissions.
