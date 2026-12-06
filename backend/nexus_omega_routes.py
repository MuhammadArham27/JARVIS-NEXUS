"""Additional endpoints for locally stored user-designed automation blueprints."""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_omega as omega

router=APIRouter(prefix='/nexus/omega',tags=['NEXUS OMEGA'])

class Blueprint(BaseModel):
    name: str = Field(min_length=2,max_length=70)
    steps: list[dict] = Field(min_length=1,max_length=8)

class Confirmation(BaseModel):
    confirmed: bool = False

@router.get('/blueprints')
async def list_blueprints():
    return {'ok':True,'blueprints':await asyncio.to_thread(omega.list_blueprints)}

@router.post('/blueprints')
async def save_blueprint(payload:Blueprint):
    try: return await asyncio.to_thread(omega.add_blueprint,payload.name,payload.steps)
    except ValueError as exc: raise HTTPException(400,str(exc)) from exc

@router.delete('/blueprints/{id}')
async def delete_blueprint(id:int, request:Confirmation):
    if not request.confirmed: raise HTTPException(403,'Confirm deletion first.')
    result=await asyncio.to_thread(omega.delete_blueprint,id)
    if not result['ok']: raise HTTPException(404,'Blueprint not found.')
    return result

@router.post('/blueprints/{id}/run')
async def run_blueprint(id:int, request:Confirmation):
    if not request.confirmed: raise HTTPException(403,'Explicit confirmation required to execute desktop actions.')
    try: return await asyncio.to_thread(omega.run_blueprint,id)
    except ValueError as exc: raise HTTPException(400,str(exc)) from exc

@router.get('/events')
async def events():
    return {'ok':True,'events':await asyncio.to_thread(omega.list_events)}

@router.post('/events/clear')
async def clear_events(request:Confirmation):
    if not request.confirmed: raise HTTPException(403,'Confirm clearing the activity history first.')
    return await asyncio.to_thread(omega.clear_events)

@router.get('/models')
async def models():
    return await omega.local_models()
