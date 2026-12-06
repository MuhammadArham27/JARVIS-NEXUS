# Windows QA repair 2

Install on top of JARVIS_WINDOWS_QA_REPAIR.zip. This is an overlay, not a full installation.

- Fix the SQLite URI handling in the diagnostic audit hook. File URIs must resolve inside the sandbox; remote authorities, VFS changes, shared cache, duplicate or unknown options, and external paths remain blocked.
- Record actual routed ASGI scopes instead of attempting to match each top-level router (important for lazy FastAPI router inclusion).
- Preserve the original pytest failure exit code; the hard route gate still fails if operations are uncovered.
- Add six SQLite URI regression tests.
- Split the long UI navigation test into individual group tests and a keyboard/diagnostic-dialog test; retain all existing controls and strengthen view checks. Wait for the genuine startup dialog to close. Drain requests during browser teardown without removing API interception. Save separate mock and real browser artifacts.
- Target the 38 reported JavaScript lint findings without disabling rules. Remove dead bindings, fix optional FaceDetector lookup, give meaningful fallback states, retain speech utterance lifetime and report unverified logout.

Local validation: 104 individual backend tests passed in an isolated Linux environment (Python 3.13.5). Coverage measured 40.5153%, 56/487 HTTP routes exercised. Overall FAIL; thresholds not changed. All modified Python and JavaScript files passed syntax checks. Ruff, Mypy, Bandit, ESLint, Vitest and Playwright not verified here for this patch. Windows-specific coverage reporting and UI behavior require a new Windows run. No legacy tests removed; 42 original standalone scripts still require migration. Remaining NPM advisories are not fixed by this overlay. Do not replace package.json or package-lock.json. No production data or credentials included.
