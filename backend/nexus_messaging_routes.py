from typing import Literal

from fastapi import APIRouter, Header
from pydantic import Field

from backend import nexus_complete
from backend import nexus_expansion as e
from backend import nexus_messaging as m
from backend.core.events import Outcome
from backend.nexus_expansion_routes import Confirm, authorize, call, confirmed, event

router=APIRouter(prefix="/nexus/messages",tags=["Reviewed outbound messages"])
class Contact(Confirm):
    label:str=Field(min_length=1,max_length=100)
    provider:Literal["email","telegram","slack","sms","whatsapp"]
    destination:str=Field(min_length=1,max_length=254)
class Draft(Confirm):
    contact_id:str=Field(min_length=1,max_length=64)
    subject:str=Field(default="",max_length=160)
    body:str=Field(min_length=1,max_length=1600)
class Send(Confirm):
    review_id:str=Field(min_length=1,max_length=80)
    passphrase:str=Field(min_length=1,max_length=128)

def configured():
    # Contact management and previews cannot send. Still require enabled permission.
    store,policy,_=e.state()
    with store.transaction() as c:
        if not policy._get(c,"flags","outbound-message") or not policy._get(c,"permissions","outbound-message") or policy._get(c,"settings","lockdown") or policy._get(c,"settings","privacy"):
            raise PermissionError("Messaging disabled")

@router.get("/contacts")
async def contacts(x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);await call(configured)
    return {"contacts":await call(m.contacts)}
@router.post("/contacts")
async def add(data:Contact,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);confirmed(data.confirmed);await call(configured)
    result=await call(m.contact_add,data.label,data.provider,data.destination)
    await event("outbound-message",Outcome.COMPLETED);return result
@router.delete("/contacts/{ident}")
async def delete(ident:str,data:Confirm,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);confirmed(data.confirmed);await call(configured)
    result=await call(m.contact_delete,ident)
    await event("outbound-message",Outcome.COMPLETED);return result
@router.post("/preview")
async def preview(data:Draft,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);confirmed(data.confirmed);await call(configured)
    return await call(m.preview,data.contact_id,data.subject,data.body,x_jarvis_session)
@router.post("/send")
async def send(data:Send,x_jarvis_session:str|None=Header(None)):
    authorize(x_jarvis_session);confirmed(data.confirmed);await call(configured)
    def verify():
        fresh=nexus_complete.authenticate(data.passphrase)
        nexus_complete.logout(fresh["token"])
        e.state()[1].check("outbound-message",confirmed=True,strong_verified=True,trusted_user=True)
    await call(verify)
    result=await call(m.execute,data.review_id,x_jarvis_session)
    await event("outbound-message",Outcome.COMPLETED if result["status"]=="provider-accepted" else Outcome.FAILED)
    return result
