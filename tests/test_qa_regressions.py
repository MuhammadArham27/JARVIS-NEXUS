"""Additional QA regressions; all use synthetic data and mocked hardware."""
import sqlite3

import pytest
from starlette.websockets import WebSocketDisconnect

from backend import nexus_expansion
from backend.core.sqlite_connection import ClosingConnection


def test_connection_closes_on_commit_and_rollback(tmp_path):
    path=tmp_path/"connection.db"
    with sqlite3.connect(path,factory=ClosingConnection) as c:
        c.execute("CREATE TABLE items (value TEXT)")
        c.execute("INSERT INTO items VALUES ('committed')")
    with pytest.raises(sqlite3.ProgrammingError):
        c.execute("SELECT 1")
    with pytest.raises(RuntimeError), sqlite3.connect(path,factory=ClosingConnection) as failed:
        failed.execute("INSERT INTO items VALUES ('rolled back')")
        raise RuntimeError("synthetic")
    with pytest.raises(sqlite3.ProgrammingError):
        failed.execute("SELECT 1")
    with sqlite3.connect(path,factory=ClosingConnection) as verify:
        assert verify.execute("SELECT value FROM items").fetchall()==[("committed",)]

def test_emergency_http_gate(client):
    policy=nexus_expansion.state()[1]
    policy.set_privacy(True)
    try:
        assert client.get("/health").status_code==200
        assert client.get("/memory").status_code==403
        assert client.post("/chat",json={"message":"synthetic"}).status_code==403
        assert client.post("/automation/execute",json={"action":"open_app","app":"notepad","confirmed":True}).status_code==403
    finally:
        policy.set_privacy(False)

def test_voice_rejects_untrusted_origin(client):
    with pytest.raises(WebSocketDisconnect) as err, client.websocket_connect("/voice",headers={"origin":"https://untrusted.invalid"}):
        pass
    assert err.value.code==1008

def test_voice_privacy_rejection(client):
    policy=nexus_expansion.state()[1]
    policy.set_privacy(True)
    try:
        with pytest.raises(WebSocketDisconnect) as err, client.websocket_connect("/voice"):
            pass
        assert err.value.code==1008
    finally:
        policy.set_privacy(False)

def test_voice_mock_stream_reconnect(client,monkeypatch):
    from backend import main
    closed=[]
    class Stream:
        def __init__(self,**kwargs): pass
        def __enter__(self): return self
        def __exit__(self,*args): closed.append(True)
    monkeypatch.setattr(main.sd,"RawInputStream",Stream)
    # No hardware access; two connections must both reach listening and clean up.
    for _ in range(2):
        with client.websocket_connect("/voice") as ws:
            assert ws.receive_json()["status"]=="listening"
    assert len(closed)==2


def test_expansion_authenticated_crud_and_logout(client):
    # Synthetic account in the disposable test database.
    password="synthetic-qa-passphrase-only"
    r=client.post("/nexus/complete/auth/enroll",json={"passphrase":password,"confirmed":True})
    assert r.status_code==200
    r=client.post("/nexus/complete/auth/login",json={"passphrase":password})
    assert r.status_code==200
    h={"X-Jarvis-Session":r.json()["token"]}
    prefix="/nexus/expansion"
    try:
        assert client.get(prefix+"/catalog",headers=h).status_code==200
        assert client.get(prefix+"/records/traits",headers=h).status_code==403
        config={"enabled":True,"permitted":True}
        assert client.post(prefix+"/features/traits",headers=h,json={**config,"confirmed":False}).status_code==403
        assert client.post(prefix+"/features/traits",headers=h,json={**config,"confirmed":True}).status_code==200
        assert client.get(prefix+"/records/traits",headers=h).json()["records"]==[]
        data={"fields":{"title":"QA preference","text":"తెలుగు"},"confirmed":True}
        r=client.post(prefix+"/records/traits",headers=h,json=data)
        assert r.status_code==200
        ident=r.json()["id"]
        assert client.put(prefix+"/records/traits/"+ident,headers=h,json={**data,"confirmed":False}).status_code==403
        data["fields"]["text"]="Python"
        assert client.put(prefix+"/records/traits/"+ident,headers=h,json=data).status_code==200
        assert client.get(prefix+"/records/traits",headers=h).json()["records"][0]["text"]=="Python"
        assert client.request("DELETE",prefix+"/records/traits/"+ident,headers=h,json={"confirmed":False}).status_code==403
        assert client.request("DELETE",prefix+"/records/traits/"+ident,headers=h,json={"confirmed":True}).status_code==200
        assert client.get(prefix+"/records/traits",headers=h).json()["records"]==[]
        assert client.get(prefix+"/events",headers=h).status_code==200
        assert client.get(prefix+"/safety",headers=h).status_code==200
    finally:
        client.post(prefix+"/features/traits",headers=h,json={"enabled":False,"permitted":False,"confirmed":True})
        assert client.post("/nexus/complete/auth/logout",headers=h).status_code==200
    assert client.get(prefix+"/catalog",headers=h).status_code==403

def test_validation_does_not_reflect_private_input(client):
    marker="synthetic-private-marker"
    r=client.post("/nexus/messages/send",json={"review_id":"test","passphrase":marker,"confirmed":"not-bool"})
    assert r.status_code==422
    assert marker not in r.text
