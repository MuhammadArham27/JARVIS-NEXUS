"""Offline checks for v15.1 faculty showcase. Does not access real hardware."""
import json,sys,types
from pathlib import Path
from unittest.mock import patch
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R))
for name in ('vosk','sounddevice'):
 if name not in sys.modules:sys.modules[name]=types.ModuleType(name)
sys.modules['vosk'].Model=lambda *a:object()
sys.modules['vosk'].KaldiRecognizer=lambda *a:object()
if 'pyautogui' not in sys.modules:
 p=types.ModuleType('pyautogui');p.FAILSAFE=True;p.PAUSE=.2;p.hotkey=lambda *a:None;sys.modules['pyautogui']=p
from fastapi.testclient import TestClient
from backend.main import app
from backend import nexus_titan as titan
from backend.showcase_routes import availability

def run():
 catalog=json.loads((R/'desktop/feature-catalog.json').read_text(encoding='utf-8'))
 feats=catalog['features']
 assert len(feats)>=324 and len({x['id'] for x in feats})==len(feats)
 assert {'v'+str(i) for i in range(3,16)}.issubset(set(x['version'] for x in feats))
 assert all(x['view'] and x['name'] and x['status'] in {'local-tested','requires-setup','limited','visual','documented','not-ready'} for x in feats)
 html=(R/'desktop/index.html').read_text(encoding='utf-8')
 assert html.count('data-view="showcase"')==1
 for element in ('scCount','scSearch','scList','scReadiness','scDemo','scMore','scDetails'):
  assert f'id="{element}"' in html
 assert '/feature-showcase.js' in html and '/feature-showcase.css' in html
 assert 'showcase' in (R/'desktop/hud.js').read_text(encoding='utf-8')
 with patch.object(titan,'setting',return_value=''):
  c=TestClient(app)
  r=c.get('/nexus/showcase/catalog-summary');assert r.status_code==200,r.text
  assert r.json()['entries']==len(feats)
  # Do not rely on actual connected Ollama, webcam, or microphone.
  with patch('backend.showcase_routes.urlopen', side_effect=OSError('offline')):
   r=c.get('/nexus/showcase/readiness');assert r.status_code==200,r.text
  d=r.json();assert d['checks']['backend']['status']=='detected'
  assert d['checks']['camera']['status']=='untested'
  assert d['checks']['microphone']['status']=='untested'
  assert d['checks']['ollama']['status']=='unverified'
  assert 'password' not in str(d).lower()
  bad=c.post('/nexus/infinity-core/security/review',json={'text':'test'},headers={'Origin':'https://untrusted.example'})
  assert bad.status_code==403
 print('FACULTY SHOWCASE: catalog, safety and read-only readiness PASS')
if __name__=='__main__':run()
