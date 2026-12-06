"""Scoped, opt-in JARVIS COMPLETE v17 routes.

Only this router uses the v17 local passphrase gate. Earlier versions' routes
continue to have their original security boundaries and are NOT covered.
"""
import asyncio

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_complete as s

router=APIRouter(prefix='/nexus/complete',tags=['Complete v17'])

class Enroll(BaseModel):
    passphrase: str = Field(min_length=1,max_length=128)
    confirmed: bool=False

class Password(BaseModel):
    passphrase: str = Field(min_length=1,max_length=128)

class Search(BaseModel):
    query: str=Field(min_length=2,max_length=120)
    limit: int=Field(default=20,ge=1,le=40)

class Steps(BaseModel):
    steps: list[dict]=Field(min_length=1,max_length=6)

class Approved(BaseModel):
    confirmed: bool=False
    sha256: str|None=None

class Pref(BaseModel):
    key: str
    value: str

class Notification(BaseModel):
    title: str=Field(min_length=1,max_length=100)
    message: str=Field(min_length=1,max_length=500)

class Update(BaseModel):
    manifest: str
    archive: str
    public_key: str
    confirmed: bool=False

class SyncExport(BaseModel):
    passphrase: str=Field(min_length=14,max_length=512)
    confirmed: bool=False
    include_legacy: bool=True

class SyncPreview(BaseModel):
    path: str
    passphrase: str

class SyncImport(SyncPreview):
    sha256: str
    confirmed: bool=False
    apply_preferences: bool=False

async def call(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except PermissionError as ex:raise HTTPException(403,str(ex))
    except (ValueError,FileNotFoundError,OSError,KeyError,TypeError) as ex:raise HTTPException(400,str(ex))

def authorized(token):
    try:s.need_session(token)
    except PermissionError as ex:raise HTTPException(403,str(ex))

@router.get('/health')
async def health():return await call(s.readiness)
@router.get('/auth/status')
async def auth_status():return await call(s.auth_status)
@router.post('/auth/enroll')
async def enroll(data:Enroll):return await call(s.enroll,data.passphrase,data.confirmed)
@router.post('/auth/login')
async def login(data:Password):return await call(s.authenticate,data.passphrase)
@router.post('/auth/logout')
async def logout(x_jarvis_session:str|None=Header(None)):return await call(s.logout,x_jarvis_session)
@router.post('/memory/search')
async def memory_search(data:Search):return await call(s.memory_search,data.query,data.limit)
@router.get('/preferences')
async def preferences():return await call(s.preferences)
@router.post('/preferences')
async def set_pref(data:Pref,x_jarvis_session:str|None=Header(None)):
    authorized(x_jarvis_session);return await call(s.save_preference,data.key,data.value)
@router.get('/missions')
async def missions():return await call(s.list_missions)
@router.post('/missions/preview')
async def preview(data:Steps):return await call(s.preview_mission,data.steps)
@router.post('/missions/{id}/run')
async def run(id:str,data:Approved,x_jarvis_session:str|None=Header(None)):
    authorized(x_jarvis_session);return await call(s.execute_mission,id,data.sha256,data.confirmed)
@router.post('/missions/{id}/rollback')
async def rollback(id:str,data:Approved,x_jarvis_session:str|None=Header(None)):
    authorized(x_jarvis_session);return await call(s.rollback_mission,id,data.confirmed)
@router.get('/notifications')
async def notifications():return await call(s.notifications)
@router.post('/notifications')
async def notification(data:Notification,x_jarvis_session:str|None=Header(None)):
    authorized(x_jarvis_session);return await call(s.notify,data.title,data.message)
@router.get('/activity')
async def activity():return await call(s.activity)
@router.post('/update/verify')
async def update(data:Update,x_jarvis_session:str|None=Header(None)):
    authorized(x_jarvis_session)
    if not data.confirmed:raise HTTPException(403,'Confirm signature and hash verification.')
    return await call(s.verify_signed_update,data.manifest,data.archive,data.public_key)
@router.post('/sync/export')
async def export(data:SyncExport,x_jarvis_session:str|None=Header(None)):
    authorized(x_jarvis_session)
    from backend.nexus_completion_plus import export_bundle
    return await call(export_bundle,data.passphrase,data.confirmed,data.include_legacy,None)
@router.post('/sync/preview')
async def sync_preview(data:SyncPreview,x_jarvis_session:str|None=Header(None)):
    authorized(x_jarvis_session)
    from backend.nexus_completion_plus import import_preview
    return await call(import_preview,data.path,data.passphrase)
@router.post('/sync/import')
async def sync_import(data:SyncImport,x_jarvis_session:str|None=Header(None)):
    authorized(x_jarvis_session)
    from backend.nexus_completion_plus import import_apply
    return await call(import_apply,data.path,data.passphrase,data.sha256,data.confirmed,data.apply_preferences)
