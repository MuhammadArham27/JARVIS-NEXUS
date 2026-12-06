# Optional NEBULA integrations — Windows setup guide

Base setup: run `SETUP_WINDOWS.bat`, install and run local Ollama if you want local AI models, then run `START_JARVIS.bat`. Keep all API servers bound to loopback.

For optional browser automation, pywinauto and local MQTT support, run `INSTALL_NEBULA_INTEGRATIONS_OPTIONAL_WINDOWS.bat`. It installs `playwright`, downloads its Chromium browser, installs `pywinauto` and `paho-mqtt`. Run it only when you understand the permissions being installed. Playwright public-site interactions use a fresh no-cookie browser; banking, password fields, purchases and deletion should be handled manually in your regular browser.

The optional local MQTT scene publisher connects only to `127.0.0.1:1883`. Install and configure your **own** local broker with access controls and test with a harmless LED or simulator first. Scenes cannot discover your home devices by themselves.

The VS Code extension source is under `integrations/vscode-jarvis/`. Open it in an Extension Development Host, or package/install it using supported VS Code tooling. The `JARVIS: Suggest & review local code patch` command sends only the selected authorized file to configured localhost Ollama and shows a diff before asking approval to apply. A rollback receipt is displayed afterward.

`BUILD_NEBULA_INSTALLER_WINDOWS.bat` compiles the **source-based** Inno Setup installer on Windows. It does not bundle Python, Node, Ollama or automatically preinstall them. A self-contained signed production installer is still outstanding.

Device sync, voice satellites, enrolled-speaker recognition and secure remote desktop phone control do not have supported production interfaces in this release. Existing approved phone-vote and encrypted manual package features remain available.
