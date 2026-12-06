"""NEBULA v14 endpoints. All actions are called by the user, not by page content."""
from __future__ import annotations

import asyncio
import zipfile

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_nebula as neb

router=APIRouter(prefix='/nexus/nebula',tags=['NEBULA v14'])

async def call(fn,*args):
 try:return await asyncio.to_thread(fn,*args)
 except PermissionError as e:raise HTTPException(403,str(e)[:350]) from e
 except (ValueError,FileNotFoundError,TypeError,RuntimeError,KeyError,ImportError,zipfile.BadZipFile,TimeoutError) as e:
  raise HTTPException(400,str(e)[:350]) from e
 except Exception as e:raise HTTPException(503,'NEBULA operation failed: '+type(e).__name__) from e

class Consent(BaseModel):confirmed:bool=False
class URL(BaseModel):url:str=Field(min_length=9,max_length=600)
class BrowserFill(URL):selector:str=Field(min_length=1,max_length=140);text:str=Field(max_length=1200)
class BrowserExecute(URL,Consent):actions:list[dict]=Field(min_length=1,max_length=5)
class Control(Consent):handle:int;title:str=Field(min_length=1,max_length=100)
class App(Consent):name:str=Field(min_length=3,max_length=50);kind:str='web'
class AppAI(BaseModel):name:str=Field(min_length=3,max_length=50);requirements:str=Field(min_length=5,max_length=1200)
class AppAICommit(Consent):review_token:str=Field(min_length=32,max_length=32)
class File(BaseModel):path:str=Field(min_length=1,max_length=1024)
class Mission(BaseModel):title:str=Field(min_length=3,max_length=120);steps:list[dict]=Field(min_length=1,max_length=8)
class MissionCreate(Consent):review_token:str=Field(min_length=30,max_length=40)
class MissionStep(Consent):id:str=Field(min_length=30,max_length=40);index:int=Field(ge=0,le=7)
class Transcript(Consent):path:str=Field(min_length=1,max_length=1024)
class Search(BaseModel):query:str=Field(min_length=2,max_length=120)
class DocPreview(File):find:str=Field(min_length=1,max_length=200);replacement:str=Field(default='',max_length=300)
class DocEdit(DocPreview,Consent):sha256:str=Field(min_length=64,max_length=64)
class Scene(BaseModel):name:str=Field(min_length=1,max_length=100);topic:str=Field(min_length=1,max_length=160);payload:str=Field(default='',max_length=100);confirmed:bool=False
class Manifest(BaseModel):manifest:dict

@router.get('/status')
async def status():return await call(neb.status)
@router.get('/readiness')
async def readiness():return await call(neb.readiness)
@router.get('/integration-lab')
async def integration_lab():return await call(neb.integration_lab)
@router.get('/activity')
async def activity():return await call(neb.activity)
@router.post('/browser/inspect')
async def browser_inspect(b:URL):return await call(neb.browser_inspect,b.url)
@router.post('/browser/form-preview')
async def browser_form_preview(b:BrowserFill):return await call(neb.browser_form_preview,b.url,b.selector,b.text)
@router.post('/browser/execute')
async def browser_execute(b:BrowserExecute):return await call(neb.browser_execute,b.url,b.actions,b.confirmed)
@router.get('/windows')
async def desktop_apps():return await call(neb.desktop_apps)
@router.post('/windows/click')
async def desktop_click(b:Control):return await call(neb.desktop_click,b.handle,b.title,b.confirmed)
@router.post('/app/create')
async def create_app(b:App):return await call(neb.create_app,b.name,b.kind,b.confirmed)
@router.post('/app/ai-preview')
async def ai_app_preview(b:AppAI):
 try:return await neb.ai_app_preview(b.name,b.requirements)
 except PermissionError as e:raise HTTPException(403,str(e)[:350]) from e
 except (ValueError,RuntimeError) as e:raise HTTPException(400,str(e)[:350]) from e
 except Exception as e:raise HTTPException(503,'Local AI generation unavailable: '+type(e).__name__) from e
@router.post('/app/ai-create')
async def ai_app_create(b:AppAICommit):return await call(neb.ai_app_create,b.review_token,b.confirmed)
@router.post('/code/review')
async def code_review(b:File):return await call(neb.code_review,b.path)
@router.post('/missions/preview')
async def mission_plan(b:Mission):return await call(neb.mission_plan,b.title,b.steps)
@router.post('/missions/create')
async def mission_create(b:MissionCreate):return await call(neb.mission_create,b.review_token,b.confirmed)
@router.get('/missions')
async def missions():return await call(neb.missions)
@router.post('/missions/step')
async def mission_step(b:MissionStep):return await call(neb.mission_step,b.id,b.index,b.confirmed)
@router.get('/missions/{id}/trace')
async def mission_trace(id:str):return await call(neb.mission_trace,id)
@router.post('/media/index')
async def media_add(b:Transcript):return await call(neb.media_add,b.path,b.confirmed)
@router.post('/media/search')
async def media_find(b:Search):return await call(neb.media_find,b.query)
@router.post('/documents/preview')
async def document_preview(b:DocPreview):return await call(neb.document_preview,b.path,b.find,b.replacement)
@router.post('/documents/export')
async def document_export(b:DocEdit):return await call(neb.document_export,b.path,b.find,b.replacement,b.sha256,b.confirmed)
@router.get('/communication')
async def communication_center():return await call(neb.communication_center)
@router.post('/scenes/preview')
async def scene_preview(b:Scene):return await call(neb.scene_preview,b.name,b.topic,b.payload)
@router.post('/scenes/publish')
async def scene_execute(b:Scene):return await call(neb.scene_execute,b.name,b.topic,b.payload,b.confirmed)
@router.get('/plugins')
async def plugins():return await call(neb.plugins)
@router.post('/plugins/scan')
async def plugin_scan(b:Manifest):return await call(neb.plugin_scan,b.manifest)
@router.get('/installer')
async def windows_packager():return await call(neb.windows_packager)
@router.get('/voice-auth')
async def voice_auth():return await call(neb.voice_auth)
@router.get('/phone-control')
async def phone_remote():return await call(neb.phone_remote)
