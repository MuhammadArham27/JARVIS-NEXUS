"""OMEGA PRIME v9 API; maintains COSMOS v8 routes unchanged."""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_prime as p
from backend.core.operation_errors import EXPECTED_OPERATION_ERRORS

router=APIRouter(prefix='/nexus/prime',tags=['OMEGA PRIME v9'])


def required(confirmed):
    if confirmed is not True:raise HTTPException(403,'Explicit confirmation in the local JARVIS desktop is required.')


def error(exc):
    if isinstance(exc,PermissionError):raise HTTPException(403,str(exc)) from exc
    if isinstance(exc,(FileNotFoundError,FileExistsError,ValueError,TypeError,RuntimeError,ImportError,KeyError)):
        raise HTTPException(400,str(exc)[:500]) from exc
    raise HTTPException(503,f'OMEGA PRIME service unavailable: {type(exc).__name__}') from exc

async def call(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except EXPECTED_OPERATION_ERRORS as exc:error(exc)

async def acall(fn,*args):
    try:return await fn(*args)
    except EXPECTED_OPERATION_ERRORS as exc:error(exc)

class Confirm(BaseModel):confirmed:bool=False
class Policy(Confirm):tool:str;mode:str
class Goal(BaseModel):title:str=Field(min_length=1,max_length=180);acceptance:str=Field(min_length=1,max_length=1600);milestones:list[dict]=Field(min_length=1,max_length=12)
class Verify(Confirm):evidence:dict
class Graph(BaseModel):steps:list[dict]=Field(min_length=1,max_length=30)
class PathIn(BaseModel):folder:str=Field(min_length=1,max_length=1024)
class Debate(BaseModel):question:str=Field(min_length=1,max_length=1200);models:list[str]=Field(min_length=2,max_length=3)
class Resource(BaseModel):language:str='python';code:str=Field(min_length=1,max_length=15000)
class Images(Confirm):first:str;second:str
class Workflow(BaseModel):nodes:list[dict]=Field(min_length=1,max_length=16)
class Budget(Confirm):category:str;max_units:int=Field(ge=1,le=10000)
class BudgetReset(Confirm):category:str
class Integration(BaseModel):name:str=Field(min_length=1,max_length=90);url:str=Field(min_length=10,max_length=1200);confirmed:bool=False
class Release(BaseModel):folder:str;name:str=Field(min_length=1,max_length=50)
class Token(Confirm):token:str=Field(min_length=32,max_length=32)
class Evidence(BaseModel):path:str;sha256:str=''
class Incident(BaseModel):kind:str;summary:str=Field(min_length=1,max_length=500)
class Secret(Confirm):name:str;value:str=Field(min_length=1,max_length=2000)
class AIDraft(BaseModel):goal:str=Field(min_length=5,max_length=1500)

@router.get('/status')
async def status():return await call(p.system_status)
@router.get('/timeline')
async def timeline():return await call(p.timeline)
@router.get('/policies')
async def policies():return await call(p.policy_list)
@router.post('/policies')
async def set_policy(b:Policy):required(b.confirmed);return await call(p.set_policy,b.tool,b.mode,b.confirmed)
@router.get('/goals')
async def goals():return await call(p.goals)
@router.post('/goals')
async def create_goal(b:Goal):return await call(p.goal_create,b.title,b.acceptance,b.milestones)
@router.get('/goals/{ident}')
async def get_goal(ident:str):return await call(p.goal_get,ident)
@router.post('/goals/{ident}/milestones/{milestone}/verify')
async def verify(ident:str,milestone:str,b:Verify):required(b.confirmed);return await call(p.goal_verify,ident,milestone,b.evidence,True)
@router.post('/goals/dependencies/preview')
async def dependencies(b:Graph):return await call(p.dependency_forecast,b.steps)
@router.get('/memory/review')
async def memory_review():return await call(p.memory_review)
@router.post('/models/debate')
async def debate(b:Debate):return await acall(p.debate,b.question,b.models)
@router.post('/models/goal-draft')
async def ai_goal_draft(b:AIDraft):return await acall(p.goal_draft,b.goal)
@router.post('/projects/pulse')
async def project_pulse(b:PathIn):return await call(p.project_pulse,b.folder)
@router.post('/projects/doctor')
async def doctor(b:PathIn):return await call(p.dependency_doctor,b.folder)
@router.post('/projects/git-recovery')
async def git_recovery(b:PathIn):return await call(p.git_recovery,b.folder)
@router.post('/projects/tests')
async def tests(b:PathIn):return await call(p.test_project,b.folder)
@router.post('/tests/isolated-preview')
async def isolate(b:Resource):return await call(p.isolated_test,b.language,b.code)
@router.post('/visual/compare')
async def compare(b:Images):required(b.confirmed);return await call(p.visual_compare,b.first,b.second)
@router.post('/workflows/preview')
async def workflow(b:Workflow):return await call(p.workflow_design,b.nodes)
@router.get('/budgets')
async def budgets():return await call(p.budget_get)
@router.post('/budgets')
async def set_budget(b:Budget):required(b.confirmed);return await call(p.budget_set,b.category,b.max_units,True)
@router.post('/budgets/reset')
async def reset_budget(b:BudgetReset):required(b.confirmed);return await call(p.budget_reset,b.category,True)
@router.post('/integrations/preview')
async def integration_preview(b:Integration):return await call(p.integration_preview,b.name,b.url)
@router.post('/integrations')
async def integration_save(b:Integration):required(b.confirmed);return await call(p.integration_save,b.name,b.url,True)
@router.get('/integrations')
async def integration_list():return await call(p.integration_list)
@router.post('/releases/preview')
async def release_preview(b:Release):return await call(p.release_preview,b.folder,b.name)
@router.post('/releases/build')
async def release_build(b:Token):required(b.confirmed);return await call(p.release_build,b.token,True)
@router.post('/evidence')
async def evidence(b:Evidence):return await call(p.evidence_inspect,b.path,b.sha256)
@router.get('/incidents')
async def incidents():return await call(p.incident_list)
@router.post('/incidents')
async def incident_create(b:Incident):return await call(p.incident_open,b.kind,b.summary)
@router.post('/incidents/{ident}/resolve')
async def resolve(ident:str,b:Confirm):required(b.confirmed);return await call(p.incident_close,ident,True)
@router.get('/quality')
async def quality():return await call(p.quality)
@router.get('/resources')
async def resource():return await call(p.resource_advice)
@router.get('/secrets/status')
async def secret_status():return await call(p.secret_status)
@router.post('/secrets')
async def secret_put(b:Secret):required(b.confirmed);return await call(p.secret_set,b.name,b.value,True)
@router.delete('/secrets/{name}')
async def secret_delete(name:str,b:Confirm):required(b.confirmed);return await call(p.secret_delete,name,True)
