# JARVIS NEXUS — QA repair 3

Apply after JARVIS_WINDOWS_QA_REPAIR_2.zip. Source-only repair; no dependency changes.
Close the running application before copying. Back up each existing overwritten file.
Do not remove original or legacy tests.

## Changes
- Fix literal LIKE search for percent, underscore and backslash, and use static SQL with closing read-only SQLite connections.
- Reject malformed JSON, non-object payloads and non-string requests in the phone handler with HTTP 400 instead of HTTP 500; unknown POST routes return 404.
- Replace fixed dynamic table-count SQL in Cosmos and Infinity Core with literal queries.
- Add 31 isolated regression cases for local approvals, rollback, file hashes, notifications, graph lifecycle, code inspection, literal search, phone handler and database counts.
- Register the new test module in the managed suite. Existing legacy migration gate remains a failing gate.

## Actual verification
Baseline Windows diagnostic from user: 104 passing tests, 40.51% coverage, 56/487 operations, all frontend stages passed.
Fresh isolated Linux Python 3.13.5 retest: 135 passing tests, 0 errors, 0 assertion failures, 0 skipped.
Backend statement coverage: 44.66% (4601/10303).
HTTP operations exercised: 83/487.
Exit 1: 85% coverage target remains unmet; route gate also remains unmet.
No coverage gates, protocol gates, security rules, or existing test assertions were relaxed.
Phone handler tests use in-memory requests; no real TLS/LAN/hardware verification.
Ruff, Mypy, Bandit and frontend retests not performed in this environment; Windows verification required.
42 legacy test scripts on the user's PC are not in the provided source archives and need review before migration.
NPM audit remains unresolved. This repair does not modify package.json or package-lock.json.
