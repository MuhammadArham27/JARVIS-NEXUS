"""Consent-gated diagnostic process. Existing global safety/auth middleware still applies."""
from __future__ import annotations

import json
import os
import subprocess  # nosec B404
import sys
import threading
from pathlib import Path

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict

router=APIRouter(prefix="/nexus/selftest",tags=["Self-test"])
ROOT=Path(__file__).resolve().parent.parent
REPORTS=ROOT/"reports"
LOCK=threading.Lock()
PROCESS=None

class RequestRun(BaseModel):
    model_config=ConfigDict(extra="forbid")
    confirmed:bool=False

@router.post("/run")
def run(req:RequestRun):
    global PROCESS
    if req.confirmed is not True:raise HTTPException(403,"Explicit diagnostic confirmation required.")
    if os.getenv("JARVIS_TEST_ROOT"):raise HTTPException(403,"Recursive self-test is blocked.")
    if getattr(sys,"frozen",False):raise HTTPException(409,"Self-test requires the source development installation.")
    with LOCK:
        if PROCESS is not None and PROCESS.poll() is None:raise HTTPException(409,"A diagnostic is already running.")
        if not (ROOT/"jarvis"/"selftest.py").is_file():raise HTTPException(503,"Diagnostic runner not installed.")
        # Do not inherit private application env variables; fixed executable, fixed module.
        env={k:v for k,v in os.environ.items() if k.upper() in {"PATH","PATHEXT","SYSTEMROOT","WINDIR","COMSPEC","SYSTEMDRIVE","TEMP","TMP","USERPROFILE","HOME","APPDATA","LOCALAPPDATA"}}
        env["PYTHONNOUSERSITE"]="1"
        env["PYTHONDONTWRITEBYTECODE"]="1"
        if REPORTS.is_symlink() or (hasattr(REPORTS,"is_junction") and REPORTS.is_junction()):
            raise HTTPException(403,"Diagnostic report folder cannot be a link.")
        REPORTS.mkdir(exist_ok=True)
        if (REPORTS/"SELFTEST_PROGRESS.json").is_symlink():raise HTTPException(403,"Linked diagnostic reports are not allowed.")
        (REPORTS/"SELFTEST_PROGRESS.json").write_text(json.dumps({"status":"PARTIAL","stage":"Starting","running":True,"completed_stages":0,"total_stages":10}),encoding="utf-8")
        try:
            PROCESS=subprocess.Popen([sys.executable,"-m","jarvis.selftest"],cwd=ROOT,env=env,  # nosec B603
                                     stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        except OSError:
            raise HTTPException(503,"Could not start diagnostic process.")
        return {"ok":True,"status":"PARTIAL","stage":"Starting","running":True}

@router.get("/report")
def report():
    with LOCK:
        running=PROCESS is not None and PROCESS.poll() is None
        f=REPORTS/"SELFTEST_PROGRESS.json"
        if REPORTS.is_symlink() or f.is_symlink():raise HTTPException(403,"Linked diagnostic reports are not allowed.")
        if f.is_file() and f.stat().st_size<=2_000_000:
            try:
                payload=json.loads(f.read_text(encoding="utf-8"))
                if not isinstance(payload,dict):raise TypeError()
                return {"ok":True,"status":payload.get("status","PARTIAL") if running or not payload.get("running") else "FAIL",
                        "stage":payload.get("stage","Unknown"),"running":running,
                        "completed_stages":payload.get("completed_stages",0),"total_stages":payload.get("total_stages",10),
                        "report":payload}
            except (OSError,ValueError,TypeError):pass
        return {"ok":True,"status":"PARTIAL","stage":"No report yet","running":running,"completed_stages":0,"total_stages":10}
