# JARVIS NEXUS — combined backend coverage QA

Cumulative source-only overlay for the existing JARVIS project, including all previous repair overlays and the complete new bulk functional suite. No need to install previous repair ZIPs again.

## Actual isolated backend verification
- 348 pytest cases passed (93 additional since the previous consolidated QA), zero failures/errors/skips.
- 8,868 / 10,364 backend statements covered: 85.5654% (required 85%).
- 487 / 487 documented HTTP method/path operations exercised; zero missing operations.
- Backend pytest + coverage + route gate exit 0.
- OpenAPI schema audit: 487 passed; malformed JSON rejection: 314 passed. These separate contract checks receive no functional coverage credit.

Scope: functional cases exercise local workflows and real file/database operations, validation, access/confirmation gates, and explicit simulated boundaries (AI, OCR, device actions, media processes, provider transports). Some routes are exercised by expected rejection tests. Route exercise is not proof of every scenario or an actual hardware test. No test thresholds, route tracking, isolation or security gates have been weakened.

## Run once
Close JARVIS and its backend. Extract ZIP to a temporary directory. With your existing project virtual environment, run `install_and_test.py --project <existing JARVIS folder> --output <new diagnostic ZIP> --audit-npm`.
Optional `--audit-npm` contacts the public npm advisory registry using package metadata; does not install packages. The installer validates every source digest, backs up changed files, skips identical files and runs all stages. It archives fresh diagnostics even on a nonzero release exit. Review reports before sharing. Your data, models, credentials, package manifests and existing dependencies are not replaced.

New test module: `overlay/tests/test_bulk_functional_qa.py`. The existing managed runner includes it. This package also retains prior cumulative repairs. `VERIFICATION.json`, `verification/backend-pytest.txt` and `verification/route-results.json` record this isolated run.

## Remaining release gates
Windows verification is still required. This Linux run did not verify frontend, npm, Ruff, Mypy or Bandit, and the shared environment pip check failed. On the previous Windows run those lint/security and npm findings remained; 39 legacy standalone scripts remain pending migration. Phone/voice protocol, actual device/desktop integrations, exhaustive per-route scenarios and load/mutation testing remain incomplete. The overall release result remains FAIL even though both backend coverage gates passed.
