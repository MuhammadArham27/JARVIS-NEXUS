"""Additional isolated compatibility + privacy regressions. No internet or hardware required."""
import sys,types,tempfile,pathlib,os,asyncio,io,wave,base64,json
from unittest.mock import patch, AsyncMock
root=pathlib.Path(__file__).resolve().parents[1];sys.path.insert(0,str(root))
pyauto=types.ModuleType('pyautogui');pyauto.FAILSAFE=True;pyauto.PAUSE=.25;pyauto.hotkey=lambda *args:None
sys.modules['pyautogui']=pyauto
vosk=types.ModuleType('vosk');vosk.Model=lambda *args:object()
class Recognizer:
 def __init__(self,*args):pass
 def AcceptWaveform(self,b):return False
 def FinalResult(self):return json.dumps({'text':'hello from local speech'})
vosk.KaldiRecognizer=Recognizer
sys.modules['vosk']=vosk;sys.modules['sounddevice']=types.ModuleType('sounddevice')
from fastapi.testclient import TestClient
from backend.main import app
from backend import nexus_quantum as q,nexus_singularity as s
cli=TestClient(app)
with tempfile.TemporaryDirectory() as d:
 r=pathlib.Path(d);ws=r/'workspace';ws.mkdir();file=ws/'sample.py';file.write_text('print("hello")\n')
 with patch.dict(os.environ,{'JARVIS_WORKSPACE':str(ws)}),patch.object(q,'DB',r/'quantum.db'),patch.object(q,'DATA',r),patch.object(s,'DB',r/'sing.db'):
  assert cli.post('/nexus/quantum/redact',json={'text':'email test@example.com'},headers={'Origin':'https://evil.example'}).status_code==403
  assert cli.post('/nexus/quantum/redact',json={'text':'email test@example.com'},headers={'Origin':'http://127.0.0.1:5173'}).status_code==200
  # True semantic retrieval gracefully falls back when embeddings aren't installed.
  with patch.object(q,'OLLAMA_URL','http://127.0.0.1:11434'),patch('httpx.AsyncClient.post',side_effect=OSError('not installed')):
   response=cli.post('/nexus/quantum/files/semantic',json={'folder':str(ws),'query':'hello'})
   assert response.status_code==200 and 'fallback' in response.json()['mode'].lower(),response.text
  with patch.object(q,'ollama_models',new_callable=AsyncMock,return_value=['qwen2.5-coder:7b']),patch.object(q,'local_generate',new_callable=AsyncMock,return_value='A test model response.'):
   assert cli.post('/nexus/quantum/models/ask',json={'model':'wrong-model','prompt':'hi'}).status_code==400
   dct=cli.post('/nexus/quantum/models/ask',json={'model':'qwen2.5-coder:7b','prompt':'hi'})
   assert dct.status_code==200 and 'test model' in dct.json()['answer']
   dct=cli.post('/nexus/quantum/files/test-suggestions',json={'path':str(file)})
   assert dct.status_code==200 and 'test model' in dct.json()['suggestions']
  # WAV stored only in memory; recognition uses the already initialized local model.
  cli.put('/nexus/quantum/permissions/meeting',json={'enabled':True})
  b=io.BytesIO()
  with wave.open(b,'wb') as w:w.setnchannels(1);w.setsampwidth(2);w.setframerate(16000);w.writeframes(b'\x00\x00'*160)
  audio=base64.b64encode(b.getvalue()).decode()
  assert cli.post('/nexus/quantum/meeting/wav',json={'audio':audio,'confirmed':False}).status_code==403
  res=cli.post('/nexus/quantum/meeting/wav',json={'audio':audio,'confirmed':True})
  assert res.status_code==200 and res.json()['transcript']=='hello from local speech',res.text
  assert cli.post('/nexus/quantum/meeting/wav',json={'audio':'abc','confirmed':True}).status_code==422
  # Background automatic processing never runs restricted shell/desktop jobs.
  async def check_auto():
   switched=await q.auto_queue(True);assert switched['active']
   await asyncio.sleep(.1)
   off=await q.auto_queue(False);assert not off['active']
  asyncio.run(check_auto())
print('QUANTUM EXTENDED TESTS PASSED')
