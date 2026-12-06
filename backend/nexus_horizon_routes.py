"""HORIZON v13 FastAPI routes; all traffic is expected to be loopback-only."""
from __future__ import annotations

import asyncio
import zipfile

from cryptography.exceptions import InvalidTag
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_horizon as h

router=APIRouter(prefix='/nexus/horizon',tags=['HORIZON v13'])

async def call(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except PermissionError as exc:raise HTTPException(403,str(exc)[:360]) from exc
    except (ValueError,TypeError,FileNotFoundError,RuntimeError,ImportError,KeyError,zipfile.BadZipFile,InvalidTag) as exc:
        raise HTTPException(400,('Invalid passphrase or encrypted package' if isinstance(exc,InvalidTag) else str(exc)[:360])) from exc
    except Exception as exc:
        raise HTTPException(503,'HORIZON operation failed: '+type(exc).__name__) from exc

class Confirm(BaseModel):confirmed:bool=False
class Notification(Confirm):title:str=Field(min_length=1,max_length=120);body:str=Field(default='',max_length=500);urgency:int=Field(default=2,ge=1,le=3)
class PathConfirmed(Confirm):path:str=Field(min_length=1,max_length=1024)
class Pair(BaseModel):left:str=Field(max_length=1024);right:str=Field(max_length=1024)
class PathOnly(BaseModel):path:str=Field(min_length=1,max_length=1024)
class MediaClip(Confirm):path:str=Field(max_length=1024);start:float=Field(ge=0,le=86400);duration:float=Field(gt=0,le=120)
class Calendar(Confirm):title:str=Field(min_length=1,max_length=150);start:str;minutes:int=Field(ge=5,le=1440);description:str=Field(default='',max_length=700)
class Email(BaseModel):recipient:str=Field(max_length=180);subject:str=Field(max_length=180);context:str=Field(max_length=1100)
class Lesson(Confirm):topic:str=Field(min_length=1,max_length=180);minutes:int=Field(ge=1,le=480);score:int=Field(ge=0,le=100);note:str=Field(default='',max_length=600)
class Practice(BaseModel):topic:str=Field(min_length=1,max_length=100);language:str
class Content(BaseModel):topic:str=Field(min_length=1,max_length=150);format:str
class Website(Confirm):url:str=Field(min_length=8,max_length=500)
class Transfer(Confirm):paths:list[str]=Field(min_length=1,max_length=8);passphrase:str=Field(min_length=12,max_length=200)
class Decrypt(Confirm):path:str=Field(max_length=1024);passphrase:str=Field(min_length=12,max_length=200)
class Storage(BaseModel):folder:str=Field(max_length=1024);min_mb:int=Field(default=5,ge=1,le=1024)
class Workspace(Confirm):view:str;layout:dict=Field(default_factory=dict)
class Eval(Confirm):model:str=Field(max_length=140);prompt:str=Field(min_length=1,max_length=1500);expected:str=Field(min_length=1,max_length=200)

@router.get('/status')
async def status():return await call(h.status)
@router.get('/briefing')
async def briefing():return await call(h.briefing)
@router.get('/notifications')
async def notifications():return await call(h.notification_list)
@router.post('/notifications')
async def add_notification(b:Notification):return await call(h.notification_add,b.title,b.body,b.urgency,b.confirmed)
@router.post('/notifications/{identifier}/ack')
async def ack(identifier:str,b:Confirm):return await call(h.notification_ack,identifier,b.confirmed)
@router.post('/media/probe')
async def probe(b:PathOnly):return await call(h.media_probe,b.path)
@router.post('/media/clip')
async def clip(b:MediaClip):return await call(h.media_clip,b.path,b.start,b.duration,b.confirmed)
@router.post('/media/captions')
async def captions(b:PathConfirmed):return await call(h.media_captions,b.path,b.confirmed)
@router.post('/documents/compare')
async def compare(b:Pair):return await call(h.compare_documents,b.left,b.right)
@router.post('/calendar/export')
async def calendar(b:Calendar):return await call(h.calendar_draft,b.title,b.start,b.minutes,b.description,b.confirmed)
@router.post('/email/draft')
async def email(b:Email):return await call(h.email_draft,b.subject,b.recipient,b.context)
@router.get('/learning')
async def learning():return await call(h.learning_summary)
@router.post('/learning')
async def learning_add(b:Lesson):return await call(h.learning_record,b.topic,b.minutes,b.score,b.note,b.confirmed)
@router.post('/learning/exercise')
async def exercise(b:Practice):return await call(h.learning_exercise,b.topic,b.language)
@router.post('/content')
async def content(b:Content):return await call(h.content_kit,b.topic,b.format)
@router.post('/websites/check')
async def website(b:Website):return await call(h.website_check,b.url,b.confirmed)
@router.get('/websites')
async def sites():return await call(h.website_list)
@router.post('/transfer/encrypt')
async def encrypt(b:Transfer):return await call(h.transfer_encrypt,b.paths,b.passphrase,b.confirmed)
@router.post('/transfer/decrypt')
async def decrypt(b:Decrypt):return await call(h.transfer_decrypt,b.path,b.passphrase,b.confirmed)
@router.post('/storage/scan')
async def storage(b:Storage):return await call(h.storage_scan,b.folder,b.min_mb)
@router.post('/workspace/snapshot')
async def workspace(b:Workspace):return await call(h.workspace_snapshot,b.view,b.layout,b.confirmed)
@router.post('/accessibility/audit')
async def accessibility(b:PathOnly):return await call(h.accessibility_audit,b.path)
@router.post('/performance/sample')
async def performance(b:Confirm):return await call(h.performance_sample,b.confirmed)
@router.get('/performance')
async def performance_history():return await call(h.performance_history)
@router.get('/timeline')
async def timeline():return await call(h.memory_timeline)
@router.get('/evaluation/models')
async def models():return await call(h.evaluation_models)
@router.post('/evaluation/run')
async def run_eval(b:Eval):return await call(h.evaluation_run,b.model,b.prompt,b.expected,b.confirmed)
@router.get('/evaluation/history')
async def history():return await call(h.evaluation_history)
@router.post('/recovery/drill')
async def recovery(b:Confirm):return await call(h.recovery_drill,b.confirmed)
@router.post('/skills/certify')
async def certify(b:PathOnly):return await call(h.skill_certify,b.path)
@router.get('/network')
async def network():return await call(h.network_snapshot)
@router.get('/installation/check')
async def installation():return await call(h.install_check)
