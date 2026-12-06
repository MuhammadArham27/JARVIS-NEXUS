"""APEX v11 routes: additive integration. No unauthenticated remote exposure intended."""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_apex as a

router=APIRouter(prefix='/nexus/apex',tags=['APEX v11'])

async def call(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except PermissionError as exc:raise HTTPException(status_code=403,detail=str(exc)[:500]) from exc
    except (ValueError,TypeError,FileNotFoundError,ImportError,RuntimeError) as exc:raise HTTPException(status_code=400,detail=str(exc)[:500]) from exc
    except Exception as exc:raise HTTPException(status_code=503,detail=f'APEX service unavailable: {type(exc).__name__}') from exc

class Confirm(BaseModel):confirmed:bool=False
class Folder(BaseModel):folder:str=Field(min_length=1,max_length=1024)
class Search(Folder):query:str=Field(min_length=1,max_length=600)
class Path(BaseModel):path:str=Field(min_length=1,max_length=1024)
class Diff(Path):replacement:str=Field(min_length=1,max_length=180000)
class Images(BaseModel):first:str=Field(min_length=1,max_length=1024);second:str=Field(min_length=1,max_length=1024);confirmed:bool=False
class Goal(BaseModel):goal:str=Field(min_length=1,max_length=800);criteria:str=Field(min_length=1,max_length=2500);stages:list[dict]|None=None;confirmed:bool=False
class Evidence(Confirm):criterion:str=Field(min_length=1,max_length=400);evidence:str=Field(min_length=1,max_length=1600)
class Tasks(BaseModel):steps:list[dict]=Field(min_length=1,max_length=35)
class Text(BaseModel):text:str=Field(min_length=1,max_length=60000)
class ShortText(BaseModel):text:str=Field(min_length=1,max_length=1000)
class Impact(Folder):changed:str=Field(min_length=1,max_length=500)
class ModelHash(Path):expected:str=''
class Settings(BaseModel):before:dict;after:dict
class Proof(BaseModel):evidence:list[dict]=Field(max_length=25)
class PhoneRevoke(Confirm):pass

@router.get('/status')
async def status():return {'ok':True,'version':'11.0','mode':'local-first','areas':30,'writes_require_review':True}
@router.get('/reality')
async def reality():return await call(a.reality_check)
@router.get('/health/first-run')
async def health():return await call(a.first_run)
@router.post('/missions/preview')
async def plan(b:Goal):return await call(a.preview_mission,b.goal,b.criteria,b.stages)
@router.post('/missions')
async def create(b:Goal):return await call(a.store_mission,b.goal,b.criteria,b.stages,b.confirmed)
@router.get('/missions')
async def list_missions():return await call(a.missions)
@router.post('/missions/{ident}/verify')
async def verify(ident:str,b:Evidence):return await call(a.verify_mission,ident,b.criterion,b.evidence,b.confirmed)
@router.post('/tasks/dependencies')
async def graph(b:Tasks):return await call(a.dependency_graph,b.steps)
@router.post('/workflows/compile')
async def compile_workflow(b:ShortText):return await call(a.workflow_compile,b.text)
@router.post('/voice/structure')
async def voice(b:ShortText):return await call(a.voice_task,b.text)
@router.post('/workspace/context')
async def context(b:Folder):return await call(a.workspace_context,b.folder)
@router.post('/workspace/scan')
async def scan(b:Folder):return await call(a.project_scan,b.folder)
@router.post('/workspace/architecture')
async def architecture(b:Folder):return await call(a.architectural_graph,b.folder)
@router.post('/workspace/impact')
async def impact(b:Impact):return await call(a.change_impact,b.folder,b.changed)
@router.post('/workspace/fusion')
async def fusion(b:Search):return await call(a.fusion,b.folder,b.query)
@router.post('/evidence/provenance')
async def provenance(b:Proof):return await call(a.provenance,b.evidence)
@router.post('/vision/frames')
async def frames(b:Images):
    if not b.confirmed:raise HTTPException(403,'Confirm access to the selected screen images.')
    return await call(a.compare_images,b.first,b.second)
@router.post('/vision/ui-repair')
async def ui_repair(b:Images):
    if not b.confirmed:raise HTTPException(403,'Confirm access to the selected UI screenshots.')
    return await call(a.ui_repair_advice,b.first,b.second)
@router.post('/meetings/search')
async def meeting(b:Search):return await call(a.meeting_search,b.folder,b.query)
@router.post('/watch/register')
async def watcher(b:Folder):return await call(a.doc_refresh,b.folder)
@router.post('/releases/readiness')
async def readiness(b:Folder):return await call(a.release_readiness,b.folder)
@router.post('/actions/dry-run')
async def dry_run(b:Diff):return await call(a.dry_run,b.path,b.replacement)
@router.post('/models/integrity')
async def model(b:ModelHash):return await call(a.model_integrity,b.path,b.expected)
@router.post('/updates/compatibility')
async def compatibility(b:Settings):return await call(a.compatibility,b.before,b.after)
@router.post('/incidents/isolate')
async def isolate(b:Text):return await call(a.fault_isolation,b.text)
@router.get('/devices')
async def devices():return await call(a.device_dashboard)
@router.post('/devices/revoke-all')
async def revoke(b:PhoneRevoke):return await call(a.device_revoke_all,b.confirmed)

class Correction(BaseModel):expected:str=Field(min_length=1,max_length=2000);observed:str=Field(min_length=1,max_length=2000);error:str=Field(default='',max_length=7000)
class Migration(Folder):target:str=Field(min_length=1,max_length=120)
class ObjectImage(Confirm):path:str=Field(min_length=1,max_length=1024);prompt:str=Field(default='Describe the visible objects and text.',max_length=700);model:str|None=None
@router.post('/missions/correction')
async def correction(b:Correction):return await call(a.correction_review,b.expected,b.observed,b.error)
@router.post('/workspace/migration')
async def migration(b:Migration):return await call(a.migration_preview,b.folder,b.target)
@router.post('/vision/objects')
async def objects(b:ObjectImage):
    if not b.confirmed:raise HTTPException(403,'Confirm sharing this image only with a local Ollama vision model.')
    try:return await a.vision_objects(b.path,b.prompt,b.model)
    except PermissionError as exc:raise HTTPException(403,str(exc)[:500]) from exc
    except Exception as exc:
        if isinstance(exc,(ValueError,RuntimeError,FileNotFoundError,ImportError)):raise HTTPException(400,str(exc)[:500]) from exc
        raise HTTPException(503,f'Local vision model unavailable: {type(exc).__name__}') from exc
