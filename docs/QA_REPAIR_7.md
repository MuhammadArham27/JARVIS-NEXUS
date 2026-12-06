# QA repair 7
Windows round 7 baseline: 186 passed; 57.2656174568% backend coverage; 189/487 routes; Ruff 484 violations (311 fixable); Bandit 49 low, 3 medium, 0 high.
## Changes
- Reject non-ASCII pairing tokens before compare_digest to avoid malformed input crashing the handler.
- Expire encrypted notes on publish/status/pull and return defensive copies of envelopes.
- Reject non-string automation actions and boolean delays in blueprint validation.
- Ignore linked and non-regular declarative skill files.
- Add 26 managed cases covering relays, malformed inputs, Omega workflow lifecycle, Infinity graph/vault/snapshot/tools/skills, and mocked team and translation.
- Migrate the assertions of v6_reg_test_nexus_omega.py and v6_reg_test_nexus_infinity_api.py; preserve original scripts and use exact normalized-content hashes in the runner. The other 39 legacy scripts remain pending.
## Fresh isolated Linux result
- 212 tests; 0 failures; 0 errors; 0 skipped.
- 6110/10364 statements (58.95%); 200/487 HTTP operations.
- Exit 1: the 85% coverage and complete route requirements remain unmet.
- Windows verification not performed in this environment. Ruff, Mypy, Bandit and frontend were not re-run here.
- Three remaining medium Bandit findings from Windows are not suppressed: all-interface LAN listener, container /tmp mount, SQL-generation prompt. They still need security review; no finding is counted as fixed in this round. Protocol, dependency audit, full coverage and legacy migration gates remain incomplete.
- No runtime accounts, credentials, real device actions or data files included.
