"""TITAN v10 additive FastAPI endpoints; older routes remain installed."""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_titan as t

router=APIRouter(prefix='/nexus/titan',tags=['TITAN v10'])


def require(confirmed):
    if confirmed is not True:raise HTTPException(status_code=403,detail='Explicit confirmation required.')

async def run(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except PermissionError as exc:raise HTTPException(403,str(exc)) from exc
    except (ValueError,TypeError,FileNotFoundError,RuntimeError,ImportError) as exc:raise HTTPException(400,str(exc)[:500]) from exc
    except Exception as exc:raise HTTPException(503,f'TITAN service error: {type(exc).__name__}') from exc

class Confirm(BaseModel):confirmed:bool=False
class Mode(Confirm):enabled:bool
class Profile(BaseModel):name:str=Field(min_length=2,max_length=41);passphrase:str=Field(default='',max_length=128)
class Switch(BaseModel):ident:str;passphrase:str=Field(default='',max_length=128)
class Skill(BaseModel):name:str=Field(min_length=2,max_length=70);examples:list[str]=Field(min_length=1,max_length=8);steps:list[dict]=Field(min_length=1,max_length=12)
class Compress(BaseModel):text:str=Field(max_length=200000);sentences:int=Field(default=5,ge=1,le=12)
class Confidence(BaseModel):text:str=Field(max_length=60000);sources:int=Field(default=0,ge=0,le=100)
class Experiment(BaseModel):prompt:str=Field(min_length=1,max_length=16000);model:str=Field(min_length=1,max_length=100);settings:dict=Field(default_factory=dict);output:str=Field(default='',max_length=50000)
class Session(BaseModel):model:str=Field(max_length=100);prompt:str=Field(max_length=16000);result:str=Field(max_length=30000);settings:dict=Field(default_factory=dict)
class Schema(BaseModel):name:str;columns:list[dict]=Field(min_length=1,max_length=30)
class Widget(BaseModel):name:str;kind:str;config:dict=Field(default_factory=dict)
class URL(BaseModel):url:str=Field(min_length=9,max_length=1200)
class URLConfirm(URL,Confirm):pass
class Text(BaseModel):text:str=Field(max_length=60000)
class TrustKey(Confirm):public_hex:str
class SignedSkill(BaseModel):payload:dict;signature_hex:str;key_id:str
class Robot(BaseModel):port:str;command:str
class RobotSend(Robot,Confirm):pass
class IOT(BaseModel):topic:str;payload:str
class IOTSend(IOT,Confirm):pass
class Notice(BaseModel):title:str=Field(min_length=1,max_length=100);body:str=Field(max_length=400)
class Retention(Confirm):days:int=Field(ge=1,le=365)

@router.get('/status')
async def status():return await run(t.status)
@router.get('/profiles')
async def profiles():return await run(t.profiles)
@router.post('/profiles')
async def create_profile(b:Profile):return await run(t.profile_create,b.name,b.passphrase)
@router.post('/profiles/switch')
async def switch(b:Switch):return await run(t.profile_switch,b.ident,b.passphrase)
@router.get('/skills')
async def skills():return await run(t.skill_list)
@router.post('/skills')
async def teach(b:Skill):return await run(t.skill_teach,b.name,b.examples,b.steps)
@router.get('/skills/{ident}/preview')
async def skill_preview(ident:str):return await run(t.skill_preview,ident)
@router.post('/context/compress')
async def compress(b:Compress):return await run(t.context_compress,b.text,b.sentences)
@router.post('/uncertainty')
async def uncertainty(b:Confidence):return await run(t.uncertainty_scan,b.text,b.sources)
@router.post('/experiments')
async def experiment(b:Experiment):return await run(t.experiment_record,b.prompt,b.model,b.settings,b.output)
@router.get('/experiments')
async def experiments():return await run(t.experiments)
@router.post('/sessions')
async def session(b:Session):return await run(t.session_store,b.model,b.prompt,b.result,b.settings)
@router.get('/sessions')
async def sessions():return await run(t.sessions)
@router.post('/schemas/preview')
async def schema_preview(b:Schema):return await run(t.schema_preview,b.name,b.columns)
@router.post('/schemas')
async def schema_save(b:Schema):return await run(t.schema_save,b.name,b.columns)
@router.get('/schemas')
async def schema_list():return await run(t.schema_list)
@router.get('/github/workflow/{language}')
async def github_flow(language:str):return await run(t.github_workflow,language)
@router.post('/widgets')
async def add_widget(b:Widget):return await run(t.dashboard_widget,b.name,b.kind,b.config)
@router.get('/widgets')
async def widgets():return await run(t.widget_list)
@router.post('/security/injection-scan')
async def injection_scan(b:Text):return await run(t.injection_scan,b.text)
@router.post('/security/trusted-keys')
async def trust(b:TrustKey):require(b.confirmed);return await run(t.trusted_key_add,b.public_hex,True)
@router.post('/security/verify-skill')
async def verify_skill(b:SignedSkill):return await run(t.verify_skill_signature,b.payload,b.signature_hex,b.key_id)
@router.post('/security/airgap')
async def airgap(b:Mode):require(b.confirmed);return await run(t.safety_mode,'airgap',b.enabled,True)
@router.post('/security/safe-mode')
async def safe_mode(b:Mode):require(b.confirmed);return await run(t.safety_mode,'safe_mode',b.enabled,True)
@router.post('/security/retention')
async def retention(b:Retention):require(b.confirmed);return await run(t.retention,b.days,True)
@router.post('/security/retention/purge')
async def purge(b:Confirm):require(b.confirmed);return await run(t.cleanup_expired,True)
@router.get('/security/activity')
async def activity():return await run(t.activity)
@router.get('/security/network-log')
async def networks():return await run(t.network_history)
@router.post('/api/preview')
async def api_preview(b:URL):return await run(t.api_preview,b.url)
@router.post('/api/read')
async def api_read(b:URLConfirm):require(b.confirmed);return await run(t.api_get,b.url,True)
@router.get('/profiler')
async def profiler(limit:int=12):return await run(t.process_snapshot,limit)
@router.post('/wearables/notifications')
async def notify(b:Notice):return await run(t.wearable_notification,b.title,b.body)
@router.get('/wearables/notifications')
async def feed():return await run(t.wearable_feed)
@router.post('/robotics/preview')
async def robot_preview(b:Robot):return await run(t.robotics_preview,b.port,b.command)
@router.post('/robotics/send')
async def robot_send(b:RobotSend):require(b.confirmed);return await run(t.robotics_send,b.port,b.command,True)
@router.post('/robotics/config')
async def robot_config(b:Mode):require(b.confirmed);return await run(t.robotics_config,b.enabled,True)
@router.post('/environment/preview')
async def iot_preview(b:IOT):return await run(t.environment_preview,b.topic,b.payload)
@router.post('/environment/send')
async def iot_send(b:IOTSend):require(b.confirmed);return await run(t.environment_send,b.topic,b.payload,True)
@router.post('/environment/config')
async def iot_config(b:Mode):require(b.confirmed);return await run(t.mqtt_config,b.enabled,True)
