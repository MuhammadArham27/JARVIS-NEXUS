"""Local-only opt-in JARVIS 15.3 completion integrations."""
import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_completion_plus as c

router=APIRouter(prefix='/nexus/completion-plus',tags=['Completion 15.3'])

class BundleCreate(BaseModel):
    passphrase:str=Field(min_length=14,max_length=512)
    confirmed:bool=False
    include_legacy:bool=True
    compartments:list[str]|None=None

class BundleOpen(BaseModel):
    path:str=Field(min_length=1,max_length=4096)
    passphrase:str=Field(min_length=14,max_length=512)

class BundleApply(BundleOpen):
    sha256:str=Field(min_length=64,max_length=64)
    confirmed:bool=False
    apply_preferences:bool=False

class Preference(BaseModel):
    key:str=Field(min_length=1,max_length=50)
    value:str=Field(min_length=1,max_length=80)
    confirmed:bool=False

class StaticApp(BaseModel):
    folder:str=Field(min_length=1,max_length=4096)
    confirmed:bool=False

async def safe(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except PermissionError as e:raise HTTPException(403,str(e))
    except (ValueError,TypeError,FileNotFoundError,NotADirectoryError) as e:raise HTTPException(400,str(e))

@router.get('/status')
async def status():return c.status()

@router.get('/preferences')
async def prefs():return await safe(c.preference_list)

@router.post('/preferences')
async def prefs_save(x:Preference):return await safe(c.preference_set,x.key,x.value,x.confirmed)

@router.post('/sync/export')
async def export(x:BundleCreate):return await safe(c.export_bundle,x.passphrase,x.confirmed,x.include_legacy,x.compartments)

@router.post('/sync/preview')
async def preview(x:BundleOpen):return await safe(c.import_preview,x.path,x.passphrase)

@router.post('/sync/import')
async def apply(x:BundleApply):return await safe(c.import_apply,x.path,x.passphrase,x.sha256,x.confirmed,x.apply_preferences)

@router.post('/apps/verify-release')
async def verify(x:StaticApp):return await safe(c.app_release_verify,x.folder,x.confirmed)

class ChallengeVerify(BaseModel):
    challenge_id:str=Field(min_length=12,max_length=64)
    reference:str=Field(min_length=1,max_length=4096)
    sample:str=Field(min_length=1,max_length=4096)
    model_dir:str=Field(min_length=1,max_length=4096)
    confirmed:bool=False

class ChallengeStart(BaseModel):
    confirmed:bool=False

@router.post('/voice/challenge')
async def challenge(x:ChallengeStart):return await safe(c.voice_challenge_start,x.confirmed)

@router.post('/voice/check')
async def voicecheck(x:ChallengeVerify):return await safe(c.voice_challenge_check,x.challenge_id,x.reference,x.sample,x.model_dir,x.confirmed)
