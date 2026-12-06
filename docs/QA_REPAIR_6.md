# QA repair 6 — completion, signed releases and conservative lint cleanup

Apply after QA repair 5. Preserve all existing data, models, environment files, dependencies and legacy test scripts.

## Changes
- WAV inspection rejects malformed input with a controlled validation error instead of an uncaught parser exception.
- Encrypted memory/preferences import uses the same preference-value checks as local preference editing. Rejects empty/whitespace-only legacy memory records. Preference database connections close on context exit.
- Signed manifests missing required fields are rejected as invalid. Windows reserved filenames, trailing dots/spaces, forbidden characters, case-insensitive duplicate archive paths and case-insensitive private path components are rejected.
- Added 19 managed regression cases for local audio, encrypted export/import and conflict handling, invalid preferences, static packaging, advisory challenge consent/expiry, signed release validation and rollback, and workflow session gating.
- Applied 65 exact standard-library import formatting suggestions and 11 equivalent regex flag changes from the uploaded Round 6 Ruff report. No lint rules disabled, no blanket unused-import removal, no unsafe fixes.
- Legacy scripts remain intact and pending full migration. Tests use synthetic files, keys and passphrases. No real hardware, account, network or desktop action was used.

## Actual isolated Linux verification
- 186 passed; 0 failures; 0 errors; 0 skipped.
- Coverage: 57.28% (5932/10357 statements).
- HTTP operations exercised: 189/487.
- All 46 modified Python files parsed successfully.
- Overall gate FAIL: coverage below 85%, route coverage below 100%.
- Ruff, Mypy and Bandit executables unavailable in this isolated environment. The 76 edits are proposed source corrections, not a measured new lint count. Windows verification is required.
- Frontend source unchanged. Prior Windows browser results are not a substitute for retesting.
- Signed-update tests use synthetic trusted keys and a synthetic installation; no real installation or publisher verification was attempted. The updater is not certified secure. The remaining Bandit and NPM findings, protocol and legacy migration gates remain unresolved.
