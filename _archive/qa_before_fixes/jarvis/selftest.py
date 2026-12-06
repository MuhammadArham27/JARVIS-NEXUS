"""Fixed-command, isolated diagnostic runner. No production DB or private config is copied."""
from __future__ import annotations
import argparse
import html
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import re

ROOT=Path(__file__).resolve().parent.parent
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
    tmp=path.with_suffix(".tmp")
    tmp.write_text(json.dumps(value,indent=2,ensure_ascii=False),encoding="utf-8")
    tmp.replace(path)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--report-dir",type=Path,default=ROOT/"reports")
    parser.add_argument("--backend-only",action="store_true",help="Run backend diagnostics only; full gate remains PARTIAL.")
    args=parser.parse_args()
    report_dir=args.report_dir.resolve()
    # Caller is local CLI; API uses a fixed report destination, not a user-provided path.
    report_dir.mkdir(parents=True,exist_ok=True)
    progress=report_dir/"SELFTEST_PROGRESS.json"
    steps=[]
    total=6 if args.backend_only else 10
    report={"status":"PARTIAL","stage":"Preparing disposable source copy","running":True,
            "completed_stages":0,"total_stages":total,"dependency_checks":dependency_report(),
            "stages":steps,"hardware":HARDWARE,"route_coverage":None,"backend_line_coverage":None}
    def publish():atomic_json(progress,report)
    def stage(name,cmd,cwd,env,timeout=240):
        report["stage"]=name;publish();print(f"=== {name} ===",flush=True)
        try:
            # Raw logs remain in the disposable directory, never in production reports.
            result=subprocess.run(cmd,cwd=cwd,env=env,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                                 timeout=timeout,text=True,encoding="utf-8",errors="replace")
            output=result.stdout
            code=result.returncode
            # Only include bounded test counts and exit codes. Avoid accidental secrets in tracebacks.
            counts=re.findall(r"\b\d+\s+(?:passed|failed|errors?|warnings?|skipped|xfailed)\b",output,re.I)
            steps.append({"name":name,"status":"PASS" if code==0 else "FAIL","exit_code":code,
                          "summary":", ".join(dict.fromkeys(counts))[:500],
                          "suggested_fix":"" if code==0 else "Run the named tool in the isolated diagnostics environment; inspect the failing test or lint rule."})
            print(f"{name}: exit {code}",flush=True)
        except (OSError,subprocess.TimeoutExpired) as exc:
            steps.append({"name":name,"status":"FAIL","exit_code":None,"summary":type(exc).__name__,
                          "suggested_fix":"Install the declared test dependencies or investigate the timeout."})
        report["completed_stages"]=len(steps);publish()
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
            stage("Backend pytest + coverage + route gate",
                  [py,"-m","pytest","-p","pytest_cov","tests","--basetemp",str(temp/"pytest-tmp"),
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
            stage("Ruff",[py,"-m","ruff","check","backend","jarvis","tests"],temp,env)
            stage("Mypy",[py,"-m","mypy","backend","jarvis","--ignore-missing-imports","--cache-dir",str(temp/"mypy-cache")],temp,env)
            stage("Bandit",[py,"-m","bandit","-r","backend","jarvis","-q"],temp,env)
            stage("Python syntax",[py,"-m","compileall","-q","backend","jarvis","tests"],temp,env)
            # Explicitly fail remaining unimplemented protocol test suites.
            report["stage"]="Protocol coverage gate"
            route=report.get("route_coverage") or {}
            protocol_ok=(route.get("websocket_status")=="PASS" and route.get("phone_bridge_status")=="PASS")
            steps.append({"name":"WebSocket and phone functional coverage gate","status":"PASS" if protocol_ok else "FAIL",
                          "summary":"Dedicated protocol coverage is incomplete.","suggested_fix":"Add isolated Vosk reconnect and token/queue-only phone tests."})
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
                # Real backend runs in its own isolated Python subprocess; tests only route to its assigned port.
                report["total_stages"]=10
                report["stage"]="Starting isolated real API";publish()
                proc=subprocess.Popen([py,"-m","jarvis.test_server"],cwd=temp,env=env,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
                try:
                    import urllib.request
                    ready=False
                    for _ in range(60):
                        if proc.poll() is not None:break
                        try:
                            with urllib.request.urlopen(f"http://127.0.0.1:{port}/health",timeout=.5) as r:ready=r.status==200
                        except OSError:pass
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
                    shutil.copytree(desktop/"test-results",report_dir/"frontend-results",dirs_exist_ok=True)
    except Exception as exc:
        steps.append({"name":"Diagnostic infrastructure","status":"FAIL","summary":type(exc).__name__,
                      "suggested_fix":"Check required files, dependencies and available temporary disk space."})
    report["completed_stages"]=len(steps)
    report["running"]=False;report["stage"]="Finished"
    report["status"]="FAIL" if any(s["status"]=="FAIL" for s in steps) else "PARTIAL"
    # A full PASS is impossible until the outstanding suite requirements are implemented.
    report["limitations"]=["No full per-route happy-path and negative matrix yet.",
      "No complete Electron IPC, visual baseline, accessibility or performance gate yet.",
      "Hardware checks are excluded from this automated run."]
    publish()
    atomic_json(report_dir/"TEST_REPORT.json",report)
    md="# JARVIS NEXUS test report\n\n"+f"Overall: **{report['status']}**\n\n"
    md+=f"HTTP routes exercised: {((report.get('route_coverage') or {}).get('http_routes_exercised','not measured'))} / {((report.get('route_coverage') or {}).get('http_schema_total','not measured'))}\n\n"
    md+=f"Backend line coverage: {report['backend_line_coverage'] if report['backend_line_coverage'] is not None else 'not measured'}\n\n"
    md+="| Stage | Status | Summary |\n|---|---|---|\n"
    for s in steps:md+=f"| {s['name']} | {s['status']} | {s.get('summary','').replace('|','/')} |\n"
    md+="\n## Hardware\n"
    for item in HARDWARE:md+=f"- {item['name']}: {item['status']} — {item['suggested_fix']}\n"
    md+="\n## Uncovered HTTP operations\n"
    for r in (report.get("route_coverage") or {}).get("uncovered",[]):md+=f"- `{r['method']} {r['path']}`\n"
    md+="\n## Limitations\n"+"\n".join("- "+s for s in report["limitations"])
    (report_dir/"TEST_REPORT.md").write_text(md,encoding="utf-8")
    (report_dir/"TEST_REPORT.html").write_text("<!doctype html><meta charset=utf-8><title>JARVIS diagnostic</title><style>body{font:16px system-ui;max-width:1000px;margin:40px auto;padding:20px;background:#0b1420;color:#dff}pre{white-space:pre-wrap}</style><h1>JARVIS NEXUS diagnostic</h1><pre>"+html.escape(md)+"</pre>",encoding="utf-8")
    return 1 if report["status"]!="PASS" else 0

if __name__=="__main__":raise SystemExit(main())
