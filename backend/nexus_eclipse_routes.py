"""Validated ECLIPSE v12 FastAPI routes; includes no unauthenticated LAN listeners."""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_eclipse as e

router=APIRouter(prefix='/nexus/eclipse',tags=['ECLIPSE v12'])
async def call(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except PermissionError as exc:raise HTTPException(403,str(exc)[:350]) from exc
    except (ValueError,TypeError,FileNotFoundError,ImportError,RuntimeError,zipfile.BadZipFile) as exc:raise HTTPException(400,str(exc)[:350]) from exc
    except Exception as exc:raise HTTPException(503,'ECLIPSE service failure: '+type(exc).__name__) from exc

# zipfile import for BadZipFile exception mapping
import zipfile


class Confirm(BaseModel):confirmed:bool=False
class Text(BaseModel):text:str=Field(max_length=6000)
class Decision(BaseModel):goal:str=Field(min_length=1,max_length=500);steps:list[dict]=Field(default_factory=list,max_length=20);evidence:list[dict]=Field(default_factory=list,max_length=20)
class Mission(Confirm):title:str=Field(min_length=1,max_length=200);tasks:list[dict]=Field(min_length=1,max_length=30)
class Advance(Confirm):step:int=Field(ge=1,le=30);state:str;notes:str=Field(default='',max_length=2000)
class Collaboration(Confirm):project:str=Field(max_length=140);role:str;task:str=Field(min_length=1,max_length=1000);result:str=Field(default='',max_length=1000)
class Alias(Confirm):phrase:str=Field(min_length=3,max_length=90);target:str
class Phrase(BaseModel):phrase:str=Field(min_length=1,max_length=90)
class Memory(Confirm):compartment:str;content:str=Field(min_length=1,max_length=1500)
class AppLaunch(Confirm):name:str=Field(min_length=1,max_length=140)
class Plugin(Confirm):name:str;reason:str=Field(default='',max_length=350)
class SignedArchive(Confirm):path:str=Field(min_length=1,max_length=1024);signature_hex:str;public_key_hex:str
class Receipt(Confirm):capability:str;scope:str=Field(default='',max_length=100);decision:str
class Folder(Confirm):folder:str=Field(min_length=1,max_length=1024)
class Project(BaseModel):folder:str=Field(min_length=1,max_length=1024);task:str=Field(min_length=1,max_length=500)

@router.get('/status')
async def status():return await call(e.status)
@router.post('/explain')
async def explain(b:Decision):return await call(e.decision_summary,b.goal,b.steps,b.evidence)
@router.get('/missions')
async def missions():return await call(e.mission_list)
@router.post('/missions')
async def mission(b:Mission):return await call(e.mission_create,b.title,b.tasks,b.confirmed)
@router.post('/missions/{ident}/checkpoint')
async def checkpoint(ident:str,b:Advance):return await call(e.mission_advance,ident,b.step,b.state,b.notes,b.confirmed)
@router.get('/missions/{ident}/checkpoints')
async def history(ident:str):return await call(e.checkpoint_history,ident)
@router.get('/collaboration')
async def collaboration():return await call(e.collaboration_list)
@router.post('/collaboration')
async def collaborate(b:Collaboration):return await call(e.collaboration_add,b.project,b.role,b.task,b.result,b.confirmed)
@router.get('/analytics')
async def analytics():return await call(e.analytics)
@router.get('/aliases')
async def aliases():return await call(e.alias_list)
@router.post('/aliases')
async def alias(b:Alias):return await call(e.alias_add,b.phrase,b.target,b.confirmed)
@router.post('/aliases/resolve')
async def resolve(b:Phrase):return await call(e.alias_resolve,b.phrase)
@router.get('/memories/{compartment}')
async def memory_list(compartment:str):return await call(e.memory_list,compartment)
@router.post('/memories')
async def memory(b:Memory):return await call(e.memory_add,b.compartment,b.content,b.confirmed)
@router.delete('/memories/{ident}')
async def memory_delete(ident:str,b:Confirm):return await call(e.memory_delete,ident,b.confirmed)
@router.get('/desktop/apps')
async def apps():return await call(e.installed_apps,100)
@router.post('/desktop/apps/launch')
async def launch(b:AppLaunch):return await call(e.app_launch,b.name,b.confirmed)
@router.post('/desktop/windows')
async def windows(b:Confirm):return await call(e.accessibility_windows,b.confirmed)
@router.get('/desktop/events')
async def events():return await call(e.desktop_event_snapshot)
@router.get('/timeline')
async def timeline():return await call(e.action_timeline,100)
@router.get('/security/lab')
async def lab():return await call(e.injection_lab)
@router.get('/security/quarantine')
async def quarantine():return await call(e.plugin_quarantine)
@router.post('/security/quarantine/failure')
async def failure(b:Plugin):return await call(e.plugin_failure,b.name,b.reason,b.confirmed)
@router.post('/security/quarantine/release')
async def release(b:Plugin):return await call(e.plugin_release,b.name,b.confirmed)
@router.post('/security/updates/stage')
async def stage(b:SignedArchive):return await call(e.stage_signed_update,b.path,b.signature_hex,b.public_key_hex,b.confirmed)
@router.post('/security/log-analysis')
async def diagnose(b:Text):return await call(e.diagnose_logs,b.text)
@router.post('/security/permissions/receipt')
async def receipt(b:Receipt):return await call(e.permission_receipt,b.capability,b.scope,b.decision,b.confirmed)
@router.get('/security/permissions/receipts')
async def receipts():return await call(e.receipts)
@router.post('/security/support-bundle')
async def support(b:Confirm):return await call(e.support_bundle,b.confirmed)
@router.post('/security/offline-pack')
async def offline(b:Folder):return await call(e.offline_pack,b.folder,b.confirmed)
@router.get('/security/windows-health')
async def health():return await call(e.integration_health)
@router.post('/development/plan')
async def developer(b:Project):return await call(e.developer_workspace,b.folder,b.task)
