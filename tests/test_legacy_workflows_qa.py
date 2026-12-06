"""Selected legacy regression migrations. Original scripts remain preserved.
All external model/website calls use synthetic fixtures; native actions are not exercised.
"""
import hashlib
from unittest.mock import patch

import httpx
import pytest

from backend import nexus_apex as apex
from backend import nexus_cosmos as cosmos
from backend import nexus_eclipse as eclipse
from backend import nexus_horizon as horizon
from backend import nexus_prime as prime
from backend import nexus_quantum as quantum
from backend import nexus_singularity as sg
from backend import nexus_titan as titan


@pytest.fixture
def legacy_workspace(tmp_path, monkeypatch):
    data = tmp_path / "data"
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    data.mkdir()
    monkeypatch.setenv("JARVIS_WORKSPACE", str(workspace))
    for mod, name in ((apex,"apex"), (eclipse,"eclipse"), (cosmos,"cosmos"),
                      (quantum,"quantum"), (horizon,"horizon"), (titan,"titan"), (prime,"prime")):
        monkeypatch.setattr(mod, "DATA", data)
        monkeypatch.setattr(mod, "DB", data / (name + ".db"))
    monkeypatch.setattr(sg, "DB", data / "singularity.db")
    monkeypatch.setattr(eclipse, "EXPORT", data / "exports")
    return workspace


def request(client, method, path, body=None, status=200):
    kwargs = {} if body is None else {"json": body}
    res = client.request(method, path, **kwargs)
    assert res.status_code == status, (path, res.status_code, res.text[:400])
    return res.json()


def test_legacy_apex_mission(client, legacy_workspace):
    base = "/nexus/apex"
    goal = {"goal":"Analyze code then review changes","criteria":"Syntax issues identified"}
    plan = request(client,"POST",base+"/missions/preview",goal)
    assert len(plan["stages"]) == 2
    assert all(x["state"] == "review_required" for x in plan["stages"])
    request(client,"POST",base+"/missions",goal,403)
    saved = request(client,"POST",base+"/missions",{**goal,"stages":plan["stages"],"confirmed":True})
    assert saved["id"] in str(request(client,"GET",base+"/missions"))
    endpoint = base+"/missions/"+saved["id"]+"/verify"
    request(client,"POST",endpoint,{"criterion":"Test","evidence":"Screenshot"},403)
    assert request(client,"POST",endpoint,{"criterion":"Syntax passed","evidence":"Synthetic reviewed output","confirmed":True})["status"] == "user_attested"
    request(client,"POST",base+"/missions/preview",{**goal,"stages":[{"title":"bad","depends":[2]}]},400)


def test_legacy_apex_dependency_and_compile(client, legacy_workspace):
    base="/nexus/apex"
    steps=[{"id":"A","depends":[]},{"id":"B","depends":["A"]},{"id":"C","depends":["B"]}]
    assert request(client,"POST",base+"/tasks/dependencies",{"steps":steps})["order"] == ["A","B","C"]
    request(client,"POST",base+"/tasks/dependencies",{"steps":[{"id":"A","depends":["B"]},{"id":"B","depends":["A"]}]},400)
    parsed=request(client,"POST",base+"/workflows/compile",{"text":"open notepad then wait 3 seconds then notify Done"})
    assert len(parsed["steps"])==3 and not parsed["executable"]
    assert request(client,"POST",base+"/workflows/compile",{"text":"delete system files"})["unparsed"]
    assert request(client,"POST",base+"/voice/structure",{"text":"Remind me about the deadline"})["category"]=="reminder"
    assert not request(client,"POST",base+"/missions/correction",{"expected":"Pass","observed":"Fail","error":"Timeout"})["exact_text_match"]


def test_legacy_apex_workspace(client, legacy_workspace):
    base="/nexus/apex"
    ws=legacy_workspace
    for name,content in {"README.md":"Project voice recognition with API integration.","requirements.txt":"fastapi>=0.1","main.py":"from util import greet\nprint(greet())\n","util.py":"def greet():\n    return \"hello\"\n","broken.py":"def oops(:\n"}.items():
        (ws/name).write_text(content,encoding="utf-8")
    folder={"folder":str(ws)}
    assert request(client,"POST",base+"/workspace/context",folder)["selected"]
    assert request(client,"POST",base+"/workspace/migration",{**folder,"target":"Python 3.12"})["manifests"]
    assert any(x["kind"]=="python_syntax" for x in request(client,"POST",base+"/workspace/scan",folder)["findings"])
    graph=request(client,"POST",base+"/workspace/architecture",folder)
    assert any(x["from"]=="main.py" and x["to"]=="util.py" for x in graph["edges"])
    assert "main.py" in request(client,"POST",base+"/workspace/impact",{**folder,"changed":"util.py"})["potentially_affected"]
    evidence=request(client,"POST",base+"/workspace/fusion",{**folder,"query":"voice recognition"})["evidence"]
    assert evidence and evidence[0]["file"]=="README.md"
    assert request(client,"POST",base+"/evidence/provenance",{"evidence":evidence[:1]})["sources"][0]["verified"]=="user_selected_source"
    assert request(client,"POST",base+"/releases/readiness",folder)["checks"]["readme"]


def test_legacy_eclipse_mission(client, legacy_workspace):
    base="/nexus/eclipse"
    mission={"title":"Test plan","tasks":[{"title":"Inspect","depends":[]},{"title":"Verify","depends":[1]}]}
    request(client,"POST",base+"/missions",mission,403)
    ident=request(client,"POST",base+"/missions",{**mission,"confirmed":True})["id"]
    assert ident in str(request(client,"GET",base+"/missions"))
    endpoint=base+"/missions/"+ident
    request(client,"POST",endpoint+"/checkpoint",{"step":2,"state":"completed","confirmed":True},400)
    for step in (1,2):
        assert request(client,"POST",endpoint+"/checkpoint",{"step":step,"state":"completed","notes":"Synthetic tests passed","confirmed":True})["step"]["state"]=="completed"
    assert len(request(client,"GET",endpoint+"/checkpoints")["items"])==2
    assert request(client,"GET",base+"/analytics")["checkpoint_outcomes"]


def test_legacy_eclipse_alias(client, legacy_workspace):
    base="/nexus/eclipse"
    request(client,"POST",base+"/aliases",{"phrase":"open lab","target":"eclipse-missions"},403)
    request(client,"POST",base+"/aliases",{"phrase":"delete everything","target":"shell","confirmed":True},400)
    assert request(client,"POST",base+"/aliases",{"phrase":"open lab","target":"eclipse-missions","confirmed":True})["behavior"]=="navigation only"
    result=request(client,"POST",base+"/aliases/resolve",{"phrase":"open lab"})
    assert result["target"]=="eclipse-missions" and result["execute"] is False
    assert request(client,"GET",base+"/aliases")["items"]


def test_legacy_eclipse_memories(client, legacy_workspace):
    base="/nexus/eclipse"
    body={"compartment":"study","content":"Prepare quiz"}
    request(client,"POST",base+"/memories",body,403)
    saved=request(client,"POST",base+"/memories",{**body,"confirmed":True})
    assert request(client,"GET",base+"/memories/study")["items"][0]["content"]=="Prepare quiz"
    assert not request(client,"GET",base+"/memories/coding")["items"]
    request(client,"DELETE",base+"/memories/"+saved["id"],{"confirmed":True})
    assert not request(client,"GET",base+"/memories/study")["items"]


def test_legacy_eclipse_receipts(client, legacy_workspace):
    base="/nexus/eclipse"
    body={"capability":"files","decision":"approved"}
    request(client,"POST",base+"/security/permissions/receipt",body,403)
    assert request(client,"POST",base+"/security/permissions/receipt",{**body,"scope":"workspace","confirmed":True})["enforcement"].startswith("receipt only")
    assert request(client,"GET",base+"/security/permissions/receipts")["items"]
    request(client,"POST",base+"/collaboration",{"project":"JARVIS","role":"reviewer","task":"Check tests"},403)
    request(client,"POST",base+"/collaboration",{"project":"JARVIS","role":"reviewer","task":"Check tests","confirmed":True})
    assert request(client,"GET",base+"/collaboration")["items"][0]["role"]=="reviewer"


def test_legacy_eclipse_quarantine(client, legacy_workspace):
    base="/nexus/eclipse"
    body={"name":"morning_focus","reason":"bad","confirmed":True}
    for _ in range(2):
        assert not request(client,"POST",base+"/security/quarantine/failure",body)["quarantined"]
    assert request(client,"POST",base+"/security/quarantine/failure",body)["quarantined"]
    assert request(client,"GET",base+"/security/quarantine")["items"][0]["disabled"]
    assert request(client,"POST",base+"/security/quarantine/release",{"name":"morning_focus","confirmed":True})["ok"]
    assert request(client,"GET",base+"/security/quarantine")["items"][0]["disabled"]==0


def test_legacy_eclipse_redaction(client, legacy_workspace):
    base="/nexus/eclipse"
    result=request(client,"POST",base+"/explain",{"goal":"Review results","steps":[{"action":"Read","result":"Done"}],"evidence":[{"source":"log","support":"secret=abc123"}]})
    assert result["confidence"]=="not_calibrated"
    assert "abc123" not in str(result)
    assert request(client,"POST",base+"/security/log-analysis",{"text":"password=abc123\nModuleNotFoundError: test"})["suspects"][0]["category"]=="Import/Dependency"
    assert "abc123" not in str(request(client,"POST",base+"/security/log-analysis",{"text":"Bearer abc123"}))


def test_legacy_cosmos_branch(client, legacy_workspace):
    base="/nexus/cosmos"
    branch=request(client,"POST",base+"/branches",{"title":"Idea A"})["id"]
    request(client,"POST",base+"/branches/"+branch+"/messages",{"role":"note","body":"Try local storage"})
    fork=request(client,"POST",base+"/branches",{"title":"Idea B","parent":branch})["id"]
    assert "Try local storage" in str(request(client,"GET",base+"/branches/"+fork))
    request(client,"POST",base+"/branches/"+branch+"/messages",{"role":"system","body":"bad"},400)
    assert branch in str(request(client,"GET",base+"/branches"))


def test_legacy_cosmos_workspace(client, legacy_workspace):
    base="/nexus/cosmos"
    body={"title":"Test","folder":str(legacy_workspace),"snapshot":{"view":"cosmos","notes":"hello"}}
    ident=request(client,"POST",base+"/workspaces",body)["id"]
    request(client,"POST",base+"/workspaces/"+ident+"/restore",{"confirmed":False},403)
    assert request(client,"POST",base+"/workspaces/"+ident+"/restore",{"confirmed":True})["snapshot"]["view"]=="cosmos"
    request(client,"POST",base+"/workspaces",{**body,"snapshot":{"shell":"rm -rf"}},400)
    assert ident in str(request(client,"GET",base+"/workspaces"))


def test_legacy_cosmos_decision(client, legacy_workspace):
    base="/nexus/cosmos"
    assert request(client,"POST",base+"/decision",{"goal":"Choose tech","options":[{"name":"A","scores":{"privacy":9}},{"name":"B","scores":{"privacy":4}}]})["ranking"][0]["name"]=="A"


class FakeResponse:
    def __init__(self,text='one'):
        self.status_code=200;self.headers={'content-type':'text/html'};self.text=text
    def iter_bytes(self):yield self.text.encode('utf8')
    def json(self):return {'models':[{'name':'local-demo:3b'}]}
    def raise_for_status(self):pass
class FakeClient:
    content='<html><title>Release</title><body>version one</body></html>'
    def __init__(self,**kw):
        assert kw.get('trust_env') is False
        assert kw.get('follow_redirects',False) is False
    def __enter__(self):return self
    def __exit__(self,*args):pass
    def stream(self,method,url,**kwargs):
        assert method=='GET' and url=='https://example.com/'
        return FakeStream(FakeResponse(self.content))
    def get(self,url):return FakeResponse()
    def post(self,url,json=None):
        assert url=='http://127.0.0.1:11434/api/generate'
        assert json['model']=='local-demo:3b'
        return FakeGenerate()
class FakeStream:
    def __init__(self,res):self.res=res
    def __enter__(self):return self.res
    def __exit__(self,*args):pass
class FakeGenerate(FakeResponse):
    def json(self):return {'response':'The answer is 4.'}

def test_legacy_horizon_network_mocks(tmp_path, monkeypatch):
    with monkeypatch.context() as scoped:
        root=tmp_path
        scoped.setattr(FakeClient, 'content', '<html><title>Release</title><body>version one</body></html>')
        with patch.object(horizon,'DATA',root),patch.object(horizon,'DB',root/'horizon.db'),patch.object(horizon.titan,'setting',return_value=''),patch.object(httpx,'Client',FakeClient),patch.object(horizon,'_validate_url',return_value='https://example.com/'),patch.object(horizon.sg,'permitted',return_value=None):
            item=horizon.website_check('https://example.com/',True)
            assert item['first_check'] and not item['changed']
            FakeClient.content='<html><title>Release</title><body>version two</body></html>'
            assert horizon.website_check('https://example.com/',True)['changed'] is True
            assert horizon.website_list()['items'][0]['changes']==1
            assert horizon.evaluation_models()['models']==['local-demo:3b']
            review=horizon.evaluation_run('local-demo:3b','What is 2+2?','4',True)
            assert review['expected_match'] and review['latency_ms']>=0
            assert horizon.evaluation_history()['items'][0]['score']==1

def test_legacy_prime_milestones(client, legacy_workspace):
    base = "/nexus/prime"
    path = legacy_workspace / "example.py"
    path.write_text("def square(x):\n    return x*x\n", encoding="utf-8")
    goal = request(client, "POST", base + "/goals", {
        "title": "Build project", "acceptance": "All tests green",
        "milestones": [{"title":"Inspect code","depends":[]},{"title":"Verify release","depends":[1]}]
    })
    gid = goal["goal"]["id"]
    first, second = [m["id"] for m in goal["milestones"]]
    endpoint = base + "/goals/" + gid + "/milestones/"
    evidence = {"kind":"file_sha256","file":str(path),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
    request(client, "POST", endpoint + second + "/verify", {"confirmed":True,"evidence":evidence},400)
    request(client, "POST", endpoint + first + "/verify", {"confirmed":False,"evidence":evidence},403)
    wrong = request(client, "POST", endpoint + first + "/verify", {"confirmed":True,"evidence":{**evidence,"sha256":"0"*64}})
    assert wrong["verified"] is False
    assert request(client,"POST",endpoint+first+"/verify",{"confirmed":True,"evidence":evidence})["verified"] is True
    assert request(client,"POST",endpoint+second+"/verify",{"confirmed":True,"evidence":evidence})["goal"]["goal"]["status"]=="verified"


def test_prime_rejects_cross_goal_dependency(legacy_workspace):
    import json
    path=legacy_workspace/"proof.txt"
    path.write_text("synthetic proof",encoding="utf-8")
    evidence={"kind":"file_sha256","file":str(path),"sha256":hashlib.sha256(path.read_bytes()).hexdigest()}
    first=prime.goal_create("Other goal","Proof",[{"title":"A"}])
    other_id=first["milestones"][0]["id"]
    assert prime.goal_verify(first["goal"]["id"],other_id,evidence,True)["verified"]
    second=prime.goal_create("Target goal","Proof",[{"title":"B"}])
    mid=second["milestones"][0]["id"]
    with prime.database() as db:
        db.execute("UPDATE milestones SET depends=? WHERE id=?", (json.dumps([other_id]),mid))
    with pytest.raises(ValueError,match="prerequisite"):
        prime.goal_verify(second["goal"]["id"],mid,evidence,True)


def test_legacy_titan_retention_and_status(client, legacy_workspace):
    base="/nexus/titan"
    assert request(client,"GET",base+"/status")["counts"] == {"skills":0,"sessions":0,"experiments":0,"widgets":0}
    request(client,"POST",base+"/security/retention",{"days":7,"confirmed":False},403)
    assert request(client,"POST",base+"/security/retention",{"days":7,"confirmed":True})["days"]==7
    request(client,"POST",base+"/security/retention/purge",{"confirmed":False},403)
    assert request(client,"POST",base+"/security/retention/purge",{"confirmed":True})["ok"]


def test_titan_explicit_retention_counts(legacy_workspace):
    # Seed synthetic old and future rows without triggering automatic expiry.
    with titan.db(apply_retention=False) as db:
        db.execute("INSERT OR REPLACE INTO config VALUES(?,?)",("retention_days","7"))
        db.executemany("INSERT INTO activity VALUES(?,?,?,?)",[
            ("old","qa","ok","2000-01-01T00:00:00+00:00"),
            ("fresh","qa","ok","2099-01-01T00:00:00+00:00"),
        ])
        db.execute("INSERT INTO skills VALUES(?,?,?,?,?,?)",("skill","default","qa","[]","[]","2000-01-01T00:00:00+00:00"))
    with pytest.raises(PermissionError):
        titan.cleanup_expired(False)
    result=titan.cleanup_expired(True)
    assert result["deleted"]["activity"]==1
    with titan.db(apply_retention=False) as db:
        assert [row["id"] for row in db.execute("SELECT id FROM activity")]==["fresh"]
        assert db.execute("SELECT COUNT(*) FROM skills").fetchone()[0]==1
