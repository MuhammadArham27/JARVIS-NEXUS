"""v15 explicit API surface; POST actions always use typed payloads and confirmations."""
import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_infinity_core as core

router=APIRouter(prefix='/nexus/infinity-core',tags=['INFINITY CORE v15'])

async def safe(fn,*args):
 try:return await asyncio.to_thread(fn,*args)
 except PermissionError as e:raise HTTPException(403,str(e)[:250]) from e
 except (ValueError,TypeError,KeyError,FileNotFoundError,TimeoutError) as e:raise HTTPException(400,str(e)[:250]) from e
 except Exception as e:raise HTTPException(503,'Operation failed: '+type(e).__name__) from e

class Confirm(BaseModel):confirmed:bool=False
class Folder(BaseModel):folder:str=Field(min_length=1,max_length=1024)
class Search(Folder):query:str=Field(min_length=2,max_length=150)
class Goal(Confirm):title:str=Field(min_length=4,max_length=130);criteria:list[str]=Field(min_length=1,max_length=12)
class Stage(Confirm):id:str;stage:str;state:str
class Check(Confirm):id:str;criterion:str;kind:str;payload:dict
class Instruction(BaseModel):text:str=Field(min_length=1,max_length=1000)
class Macro(Confirm):phrase:str=Field(min_length=3,max_length=100);steps:list[dict]=Field(min_length=1,max_length=7)
class Skill(Confirm):name:str;examples:list[dict]=Field(min_length=2,max_length=12)
class Models(BaseModel):question:str=Field(min_length=5,max_length=1500);models:list[str]=Field(min_length=2,max_length=3)
class Plan(BaseModel):actions:list[dict]=Field(min_length=1,max_length=16)
class Text(BaseModel):text:str=Field(default='',max_length=12000)
class Export(Confirm):compartment:str;passphrase:str=Field(min_length=12,max_length=256)
class Import(BaseModel):path:str;passphrase:str=Field(min_length=12,max_length=256)
class Timer(Confirm):label:str;kind:str='reminder';due:str
class Identifier(Confirm):id:str
class Ha(Confirm):entity_id:str;action:str
class Robot(BaseModel):program:list[dict]=Field(min_length=1,max_length=30)
class Evidence(BaseModel):path:str;expected_sha256:str
class Browser(BaseModel):url:str;actions:list[dict]=Field(min_length=1,max_length=5)
class Action(BaseModel):action:str

@router.get('/status')
async def status():return await safe(core.overview)
@router.get('/goals')
async def goals():return await safe(core.goal_list)
@router.post('/goals')
async def goal_new(x:Goal):return await safe(core.goal_create,x.title,x.criteria,x.confirmed)
@router.post('/goals/stage')
async def goal_stage(x:Stage):return await safe(core.goal_stage,x.id,x.stage,x.state,x.confirmed)
@router.post('/goals/check')
async def goal_check(x:Check):return await safe(core.goal_check,x.id,x.criterion,x.kind,x.payload,x.confirmed)
@router.get('/goals/{ident}/validation')
async def goal_validation(ident:str):return await safe(core.validation_preview,ident)
@router.get('/decisions')
async def decisions():return await safe(core.decision_history)
@router.post('/voice/compile')
async def voice_compile(x:Instruction):return await safe(core.workflow_from_voice,x.text)
@router.get('/macros')
async def macros():return await safe(core.macros)
@router.post('/macros')
async def macro_new(x:Macro):return await safe(core.macro_create,x.phrase,x.steps,x.confirmed)
@router.post('/macros/match')
async def macro_match(x:Instruction):return await safe(core.macro_match,x.text)
@router.get('/skills')
async def skills():return await safe(core.skills)
@router.post('/skills')
async def skill_new(x:Skill):return await safe(core.skill_train,x.name,x.examples,x.confirmed)
@router.post('/skills/suggest')
async def skill_suggest(x:Instruction):return await safe(core.skill_suggest,x.text)
@router.post('/council')
async def council(x:Models):
 try:return await core.model_council(x.question,x.models)
 except PermissionError as e:raise HTTPException(403,str(e)) from e
 except (ValueError,RuntimeError) as e:raise HTTPException(400,str(e)) from e
 except Exception as e:raise HTTPException(503,'Local model council unavailable: '+type(e).__name__) from e
@router.post('/research')
async def research(x:Instruction):
 try:return await core.research_report(x.text)
 except PermissionError as e:raise HTTPException(403,str(e)) from e
 except ValueError as e:raise HTTPException(400,str(e)) from e
 except Exception as e:raise HTTPException(503,'Research unavailable: '+type(e).__name__) from e
@router.post('/suggestions')
async def suggestions(x:Folder):return await safe(core.contextual_suggestions,x.folder)
@router.post('/files/search')
async def file_search(x:Search):return await safe(core.file_intelligence,x.folder,x.query)
@router.post('/clipboard/check')
async def clipboard_policy(x:Text):return await safe(core.clipboard_policy,x.text)
@router.post('/schedule')
async def schedule(x:Timer):return await safe(core.timer_create,x.label,x.kind,x.due,x.confirmed)
@router.get('/schedule/due')
async def schedule_due():return await safe(core.timer_due)
@router.post('/schedule/ack')
async def schedule_ack(x:Identifier):return await safe(core.timer_finish,x.id,x.confirmed)
@router.post('/permissions/preview')
async def permissions(x:Plan):return await safe(core.permission_simulator,x.actions)
@router.post('/security/review')
async def threat(x:Text):return await safe(core.threat_review,x.text)
@router.post('/memory/export')
async def memory_export(x:Export):return await safe(core.memory_export,x.compartment,x.passphrase,x.confirmed)
@router.post('/memory/verify')
async def memory_verify(x:Import):return await safe(core.memory_import_preview,x.path,x.passphrase)
@router.get('/compatibility')
async def compatibility():return await safe(core.compat_check)
@router.get('/reliability')
async def reliability():return await safe(core.reliability)
@router.get('/resource-governor')
async def resources():return await safe(core.resource_governor)
@router.post('/recovery/verify')
async def recovery(x:Evidence):return await safe(core.recovery_preview,x.path,x.expected_sha256)
@router.get('/privacy')
async def privacy():return await safe(core.privacy_timeline)
@router.get('/devices')
async def devices():return await safe(core.device_dashboard)
@router.post('/home/preview')
async def home_preview(x:Ha):return await safe(core.homeassistant_preview,x.entity_id,x.action)
@router.post('/home/execute')
async def home_execute(x:Ha):return await safe(core.homeassistant_execute,x.entity_id,x.action,x.confirmed)
@router.post('/robotics/simulate')
async def robotics(x:Robot):return await safe(core.robot_simulator,x.program)
@router.get('/mobile')
async def mobile():return await safe(core.mobile_companion_status)
@router.post('/faults/review')
async def fault(x:Text):return await safe(core.smart_failure_review,x.text)
@router.post('/windows/preview')
async def windows_preview(x:Action):return await safe(core.screen_control_preview,x.action)
@router.post('/browser/preview')
async def browser_preview(x:Browser):return await safe(core.browser_workflow_preview,x.url,x.actions)
@router.post('/project/progress')
async def project_progress(x:Folder):return await safe(core.project_progress,x.folder)
