# QA Repair 4 — legacy migration and database query corrections

Install over QA Repair 3 only, with JARVIS stopped and a backup of each overwritten file.
No dependency, private configuration, runtime database, model or frontend files are included.

Changes:
- Migrate the complete assertion set of test_horizon_network_mock.py to an isolated managed test; original source remains in place. The runner recognizes only the SHA-256 of the reviewed original (normalized newlines), and keeps changed originals pending.
- Port selected legacy Apex, Eclipse, Cosmos, PRIME and TITAN regression scenarios to the managed suite. The original scripts remain pending full migration.
- PRIME milestone verification now restricts verified prerequisites to the same goal, with static parameterized SQL.
- TITAN uses fixed SQL statements for status and retention. Explicit cleanup counts and deletes records within one transaction, without its own automatic pre-cleanup. An earlier automatic expiry elsewhere can already have removed old rows.
- 17 new managed tests, including fully mocked website/model evaluation, cross-goal dependency rejection, and retention scope.

Fresh isolated Linux test results:
- 152 passed, 0 failures, 0 errors, 0 skipped.
- 50.06% statement coverage, 5160/10307 statements.
- 132/487 HTTP operations exercised.
- Overall FAIL: coverage and route gates unchanged; legacy migration, protocol and other release gates pending.
- All four changed Python files parsed successfully.
- No Ruff, Mypy, Bandit or Windows browser run in this environment. Windows revalidation required.
- An intermediate run reused synthetic state and had two fixture-related failures; a new disposable root produced the clean result above.
- 41 original legacy files remain pending full migration (including partial migrations). No originals deleted or run as standalone scripts.
