import asyncio

import pytest

from backend.core.events import Event, EventBus, EventKind, Outcome
from backend.core.jobs import JobManager
from backend.core.policy import Policy, Risk, Rule
from backend.core.resilience import CircuitBreaker, CircuitOpen, RequestCache
from backend.core.store import Store


@pytest.fixture
def store(tmp_path):
    return Store(tmp_path / "core.db")

def test_policy_denies_default_untrusted_and_unconfirmed(store):
    p=Policy(store,{"send":Rule("messages",Risk.HIGH,outbound=True)})
    with pytest.raises(PermissionError): p.check("send",trusted_user=True,confirmed=True,strong_verified=True)
    p.configure_feature("messages",enabled=True,permitted=True)
    for args in ({},{"trusted_user":True},{"trusted_user":True,"confirmed":True}):
        with pytest.raises(PermissionError): p.check("send",**args)
    p.check("send",trusted_user=True,confirmed=True,strong_verified=True)
    p.set_privacy(True)
    with pytest.raises(PermissionError): p.check("send",trusted_user=True,confirmed=True,strong_verified=True)
    p.set_privacy(False)
    p.lockdown()
    with pytest.raises(PermissionError): p.check("send",trusted_user=True,confirmed=True,strong_verified=True)

def test_audit_tamper(store):
    p=Policy(store,{"read":Rule("local",Risk.LOW,consequential=False)})
    p.configure_feature("local",enabled=True,permitted=True)
    assert p.verify_audit()
    with store.transaction() as c:
        c.execute("UPDATE audit SET outcome='changed' WHERE id=1")
    assert not p.verify_audit()

def test_events_dead_letter_and_no_execution_on_replay(store):
    bus=EventBus(store,known_features={"local"})
    calls=[]
    async def broken(event):
        calls.append(event)
        raise RuntimeError("sensitive exception ignored")
    bus.subscribe(EventKind.JOB,"worker",broken)
    asyncio.run(bus.publish(Event(EventKind.JOB,"local",Outcome.STARTED)))
    assert len(bus.replay())==1 and len(calls)==1
    with store.transaction() as c:
        assert c.execute("SELECT count(*) FROM dead_letters").fetchone()[0]==1

def test_breaker_half_open():
    time=[0.]
    b=CircuitBreaker(1,5,lambda:time[0])
    def fail(): raise OSError()
    with pytest.raises(OSError): b.call(fail)
    with pytest.raises(CircuitOpen): b.call(lambda:1)
    time[0]=6
    assert b.call(lambda:1)==1

def test_cache_privacy_and_expiry():
    time=[0.]
    c=RequestCache(2,5,lambda:time[0])
    k=c.key("model","question",{})
    c.put(k,"secret")
    assert c.get(k) is None
    c.put(k,"public answer",privacy_safe=True)
    assert c.get(k)=="public answer"
    time[0]=6
    assert c.get(k) is None

def test_jobs_progress_and_rejected_kind(store):
    m=JobManager(store,{"demo":lambda stop,progress:progress(50)})
    with pytest.raises(ValueError): m.create("unregistered")
    jid=m.create("demo")
    assert m.run(jid)=="completed"
    assert m.status(jid)["progress"]==100
