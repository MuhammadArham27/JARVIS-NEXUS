# TITAN v10 security and privacy boundaries

## Local threat model

JARVIS's FastAPI server listens on `127.0.0.1:8000` and the Vite UI on `127.0.0.1:5173`. The origin middleware denies untrusted browser origin headers for TITAN/PRIME/COSMOS/QUANTUM mutations. These checks **do not authenticate another local process running with your OS privileges**. Do not expose the Python server, port forwarding, or remote development proxy to a public IP or untrusted network. Profile passphrases help avoid accidental cross-profile switching; they are not independent OS identities. Older personal data remains outside TITAN's profile scope.

## Airgap and safe mode

- Airgap blocks all earlier `/nexus/*`, `/chat`, and `/automation/*` endpoints and v10 Internet-enabled tools, to favor false negatives over unintended outgoing requests. This may also temporarily block offline older-version features. It does not alter a network firewall, terminate existing sessions or stop other programs.
- Safe mode blocks state-changing `/nexus/*`, `/memory/*`, `/automation/*` and `/chat` HTTP requests. Its own enable/disable endpoints remain reachable for recovery. Both modes can be toggled from the local Titan Guardian interface with confirmation.
- An unrelated process running as the same user may be able to call the loopback API; these are workflow protections, **not malware resistance**.

## Hardware

The robotic serial bridge is disabled by default, restricted to five ASCII commands, requires explicit confirmation, and does not auto-discover equipment. Physical controllers must enforce emergency stops, current limits and safe motion independently. The optional environment bridge is likewise disabled by default, only supports localhost MQTT, and allows specific lighting/status topics. Neither bridge controls locks, doors, vehicles, weapons or high-risk physical systems.

## External content, signing and data

The injection scanner is heuristic and cannot reliably detect all prompt injection. Read-only API GETs reject private/non-global destinations, HTTP, custom headers, redirects and responses above 100 KB; the TLS connection uses the previously validated IP and original hostname for certificate validation. Remote responses are explicitly treated as untrusted input. The signed-skill verifier validates Ed25519 signatures only and never executes the package. It does not prove that a signer or package is safe.

TITAN stores profile/skill/experiment data in `data/nexus_titan.db`. Its retention policy applies on database access to ephemeral experiment/session/notification and metadata rows; it never automatically deletes earlier version memories, vaults or notes. Before migrating old installations, make a backup of your personal `data/` directory and `jarvis.env` locally. The release ZIP excludes both and excludes test runtime databases, cache directories, and credential files.

## Setup warnings

Use `INSTALL_TITAN_HARDWARE_OPTIONAL_WINDOWS.bat` only when using hardware. Set `JARVIS_MQTT_HOST=127.0.0.1` only after configuring a local broker; do not place secrets in source files. Test in a separate Windows account or disposable workspace before using production files and devices.
