"""JARVIS TEST-READY v19 endpoints. All effects are session gated and opt-in."""
from __future__ import annotations

import asyncio
import json
import os
import platform
from pathlib import Path

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_complete as complete
from backend import nexus_finish as workflows
from backend import nexus_pro
from backend import nexus_release_v19 as updates

router=APIRouter(prefix='/nexus/v19',tags=['JARVIS v19 integration readiness'])

class Steps(BaseModel):
    steps:list[dict]=Field(min_length=1,max_length=8)
class Run(BaseModel):
    id:str
    sha256:str
    confirmed:bool=False
class Stage(BaseModel):
    manifest:str
    archive:str
    public_key:str
    confirmed:bool=False

def need(token):
    try:complete.need_session(token)
    except PermissionError as exc:raise HTTPException(403,str(exc))

async def call(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except PermissionError as exc:raise HTTPException(403,str(exc))
    except (ValueError,TypeError,FileNotFoundError,OSError) as exc:raise HTTPException(400,str(exc))

@router.get('/readiness')
async def readiness():
    return {'ok':True,'version':'19.0-test-ready','platform':platform.system(),
      'features':[
        {'name':'desktop automation','status':'reviewed local engine','requires':'Local session, enabled automation policy, explicit desktop-action environment flag; hardware tests outstanding'},
        {'name':'voice and camera','status':'explicit diagnostics available','requires':'Optional device packages, system permission and real Windows microphone/webcam tests'},
        {'name':'Windows Hello','status':'existing Windows UserConsentVerifier adapter','requires':'Windows 10/11, supported winsdk and configured Hello; OS verification untested here'},
        {'name':'encrypted sync','status':'optional running session (additive memory/settings)','requires':'Two devices, pinned HTTPS relay, shared session-only passphrase; not all-database sync'},
        {'name':'signed updates','status':'verified staging, stopped-app apply and rollback','requires':'Independently pinned signing key and trusted signed release; actual Windows installation not tested'},
        {'name':'Windows installer','status':'Windows build recipe with compiled backend & packaged Electron UI','requires':'Build on Windows with PyInstaller, electron-builder and Inno Setup'},
        {'name':'end-to-end testing','status':'local automated tests plus Windows hardware test scripts','requires':'Run RUN_V19_TESTS_WINDOWS.bat and hardware checks on your own Windows PC'}],
      'automation':await call(workflows.status),'desktop_actions_enabled':os.getenv('JARVIS_ALLOW_DESKTOP_ACTIONS')=='1',
      'strict_auth_enabled':os.getenv('JARVIS_PRO_STRICT_AUTH')=='1',
      'windows_hello_verified_on_this_pc':False,
      'sync_scope':nexus_pro.sync_status()['encrypted_snapshot']['contents'],
      'no_remote_desktop_actions':True}

@router.post('/automation/preview')
async def automation_preview(item:Steps,x_jarvis_session:str|None=Header(None)):
    need(x_jarvis_session)
    return await call(workflows.preview,item.steps)
@router.post('/automation/run')
async def automation_run(item:Run,x_jarvis_session:str|None=Header(None)):
    need(x_jarvis_session)
    return await call(workflows.run,item.id,item.sha256,item.confirmed)
@router.post('/automation/cancel')
async def automation_cancel(x_jarvis_session:str|None=Header(None)):
    need(x_jarvis_session)
    return await call(workflows.cancel)
@router.get('/automation/status')
async def automation_status():return await call(workflows.status)
@router.post('/update/stage')
async def update_stage(item:Stage,x_jarvis_session:str|None=Header(None)):
    need(x_jarvis_session)
    return await call(updates.stage_signed,item.manifest,item.archive,item.public_key,item.confirmed)
@router.get('/update/stage/{stage_id}')
async def update_status(stage_id:str,x_jarvis_session:str|None=Header(None)):
    need(x_jarvis_session)
    return await call(updates.stage_status,stage_id)
@router.get('/hardware/diagnostic-status')
async def hardware_status():
    folder=Path(__file__).resolve().parent.parent/'data'/'validation'
    latest=max(folder.glob('hardware_*.json'),default=None) if folder.exists() else None
    if latest:
        try:
            obj=json.loads(latest.read_text(encoding='utf8'))
            return {'ok':True,'recorded_at':obj.get('timestamp_utc'),'platform':obj.get('platform'),
              'checks':{k:v for k,v in obj.items() if k in {'microphone','camera','hello','desktop','ollama'}},
              'local_report_only':True}
        except (ValueError,TypeError,OSError):pass
    return {'ok':True,'checks':None,'note':'No on-device hardware report yet. Run the explicit Windows validation script.'}
