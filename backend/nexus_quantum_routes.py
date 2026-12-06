"""Documented v7 local-first API. Consequential operations require explicit approval."""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_quantum as q
from backend.core.operation_errors import EXPECTED_OPERATION_ERRORS

router=APIRouter(prefix='/nexus/quantum',tags=['QUANTUM v7'])

def confirm(yes):
 if yes is not True:raise HTTPException(403,'Review and explicitly confirm this operation in JARVIS.')

def fail(error):
 if isinstance(error,PermissionError):raise HTTPException(403,str(error)) from error
 if isinstance(error,(ValueError,FileNotFoundError,FileExistsError,RuntimeError)):
  raise HTTPException(400,str(error)) from error
 raise HTTPException(503,f'Quantum tool unavailable: {type(error).__name__}') from error

async def run(fn,*args):
 try:return await asyncio.to_thread(fn,*args)
 except EXPECTED_OPERATION_ERRORS as e:fail(e)

async def async_run(fn,*args):
 try:return await fn(*args)
 except EXPECTED_OPERATION_ERRORS as e:fail(e)

class Enabled(BaseModel):enabled:bool
class Text(BaseModel):text:str=Field(min_length=1,max_length=20000)
class Query(BaseModel):query:str=Field(min_length=1,max_length=500)
class Task(BaseModel):task:str=Field(min_length=1,max_length=500)
class Path(BaseModel):path:str=Field(min_length=1,max_length=1024)
class Search(BaseModel):folder:str=Field(min_length=1,max_length=1024);query:str=Field(min_length=1,max_length=500)
class Research(Query):synthesis:bool=True;model:str|None=Field(default=None,max_length=100)
class URL(BaseModel):url:str=Field(min_length=9,max_length=1200)
class Job(BaseModel):kind:str=Field(min_length=2,max_length=50);payload:dict=Field(default_factory=dict)
class Code(BaseModel):language:str='python';source:str=Field(min_length=1,max_length=15000);confirmed:bool=False
class Secret(BaseModel):password:str=Field(min_length=12,max_length=500);path:str='';confirmed:bool=False
class Translation(BaseModel):text:str=Field(min_length=1,max_length=2000);language:str=Field(min_length=2,max_length=45)
class Benchmark(BaseModel):prompt:str=Field(min_length=1,max_length=700)
class Transcript(BaseModel):transcript:str=Field(min_length=1,max_length=20000)
class Yes(BaseModel):confirmed:bool=False
class QueueMode(BaseModel):enabled:bool;confirmed:bool=False
class WAV(BaseModel):audio:str=Field(min_length=100,max_length=4_500_000);confirmed:bool=False

@router.get('/health')
async def health():return {'ok':True,'version':'7.0.0','areas':29,'principles':['local first','consent','no host code fallback'],'experimental':['voice diarization','3D graphics','desktop window layout']}
@router.get('/permissions')
async def permissions():return await run(q.permissions)
@router.put('/permissions/{key}')
async def update_permission(key:str,body:Enabled):return await run(q.permission_set,key,body.enabled)
@router.get('/timeline')
async def timeline():return await run(q.timeline)
@router.post('/redact')
async def redaction(body:Text):return await run(q.redact,body.text)
@router.get('/models')
async def model_list():return {'ok':True,'models':await async_run(q.ollama_models)}
@router.post('/models/route')
async def model_route(body:Task):return await async_run(q.model_route,body.task)
@router.post('/research')
async def research(body:Research):return await async_run(q.research,body.query,body.synthesis,body.model)
@router.post('/files/search')
async def search_files(body:Search):return await run(q.semantic_search,body.folder,body.query)
@router.post('/files/inspect')
async def inspect(body:Path):return await run(q.static_test,body.path)
@router.post('/browser/preview')
async def browser(body:URL):return await async_run(q.browser_preview,body.url)
@router.post('/sandbox/preview')
async def sandbox_preview(body:Code):return await run(q.sandbox_preview,body.language,body.source)
@router.post('/sandbox/run')
async def sandbox_run(body:Code):
 confirm(body.confirmed);return await run(q.sandbox_run,body.language,body.source)
@router.get('/tasks')
async def tasks():return await run(q.task_list)
@router.post('/tasks')
async def task_create(body:Job):return await run(q.task_create,body.kind,body.payload)
@router.post('/tasks/{id}/run')
async def task_run(id:str,body:Yes):
 confirm(body.confirmed);return await async_run(q.task_run,id)
@router.get('/diagnostics')
async def diagnostics():return await run(q.diagnostics)
@router.get('/doctor')
async def doctor():return await run(q.doctor)
@router.get('/benchmarks')
async def benchmarks():return await run(q.metrics)
@router.post('/benchmarks/local')
async def benchmark(body:Benchmark):return await async_run(q.benchmark_model,body.prompt)
@router.get('/skills/scan')
async def scan_skills():return await run(q.inspect_skills)
@router.post('/meeting/extract')
async def meeting(body:Transcript):return await run(q.speaker_summary,body.transcript)
@router.post('/interpret')
async def interpret(body:Translation):return await async_run(q.interpret,body.text,body.language)
@router.get('/backup/status')
async def backup_status():return await run(q.backup_status)
@router.post('/backup/create')
async def backup_create(body:Secret):
 confirm(body.confirmed);return await run(q.make_backup,body.password)
@router.post('/backup/preview')
async def backup_preview(body:Secret):
 files=await run(q.restore_preview,body.path,body.password)
 return {'ok':True,'files':[{'name':name,'bytes':len(content)} for name,content in files.items()]}
@router.post('/backup/restore')
async def backup_restore(body:Secret):
 confirm(body.confirmed);return await run(q.restore_backup,body.path,body.password)

@router.post('/files/semantic')
async def semantic(body:Search):return await async_run(q.embedding_search,body.folder,body.query)
@router.post('/files/test-suggestions')
async def test_suggest(body:Path):return await async_run(q.test_suggestions,body.path)
@router.post('/browser/summary')
async def browser_summary(body:URL):return await async_run(q.browser_summary,body.url)
@router.post('/meeting/wav')
async def transcribe(body:WAV):
 confirm(body.confirmed);return await async_run(q.transcribe_wav,body.audio)
@router.get('/tasks/auto-status')
async def auto_status():return await run(q.queue_status)
@router.post('/tasks/auto-mode')
async def auto_mode(body:QueueMode):
 confirm(body.confirmed);return await async_run(q.auto_queue,body.enabled)

class ModelAsk(BaseModel):model:str=Field(min_length=1,max_length=100);prompt:str=Field(min_length=1,max_length=1500)
@router.post('/models/ask')
async def model_ask(body:ModelAsk):return await async_run(q.model_ask,body.model,body.prompt)
