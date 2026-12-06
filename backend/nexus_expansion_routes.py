"""Authenticated expansion API. No outbound execution or model-directed actions."""
import asyncio

from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel, Field, StrictBool

from backend import nexus_complete
from backend import nexus_expansion as s
from backend.core.capabilities import discover
from backend.core.events import Event, EventKind, Outcome
from backend.core.governor import ResourceGovernor
from backend.core.operation_errors import EXPECTED_OPERATION_ERRORS
from backend.core.resilience import CircuitOpen

_governor=ResourceGovernor()

router=APIRouter(prefix="/nexus/expansion",tags=["Expansion local tools"])

class Confirm(BaseModel):
    confirmed: StrictBool=False

class Configuration(Confirm):
    enabled: StrictBool=False
    permitted: StrictBool=False

class RecordInput(Confirm):
    fields: dict[str,str]=Field(max_length=8)

class Review(Confirm):
    correct: StrictBool

class ToolInput(Confirm):
    text: str=Field(default="",max_length=16000)
    path: str=Field(default="",max_length=1024)
    date: str=Field(default="",max_length=80)
    id: str=Field(default="",max_length=64)
    model: str=Field(default="",max_length=100)
    models: list[str]=Field(default_factory=list,max_length=3)

class Privacy(Confirm):
    enabled: StrictBool

def authorize(token):
    try:nexus_complete.need_session(token)
    except PermissionError:raise HTTPException(403,"Authenticate with your existing local passphrase.")

def confirmed(value):
    if value is not True:raise HTTPException(403,"Explicit confirmation required.")

def known(kind, choices):
    if kind not in choices:raise HTTPException(404,"Unknown feature.")

async def call(fn,*args,**kwargs):
    try:return await asyncio.to_thread(fn,*args,**kwargs)
    except PermissionError:raise HTTPException(403,"Permission denied or feature disabled.")
    except (ValueError,OSError,KeyError,TypeError,UnicodeError,SyntaxError):raise HTTPException(400,"Invalid input or selected resource unavailable.")
    except CircuitOpen:raise HTTPException(503,"Local model temporarily unavailable.")
    except EXPECTED_OPERATION_ERRORS:raise HTTPException(503,"Local operation unavailable.")

async def event(kind,outcome):
    await s.state()[2].publish(Event(EventKind.SERVICE,kind,outcome))

@router.get("/catalog")
async def catalog(x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session)
    return await call(s.catalog)

@router.get("/capabilities")
async def capabilities(x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session)
    return await call(discover)

@router.get("/events")
async def events(x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session)
    return await call(lambda:s.state()[2].replay(100))

@router.post("/features/{kind}")
async def configure(kind:str,data:Configuration,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);confirmed(data.confirmed);known(kind,s.FEATURES)
    await call(s.configure,kind,data.enabled,data.permitted)
    await event(kind,Outcome.COMPLETED)
    return {"configured":True}

@router.get("/records/{kind}")
async def list_records(kind:str,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);known(kind,s.RECORDS)
    # Reading already-approved stored records does not run actions or inspect hardware.
    # A server-side policy check is still required for the feature.
    await call(s.approve,kind,True)
    return {"records":await call(s.records,kind)}

@router.post("/records/{kind}")
async def create_record(kind:str,data:RecordInput,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);known(kind,s.RECORDS)
    await call(s.approve,kind,data.confirmed)
    result=await call(s.save_record,kind,data.fields)
    await event(kind,Outcome.COMPLETED)
    return result

@router.put("/records/{kind}/{ident}")
async def edit_record(kind:str,ident:str,data:RecordInput,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);known(kind,s.RECORDS)
    await call(s.approve,kind,data.confirmed)
    result=await call(s.edit_record,kind,ident,data.fields)
    await event(kind,Outcome.COMPLETED)
    return result

class FactRevision(Confirm):
    text: str=Field(min_length=1,max_length=16000)
    effective_at: str=Field(min_length=1,max_length=80)

@router.post("/temporal/{ident}/revise")
async def revise_fact(ident:str,data:FactRevision,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session)
    await call(s.approve,"temporal",data.confirmed)
    result=await call(s.revise_fact,ident,data.text,data.effective_at)
    await event("temporal",Outcome.COMPLETED)
    return result

@router.delete("/records/{kind}/{ident}")
async def delete_record(kind:str,ident:str,data:Confirm,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);known(kind,s.RECORDS)
    await call(s.approve,kind,data.confirmed)
    result=await call(s.remove_record,kind,ident)
    await event(kind,Outcome.COMPLETED)
    return result

@router.post("/flashcards/{ident}/review")
async def review(ident:str,data:Review,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session)
    await call(s.approve,"flashcards",data.confirmed)
    result=await call(s.review_flashcard,ident,data.correct)
    await event("flashcards",Outcome.COMPLETED)
    return result

@router.post("/tools/{kind}")
async def tool(kind:str,data:ToolInput,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);known(kind,s.TOOLS)
    await call(s.approve,kind,data.confirmed)
    # Local model output is never parsed as a command. No new OS actions are offered.
    def run_bounded():
        with _governor.admission():
            return s.perform(kind,text=data.text,path=data.path,date=data.date,id=data.id,model=data.model,models=data.models)
    result=await call(run_bounded)
    from backend.core.policy import append_audit
    def record_success():
        with s.state()[0].transaction() as c:
            append_audit(c,kind,"run","completed")
    await call(record_success)
    await event(kind,Outcome.COMPLETED)
    return result

@router.post("/privacy")
async def privacy(data:Privacy,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);confirmed(data.confirmed)
    await call(lambda:s.state()[1].set_privacy(data.enabled))
    await event("guardian",Outcome.COMPLETED)
    if data.enabled:
        from backend import nexus_phone
        await call(nexus_phone.stop)
    return {"enabled":data.enabled,"scope":"Conservative application API gate; not an OS firewall."}

@router.post("/lockdown")
async def lockdown(data:Confirm,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);confirmed(data.confirmed)
    await call(lambda:s.state()[1].lockdown())
    await event("guardian",Outcome.COMPLETED)
    from backend import nexus_phone
    await call(nexus_phone.stop)
    return {"locked":True,"scope":"New API actions and phone bridge blocked; active legacy operations may finish."}

@router.get("/safety")
async def safety():
    from backend.core.emergency import flags
    return await call(flags)

@router.post("/unlock")
async def unlock(data:Confirm,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);confirmed(data.confirmed)
    await call(lambda:s.state()[1].unlock())
    await event("guardian",Outcome.COMPLETED)
    return {"locked":False,"notice":"Previously revoked permissions remain disabled."}
