"""Permission-gated endpoints for JARVIS Infinity."""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_infinity as inf
from backend.core.operation_errors import EXPECTED_OPERATION_ERRORS

router=APIRouter(prefix='/nexus/infinity',tags=['INFINITY V5'])

def require(confirmed):
    if not confirmed: raise HTTPException(403,'Confirm this operation from the desktop first.')

def failure(exc):
    if isinstance(exc,(ValueError,RuntimeError,FileNotFoundError)): raise HTTPException(400,str(exc)) from exc
    raise HTTPException(503,'Local Infinity service unavailable.') from exc

class Yes(BaseModel): confirmed:bool=False
class Node(BaseModel): title:str=Field(min_length=1,max_length=100);kind:str='note';detail:str=Field('',max_length=4000)
class Link(BaseModel): source:int;target:int;label:str=Field('related to',min_length=1,max_length=80)
class VaultNote(BaseModel): title:str=Field(min_length=1,max_length=100);content:str=Field(min_length=1,max_length=10000);password:str=Field(min_length=10,max_length=500)
class VaultOpen(BaseModel): password:str=Field(min_length=1,max_length=500)
class FilePath(BaseModel): path:str=Field(min_length=1,max_length=1024);confirmed:bool=False
class TeamTask(BaseModel): task:str=Field(min_length=1,max_length=1600);prefer_cloud:bool=False
class Translation(BaseModel): text:str=Field(min_length=1,max_length=4000);target:str=Field(min_length=2,max_length=70)
class Code(BaseModel): code:str=Field(min_length=1,max_length=20000);language:str='python'
class ModelTask(BaseModel): model:str=Field(min_length=1,max_length=100);prompt:str=Field(min_length=1,max_length=1000)
class ToolState(BaseModel): enabled:bool
class RouteQuery(BaseModel): task:str=Field(min_length=1,max_length=1600)

@router.get('/health')
async def health():
    return {'ok':True,'version':'5.0.0','modules':len(inf.TOOL_HUB),'privacy':'manual permissions, local first'}
@router.get('/graph')
async def graph():return await asyncio.to_thread(inf.graph)
@router.post('/graph/nodes')
async def add_node(q:Node):
    try:return await asyncio.to_thread(inf.create_node,q.title,q.kind,q.detail)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
@router.post('/graph/links')
async def add_link(q:Link):
    try:return await asyncio.to_thread(inf.link_nodes,q.source,q.target,q.label)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
@router.delete('/graph/nodes/{id}')
async def del_node(id:int,q:Yes):
    require(q.confirmed);return await asyncio.to_thread(inf.delete_node,id)
@router.get('/vault')
async def vault_list():return await asyncio.to_thread(inf.vault_list)
@router.post('/vault')
async def vault_add(q:VaultNote):
    try:return await asyncio.to_thread(inf.vault_add,q.title,q.content,q.password)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
@router.post('/vault/{id}/open')
async def vault_open(id:int,q:VaultOpen):
    try:return await asyncio.to_thread(inf.vault_open,id,q.password)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
@router.delete('/vault/{id}')
async def vault_del(id:int,q:Yes):
    require(q.confirmed);return await asyncio.to_thread(inf.vault_delete,id)
@router.get('/snapshots')
async def snapshots():return await asyncio.to_thread(inf.snapshot_list)
@router.post('/snapshots')
async def snapshot(q:FilePath):
    require(q.confirmed)
    try:return await asyncio.to_thread(inf.snapshot_file,q.path)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
@router.post('/snapshots/{id}/restore')
async def restore(id:str,q:Yes):
    require(q.confirmed)
    try:return await asyncio.to_thread(inf.restore_snapshot,id)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
@router.get('/tools')
async def tools():return await asyncio.to_thread(inf.tools_list)
@router.put('/tools/{key}')
async def tool(key:str,q:ToolState):
    try:return await asyncio.to_thread(inf.tool_enable,key,q.enabled)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
@router.post('/inspect-code')
async def inspect(q:Code):
    try:return await asyncio.to_thread(inf.inspect_code,q.code,q.language)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
@router.post('/team')
async def team(q:TeamTask):
    try:return await inf.ai_team(q.task,q.prefer_cloud)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
@router.post('/translate')
async def translate(q:Translation):
    try:return await inf.translate(q.text,q.target)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
@router.post('/benchmark')
async def benchmark(q:ModelTask):
    try:return await inf.benchmark(q.prompt,q.model)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
@router.post('/router')
async def route(q:RouteQuery):return inf.route_info(q.task)

@router.get('/skills')
async def skills():
    try:return await asyncio.to_thread(inf.load_skills)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)

@router.post('/skills/{id}/run')
async def run_skill(id:str,q:Yes):
    require(q.confirmed)
    try:return await asyncio.to_thread(inf.run_skill,id)
    except EXPECTED_OPERATION_ERRORS as exc:failure(exc)
