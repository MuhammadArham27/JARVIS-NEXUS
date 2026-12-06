"""Thin FastAPI routes for Singularity v6. All mutating OS actions require confirmation."""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_singularity as s
from backend.core.operation_errors import EXPECTED_OPERATION_ERRORS

router=APIRouter(prefix='/nexus/singularity',tags=['SINGULARITY v6'])

def require(value):
    if value is not True:raise HTTPException(403,'Explicit desktop confirmation required.')

def fail(e):
    if isinstance(e,PermissionError):raise HTTPException(403,str(e)) from e
    if isinstance(e,(ValueError,FileNotFoundError,FileExistsError,RuntimeError)):
        raise HTTPException(400,str(e)) from e
    raise HTTPException(503,f'Singularity service unavailable: {type(e).__name__}') from e

async def work(fn,*args):
    try:return await asyncio.to_thread(fn,*args)
    except EXPECTED_OPERATION_ERRORS as e:fail(e)

class Yes(BaseModel):confirmed:bool=False
class Name(BaseModel):name:str=Field(min_length=2,max_length=60);template:str='web'
class Token(BaseModel):token:str=Field(min_length=10,max_length=100);confirmed:bool=False
class Thought(BaseModel):task:str=Field(min_length=1,max_length=2500)
class PathRequest(BaseModel):path:str=Field(min_length=1,max_length=1024)
class PathQuery(PathRequest):query:str=Field(min_length=1,max_length=1800);confirmed:bool=False
class Steps(BaseModel):steps:list[dict]=Field(min_length=1,max_length=8)
class Slides(BaseModel):title:str=Field(min_length=2,max_length=60);topics:str=Field(min_length=1,max_length=2000)
class Study(BaseModel):notes:str=Field(min_length=1,max_length=12000)
class Search(BaseModel):query:str=Field(min_length=2,max_length=100)
class Setting(BaseModel):enabled:bool
class Undo(Yes):receipt:str=Field(min_length=10,max_length=60)
class Camera(Yes):image:str=Field(min_length=700,max_length=2_800_000);question:str=Field('',max_length=600)
class Note(BaseModel):title:str=Field(min_length=1,max_length=100);body:str=Field(min_length=1,max_length=1200)

@router.get('/health')
async def health():return {'ok':True,'version':'6.0.0','modules':27,'mode':'local-first supervised','status':'source build'}
@router.get('/permissions')
async def permissions():return await work(s.permissions)
@router.put('/permissions/{key}')
async def permission(key:str, body:Setting):return await work(s.set_permission,key,body.enabled)
@router.get('/history')
async def history():return await work(s.history)
@router.get('/analytics')
async def analytics():return await work(s.analytics)
@router.get('/diagnostics')
async def diagnostics():return await work(s.diagnostics)
@router.post('/architect')
async def architect(body:Thought):
    try:return await s.architect(body.task)
    except EXPECTED_OPERATION_ERRORS as e:fail(e)
@router.post('/project/preview')
async def preview_project(body:Name):return await work(s.project_preview,body.name,body.template)
@router.post('/project/create')
async def create_project(body:Token):
    require(body.confirmed);return await work(s.project_create,body.token)
@router.post('/context')
async def context(body:PathRequest):return await work(s.context,body.path)
@router.post('/twin')
async def twin(body:Steps):return await work(s.simulate,body.steps)
@router.post('/database/schema')
async def schema(body:PathRequest):return await work(s.sqlite_schema,body.path)
@router.post('/database/query')
async def query(body:PathQuery):
    require(body.confirmed);return await work(s.sqlite_query,body.path,body.query)
@router.post('/database/suggest')
async def database_suggest(body:PathQuery):
    try:return await s.sql_suggest(body.path,body.query)
    except EXPECTED_OPERATION_ERRORS as e:fail(e)
@router.post('/slides/preview')
async def slides_preview(body:Slides):return await work(s.slides_preview,body.title,body.topics)
@router.post('/slides/create')
async def slides_create(body:Token):
    require(body.confirmed);return await work(s.slides_create,body.token)
@router.post('/documentation/preview')
async def docs_preview(body:PathRequest):return await work(s.project_docs,body.path)
@router.post('/documentation/create')
async def docs_create(body:Token):
    require(body.confirmed);return await work(s.docs_write,body.token)
@router.post('/git')
async def git(body:PathRequest):return await work(s.git_summary,body.path)
@router.post('/study')
async def study(body:Study):return await work(s.study_cards,body.notes)
@router.get('/organizer/preview')
async def organize_preview():return await work(s.download_plan)
@router.post('/organizer/apply')
async def organizer_apply(body:Token):
    require(body.confirmed);return await work(s.download_apply,body.token)
@router.post('/organizer/undo')
async def undo(body:Undo):
    require(body.confirmed);return await work(s.undo,body.receipt)
@router.post('/study/quiz')
async def study_quiz(body:Study):return await work(s.study_quiz,body.notes)
@router.post('/universal-search')
async def search(body:Search):return await work(s.universal_search,body.query)
@router.post('/video/frame')
async def video(body:Camera):
    require(body.confirmed)
    try:return await s.video_frame(body.image,body.question)
    except EXPECTED_OPERATION_ERRORS as e:fail(e)
@router.get('/extensions')
async def extensions():return await work(s.extensions)
@router.get('/device-notes')
async def device_notes():return await work(s.list_device_notes)
@router.post('/device-notes')
async def device_note(body:Note):return await work(s.save_device_note,body.title,body.body)
