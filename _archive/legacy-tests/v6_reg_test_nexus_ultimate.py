import sys,types,importlib,asyncio,tempfile
from pathlib import Path
from unittest.mock import patch
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
# Environment cannot access display/sound devices; replace peripheral imports with stubs.
pyauto=types.ModuleType('pyautogui');pyauto.FAILSAFE=True;pyauto.PAUSE=.25;pyauto.hotkey=lambda *args:None
sys.modules['pyautogui']=pyauto
vosk=types.ModuleType('vosk');vosk.Model=lambda *args: object();vosk.KaldiRecognizer=lambda *args: object()
sys.modules['vosk']=vosk
sd=types.ModuleType('sounddevice');sys.modules['sounddevice']=sd
from fastapi.testclient import TestClient
from backend.main import app
from backend import nexus_services as svc
cli=TestClient(app)
print('health',cli.get('/health').status_code)
print('capabilities',cli.get('/nexus/capabilities').json()['ok'])
print('system',cli.get('/nexus/system').json()['ok'])
print('models',cli.get('/nexus/voice-models').json()['models'])
assert cli.post('/nexus/screen',json={'question':'Hello'}).status_code == 403
assert cli.post('/nexus/email/send',json={'to':'a@example.com','body':'Hi'}).status_code == 403
assert cli.post('/nexus/agent/execute',json={'plan_id':'foobar'}).status_code == 403
assert cli.post('/nexus/phone/start',json={'confirmed':False}).status_code == 403
with tempfile.TemporaryDirectory() as d:
 with patch.object(svc,'DATA',Path(d)),patch.object(svc,'DB',Path(d)/'tasks.db'):
  reminder=cli.post('/nexus/reminders',json={'title':'Test reminder','due_at':'2030-01-01T10:00:00+05:30'})
  print('reminder created',reminder.status_code,reminder.json())
  assert reminder.status_code == 200
  items=cli.get('/nexus/reminders').json()['reminders']
  assert len(items)==1
  assert cli.delete('/nexus/reminders/'+str(items[0]['id'])).json()['ok']
  assert not cli.get('/nexus/reminders').json()['reminders']
  assert not cli.get('/nexus/reminders/due').json()['due']
print('bad path',cli.post('/nexus/document',json={'path':'/etc/passwd','question':'read'}).status_code)
with patch.object(svc,'generate', return_value='{"steps":[{"action":"open_app","app":"notepad"},{"action":"wait","seconds":1}]}' ):
  resp=cli.post('/nexus/agent/plan',json={'task':'Open notepad and wait'}).json()
  print('plan',resp)
  assert resp['ok'] and len(resp['steps'])==2
  with patch('backend.automation.run_workflow',return_value={'ok':True,'message':'Test simulated'}):
   result=cli.post('/nexus/agent/execute',json={'plan_id':resp['plan_id'],'confirmed':True})
   print('plan execute',result.json());assert result.status_code==200
   replay=cli.post('/nexus/agent/execute',json={'plan_id':resp['plan_id'],'confirmed':True})
   assert replay.status_code == 400
print('ALL BACKEND SMOKE TESTS PASSED')
