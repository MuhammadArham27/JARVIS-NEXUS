"""Initial expansion regressions; run only through the isolated self-test runner."""
import pytest

from backend import nexus_expansion as e
from backend.core.governor import ResourceGovernor


@pytest.fixture
def service(tmp_path,monkeypatch):
    e.state.cache_clear()
    monkeypatch.setattr(e,"DB",tmp_path/"expansion.db")
    yield e
    e.state.cache_clear()

def test_flags_default_off(service):
    assert not any(x["enabled"] for x in service.catalog()["records"])
    with pytest.raises(PermissionError):service.approve("traits",True)

def test_confirmation_and_lockdown(service):
    service.configure("traits",True,True)
    with pytest.raises(PermissionError):service.approve("traits",False)
    service.approve("traits",True)
    service.state()[1].lockdown()
    with pytest.raises(PermissionError):service.approve("traits",True)

def test_unicode_traits_and_remove(service):
    ident=service.save_record("traits",{"title":"Preferred language","text":"తెలుగు 日本語"})["id"]
    assert service.records("traits")[0]["text"]=="తెలుగు 日本語"
    assert service.remove_record("traits",ident)["deleted"]
    assert service.records("traits")==[]

def test_temporal_query(service):
    service.configure("temporal",True,True)
    service.save_record("temporal",{"title":"Fact","text":"Old","valid_from":"2025-01-01T00:00:00Z","valid_to":"2026-01-01T00:00:00Z"})
    assert service.perform("temporal-query",date="2025-06-01T00:00:00Z")["facts"]
    assert not service.perform("temporal-query",date="2026-06-01T00:00:00Z")["facts"]

def test_calendar_overlap(service):
    service.configure("calendar",True,True)
    for start,end in [("09","11"),("10","12"),("12","13")]:
        service.save_record("calendar",{"title":"Event","start":f"2026-12-05T{start}:00:00Z","end":f"2026-12-05T{end}:00:00Z"})
    assert len(service.perform("calendar-conflicts")["conflicts"])==1

def test_finance_exact_totals(service):
    service.configure("expenses",True,True)
    for amount in ["0.10","0.20"]:
        service.save_record("expenses",{"title":"Expense","amount":amount,"currency":"INR"})
    assert service.perform("finance-summary")["totals"]["INR"]=="0.30"

def test_flashcards(service):
    ident=service.save_record("flashcards",{"title":"Question","answer":"Answer"})["id"]
    assert service.review_flashcard(ident,True)["interval_days"]==1
    assert service.review_flashcard(ident,True)["interval_days"]==2
    assert service.review_flashcard(ident,False)["interval_days"]==1

def test_path_scope_and_integrity(service,tmp_path,monkeypatch):
    monkeypatch.setenv("JARVIS_WORKSPACE",str(tmp_path))
    f=tmp_path/"sample.txt";f.write_text("original")
    service.configure("integrity",True,True)
    ident=service.save_record("integrity",{"title":"File","path":str(f)})["id"]
    assert service.perform("integrity-check",id=ident)["match"]
    f.write_text("changed")
    assert not service.perform("integrity-check",id=ident)["match"]
    for raw in ("../test.txt",r"\\server\share\file",str(tmp_path/".."/"sample.txt")):
        with pytest.raises((ValueError,OSError)):service.scoped_path(raw)

def test_url_and_html_untrusted(service):
    result=service.perform("url-risk",text="http://127.0.0.1/path")
    assert result["count"]>=2
    html=service.perform("safe-website-preview",text="<script>alert(1)</script>")["html"]
    assert "<script>" not in html and "&lt;script&gt;" in html

def test_governor_admission():
    governor=ResourceGovernor(max_concurrent=1,sample=lambda:(0,0))
    with governor.admission(), pytest.raises(RuntimeError), governor.admission():
        pass
    with pytest.raises(RuntimeError), ResourceGovernor(sample=lambda:(0,99)).admission():pass

@pytest.mark.parametrize("method,path,body",[
 ("GET","catalog",None),("GET","capabilities",None),("GET","events",None),
 ("POST","features/traits",{"enabled":True,"permitted":True,"confirmed":True}),
 ("GET","records/traits",None),("POST","records/traits",{"fields":{"title":"x","text":"y"},"confirmed":True}),
 ("DELETE","records/traits/nope",{"confirmed":True}),
 ("POST","flashcards/nope/review",{"correct":True,"confirmed":True}),
 ("POST","tools/url-risk",{"text":"https://example.invalid","confirmed":True}),
 ("POST","privacy",{"enabled":True,"confirmed":True}),
 ("POST","lockdown",{"confirmed":True})
])
def test_new_routes_require_session(client,method,path,body):
    kwargs={} if body is None else {"json":body}
    assert client.request(method,"/nexus/expansion/"+path,**kwargs).status_code==403
