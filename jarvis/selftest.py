"""Fixed-command, isolated diagnostic runner. No production DB or private config is copied."""
from __future__ import annotations

import argparse
import hashlib
import html
import json
import logging
import os
import re
import shutil
import socket
import subprocess  # nosec B404
import sys
import tempfile
import time
import traceback
from pathlib import Path

import psutil

from jarvis.legacy_migrations import (
    BACKEND_CASES,
    BROWSER_CASES,
    TOOL_CASES,
    browser_passes,
    junit_passed,
    original_matches,
)

logger = logging.getLogger(__name__)

ROOT=Path(__file__).resolve().parent.parent
MANAGED_TESTS=(
    "test_backend.py", "test_core_foundation.py", "test_expansion.py",
    "test_master_completion.py", "test_qa_regressions.py",
    "test_windows_isolation.py", "test_local_workflows_qa.py", "test_legacy_workflows_qa.py",
    "test_local_security_qa.py", "test_completion_updates_qa.py", "test_relay_and_omega_qa.py",
    "test_local_read_contracts_qa.py", "test_bulk_functional_qa.py", "test_protocol_qa.py",
    "test_final_security_qa.py",
    "test_release_remaining_qa.py",
    "test_release_quality_qa.py",
)
# Only originals with fully migrated assertions and the reviewed content hash
# may be counted as migrated. A changed original stays pending review.
MIGRATED_LEGACY = {"test_horizon_network_mock.py": "900c8707d3a744c5c425105860c5fcb8f76396cc2718d7eb1b08a95ba1741738",
                   "v6_reg_test_nexus_omega.py": "530e57f43661e02fa2d3fcd1c0d9c3bddcc5e1c186dde42bf8f28dbaa8cf40ec",
                   "v6_reg_test_nexus_infinity_api.py": "512307c359304bbcd54b1c59fe90859b1a378d8cffe5c985d2db73d949d82047",
                   "test_showcase_smoke.py": "49085e2ac2c8601a7c97a723a87c8db531189eae5f4715cda7925932ec1027a9",
                   "v6_reg_test_nexus_ultimate.py": "f04102a2509cb6366b20046f7251917d29e8bac31544ef34e9003960fcbc7986",
                   "test_quantum_extended.py": "dfdf7bae3f8389044632b690a06b902800ab6c04873ef5893835b09b21716017"}
HARDWARE=[
 {"name":name,"status":"NOT-VERIFIABLE","suggested_fix":steps}
 for name,steps in [
 ("Microphone/Vosk","Run the original consent-gated Windows microphone diagnostic with a local Vosk model."),
 ("Camera/MediaPipe","Run the original consent-gated camera diagnostic on the Windows PC."),
 ("Serial/MQTT","Connect an authorized device and use the existing opt-in device diagnostics."),
 ("Ollama inference","Start Ollama, install the intended local model, and explicitly test a synthetic prompt."),
 ("SMTP/IMAP","Use a dedicated test mailbox with explicit consent; never put credentials in reports."),
 ("Phone LAN/HTTPS","Use an authorized device on a trusted LAN; verify pairing and queue-only operation."),
 ("Windows native desktop, tray, overlay, Hello","Verify on the target Windows installation with explicit consent.")
 ]]
def copy_tree(source,dest,extensions):
    if not source.is_dir():raise RuntimeError(f"Missing required source directory: {source.name}")
    excluded={"__pycache__","node_modules","data","dist","build","build-electron","coverage","reports","_archive"}
    for folder,dirs,files in os.walk(source,followlinks=False):
        folder=Path(folder)
        dirs[:]=[n for n in dirs if not n.startswith(".") and n not in excluded
                 and not (folder/n).is_symlink() and not (hasattr(folder/n,"is_junction") and (folder/n).is_junction())]
        for name in files:
            path=folder/name
            if name.startswith(".") or path.is_symlink() or path.suffix.lower() not in extensions:continue
            relative=path.relative_to(source)
            out=dest/relative;out.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,out)

def free_port():
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1",0));return sock.getsockname()[1]

def dependency_report():
    return {"python":sys.version.split()[0],"node":bool(shutil.which("node")),
            "npm":bool(shutil.which("npm")),"ffmpeg":bool(shutil.which("ffmpeg")),
            "ollama_executable":bool(shutil.which("ollama")),
            "ollama_models":"NOT-VERIFIABLE — live service not queried",
            "optional_packages":{k:__import__("importlib.util",fromlist=["find_spec"]).find_spec(k) is not None
                                 for k in ("pytest","pytest_cov","ruff","mypy","bandit","httpx","fastapi","cryptography")}}

def safe_env(temp,port):
    # Allow only operating-system and executable lookup settings, no application credentials.
    keep={"PATH","PATHEXT","SYSTEMROOT","WINDIR","COMSPEC","SYSTEMDRIVE","PROCESSOR_ARCHITECTURE","NUMBER_OF_PROCESSORS","LANG","LC_ALL"}
    env={k:v for k,v in os.environ.items() if k.upper() in keep}
    home=temp/"home";home.mkdir()
    workspace=home/"Documents"/"JARVIS_WORKSPACE";workspace.mkdir(parents=True)
    for folder in ("Desktop","Downloads"): (home/folder).mkdir()
    for folder in ("AppData/Roaming","AppData/Local","tmp"): (home/folder).mkdir(parents=True)
    env.update({"HOME":str(home),"USERPROFILE":str(home),"APPDATA":str(home/"AppData/Roaming"),
      "LOCALAPPDATA":str(home/"AppData/Local"),"TEMP":str(home/"tmp"),"TMP":str(home/"tmp"),"TMPDIR":str(home/"tmp"),
      "PYTHONPATH":str(temp),"PYTHONNOUSERSITE":"1","PYTHONDONTWRITEBYTECODE":"1",
      "PYTEST_DISABLE_PLUGIN_AUTOLOAD":"1","JARVIS_TEST_ROOT":str(temp),
      "JARVIS_TEST_PORT":str(port),"JARVIS_WORKSPACE":str(workspace),"AI_MODE":"local",
      "OLLAMA_URL":"http://127.0.0.1:1","JARVIS_ALLOW_DESKTOP_ACTIONS":"0",
      "JARVIS_PRO_STRICT_AUTH":"0","COVERAGE_FILE":str(temp/".coverage"),
      "NO_PROXY":"127.0.0.1,localhost","CI":"true"})
    return env

def atomic_json(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    # A unique staging file avoids collisions between concurrent report writers.
    # Windows readers and sync clients can temporarily deny an atomic replacement.
    payload=json.dumps(value,indent=2,ensure_ascii=False)
    fd,filename=tempfile.mkstemp(prefix=path.name+".",suffix=".tmp",dir=path.parent)
    tmp=Path(filename)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as handle:
            handle.write(payload)
        for attempt in range(8):
            try:
                tmp.replace(path)
                return
            except PermissionError:
                if attempt==7:
                    raise
                time.sleep(min(0.1*2**attempt,1.0))
    finally:
        tmp.unlink(missing_ok=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--report-dir",type=Path,default=ROOT/"reports")
    parser.add_argument("--backend-only",action="store_true",help="Run backend diagnostics only; full gate remains PARTIAL.")
    parser.add_argument("--audit-npm",action="store_true",help="Opt in to querying public npm security advisories with package metadata only.")
    parser.add_argument(
        "--ci", action="store_true",
        help="Verify automated CI without claiming hardware certification."
    )
    args=parser.parse_args()

    if args.ci and args.backend_only:
        parser.error("--ci requires the full automated suite.")
    report_dir=args.report_dir.resolve()
    # Caller is local CLI; API uses a fixed report destination, not a user-provided path.
    report_dir.mkdir(parents=True,exist_ok=True)
    diagnostic_root=report_dir/"diagnostics"
    diagnostic_root.mkdir(exist_ok=True)
    run_dir=Path(tempfile.mkdtemp(prefix="run-",dir=diagnostic_root))
    progress=report_dir/"SELFTEST_PROGRESS.json"
    steps=[]
    total=(9 if args.backend_only else 15)+int(args.audit_npm)+len(BACKEND_CASES)
    report={"status":"PARTIAL","stage":"Preparing disposable source copy","running":True,
            "completed_stages":0,"total_stages":total,"dependency_checks":dependency_report(),
            "stages":steps,"hardware":HARDWARE,"route_coverage":None,"backend_line_coverage":None,
            "diagnostic_directory":str(run_dir.relative_to(report_dir))}
    def publish():atomic_json(progress,report)
    def stage(name,cmd,cwd,env,timeout=240):
        report["stage"]=name;publish();print(f"=== {name} ===",flush=True)
        try:
            # Raw logs remain in the disposable directory, never in production reports.
            stage_log = run_dir / f"stage_{len(steps)+1:02}.txt"
            with stage_log.open("wb") as handle:
                process = subprocess.Popen(  # nosec B603
                    cmd, cwd=cwd, env=env,
                    stdout=handle, stderr=subprocess.STDOUT
                )
                try:
                    code = process.wait(timeout=timeout)
                except subprocess.TimeoutExpired:
                    try:
                        children = psutil.Process(
                            process.pid
                        ).children(recursive=True)
                    except psutil.NoSuchProcess:
                        children = []

                    try:
                        for child in reversed(children):
                            try:
                                child.kill()
                            except psutil.NoSuchProcess:
                                continue
                    finally:
                        if process.poll() is None:
                            process.kill()
                        process.wait(timeout=10)

                    _, alive = psutil.wait_procs(
                        children, timeout=10
                    )

                    if alive:
                        raise RuntimeError(
                            "Diagnostic child processes did not terminate."
                        )

                    raise

            output = stage_log.read_text(
                encoding="utf-8", errors="replace"
            )
            # Only include bounded test counts and exit codes. Avoid accidental secrets in tracebacks.
            counts=re.findall(r"(?<!:)\b\d+\s+(?:passed|failed|errors?|warnings?|skipped|xfailed)\b",output,re.IGNORECASE)
            steps.append({"name":name,"status":"PASS" if code==0 else "FAIL","exit_code":code,
                          "summary":", ".join(dict.fromkeys(counts))[:500],
                          "suggested_fix":"" if code==0 else "Run the named tool in the isolated diagnostics environment; inspect the failing test or lint rule."})
            print(f"{name}: exit {code}",flush=True)
        except (OSError,subprocess.TimeoutExpired) as exc:
            (run_dir/f"stage_{len(steps)+1:02}_error.txt").write_text(str(exc),encoding="utf-8")
            steps.append({"name":name,"status":"FAIL","exit_code":None,"summary":type(exc).__name__,
                          "suggested_fix":"Install the declared test dependencies or investigate the timeout."})
        report["completed_stages"]=len(steps);publish()
    migration_results = {}
    legacy = []
    migrated = []
    try:
        with tempfile.TemporaryDirectory(prefix="jarvis-nexus-qa-") as tmp:
            temp=Path(tmp).resolve()
            (temp/".jarvis-test-sandbox").write_text("synthetic diagnostic only")
            for name in ("backend","jarvis","tests"):
                copy_tree(ROOT/name,temp/name,{".py"})
            (temp/"models"/"vosk-model-small-en-us-0.15").mkdir(parents=True)
            (temp/"data").mkdir()
            for name in ("pytest.ini","pyproject.toml"):
                if (ROOT/name).is_file():shutil.copy2(ROOT/name,temp/name)
            port=free_port();env=safe_env(temp,port)
            py=sys.executable
            # Older releases shipped standalone scripts with import-time actions and
            # SystemExit. They must be reviewed and migrated before being run in pytest.
            # Keep the files intact, and fail a separate gate rather than silently skip.
            missing=[name for name in MANAGED_TESTS if not (temp/"tests"/name).is_file()]
            legacy = []
            migrated = []
            for f in sorted((temp/"tests").rglob("*.py")):
                relative = f.relative_to(temp/"tests").as_posix()
                if f.name in {"conftest.py","__init__.py"} or relative in MANAGED_TESTS:
                    continue
                if relative in {"legacy_migrated/" + name for name in (*BACKEND_CASES, "tls_fixture.py")}:
                    continue
                expected_hash = MIGRATED_LEGACY.get(relative)
                if expected_hash and hashlib.sha256(f.read_text(encoding="utf-8").encode("utf-8")).hexdigest() == expected_hash:
                    migrated.append(str(f.relative_to(temp)))
                else:
                    legacy.append(str(f.relative_to(temp)))
            # Fully migrated originals remain available for provenance and are
            # hash checked, not imported or executed.
            for name, expected_hash in MIGRATED_LEGACY.items():
                original = ROOT / "_archive" / "legacy-tests" / name
                if original.is_file():
                    marker = "_archive/legacy-tests/" + name
                    if hashlib.sha256(original.read_text(encoding="utf-8").encode("utf-8")).hexdigest() == expected_hash:
                        migrated.append(marker)
                    else:
                        legacy.append(marker)
                elif not (temp / "tests" / name).is_file():
                    legacy.append("Missing legacy original: " + name)
            report["legacy_tests_migrated"]=migrated
            report["legacy_tests_pending_review"]=legacy
            report["missing_managed_tests"]=missing
            if missing:raise RuntimeError("Missing required managed tests: "+", ".join(missing))
            # A reviewed legacy test verifies the actual public feature catalog
            # and its UI assets. No user files or node_modules are copied here.
            (temp / "desktop").mkdir(exist_ok=True)
            for filename in ("feature-catalog.json", "index.html", "hud.js", "feature-showcase.js", "feature-showcase.css"):
                shutil.copy2(ROOT / "desktop" / filename, temp / "desktop" / filename)
            stage("Backend pytest + coverage + route gate",
                  [py,"-m","pytest","-p","pytest_cov",*[f"tests/{name}" for name in MANAGED_TESTS],"--basetemp",str(temp/"pytest-tmp"),"--log-file",str(temp/"pytest.log"),
                   "--cov=backend","--cov-report=json:coverage.json","--cov-report=html:coverage",
                   "--cov-fail-under=85","--junitxml=pytest-results.xml","-q"],temp,env,420)
            for file,key in [("route-results.json","route_coverage"),("coverage.json","coverage")]:
                if (temp/file).is_file():
                    raw=json.loads((temp/file).read_text(encoding="utf-8"))
                    if key=="coverage":
                        report["backend_line_coverage"]=raw.get("totals",{}).get("percent_covered")
                    else:report[key]=raw
            if (temp/"openapi-snapshot.json").is_file():
                # Synthetic OpenAPI contains source schemas, not private runtime data.
                shutil.copy2(temp/"openapi-snapshot.json",report_dir/"OPENAPI.json")
            if (temp/"coverage").is_dir():
                target=report_dir/"coverage"
                shutil.copytree(temp/"coverage",target,dirs_exist_ok=True)
            for artifact in ("route-results.json","coverage.json","openapi-snapshot.json","pytest-results.xml","pytest.log"):
                if (temp/artifact).is_file():shutil.copy2(temp/artifact,run_dir/artifact)
            if (temp/"openapi-snapshot.json").is_file():
                stage("OpenAPI contract audit (schema only)",
                      [py,"-m","jarvis.contract_audit",str(temp/"openapi-snapshot.json"),str(temp/"contract-results.json")],temp,env)
                if (temp/"contract-results.json").is_file():
                    shutil.copy2(temp/"contract-results.json",run_dir/"contract-results.json")
                    contract=json.loads((temp/"contract-results.json").read_text(encoding="utf-8"))
                    report["contract_audit"]={k:v for k,v in contract.items() if k!="operations"}
            else:
                steps.append({"name":"OpenAPI contract audit (schema only)","status":"FAIL","summary":"No fresh OpenAPI snapshot."})
            # Separate pristine synthetic state and separate accounting.
            request_root=temp/"request-contracts"
            request_root.mkdir()
            (request_root/".jarvis-test-sandbox").write_text("synthetic request diagnostics")
            for name in ("backend","jarvis"):
                copy_tree(ROOT/name,request_root/name,{".py"})
            (request_root/"data").mkdir()
            (request_root/"models"/"vosk-model-small-en-us-0.15").mkdir(parents=True)
            request_env=safe_env(request_root,free_port())
            stage("Malformed JSON rejection (separate request contract gate)",
                  [py,"-m","jarvis.request_audit"],request_root,request_env,420)
            report["stage"]="Collecting malformed JSON audit artifacts"
            if (request_root/"request-audit.json").is_file():
                shutil.copy2(request_root/"request-audit.json",run_dir/"request-audit.json")
                requests=json.loads((request_root/"request-audit.json").read_text(encoding="utf-8"))
                report["request_audit"]={k:v for k,v in requests.items() if k!="operations"}
            stage("Python dependency compatibility",[py,"-m","pip","check"],temp,env)
            # Optional registry audit never installs packages or runs lifecycle scripts.
            if args.audit_npm:
                audit_dir=temp/"npm-audit"
                audit_dir.mkdir()
                for filename in ("package.json","package-lock.json"):
                    shutil.copy2(ROOT/"desktop"/filename,audit_dir/filename)
                npm=shutil.which("npm")
                node_path=shutil.which("node")
                npm_cli=None
                if npm:
                    npm_path=Path(npm).resolve()
                    candidates=[npm_path.parent/"node_modules"/"npm"/"bin"/"npm-cli.js",npm_path]
                    if node_path:
                        candidates.append(Path(node_path).parent/"node_modules"/"npm"/"bin"/"npm-cli.js")
                    npm_cli=next((candidate for candidate in candidates if candidate.name=="npm-cli.js" and candidate.is_file()),None)
                if npm_cli is None or not node_path:
                    steps.append({"name":"NPM security audit","status":"FAIL","summary":"Cannot locate installed npm CLI."})
                else:
                    empty_user=audit_dir/"empty-user.npmrc"
                    empty_global=audit_dir/"empty-global.npmrc"
                    empty_user.touch()
                    empty_global.touch()
                    stage("NPM security audit",
                          [node_path,str(npm_cli),"audit","--json","--ignore-scripts",
                           "--registry=https://registry.npmjs.org","--userconfig="+str(empty_user),
                           "--globalconfig="+str(empty_global)],audit_dir,env,180)
                    raw_file=run_dir/f"stage_{len(steps):02}.txt"
                    if raw_file.is_file():
                        try:
                            npm_result=json.loads(raw_file.read_text(encoding="utf-8"))
                            report["npm_vulnerabilities"]=npm_result.get("metadata",{}).get("vulnerabilities")
                        except ValueError:
                            pass
            else:
                report["npm_audit"]="NOT-RUN — use --audit-npm to opt in."
            if not args.backend_only:
                # Read-only migrations of reviewed static UI assertions; legacy
                # originals remain intact and never execute.
                copy_tree(ROOT/"desktop",temp/"desktop",{".js",".cjs",".mjs",".css",".html",".json"})
                archive_source=ROOT/"_archive"/"legacy-tests"
                if archive_source.is_dir():
                    copy_tree(archive_source,temp/"legacy-originals",{".py"})
                report["total_stages"]+=1
                stage("Legacy static UI contract audit",
                      [py,"-m","jarvis.legacy_static_audit"],temp,env,180)
                static_file=temp/"legacy-static-results.json"
                if static_file.is_file():
                    shutil.copy2(static_file,run_dir/"legacy-static-results.json")
                    static_results=json.loads(static_file.read_text(encoding="utf-8"))
                    report["legacy_static_results"]=static_results
                    static_pass={row["original"] for row in static_results if row["status"]=="PASS"}
                    migrated_now=[name for name in legacy if Path(name).name in static_pass]
                    migrated.extend(migrated_now)
                    for name in sorted(static_pass):
                        archived=temp/"legacy-originals"/name
                        if archived.is_file() and not (temp/"tests"/name).is_file():
                            migrated.append("_archive/legacy-tests/"+name)
                    legacy=[name for name in legacy if name not in migrated_now]
                    report["legacy_tests_migrated"]=migrated
                    report["legacy_tests_pending_review"]=legacy
            # Each migrated script has a fresh process and synthetic database.
            # Never run an original standalone script or count a missing original as migrated.
            for name, expected in BACKEND_CASES.items():
                marker = str(Path("tests") / name)
                if not original_matches(ROOT, name, expected):
                    migration_results[name] = {"status": "FAIL", "reason": "Original missing or changed"}
                    if marker not in legacy:
                        legacy.append(marker)
                    continue
                source = ROOT / "tests" / "legacy_migrated"
                case_root = temp / "legacy-runtime" / Path(name).stem
                case_root.mkdir(parents=True)
                (case_root / ".jarvis-test-sandbox").write_text("synthetic legacy diagnostic only", encoding="utf-8")
                for folder in ("backend", "jarvis"):
                    copy_tree(ROOT / folder, case_root / folder, {".py"})
                (case_root / "data").mkdir()
                (case_root / "models" / "vosk-model-small-en-us-0.15").mkdir(parents=True)
                case_tests = case_root / "tests"
                case_tests.mkdir()
                if name in TOOL_CASES and (ROOT / "tools").is_dir():
                    copy_tree(ROOT / "tools", case_root / "tools", {".py"})
                for filename in (name, "conftest.py"):
                    shutil.copy2(source / filename, case_tests / filename)
                shutil.copy2(source / "tls_fixture.py", case_root / "legacy_tls_fixture.py")
                case_env = safe_env(case_root, free_port())
                if name in TOOL_CASES and (case_root / "tools").is_dir():
                    case_env["PYTHONPATH"] += os.pathsep + str(case_root / "tools")
                case_xml = case_root / "legacy.xml"
                stage("Legacy migrated: " + name,
                      [py, "-m", "pytest", str(case_tests / name), "--rootdir", str(case_root),
                       "-p", "no:cacheprovider", "--basetemp", str(case_root / "pytest-tmp"),
                       "--log-file", str(case_root / "pytest.log"), "--junitxml", str(case_xml), "-q"],
                      case_root, case_env, 180)
                verified = steps[-1]["status"] == "PASS" and junit_passed(case_xml)
                migration_results[name] = {"status": "PASS" if verified else "FAIL",
                                           "scope": "isolated synthetic backend workflow"}
                if case_xml.is_file():
                    shutil.copy2(case_xml, run_dir / ("legacy-" + Path(name).stem + ".xml"))
                if verified:
                    if marker in legacy:
                        legacy.remove(marker)
                    migrated.append(marker)
                else:
                    steps[-1]["status"] = "FAIL"
                    if marker not in legacy:
                        legacy.append(marker)
                report["legacy_tests_migrated"] = migrated
                report["legacy_tests_pending_review"] = legacy
                report["legacy_runtime_results"] = migration_results
                publish()
            stage("Ruff",[py,"-m","ruff","check","backend","jarvis","tests","--config",'lint.isort.known-first-party = ["tools"]'],temp,env)
            stage("Mypy",[py,"-m","mypy","backend","jarvis","--ignore-missing-imports","--cache-dir",str(temp/"mypy-cache")],temp,env)
            stage("Bandit",[py,"-m","bandit","-r","backend","jarvis","-q"],temp,env)
            stage("Python syntax",[py,"-m","compileall","-q","backend","jarvis","tests"],temp,env)
            # Require all named isolated protocol regression cases to pass.
            report["stage"]="Protocol coverage gate"
            route=report.get("route_coverage") or {}
            protocol_ok=(route.get("websocket_status")=="PASS" and route.get("phone_bridge_status")=="PASS")
            steps.append({"name":"WebSocket and phone functional coverage gate","status":"PASS" if protocol_ok else "FAIL",
                          "summary":("Isolated WebSocket and verified loopback HTTPS tests passed; physical integrations not verified." if protocol_ok else "Required protocol cases did not all pass."),
                          "suggested_fix":"" if protocol_ok else "Inspect protocol_results and the pytest log."})
            report["completed_stages"]=len(steps);publish()
            if not args.backend_only:
                # Frontend tooling is local, fixed commands, and runs in a copied UI source directory.
                copy_tree(ROOT/"desktop",temp/"desktop",{".js",".cjs",".mjs",".css",".html",".json",".png",".svg",".woff",".woff2",".ts"})
                desktop=temp/"desktop"
                env["PLAYWRIGHT_BROWSERS_PATH"]=str(ROOT/"desktop"/".qa-browser")
                # Reuse the installed toolchain only; never copy production browser profiles.
                deps=ROOT/"desktop"/"node_modules"
                if deps.is_dir():
                    # Copy rather than junction/symlink to prevent tests modifying the real tree.
                    for folder,dirs,files in os.walk(deps,followlinks=False):
                        for name in dirs+files:
                            entry=Path(folder)/name
                            if (entry.is_symlink() or (hasattr(entry,"is_junction") and entry.is_junction())) and not entry.resolve().is_relative_to(deps.resolve()):
                                raise RuntimeError("Dependency link outside installed node_modules")
                    shutil.copytree(deps,desktop/"node_modules",symlinks=False,dirs_exist_ok=True)
                node=shutil.which("node")
                if not node:raise RuntimeError("Node.js not installed")
                # Use direct Node entry points; avoid shell interpretation.
                stage("Frontend Vitest",[node,str(desktop/"node_modules/vitest/vitest.mjs"),"run"],desktop,env)
                stage("Frontend ESLint",[node,str(desktop/"node_modules/eslint/bin/eslint.js"),"."],desktop,env)
                stage("Frontend Playwright (mock API)",
                      [node,str(desktop/"node_modules/@playwright/test/cli.js"),"test","--project=mock"],desktop,env,420)
                if (desktop/"test-results").is_dir():
                    shutil.copytree(desktop/"test-results",run_dir/"frontend-mock",dirs_exist_ok=True)
                # Real backend runs in its own isolated Python subprocess; tests only route to its assigned port.
                report["total_stages"]=16+len(BACKEND_CASES)+int(args.audit_npm)
                report["stage"]="Starting isolated real API";publish()
                with (run_dir/"backend_startup.txt").open("w",encoding="utf-8") as backend_log:
                    proc=subprocess.Popen([py,"-m","jarvis.test_server"],cwd=temp,env=env,stdout=backend_log,stderr=subprocess.STDOUT)  # nosec B603
                try:
                    from backend.core.loopback import get_local
                    ready=False
                    for _ in range(60):
                        if proc.poll() is not None:break
                        try:
                            get_local(port, "/health", .5)
                            ready=True
                        except (OSError, ValueError):pass
                        if ready:break
                        time.sleep(.25)
                    if not ready:
                        steps.append({"name":"Frontend Playwright (isolated real API)","status":"FAIL","summary":"Test backend did not start.","suggested_fix":"Inspect import/dependency failures in backend tests."})
                    else:stage("Frontend Playwright (isolated real API)",
                               [node,str(desktop/"node_modules/@playwright/test/cli.js"),"test","--project=real"],desktop,env,420)
                finally:
                    proc.terminate()
                    try:proc.wait(timeout=10)
                    except subprocess.TimeoutExpired:proc.kill();proc.wait()
                if (desktop/"test-results").is_dir():
                    shutil.copytree(desktop/"test-results",run_dir/"frontend-real",dirs_exist_ok=True)
                    shutil.copytree(desktop/"test-results",report_dir/"frontend-results",dirs_exist_ok=True)
                # All legacy browser writes are mocked; the existing real-API
                # project remains a separate, unchanged release gate.
                stage("Legacy Chromium interaction audit (mock API)",
                      [node, str(desktop / "node_modules/@playwright/test/cli.js"), "test",
                       "--config", "playwright.legacy.config.js"], desktop, env, 1800)
                browser_report = desktop / "legacy-browser-results.json"
                passed_browser = set()
                if browser_report.is_file():
                    shutil.copy2(browser_report, run_dir / browser_report.name)
                    passed_browser = browser_passes(json.loads(browser_report.read_text(encoding="utf-8")))
                if (desktop / "legacy-test-results").is_dir():
                    shutil.copytree(desktop / "legacy-test-results", run_dir / "legacy-browser", dirs_exist_ok=True)
                for name, expected in BROWSER_CASES.items():
                    marker = str(Path("tests") / name)
                    verified = name in passed_browser and original_matches(ROOT, name, expected)
                    migration_results[name] = {"status": "PASS" if verified else "FAIL",
                                               "scope": "real Chromium, synthetic API"}
                    if verified:
                        if marker in legacy:
                            legacy.remove(marker)
                        migrated.append(marker)
                    elif marker not in legacy:
                        legacy.append(marker)
    except Exception as exc:
        logger.exception("Diagnostic infrastructure failed (%s)", type(exc).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), exc.__traceback__))
        (run_dir/"infrastructure_error.txt").write_text(type(exc).__name__,encoding="utf-8")
        # Record locations and numeric OS errors, not exception messages,
        # source lines, environment variables, or full filesystem paths.
        details={"type":type(exc).__name__,"stage":report.get("stage"),
                 "errno":getattr(exc,"errno",None),"winerror":getattr(exc,"winerror",None),
                 "frames":[{"file":Path(frame.filename).name,"function":frame.name,"line":frame.lineno}
                           for frame in traceback.extract_tb(exc.__traceback__)]}
        (run_dir/"infrastructure_error_details.json").write_text(
            json.dumps(details,indent=2),encoding="utf-8")
        steps.append({"name":"Diagnostic infrastructure","status":"FAIL","summary":type(exc).__name__,
                      "suggested_fix":"Check required files, dependencies and available temporary disk space."})
    for name in (*BACKEND_CASES, *BROWSER_CASES):
        if migration_results.get(name, {}).get("status") != "PASS":
            marker = str(Path("tests") / name)
            if marker not in legacy:
                legacy.append(marker)
    report["legacy_tests_migrated"] = sorted(set(migrated))
    report["legacy_tests_pending_review"] = sorted(set(legacy))
    report["legacy_runtime_results"] = migration_results
    atomic_json(run_dir / "legacy-runtime-results.json", migration_results)
    steps.append({"name": "Legacy standalone test migration gate",
                  "status": "FAIL" if legacy else "PASS",
                  "summary": f"{len(legacy)} scripts pending; {len(migrated)} original scripts verified",
                  "suggested_fix": "Inspect individual legacy runtime results." if legacy else ""})
    report["completed_stages"]=len(steps)
    report["total_stages"]=len(steps)
    report["running"]=False;report["stage"]="Finished"
    report["status"]="FAIL" if any(s["status"]=="FAIL" for s in steps) else "PARTIAL"

    required_stages = {
        "Backend pytest + coverage + route gate",
        "OpenAPI contract audit (schema only)",
        "Malformed JSON rejection (separate request contract gate)",
        "Python dependency compatibility",
        "Legacy static UI contract audit",
        "Ruff",
        "Mypy",
        "Bandit",
        "Python syntax",
        "WebSocket and phone functional coverage gate",
        "Frontend Vitest",
        "Frontend ESLint",
        "Frontend Playwright (mock API)",
        "Frontend Playwright (isolated real API)",
        "Legacy Chromium interaction audit (mock API)",
        "Legacy standalone test migration gate",
    }

    required_stages.update(
        "Legacy migrated: " + case for case in BACKEND_CASES
    )

    completed = {step["name"] for step in steps}

    automated_ok = (
        required_stages.issubset(completed)
        and all(step["status"] == "PASS" for step in steps)
        and report.get("missing_managed_tests") == []
        and report.get("legacy_tests_pending_review") == []
    )

    report["automated_ci_status"] = (
        "NOT-RUN" if args.backend_only
        else "PASS" if automated_ok else "FAIL"
    )
    # A full PASS is impossible until the outstanding suite requirements are implemented.
    report["limitations"]=["Schema audit is not functional testing. No full per-route happy-path and negative matrix yet.",
      "No complete Electron IPC, visual baseline, accessibility or performance gate yet.",
      "Hardware checks are excluded from this automated run.",
      "Mutation, fuzzing beyond malformed JSON, soak/load, and full migration gates remain incomplete.",
      "npm audit requires explicit opt-in; registry advisories are not runtime proof."]
    publish()
    atomic_json(report_dir/"TEST_REPORT.json",report)
    md="# JARVIS NEXUS test report\n\n"+f"Overall: **{report['status']}**\n\n"
    md+=f"HTTP routes exercised: {((report.get('route_coverage') or {}).get('http_routes_exercised','not measured'))} / {((report.get('route_coverage') or {}).get('http_schema_total','not measured'))}\n\n"
    md+=f"Backend line coverage: {report['backend_line_coverage'] if report['backend_line_coverage'] is not None else 'not measured'}\n\n"
    for key,label in (("contract_audit","Published OpenAPI contracts"),("request_audit","Malformed JSON rejections")):
        result=report.get(key)
        if result:
            md+=f"{label}: {result['passed']} / {result['total']} passed (separate from functional coverage)\\n\\n"
    if report.get("npm_vulnerabilities") is not None:
        md+="NPM vulnerabilities: "+str(report["npm_vulnerabilities"])+"\\n\\n"
    md+="| Stage | Status | Summary |\\n|---|---|---|\\n"
    for s in steps:md+=f"| {s['name']} | {s['status']} | {s.get('summary','').replace('|','/')} |\n"
    md+="\n## Diagnostic logs\n"+str(run_dir.relative_to(report_dir))+"\n"
    if report.get("legacy_tests_migrated"):
        md+="\n## Legacy scripts with assertions migrated into managed tests\n"
        md+="\n".join("- `"+name+"`" for name in report["legacy_tests_migrated"])+"\n"
    if report.get("legacy_tests_pending_review"):
        md+="\n## Legacy scripts pending migration (not executed)\n"
        md+="\n".join("- `"+name+"`" for name in report["legacy_tests_pending_review"])+"\n"
    md+="\n## Hardware\n"
    for item in HARDWARE:md+=f"- {item['name']}: {item['status']} — {item['suggested_fix']}\n"
    md+="\n## Uncovered HTTP operations\n"
    for r in (report.get("route_coverage") or {}).get("uncovered",[]):md+=f"- `{r['method']} {r['path']}`\n"
    md+="\n## Limitations\n"+"\n".join("- "+s for s in report["limitations"])
    (report_dir/"TEST_REPORT.md").write_text(md,encoding="utf-8")
    (report_dir/"TEST_REPORT.html").write_text("<!doctype html><meta charset=utf-8><title>JARVIS diagnostic</title><style>body{font:16px system-ui;max-width:1000px;margin:40px auto;padding:20px;background:#0b1420;color:#dff}pre{white-space:pre-wrap}</style><h1>JARVIS NEXUS diagnostic</h1><pre>"+html.escape(md)+"</pre>",encoding="utf-8")
    for artifact in ("TEST_REPORT.json","TEST_REPORT.md","TEST_REPORT.html","SELFTEST_PROGRESS.json"):
        shutil.copy2(report_dir/artifact,run_dir/artifact)
    print(f"Detailed diagnostics: {run_dir}",flush=True)
    print(
        "Automated CI status:",
        report["automated_ci_status"],
        flush=True
    )

    if args.ci:
        return 0 if automated_ok else 1

    return 1 if report["status"]!="PASS" else 0

if __name__=="__main__":raise SystemExit(main())
