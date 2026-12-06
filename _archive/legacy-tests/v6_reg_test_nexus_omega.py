import sys,types,asyncio,tempfile,sqlite3
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
pyauto=types.ModuleType('pyautogui');pyauto.FAILSAFE=True;pyauto.PAUSE=.25;pyauto.hotkey=lambda *args:None
sys.modules['pyautogui']=pyauto
vosk=types.ModuleType('vosk');vosk.Model=lambda *args: object();vosk.KaldiRecognizer=lambda *args: object();sys.modules['vosk']=vosk
sys.modules['sounddevice']=types.ModuleType('sounddevice')
from fastapi.testclient import TestClient
from backend.main import app
from backend import nexus_omega as omega
client=TestClient(app)
with tempfile.TemporaryDirectory() as tmp:
 with patch.object(omega,'DB',Path(tmp)/'omega.db'):
  assert client.get('/health').status_code==200
  assert client.get('/nexus/omega/blueprints').json()['blueprints']==[]
  invalid=client.post('/nexus/omega/blueprints',json={'name':'Bad workflow','steps':[{'action':'shell','command':'whoami'}]})
  assert invalid.status_code==400,invalid.text
  invalid=client.post('/nexus/omega/blueprints',json={'name':'Bad workflow','steps':[{'action':'click','x':4,'y':5}]})
  assert invalid.status_code==400,invalid.text
  saved=client.post('/nexus/omega/blueprints',json={'name':'Morning briefing','steps':[{'action':'open_app','app':'calculator'},{'action':'wait','seconds':1}]})
  assert saved.status_code==200,saved.text
  bid=saved.json()['id']
  assert len(client.get('/nexus/omega/blueprints').json()['blueprints'])==1
  assert client.post(f'/nexus/omega/blueprints/{bid}/run',json={'confirmed':False}).status_code==403
  with patch('backend.nexus_omega.run_workflow',return_value={'ok':True,'results':[],'message':'Simulated success'}) as run:
   result=client.post(f'/nexus/omega/blueprints/{bid}/run',json={'confirmed':True})
   assert result.status_code==200 and result.json()['ok']
   assert run.call_args.args[0][0]['action']=='open_app'
  denied=client.request('DELETE',f'/nexus/omega/blueprints/{bid}',json={'confirmed':False})
  assert denied.status_code==403
  deleted=client.request('DELETE',f'/nexus/omega/blueprints/{bid}',json={'confirmed':True})
  assert deleted.json()['ok']
  assert len(client.get('/nexus/omega/blueprints').json()['blueprints'])==0
  events=client.get('/nexus/omega/events').json()['events']
  assert {'blueprint_saved','blueprint_deleted','blueprint_executed'} <= {e['action'] for e in events}
  assert all('message' not in e for e in events)
  with sqlite3.connect(omega.DB) as c:
   assert c.execute('SELECT COUNT(*) FROM events').fetchone()[0]>=3
  assert client.post('/nexus/omega/events/clear',json={'confirmed':False}).status_code==403
  assert client.post('/nexus/omega/events/clear',json={'confirmed':True}).status_code==200
  assert not client.get('/nexus/omega/events').json()['events']
  assert client.get('/nexus/omega/models').status_code==200
print('OMEGA API TESTS PASSED')
