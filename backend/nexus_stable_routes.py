"""Stable Edition API; deliberately limited to local read-only and reviewed actions."""
import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_stable as s

router=APIRouter(prefix='/nexus/stable',tags=['Stable Edition v16'])

class Prompt(BaseModel):
    text:str=Field(min_length=1,max_length=400)
class MissionRequest(BaseModel):
    steps:list[dict]=Field(min_length=1,max_length=8)
class RunRequest(BaseModel):
    sha256:str=Field(min_length=64,max_length=64)
    confirmed:bool=False

async def run(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except PermissionError as exc:raise HTTPException(403,str(exc))
    except (ValueError,FileNotFoundError,OSError) as exc:raise HTTPException(400,str(exc))

@router.get('/health')
async def health():return await run(s.health)
@router.get('/models')
async def models():return await run(s.model_probe)
@router.get('/resources')
async def resources():return await run(s.resource_probe)
@router.get('/integrations')
async def integrations():return await run(s.integration_contract)
@router.post('/command/route')
async def command(request:Prompt):return await run(s.command_route,request.text)
@router.post('/command/offline')
async def offline(request:Prompt):return await run(s.offline_help,request.text)
@router.post('/missions/preview')
async def preview(request:MissionRequest):return await run(s.create_mission,request.steps)
@router.post('/missions/{mission_id}/execute')
async def execute(mission_id:str, request:RunRequest):
    return await run(s.execute_mission,mission_id,request.sha256,request.confirmed)
@router.get('/missions')
async def missions():return await run(s.list_missions)
@router.get('/missions/{mission_id}')
async def mission(mission_id:str):return await run(s.mission,mission_id)
@router.get('/receipts')
async def receipts():return await run(s.receipts)
@router.get('/recovery')
async def recovery():return await run(s.recovery_report)
