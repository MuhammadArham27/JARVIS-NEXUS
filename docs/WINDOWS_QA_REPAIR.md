# Windows QA repair

Overlay only; does not change package.json, package-lock.json, production data, models, or environment files. Keep JARVIS closed during installation. Back up overwritten files.

Corrects reduced-motion startup overlay and narrow CPython 3.12 Windows loopback socketpair permission in diagnostic sandbox. The managed pytest suite is explicit; any additional legacy Python scripts in tests/ are reported under a separate FAIL migration gate and are not executed until reviewed. No old scripts are deleted. Per-run logs and newly generated test artifacts are saved to reports/diagnostics/run-*/. The 85% line coverage and complete HTTP route/protocol gates remain enabled.

Local Linux regression results: 98 individual tests passed, zero individual failures, 40.52% backend line coverage, 56 of 487 HTTP operations exercised. Overall gate FAIL. Windows socketpair, Playwright, mypy, Ruff and Bandit require rerun; the changes are not a verified Windows pass. Other lint/security findings are outstanding.
