import json
import sqlite3
from contextlib import closing
from datetime import UTC, datetime, timedelta

import pytest

from backend import (
    memory,
    nexus_complete,
    nexus_eclipse,
    nexus_infinity,
    nexus_release_v19,
    nexus_services,
)


def test_health(client):
    r=client.get("/health");assert r.status_code==200
    assert r.json()["status"]=="ok"

def test_openapi(client,sandbox):
    r=client.get("/openapi.json");assert r.status_code==200
    schema=r.json()
    assert "/health" in schema["paths"]
    assert "/nexus/selftest/run" in schema["paths"]
    assert len(schema["paths"])>300
    (sandbox/"openapi-snapshot.json").write_text(json.dumps(schema,indent=2),encoding="utf-8")

@pytest.mark.parametrize("body",[{},{"message":""},{"message":"x"*10001}])
def test_chat_invalid(client,body):
    assert client.post("/chat",json=body).status_code==422

def test_memory_roundtrip(client):
    content="QA only — Python తెలుగు café ' OR 1=1 --"
    saved=memory.save_memory(content);assert saved["ok"]
    mid=saved["id"]
    assert memory.save_memory(content)["id"]==mid
    r=client.get("/memory");assert r.status_code==200
    assert any(m["id"]==mid for m in r.json()["memories"])
    r=client.get("/memory/search",params={"q":"Python"});assert r.status_code==200
    assert any(m["id"]==mid for m in r.json()["memories"])
    for body in ({},{"content":"new","confirmed":False}):
        assert client.put(f"/memory/{mid}",json=body).status_code in (403,422)
    assert client.put(f"/memory/{mid}",json={"content":"x"*1001,"confirmed":True}).status_code==422
    assert client.put(f"/memory/{mid}",json={"content":"Updated QA memory","confirmed":True}).status_code==200
    for body in ({},{"confirmed":False}):
        assert client.request("DELETE",f"/memory/{mid}",json=body).status_code==403
    assert client.request("DELETE",f"/memory/{mid}",json={"confirmed":True}).status_code==200
    assert client.request("DELETE",f"/memory/{mid}",json={"confirmed":True}).status_code==404

@pytest.mark.parametrize("confirmed",[False,None])
def test_automation_confirmation(client,confirmed):
    body={"action":"open_app","app":"notepad"}
    if confirmed is not None:body["confirmed"]=confirmed
    assert client.post("/automation/execute",json=body).status_code==403

def test_automation_bad_action(client):
    assert client.post("/automation/execute",json={"action":"shell","confirmed":True}).status_code==422

def test_origin_block(client):
    r=client.post("/automation/execute",json={"action":"open_app","confirmed":True,"app":"notepad"},
                  headers={"Origin":"https://untrusted.invalid"})
    assert r.status_code==403

def test_system(client):
    r=client.get("/nexus/system");assert r.status_code==200
    for key in ["cpu_percent","memory_percent","disk_percent","battery_percent"]:
        assert r.json()[key] is None or 0<=r.json()[key]<=100

def test_reminders(client):
    title="QA reminder తెలుగు"
    due=(datetime.now(UTC)+timedelta(days=1)).isoformat()
    r=client.post("/nexus/reminders",json={"title":title,"due_at":due});assert r.status_code==200
    rid=r.json()["id"]
    r=client.get("/nexus/reminders");assert any(x["id"]==rid for x in r.json()["reminders"])
    assert client.delete(f"/nexus/reminders/{rid}").status_code==200
    assert all(x["id"]!=rid for x in client.get("/nexus/reminders").json()["reminders"])
    assert client.post("/nexus/reminders",json={"title":"x"*241,"due_at":due}).status_code==422

def test_legacy_reminder_migration(tmp_path,monkeypatch):
    db=tmp_path/"legacy.db"
    with closing(sqlite3.connect(db)) as c, c:
        c.execute("CREATE TABLE reminders(id INTEGER PRIMARY KEY,title TEXT,due_at TEXT,completed INTEGER DEFAULT 0,delivered INTEGER DEFAULT 0,created_at TEXT)")
        c.execute("INSERT INTO reminders(id,title,due_at,created_at) VALUES(7,'old','2099','old')")
    monkeypatch.setattr(nexus_services,"DATA",tmp_path)
    monkeypatch.setattr(nexus_services,"DB",db)
    nexus_services.setup_db()
    with closing(sqlite3.connect(db)) as c, c:
        assert c.execute("SELECT id,title,action_steps FROM reminders").fetchone()==(7,"old","")

def test_blueprints(client):
    assert client.get("/nexus/omega/blueprints").status_code==200
    assert client.post("/nexus/omega/blueprints",json={"name":"QA","steps":[{"action":"shell"}]}).status_code==400
    assert client.post("/nexus/omega/blueprints",json={"name":"QA","steps":[{"action":"wait","seconds":0}]*9}).status_code==422
    r=client.post("/nexus/omega/blueprints",json={"name":"QA blueprint","steps":[{"action":"wait","seconds":0}]})
    assert r.status_code==200;bid=r.json()["id"]
    assert client.post(f"/nexus/omega/blueprints/{bid}/run",json={"confirmed":False}).status_code==403
    assert client.request("DELETE",f"/nexus/omega/blueprints/{bid}",json={"confirmed":False}).status_code==403
    assert client.request("DELETE",f"/nexus/omega/blueprints/{bid}",json={"confirmed":True}).status_code==200

@pytest.mark.parametrize("path",["../outside.txt","/outside.txt","C:/outside.txt",r"C:\outside.txt",r"\\server\share\x.txt",".env","x.db"])
def test_workspace_path_rejection(path):
    with pytest.raises((PermissionError,ValueError,FileNotFoundError)):
        nexus_complete.safe_path(path,may_not_exist=True)

def test_workspace_allowed(sandbox):
    p=nexus_complete.workspace_root()/"qa.txt"
    p.write_text("synthetic",encoding="utf-8")
    assert nexus_complete.safe_path("qa.txt").resolve()==p.resolve()

def test_document_path_rejected(tmp_path):
    f=tmp_path/"outside.txt";f.write_text("synthetic",encoding="utf-8")
    with pytest.raises(ValueError):nexus_services.approved_path(str(f))

@pytest.mark.parametrize("path,body",[
    ("/nexus/screen",{"question":"QA"}),
    ("/nexus/email/send",{"to":"qa@example.invalid","subject":"QA","body":"QA"}),
    ("/nexus/phone/start",{}),
    ("/nexus/face/delete",{}),
    ("/nexus/agent/execute",{"plan_id":"fake"}),
    ("/nexus/schedules",{"plan_id":"fake","title":"QA","due_at":"2099-01-01T00:00:00Z"}),
    ("/nexus/schedules/123/run",{}),
    ("/nexus/infinity/snapshots",{"path":"fake.txt"}),
    ("/nexus/infinity/snapshots/fake/restore",{}),
])
def test_confirmation_missing(client,path,body):
    for explicit in (False,True):
        data={**body,**({"confirmed":False} if explicit else {})}
        assert client.post(path,json=data).status_code==403

@pytest.mark.parametrize("token",[None,"invalid-session"])
def test_v19_auth_required(client,token):
    headers={"X-Jarvis-Session":token} if token else {}
    r=client.post("/nexus/v19/automation/preview",headers=headers,json={"steps":[{"action":"open_app","app":"notepad"}]})
    assert r.status_code==403

def test_vault_wrong_passphrase(client):
    r=client.post("/nexus/infinity/vault",json={"title":"QA","content":"synthetic note","password":"qa-test-passphrase"})
    assert r.status_code==200; ident=r.json()["id"]
    r=client.post(f"/nexus/infinity/vault/{ident}/open",json={"password":"wrong-test-password"})
    assert 400<=r.status_code<500
    assert "synthetic note" not in r.text
    assert client.request("DELETE",f"/nexus/infinity/vault/{ident}",json={"confirmed":True}).status_code==200

def test_selftest_confirmation(client):
    assert client.post("/nexus/selftest/run",json={"confirmed":False}).status_code==403
    assert client.get("/nexus/selftest/report").status_code==200

def test_update_path_rejects_traversal():
    for p in ("../x.py","backend/../x.py","/x.py","data/x.db","backend/.env"):
        with pytest.raises((PermissionError,ValueError)):nexus_release_v19._rel(p)


def test_agent_rejects_nonallowlisted_operation(client,monkeypatch):
    async def bad_plan(*args,**kwargs):
        return '{"steps":[{"action":"shell","command":"not permitted"}]}'
    monkeypatch.setattr(nexus_services,"generate",bad_plan)
    r=client.post("/nexus/agent/plan",json={"task":"QA reject non-allowlisted action"})
    assert 400<=r.status_code<500

def test_snapshot_roundtrip_and_tamper(client,sandbox):
    p=nexus_complete.workspace_root()/"snapshot-qa.txt"
    p.write_text("version one",encoding="utf-8")
    r=client.post("/nexus/infinity/snapshots",json={"path":str(p),"confirmed":True})
    assert r.status_code==200; ident=r.json()["id"]
    p.write_text("version two",encoding="utf-8")
    assert client.get("/nexus/infinity/snapshots").status_code==200
    r=client.post(f"/nexus/infinity/snapshots/{ident}/restore",json={"confirmed":True})
    assert r.status_code==200 and p.read_text()=="version one"
    (nexus_infinity.SNAPSHOTS/ident).write_bytes(b"tampered")
    p.write_text("do not overwrite",encoding="utf-8")
    r=client.post(f"/nexus/infinity/snapshots/{ident}/restore",json={"confirmed":True})
    assert 400<=r.status_code<500 and p.read_text()=="do not overwrite"

def test_signed_archive_tamper(tmp_path):
    import zipfile

    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
    archive=tmp_path/"update.zip"
    with zipfile.ZipFile(archive,"w") as z:z.writestr("backend/qa.py","# synthetic")
    key=Ed25519PrivateKey.generate()
    signature=key.sign(archive.read_bytes()).hex()
    public=key.public_key().public_bytes(serialization.Encoding.Raw,serialization.PublicFormat.Raw).hex()
    with zipfile.ZipFile(archive,"a") as z:z.writestr("backend/qa2.py","# altered")
    with pytest.raises(PermissionError):
        nexus_eclipse.stage_signed_update(str(archive),signature,public,confirmed=True)

def test_parallel_health(client):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=4) as pool:
        responses=list(pool.map(lambda _:client.get("/health"),range(8)))
    assert all(r.status_code==200 for r in responses)

def test_ollama_registry_mocked(client,monkeypatch):
    import httpx

    from backend import models
    # MockTransport prevents external calls, including accidental real Ollama access.
    real_client=httpx.AsyncClient
    def answer(req):
        assert req.url.path=="/api/tags"
        return httpx.Response(200,json={"models":[{"name":"qa-model","size":1024}]})
    monkeypatch.setattr(models,"OLLAMA_URL","http://127.0.0.1:1")
    def mocked(*a,**k):
        return real_client(*a,**{**k,"transport":httpx.MockTransport(answer)})
    monkeypatch.setattr(httpx,"AsyncClient",mocked)
    response=client.get("/nexus/omega/models")
    assert response.status_code==200 and response.json()["models"][0]["name"]=="qa-model"
