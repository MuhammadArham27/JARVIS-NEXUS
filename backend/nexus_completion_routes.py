"""Explicit opt-in endpoints for optional JARVIS integrations."""
import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import device_crypto
from backend import nexus_completion as completion

router=APIRouter(prefix='/nexus/completion', tags=['JARVIS 15.2 completion'])

class AudioRequest(BaseModel):
    path: str = Field(min_length=1,max_length=4096)
    confirmed: bool=False

class CompareRequest(BaseModel):
    reference: str = Field(min_length=1,max_length=4096)
    sample: str = Field(min_length=1,max_length=4096)
    confirmed: bool=False

async def guarded(fn,*args):
    try:
        return await asyncio.to_thread(fn,*args)
    except (ValueError,PermissionError) as exc:
        raise HTTPException(status_code=403 if isinstance(exc,PermissionError) else 400,detail=str(exc))
    except (RuntimeError,FileNotFoundError) as exc:
        raise HTTPException(status_code=503,detail=str(exc))

@router.get('/status')
async def status():return completion.status()

@router.get('/sync/status')
async def sync():return device_crypto.status()

@router.post('/audio/inspect')
async def inspect(body: AudioRequest):return await guarded(completion.audio_summary,body.path,body.confirmed)

@router.post('/audio/diarize')
async def diarize(body: AudioRequest):return await guarded(completion.speaker_diarization,body.path,body.confirmed)

@router.post('/audio/similarity')
async def similarity(body: CompareRequest):return await guarded(completion.voice_similarity,body.reference,body.sample,body.confirmed)
