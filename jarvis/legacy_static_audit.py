"""Migrated, read-only legacy HTML, routing and syntax contracts.

Do not import or execute any legacy script. Hash only the reviewed originals.
"""
from __future__ import annotations

import hashlib
import json
import re
import subprocess  # nosec B404
from html.parser import HTMLParser
from pathlib import Path

from backend.core.executables import node_syntax_env, resolve_executable

ROOT = Path(__file__).resolve().parent.parent

# SHA256 of newline-normalized, reviewed legacy source.
EXPECTED = {'test_cosmos_structure.py': '2cdc65f4ae6717f11f00d63fcf20745e43527f3394569061007b3902f9bbb93e', 'test_quantum_structure.py': 'ae244f3d3fd07691b0f38791780c119c26d9dd8f66001c8a63df092c8cbef4b4', 'test_apex_ui.py': '5ba270f37ac6f675b2682fc207d61b2b3fddde8a4a33bcdd33f745ebe40d3f82', 'test_eclipse_ui.py': 'f816116a595552ef0ecdc130576eb426ebbcfae14c76e3467eb0342a329bd252', 'test_horizon_ui.py': 'e95900991d497105644ae8c839dee3e6e14dac4912f9a1d07bd1b96349a0f49d', 'test_infinity_core_ui.py': '810901e72134e6b2e40ba1e89d7eb4f03af27b46c69738eba818959100007397', 'test_nebula_ui.py': 'c4b13da9d39b21b06cbff176e22c45e6e861bdd1acb61d18acaa04eab47c6244', 'test_titan_ui.py': 'cabb44c2ebb84c51f27ae18566950c1023ebed711911bfb5d44d95cbca5460f6'}

# Original assertion sets: filename, page family, expected views, action attribute,
# minimum controls, and the JavaScript files whose syntax was checked.
CASES = (
    ("test_cosmos_structure.py", "cosmos", ("cosmos", "cosmos-workshop", "cosmos-agents", "cosmos-trust"), "data-cx-action", 0, ("main.js","cosmos-ui.js","renderer.js","nexus-ui.js","quantum-ui.js")),
    ("test_quantum_structure.py", "quantum", ("quantum","quantum-lab","quantum-guard"), "data-q-action", 35, ("main.js","preload.cjs","quantum-ui.js","annotation.js","hud.js")),
    ("test_apex_ui.py", "apex", ("apex","apex-missions","apex-engineering","apex-vision","apex-guardian"), "data-apex-action", 20, ("ALL_JS",)),
    ("test_eclipse_ui.py", "eclipse", ("eclipse","eclipse-missions","eclipse-desktop","eclipse-theater","eclipse-guardian"), "data-ec-action", 28, ("ALL_JS","preload.cjs")),
    ("test_horizon_ui.py", "horizon", ("horizon","horizon-studio","horizon-devices","horizon-archive","horizon-lab"), "data-hz-action", 45, ("ALL_JS",)),
    ("test_infinity_core_ui.py", "infinity-core", ("infinity-core","infinity-missions","infinity-workspace","infinity-devices","infinity-guardian"), "data-ic-action", 0, ("ALL_JS",)),
    ("test_nebula_ui.py", "nebula", ("nebula","nebula-missions","nebula-tools","nebula-connect","nebula-guard"), "data-nb-action", 25, ("ALL_JS",)),
    ("test_titan_ui.py", "titan", ("titan","titan-mind","titan-engineering","titan-devices","titan-guardian"), "data-titan-action", 40, ("main.js","preload.cjs","hud.js","renderer.js","titan-ui.js","prime-ui.js","cosmos-ui.js")),
)


class Inspector(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.values: dict[str, list[str]] = {}

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for key, value in attrs:
            if value is not None:
                self.values.setdefault(key, []).append(value)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def main():
    desktop = ROOT / "desktop"
    markup = (desktop / "index.html").read_text(encoding="utf-8")
    hud = (desktop / "hud.js").read_text(encoding="utf-8")
    main_source = (ROOT / "backend" / "main.py").read_text(encoding="utf-8")
    parser = Inspector()
    parser.feed(markup)
    node = resolve_executable("node")
    syntax = {}
    result = []
    for filename, family, views, attribute, minimum, scripts in CASES:
        row = {"original": filename, "status": "FAIL"}
        try:
            original_path = ROOT / "tests" / filename
            if not original_path.is_file():
                original_path = ROOT / "legacy-originals" / filename
            original = original_path.read_text(encoding="utf-8")
            require(hashlib.sha256(original.encode("utf-8")).hexdigest() == EXPECTED[filename],
                    "Legacy source changed; review required.")
            ids = parser.values.get("id", [])
            require(len(ids) == len(set(ids)), "Duplicate HTML IDs.")
            for view in views:
                require(view in parser.values.get("data-view-link", []), "Missing navigation link: " + view)
                if family == "cosmos":
                    require("view-" + view in ids, "Missing view ID: " + view)
                else:
                    require(view in parser.values.get("data-view", []), "Missing view: " + view)
                if family not in {"cosmos", "quantum", "titan"}:
                    if family == "apex":
                        require(view == "apex" or repr(view) + ":" in hud, "Missing HUD view: " + view)
                    else:
                        require(view in hud, "Missing HUD view: " + view)
            if family == "titan":
                require("titan" in hud, "Missing TITAN HUD registration.")
            actions = parser.values.get(attribute, [])
            require(len(actions) >= minimum, "Missing legacy action controls.")
            js = (desktop / (family + "-ui.js")).read_text(encoding="utf-8")
            if family == "quantum":
                methods = set(re.findall(r"\basync\s+(\w+)\s*\(", js)) | set(re.findall(r"\n\s*(\w+)\s*\([^\)]*\)\s*\{", js))
                require(not set(actions) - methods, "Unwired QUANTUM controls.")
                require("/quantum-ui.js" in parser.values.get("src", []), "Missing QUANTUM script tag.")
            else:
                for action in set(actions):
                    require(re.search(r"\b(?:async\s+)?" + re.escape(action) + r"\s*\(", js),
                            "Missing action handler: " + action)
                for name in (family + ".css", family + "-ui.js"):
                    require((desktop / name).is_file() and name in markup, "Missing UI asset: " + name)
                    if family in {"cosmos", "nebula"}:
                        require("/" + name in markup, "Missing rooted UI asset: " + name)
                router = family.replace("-", "_") + "_router"
                require("app.include_router(" + router + ")" in main_source if family != "infinity-core" else router in main_source,
                        "Missing backend router.")
            if family == "cosmos":
                # The old literal prefix list was replaced by the universal /nexus/
                # origin guard. Require actual registered route families in fresh schema.
                schema = json.loads((ROOT / "openapi-snapshot.json").read_text(encoding="utf-8"))
                for group in ("cosmos", "quantum"):
                    require(any(path.startswith("/nexus/" + group + "/") for path in schema["paths"]),
                            "Missing API family: " + group)
                require("request.url.path.startswith(('/nexus/'" in main_source,
                        "Missing general NEXUS origin guard.")
                routes = (ROOT / "backend" / "nexus_cosmos_routes.py").read_text(encoding="utf-8")
                require(routes.count("@router.") >= 33, "COSMOS route inventory shrank.")
            if not node:
                raise ValueError("Node.js unavailable.")
            selected = set(scripts) - {"ALL_JS"}
            if "ALL_JS" in scripts:
                selected.update(path.name for path in desktop.glob("*.js"))
            for name in sorted(selected):
                if name not in syntax:
                    checked = subprocess.run([node, "--check", str(desktop / name)],  # nosec B603
                                             capture_output=True, text=True, timeout=15, check=False, env=node_syntax_env())
                    syntax[name] = checked.returncode == 0
                require(syntax[name], "JavaScript syntax failed: " + name)
            row.update(status="PASS", actions=len(actions), views=len(views))
        except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
            row["reason"] = str(exc)
        result.append(row)
        print(filename + ": " + row["status"] + (" — " + row["reason"] if "reason" in row else ""), flush=True)
    (ROOT / "legacy-static-results.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return int(any(row["status"] != "PASS" for row in result))


if __name__ == "__main__":
    raise SystemExit(main())
