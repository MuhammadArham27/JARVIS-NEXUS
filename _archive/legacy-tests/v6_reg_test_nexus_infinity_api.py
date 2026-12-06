import sys,types,asyncio,tempfile,os,hashlib
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
pyauto=types.ModuleType('pyautogui');pyauto.FAILSAFE=True;pyauto.PAUSE=.25;pyauto.hotkey=lambda *args:None
sys.modules['pyautogui']=pyauto
vosk=types.ModuleType('vosk');vosk.Model=lambda *args:object();vosk.KaldiRecognizer=lambda *args:object();sys.modules['vosk']=vosk
sys.modules['sounddevice']=types.ModuleType('sounddevice')
from fastapi.testclient import TestClient
from backend.main import app
from backend import nexus_infinity as n
from backend import nexus_omega as omega
client=TestClient(app)
with tempfile.TemporaryDirectory() as tmp:
 workspace=Path(tmp)/'workspace';workspace.mkdir()
 with patch.dict(os.environ,{'JARVIS_WORKSPACE':str(workspace)}),patch.object(n,'DB',Path(tmp)/'inf.db'),patch.object(n,'SNAPSHOTS',Path(tmp)/'snapshots'),patch.object(n,'SKILL_DIR',Path(tmp)/'skills'),patch.object(omega,'DB',Path(tmp)/'omega.db'):
  n.SKILL_DIR.mkdir()
  assert client.get('/nexus/infinity/health').json()['version']=='5.0.0'
  assert client.get('/nexus/infinity/graph').json()['nodes']==[]
  q=client.post('/nexus/infinity/graph/nodes',json={'title':'Jarvis','kind':'project','detail':'Personal OS'})
  assert q.status_code==200,q.text
  first=q.json()['id']
  second=client.post('/nexus/infinity/graph/nodes',json={'title':'Home','kind':'idea','detail':'Design'}).json()['id']
  linked=client.post('/nexus/infinity/graph/links',json={'source':first,'target':second,'label':'builds'})
  assert linked.status_code==200,linked.text
  assert len(client.get('/nexus/infinity/graph').json()['links'])==1
  assert client.request('DELETE',f'/nexus/infinity/graph/nodes/{first}',json={'confirmed':False}).status_code==403
  assert client.request('DELETE',f'/nexus/infinity/graph/nodes/{first}',json={'confirmed':True}).status_code==200
  assert client.get('/nexus/infinity/graph').json()['links']==[]
  secure=client.post('/nexus/infinity/vault',json={'title':'Draft','content':'private sample text','password':'test-password-123'})
  assert secure.status_code==200,secure.text
  id=secure.json()['id']
  assert 'private sample text' not in str(client.get('/nexus/infinity/vault').json())
  assert client.post(f'/nexus/infinity/vault/{id}/open',json={'password':'bad'}).status_code==400
  assert client.post(f'/nexus/infinity/vault/{id}/open',json={'password':'test-password-123'}).json()['content']=='private sample text'
  assert client.request('DELETE',f'/nexus/infinity/vault/{id}',json={'confirmed':False}).status_code==403
  assert client.request('DELETE',f'/nexus/infinity/vault/{id}',json={'confirmed':True}).status_code==200
  file=workspace/'notes.py';file.write_text('print(1)\n')
  denied=client.post('/nexus/infinity/snapshots',json={'path':str(file),'confirmed':False})
  assert denied.status_code==403
  ok=client.post('/nexus/infinity/snapshots',json={'path':str(file),'confirmed':True})
  assert ok.status_code==200,ok.text
  snapshot=ok.json()['id']
  file.write_text('print(2)\n')
  assert client.post(f'/nexus/infinity/snapshots/{snapshot}/restore',json={'confirmed':False}).status_code==403
  restored=client.post(f'/nexus/infinity/snapshots/{snapshot}/restore',json={'confirmed':True})
  assert restored.status_code==200,restored.text
  assert file.read_text()=='print(1)\n'
  assert len(client.get('/nexus/infinity/snapshots').json()['snapshots'])==2
  outside=Path(tmp)/'not-allowed.py';outside.write_text('print(3)')
  assert client.post('/nexus/infinity/snapshots',json={'path':str(outside),'confirmed':True}).status_code==400
  assert client.post('/nexus/infinity/inspect-code',json={'code':'eval("1")','language':'python'}).json()['issues'][0]['line']==1
  assert client.post('/nexus/infinity/inspect-code',json={'code':'foo(', 'language':'python'}).json()['issues'][0]['severity']=='error'
  assert len(client.get('/nexus/infinity/tools').json()['tools'])>10
  disabled=client.put('/nexus/infinity/tools/team',json={'enabled':False})
  assert disabled.status_code==200
  assert client.post('/nexus/infinity/team',json={'task':'hello'}).status_code==400
  client.put('/nexus/infinity/tools/team',json={'enabled':True})
  with patch('backend.nexus_infinity.generate',side_effect=['Research','Build','Review']):
   reply=client.post('/nexus/infinity/team',json={'task':'Create a software plan'})
   assert reply.status_code==200,reply.text
   assert len(reply.json()['agents'])==3
  (n.SKILL_DIR/'okay.json').write_text('{"name":"Allowed","steps":[{"action":"open_app","app":"notepad"}]}')
  (n.SKILL_DIR/'blocked.json').write_text('{"name":"Blocked","steps":[{"action":"shell","command":"id"}]}')
  skills=client.get('/nexus/infinity/skills').json()['skills']
  assert len(skills)==1 and skills[0]['name']=='Allowed',skills
  assert client.post('/nexus/infinity/skills/okay/run',json={'confirmed':False}).status_code==403
  with patch('backend.automation.run_workflow',return_value={'ok':True,'results':[]}):
   assert client.post('/nexus/infinity/skills/okay/run',json={'confirmed':True}).status_code==200
print('INFINITY API TESTS PASSED')
