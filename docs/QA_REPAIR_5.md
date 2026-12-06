# QA Repair 5
Baseline: Windows round 5, 152 passed, 50.05% line coverage, 132/487 HTTP operations, 554 Ruff findings, 56 Bandit findings.
Changes:
- Direct IPv4 loopback HTTP probes, bounded responses, no proxy use or automatic redirects. Used for APEX, Stable, showcase, and isolated QA backend readiness.
- Singularity rejects symbolic links before resolving selected paths and verifies the preview SHA-256 before moving Downloads files. This does not eliminate filesystem race conditions.
- Added 15 managed regression cases for synthetic local workflows and probe boundaries. Selected legacy assertions migrated, but neither original legacy script is fully migrated, so the 41-script pending gate remains.
- Fixed literal newline formatting in migrated-legacy report.
Fresh Linux isolated verification: 167 tests, 0 failures, 0 errors, 0 skipped; 53.60% statement coverage (5535/10327); 170/487 operations. Exit 1 due to coverage/route gate. No gate weakened.
Windows rerun required, including frontend real-API readiness, Ruff, Mypy and Bandit. Those linters are unavailable in the Linux environment. NPM, remaining legacy scripts, full protocol testing, coverage and hardware checks remain unresolved. The archive does not alter package manifests or user data.
