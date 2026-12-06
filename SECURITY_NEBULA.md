# NEBULA v14 security model and remaining risks

## Controls introduced

1. Public-browser operations accept only HTTPS, reject credentials in URLs, `localhost`, private/reserved DNS resolutions, nonstandard ports and off-host resources. Every interaction opens a fresh no-cookie Playwright context; at most five explicitly supplied fill/click actions per approved request. Sensitive input types and high-impact button labels are refused. This is **not** a guarantee that a public website is harmless; do not rely on it for banking, shopping, account administration or security-critical tasks.
2. Windows UIA actions are disabled unless running on Windows with optional `pywinauto`, use an explicit window handle and exact visible Button title, and require a fresh user confirmation.
3. Local app generation creates new folders only in configured JARVIS workspace. Name validation prevents traversal; existing project directories are not overwritten. AI-generated JS is staged for source review and optional static syntax checking before any file is written. JARVIS does not execute it.
4. Local DOCX/XLSX edits create new copies after a hash-checked preview. Original files are not modified. Symlink files are refused; approved roots are enforced.
5. Mission plans accept only a predefined set of bounded operations; each step requires approval, is run in strict order, and cannot be repeated under the same mission ID. Audit log records step type/status, not the body of a document.
6. Smart-home MQTT writes are localhost-only with exact topic, no wildcards and explicit confirmation. **A localhost broker may still control physical devices**. Configure broker ACLs independently.
7. Phone voting, remote execution and biometrics remain untrusted/disabled; no phone vote becomes an automatic desktop action.
8. The old TITAN safe-mode/airgap and existing v6 privacy permissions remain in force. The app must be started with `--host 127.0.0.1` on Python and Vite.

## Limitations requiring attention

- Loopback HTTP endpoints are not authenticated at the OS level. A malicious local process may be able to issue requests with `confirmed: true`; confirmation is an API flag, not proof of a physical click. Do not expose port 8000 to LAN/Internet.
- The public-host DNS check is a best-effort SSRF barrier, not DNS pinning or a hardened network sandbox. Redirects/subresource hosts are restricted, but no untrusted browser is perfectly isolated.
- A confirmation cannot guarantee a click is harmless on a changing website or application. Use a non-privileged account and avoid financial/irreversible actions.
- Generated code can be malicious despite basic string scanning and syntax checks. Review it and run tests in an isolated environment before opening in a browser with sensitive accounts.
- External account credentials, private audio, face samples and remote-device tokens are not bundled in the ZIP. Users must configure integrations after extraction.
- HORIZON's existing offline AES-GCM transfer is not a secure live-sync protocol. Do not expose any unauthenticated transport.
- Software-only test results do not establish Windows accessibility, real camera, microphone, Ollama inference, Playwright browser install or physical MQTT operation.
