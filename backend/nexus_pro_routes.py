"""PRO v18 REST facade. New state-changing routes require an existing local v17 session."""
import asyncio

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_complete as c
from backend import nexus_pro as p

router=APIRouter(prefix='/nexus/pro',tags=['PRO v18'])

class PermissionChange(BaseModel):
    tool:str
    enabled:bool
    confirmed:bool=False
class Search(BaseModel):
    query:str=Field(min_length=2,max_length=120)
    limit:int=Field(default=25,ge=1,le=40)
    include_memory:bool=True
class Quality(BaseModel):
    component:str=Field(min_length=2,max_length=48)
    status:str
    duration_ms:int=Field(ge=0,le=300000)

async def call(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except PermissionError as exc:raise HTTPException(403,str(exc))
    except (ValueError,FileNotFoundError,OSError) as exc:raise HTTPException(400,str(exc))

def need(token):
    try:c.need_session(token)
    except PermissionError as exc:raise HTTPException(403,str(exc))

@router.get('/readiness')
async def readiness():return await call(p.readiness)
@router.get('/permissions')
async def permissions():return await call(p.permissions)
@router.post('/permissions')
async def permission(d:PermissionChange,x_jarvis_session:str|None=Header(None)):
    need(x_jarvis_session);return await call(p.set_permission,d.tool,d.enabled,d.confirmed)
@router.get('/privacy/history')
async def activity():return await call(p.audit_history)
@router.post('/search')
async def search(d:Search):return await call(p.search_workspace,d.query,d.limit,d.include_memory)
@router.get('/voice/devices')
async def voice():return await call(p.voice_devices)
@router.get('/performance')
async def performance():return await call(p.perf)
@router.get('/sync/status')
async def sync():return await call(p.sync_status)
@router.get('/release/status')
async def release():return await call(p.release_status)
@router.get('/quality')
async def quality():return await call(p.quality_report)
@router.post('/quality')
async def record(d:Quality,x_jarvis_session:str|None=Header(None)):
    need(x_jarvis_session);return await call(p.quality_record,d.component,d.status,d.duration_ms)
@router.post('/auth/windows-hello')
async def hello():
    try:return await p.request_windows_hello()
    except PermissionError as exc:raise HTTPException(403,str(exc))
    except RuntimeError as exc:raise HTTPException(501,str(exc))
