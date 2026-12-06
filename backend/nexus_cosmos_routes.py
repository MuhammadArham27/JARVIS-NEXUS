"""COSMOS v8: typed, permission-gated, bounded APIs. Desktop confirmation required for writes."""
from __future__ import annotations

import asyncio

import httpx
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_cosmos as c
from backend.core.operation_errors import EXPECTED_OPERATION_ERRORS

router=APIRouter(prefix='/nexus/cosmos',tags=['COSMOS v8'])

def yes(value):
    if value is not True:raise HTTPException(403,'Review this action and confirm it from your desktop.')

def failure(error):
    if isinstance(error,PermissionError):raise HTTPException(403,str(error)) from error
    if isinstance(error,(ValueError,FileNotFoundError,FileExistsError,RuntimeError,ImportError)):
        raise HTTPException(400,str(error)[:400]) from error
    if isinstance(error,(httpx.HTTPError,TimeoutError)):
        raise HTTPException(503,'The configured local Ollama service is unavailable.') from error
    raise HTTPException(503,f'COSMOS service error: {type(error).__name__}') from error

async def sync(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)

async def asynchronous(fn,*args):
    try:return await fn(*args)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)

class Yes(BaseModel):confirmed:bool=False
class NewBranch(BaseModel):title:str=Field(min_length=1,max_length=90);parent:str|None=None
class Entry(BaseModel):role:str='user';body:str=Field(min_length=1,max_length=6000)
class Workspace(BaseModel):title:str=Field(min_length=1,max_length=75);folder:str=Field(min_length=1,max_length=1024);snapshot:dict=Field(default_factory=dict)
class Context(BaseModel):files:list[str]=Field(default_factory=list,max_length=4);clipboard:str=Field('',max_length=2000)
class Patch(BaseModel):path:str=Field(min_length=2,max_length=1024);replacement:str=Field(min_length=1,max_length=42000)
class Suggest(BaseModel):path:str=Field(min_length=2,max_length=1024);instructions:str=Field(min_length=1,max_length=1800)
class Token(Yes):token:str=Field(min_length=32,max_length=32)
class Receipt(Yes):receipt:str=Field(min_length=32,max_length=32)
class Artifact(BaseModel):title:str=Field(min_length=1,max_length=90);body:str=Field(min_length=1,max_length=16000);kind:str='docx'
class Design(BaseModel):image:str=Field(min_length=700,max_length=3700000);request:str=Field('',max_length=600);model:str=Field('',max_length=100)
class Task(BaseModel):task:str=Field(min_length=1,max_length=2200)
class Options(BaseModel):goal:str=Field(min_length=1,max_length=200);options:list[dict]=Field(min_length=2,max_length=6)
class Delegate(BaseModel):task:str=Field(min_length=1,max_length=1500);roles:list[str]=Field(default_factory=lambda:['Architect','Developer','Reviewer'],max_length=4)
class Hub(BaseModel):tool:str=Field(min_length=1,max_length=45);payload:dict=Field(default_factory=dict)
class Steps(BaseModel):steps:list[dict]=Field(min_length=1,max_length=6)
class Folder(BaseModel):folder:str=Field(min_length=1,max_length=1024)
class Switch(Yes):enabled:bool

@router.get('/health')
async def health():return await sync(c.health_review)
@router.get('/privacy')
async def privacy():return await sync(c.privacy_report)
@router.get('/timeline')
async def timeline():return await sync(c.trace_list)
@router.get('/approvals')
async def approvals():return await sync(c.approvals)
@router.post('/approvals/{id}/deny')
async def deny(id:str,body:Yes):yes(body.confirmed);return await sync(c.deny,id)
@router.post('/approvals/{id}/review-remote')
async def approve_remote(id:str,body:Yes):yes(body.confirmed);return await sync(c.approve_remote,id)

@router.get('/branches')
async def branches():return await sync(c.branch_list)
@router.post('/branches')
async def new_branch(body:NewBranch):return await sync(c.branch_new,body.title,body.parent)
@router.get('/branches/{id}')
async def messages(id:str):return await sync(c.branch_messages,id)
@router.post('/branches/{id}/messages')
async def message(id:str,body:Entry):return await sync(c.branch_add,id,body.role,body.body)

@router.get('/workspaces')
async def workspaces():return await sync(c.workspace_list)
@router.post('/workspaces')
async def save_workspace(body:Workspace):return await sync(c.workspace_save,body.title,body.folder,body.snapshot)
@router.post('/workspaces/{id}/restore')
async def restore_workspace(id:str,body:Yes):yes(body.confirmed);return await sync(c.workspace_restore,id)
@router.post('/context')
async def context(body:Context):return await sync(c.context_preview,body.files,body.clipboard)

@router.post('/pair/preview')
async def patch_preview(body:Patch):return await sync(c.change_preview,body.path,body.replacement)
@router.post('/pair/suggest')
async def patch_suggest(body:Suggest):return await asynchronous(c.change_suggest,body.path,body.instructions)
@router.post('/pair/apply')
async def patch_apply(body:Token):yes(body.confirmed);return await sync(c.change_apply,body.token)
@router.post('/pair/rollback')
async def patch_rollback(body:Receipt):yes(body.confirmed);return await sync(c.change_rollback,body.receipt)
@router.post('/project/plan')
async def project_plan(body:Task):return await asynchronous(c.app_architect,body.task)
@router.post('/project/static-tests')
async def static_tests(body:Folder):return await sync(c.test_report,body.folder)
@router.post('/decision')
async def decision(body:Options):return await sync(c.choice_simulation,body.goal,body.options)

@router.post('/artifacts/preview')
async def artifact_preview(body:Artifact):return await sync(c.artifact_preview,body.title,body.body,body.kind)
@router.post('/artifacts/export')
async def artifact_export(body:Token):yes(body.confirmed);return await sync(c.artifact_commit,body.token)
@router.post('/design-to-code')
async def design_to_code(body:Design):return await asynchronous(c.design_to_code,body.image,body.request,body.model)

@router.get('/hub')
async def hub():return await sync(c.hub_list)
@router.post('/hub/preview')
async def hub_preview(body:Hub):return await sync(c.hub_preview,body.tool,body.payload)
@router.post('/hub/run')
async def hub_run(body:Token):yes(body.confirmed);return await asynchronous(c.hub_run,body.token)
@router.post('/agents/delegate')
async def delegate(body:Delegate):return await asynchronous(c.delegate,body.task,body.roles)
@router.post('/agents/debug')
async def debug(body:Steps):return await asynchronous(c.agent_debug,body.steps)

@router.get('/watches')
async def watches():return await sync(c.watcher_list)
@router.post('/watches')
async def watch(body:Folder):return await sync(c.watcher_create,body.folder)
@router.post('/watches/poll')
async def poll(body:Yes):yes(body.confirmed);return await sync(c.watcher_poll)
@router.post('/watches/{id}/switch')
async def watch_switch(id:str,body:Switch):yes(body.confirmed);return await sync(c.watcher_switch,id,body.enabled)

@router.get('/collaboration')
async def collaboration():return await sync(c.collaboration)
@router.post('/collaboration/import')
async def collab_import(body:Yes):yes(body.confirmed);return await sync(c.remote_to_inbox)
