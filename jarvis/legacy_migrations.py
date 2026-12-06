"""Reviewed legacy-source identities and migrated test result validation."""
import hashlib
import re
from pathlib import Path

BACKEND_CASES = {'test_apex_smoke.py': 'defbb6b1dd96162569dc041c03eaf9646bd34c0cabbbea0b132e361e108c697e', 'test_completion_bundle_tls.py': '4bd66f9a6e8163e31af9ec077db290d088c45533bd8eef68a8659a7a2115d38c', 'test_completion_plus_smoke.py': 'd8b4a322b38acb53b8aba3ab88b9be481b47fe7f2b8b4bec27ff8aa205dcd6ff', 'test_completion_smoke.py': '876ab6b9137192a2e3e9d6b83db34997179421cfaca582ccc0e1d670db067813', 'test_completion_tls.py': 'f58d9b88ad49f4897f49448a520e03b8aaa9bbb112e83e79479dd4212f76caaf', 'test_cosmos_smoke.py': '9c2d2448861fde5b3677447ba9307c76a9ed8f07c7b119ccd1da513925392060', 'test_eclipse_smoke.py': '15d168ff9e26c3f84f0104ebce0d8d9623d9e5c6ae525de9f5e0640e64ca028f', 'test_horizon_smoke.py': '8a664b03860807d024d8de5e7db4dfda2d4efc6950232cc86a681e0568ceefaf', 'test_infinity_core_smoke.py': '3dfb4bf4ead350ff481c05a9defb2b2d802556136ac3c88cddc3fe9de315ed3c', 'test_infinity_core_smoke_backup.py': 'a23cf50122a08da228c9943b5f7fd920d148d7840fbc81a392e6f6d3dbc0e3da', 'test_nebula_smoke.py': '0c3af70b19e98f86d0e45c4c2283d1e33715c1f0df22f70b264168c23c402dd7', 'test_nebula_smoke_backup.py': 'd9b9b73b7b251dfd9baf3cbbcfc1b73e3967c07fd5e3040e2908f53d65493d09', 'test_prime_smoke.py': 'd5357b9edb53fe5fb9efb4a903844bf9b1adec75b92c3c3a65cb54be12f24d9d', 'test_quantum_smoke.py': '9018cb3855a0897882519abacb2cdf50ea2c31f8899da8ae534fcfa19adc71b8', 'test_singularity_smoke.py': '39073bda984ed93c59f28f8156c3de318b4aa53248abfac9be38fe54a6762e5f', 'test_titan_smoke.py': 'b177c96732850e83e5ff0dec580f87e7b537ad18e13e736d1ec46affc68948a0', 'test_v19_integrations.py': 'a2ac07dd4b11b9cf77537e53fa34fa583e225deb5380e1432b99608dd6eba849', 'v6_reg_test_nexus_advanced.py': '1e6a0507e1f987a8bb4502267ab76f8182f8743a9dea751c2700cd5c1cf92483'}
BROWSER_CASES = {'test_apex_browser.py': 'a2c7a6db9bd53b2ab87532c6a2c435f733a91eb87b3f8c1f1f6310d21cf8b8e5', 'test_completion_browser.py': '5103d7204ede2f860111f4fff574769b581f969206ddfae565d604dcc496d4f2', 'test_completion_plus_browser.py': '7fb4358f4b4a4a9bbd6f622cb1c57d07694f4db160540e7c7114809125562599', 'test_eclipse_browser.py': 'be832d2eaf9e21f526b8f9fd30c2fbffd7d9bdc7da6f207085186b40f6fe1e5d', 'test_horizon_browser.py': 'b0df56ac25decb3a23ae4088024b43b606d339395a6cd9b87db537bb0d41e95a', 'test_infinity_core_browser.py': '77b13f19dd8246639eaf5ded4576b10661d04b2c9b427064ef561df20fa52a5a', 'test_nebula_browser.py': '19edf159de07ad0cfaa5cc35952c4401e85ec821de7ccefa46bb828ab984dcb4', 'test_prime_ui.py': 'ed6fddf03809d5a2c4c286bc8a56c54d1cdc2ce6e8dd4498f0c69530ff2e4b44', 'test_showcase_browser.py': '1ed646491f3afd56f0cdb3c3a8e66b5f484b547f43f1cc1ce00af6f85b8f0bc8', 'test_titan_browser.py': '6908822a0a9e43a026c638909d1c00a26f7419b8880e80ed69b7de9883f4a506'}
TOOL_CASES = ['test_completion_bundle_tls.py', 'test_completion_plus_smoke.py', 'test_completion_smoke.py', 'test_completion_tls.py', 'test_v19_integrations.py']

def original_matches(root: Path, name: str, expected: str) -> bool:
    original = root / "tests" / name
    return original.is_file() and hashlib.sha256(original.read_text(encoding="utf-8").encode("utf-8")).hexdigest() == expected


def junit_passed(path: Path) -> bool:
    # Pytest generates this local XML; inspect the bounded suite attributes.
    if not path.is_file():
        return False
    tags = re.findall(r"<testsuite\b[^>]*>", path.read_text(encoding="utf-8"))
    if not tags:
        return False
    totals = {key: 0 for key in ("tests", "failures", "errors", "skipped")}
    for tag in tags:
        for key in totals:
            match = re.search(r'\b' + key + r'="(\d+)"', tag)
            if not match:
                return False
            totals[key] += int(match.group(1))
    return totals["tests"] > 0 and not any(totals[key] for key in ("failures", "errors", "skipped"))


def browser_passes(report: dict) -> set[str]:
    observed: dict[str, list[bool]] = {}

    def visit(suite):
        for spec in suite.get("specs", []):
            name = spec.get("title", "")
            if name not in BROWSER_CASES:
                continue
            tests = spec.get("tests", [])
            valid = len(tests) == 1
            if valid:
                test = tests[0]
                results = test.get("results", [])
                valid = (test.get("expectedStatus") == "passed" and
                         test.get("status") == "expected" and len(results) == 1 and
                         results[0].get("status") == "passed")
            observed.setdefault(name, []).append(valid)
        for child in suite.get("suites", []):
            visit(child)

    for suite in report.get("suites", []):
        visit(suite)
    return {name for name, passes in observed.items() if passes == [True]}
