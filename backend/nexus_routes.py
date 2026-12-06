"""Opt-in JARVIS upgrade endpoints. Imported by the existing FastAPI app."""
from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend import nexus_phone as phone
from backend import nexus_services as service
from backend import nexus_vision as vision
from backend.core.operation_errors import EXPECTED_OPERATION_ERRORS

router = APIRouter(prefix='/nexus', tags=['NEXUS ULTIMATE'])

class Query(BaseModel):
    query: str = Field(min_length=1, max_length=1500)
    limit: int = Field(5, ge=1, le=8)

class DocumentQuestion(BaseModel):
    path: str = Field(min_length=1, max_length=1024)
    question: str = Field(min_length=1, max_length=1200)
    language: str = Field('English', max_length=30)

class CodingQuestion(BaseModel):
    question: str = Field(min_length=1, max_length=2500)
    code: str = Field('', max_length=18000)
    path: str = Field('', max_length=1024)
    language: str = Field('English', max_length=30)

class ScreenQuestion(BaseModel):
    question: str = Field('Describe what is on the screen', max_length=1400)
    confirmed: bool = False

class ReminderCreate(BaseModel):
    title: str = Field(min_length=1, max_length=240)
    due_at: str = Field(min_length=15, max_length=45)

class PlanRequest(BaseModel):
    task: str = Field(min_length=1, max_length=1500)

class PlanExecute(BaseModel):
    plan_id: str = Field(min_length=1, max_length=100)
    confirmed: bool = False

class EmailRequest(BaseModel):
    to: str = Field(min_length=3, max_length=250)
    subject: str = Field('', max_length=200)
    body: str = Field(min_length=1, max_length=12000)
    confirmed: bool = False

class CameraRequest(BaseModel):
    image: str = Field(min_length=100, max_length=4_100_000)
    confirmed: bool = False

class Yes(BaseModel):
    confirmed: bool = False


def require_confirmation(ok):
    if not ok:
        raise HTTPException(status_code=403, detail='Explicit user confirmation required.')


def fail(exc):
    if isinstance(exc, (ValueError, TypeError, RuntimeError)):
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    raise HTTPException(status_code=503, detail='Local service unavailable.') from exc

@router.get('/system')
async def system():
    return await asyncio.to_thread(service.system_health)

@router.post('/search')
async def search(req: Query):
    try: return await service.internet_search(req.query, req.limit)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.post('/screen')
async def screen(req: ScreenQuestion):
    require_confirmation(req.confirmed)
    try: return await service.analyze_screen(req.question)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.post('/document')
async def document(req: DocumentQuestion):
    try: return await service.document_question(req.path,req.question,req.language)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.post('/code')
async def code(req: CodingQuestion):
    try: return await service.coding_helper(req.question,req.code,req.path,req.language)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.get('/reminders')
async def reminders():
    return {'ok':True,'reminders':await asyncio.to_thread(service.list_reminders)}

@router.get('/reminders/due')
async def due():
    return {'ok':True,'due':await asyncio.to_thread(service.pop_due_reminders)}

@router.post('/reminders')
async def create_reminder(req: ReminderCreate):
    try: return await asyncio.to_thread(service.add_reminder,req.title,req.due_at)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.delete('/reminders/{item_id}')
async def delete_reminder(item_id: int):
    return await asyncio.to_thread(service.dismiss_reminder,item_id)

@router.post('/agent/plan')
async def plan(req: PlanRequest):
    try: return await service.create_agent_plan(req.task)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.post('/agent/execute')
async def execute(req: PlanExecute):
    require_confirmation(req.confirmed)
    try: return await asyncio.to_thread(service.execute_agent_plan, req.plan_id)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.post('/email/send')
async def email_send(req: EmailRequest):
    require_confirmation(req.confirmed)
    try: return await asyncio.to_thread(service.send_email, req.to,req.subject,req.body)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.get('/email/inbox')
async def email_inbox():
    try: return await asyncio.to_thread(service.inbox_preview)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.post('/face/enroll')
async def enroll(req: CameraRequest):
    require_confirmation(req.confirmed)
    try: return await asyncio.to_thread(vision.enroll,req.image)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.post('/face/check')
async def face_check(req: CameraRequest):
    require_confirmation(req.confirmed)
    try: return await asyncio.to_thread(vision.match,req.image)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.post('/face/delete')
async def face_delete(req: Yes):
    require_confirmation(req.confirmed)
    return await asyncio.to_thread(vision.clear_faces)

@router.post('/gesture')
async def gesture(req: CameraRequest):
    require_confirmation(req.confirmed)
    try: return await asyncio.to_thread(vision.gesture,req.image)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.post('/phone/start')
async def phone_start(req: Yes):
    require_confirmation(req.confirmed)
    try: return await asyncio.to_thread(phone.start)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.post('/phone/stop')
async def phone_stop():
    return await asyncio.to_thread(phone.stop)

@router.get('/phone/requests')
async def phone_requests():
    return phone.requests()

@router.delete('/phone/requests/{request_id}')
async def phone_dismiss(request_id: str):
    return phone.dismiss(request_id)

@router.get('/capabilities')
async def capabilities():
    import importlib.util
    extra = ['psutil','pypdf','docx','ddgs','mediapipe','cv2']
    return {'ok':True, 'optional_installed':{name:importlib.util.find_spec(name) is not None for name in extra},
            'service_rules':'Cameras, screen capture, email sending, LAN access and desktop workflows require approval.',
            'vision_model':__import__('os').getenv('VISION_MODEL','llava:7b')}

@router.get('/voice-models')
async def voice_models():
    folder = service.ROOT / 'models'
    names = sorted(p.name for p in folder.glob('vosk-model*') if p.is_dir())
    return {'ok':True,'models':names,'default':'vosk-model-small-en-us-0.15'}

class ScheduleRequest(BaseModel):
    plan_id: str = Field(min_length=1,max_length=100)
    title: str = Field(min_length=1,max_length=240)
    due_at: str = Field(min_length=15,max_length=45)
    confirmed: bool = False

@router.post('/schedules')
async def schedule_plan(req: ScheduleRequest):
    require_confirmation(req.confirmed)
    try: return await asyncio.to_thread(service.schedule_agent_plan, req.plan_id,req.title,req.due_at)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)

@router.post('/schedules/{schedule_id}/run')
async def run_scheduled(schedule_id: int, req: Yes):
    require_confirmation(req.confirmed)
    try: return await asyncio.to_thread(service.run_scheduled_plan,schedule_id)
    except EXPECTED_OPERATION_ERRORS as exc: fail(exc)
