#!/usr/bin/env python3
"""Actual full-app FastAPI import and read-only integration path smoke.
Runs on Windows after setup; no hardware activation, no network or filesystem writes.
"""
import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from fastapi.testclient import TestClient
from backend.main import app
with TestClient(app) as client:
  for path in ('/health','/nexus/v19/readiness','/nexus/v19/automation/status','/nexus/v19/hardware/diagnostic-status','/nexus/pro/readiness'):
    response=client.get(path)
    if response.status_code!=200:raise RuntimeError(f'{path}: HTTP {response.status_code}: {response.text[:300]}')
    print('PASSED full-app route',path)
  response=client.post('/nexus/v19/automation/preview',json={'steps':[{'action':'open_app','app':'notepad'}]})
  if response.status_code!=403:raise RuntimeError(f'Missing session not denied: HTTP {response.status_code}')
  print('PASSED denial for unapproved desktop workflow')
print(json.dumps({'ok':True,'real_app_import':True,'real_mic_tested':False,'real_camera_tested':False,'automation_executed':False}))
