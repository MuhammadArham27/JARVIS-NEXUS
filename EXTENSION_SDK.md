# Singularity v6 declarative extension SDK

This SDK accepts **JSON manifests only**, not runnable Python, JavaScript, PowerShell, executable files, unknown remote plugins, or privileged code. Extension files can be inspected under `extensions/*.json` and enumerated in **Aegis Command → Safe extension packs**.

Example:

```json
{
  "schema_version": 1,
  "name": "My Focus Routine",
  "description": "Open a safe app and wait briefly",
  "steps": [
    {"action": "open_app", "app": "notepad"},
    {"action": "wait", "seconds": 1}
  ]
}
```

The manifest supports at most **eight** explicitly allowlisted steps validated by `backend.nexus_omega.validate_steps`: `open_app` with an approved app name, `open_website` with a normal HTTP(S) URL, `search_files` with a bounded query, `hotkey` with an allowlisted shortcut, `screenshot`, and `wait` (0–5 seconds). To run an extension, manually inspect its manifest, add the corresponding steps in **Omega Lab**, review them again and confirm. **Scanning or installing a JSON manifest never runs it.**

To add a new capability, implement a new Python service with input validation and explicit permission/confirmation gates, expose a FastAPI route, provide a visible Electron UI control, and add unit and integration tests. Never load untrusted code or call `subprocess(shell=True)` from extension manifests.
