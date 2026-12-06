"""JARVIS INFINITY CORE v15: local-first, reviewed tools and persisted mission checks.

No unrestricted commands, arbitrary browsing, auto-application control, or remote execution.
All external text is data, never an instruction to execute an unreviewed tool call.
"""
from __future__ import annotations

import asyncio
import hashlib
import hmac
import json
import logging
import os
import platform
import re
import secrets
import sqlite3
import time
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from backend import nexus_apex as apex
from backend import nexus_eclipse as eclipse
from backend import nexus_nebula as nebula
from backend import nexus_quantum as quantum
from backend import nexus_singularity as sg
from backend import nexus_titan as titan

logger = logging.getLogger(__name__)

ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/'data'
DB=DATA/'nexus_infinity_core.db'
EXPORTS=DATA/'infinity_exports'
MAX_TEXT=12000
STAGES=('requirements','implementation','testing','documentation','release')
PERMISSIONS={'file':'local_files','action':'desktop_actions','network':'ai_network','remote':'remote'}

def stamp():return datetime.now(UTC).isoformat(timespec='seconds')
def token():return uuid.uuid4().hex
def limit(v,n=220):return str(v or '').strip().replace('\0','')[:n]
def approval(flag,reason):
 if flag is not True:raise PermissionError('Explicit approval required: '+reason)
 if titan.setting('safe_mode')=='1':raise PermissionError('Safe mode blocks state changes.')
def capability(name):
 sg.permitted(PERMISSIONS[name]);
 if name=='network' and titan.setting('airgap')=='1':raise PermissionError('Airgap mode blocks external AI and network calls.')

def allowed_file(raw,ext=None,max_bytes=12_000_000):
 capability('file')
 p=Path(raw).expanduser()
 if p.is_symlink():raise PermissionError('Symbolic links are not accepted.')
 p=p.resolve(strict=True)
 if not p.is_file() or p.stat().st_size>max_bytes:raise ValueError('File missing or too large.')
 if ext and p.suffix.lower() not in ext:raise ValueError('Unsupported file type.')
 if not any(p.is_relative_to(x) for x in sg.roots()):raise PermissionError('File outside approved folders.')
 return p

def allowed_folder(raw):
 capability('file')
 p=Path(raw).expanduser()
 if p.is_symlink():raise PermissionError('Symlink folders refused.')
 p=p.resolve(strict=True)
 if not p.is_dir() or not any(p.is_relative_to(root) for root in sg.roots()):raise PermissionError('Outside authorized folders.')
 return p

@contextmanager
def database():
 DATA.mkdir(parents=True,exist_ok=True)
 c=sqlite3.connect(DB,timeout=9)
 c.row_factory=sqlite3.Row
 c.executescript('''
 CREATE TABLE IF NOT EXISTS goals(id TEXT PRIMARY KEY,title TEXT,stages TEXT,criteria TEXT,state TEXT,created TEXT,updated TEXT);
 CREATE TABLE IF NOT EXISTS decisions(id TEXT PRIMARY KEY,kind TEXT,outcome TEXT,created TEXT);
 CREATE TABLE IF NOT EXISTS aliases(id TEXT PRIMARY KEY,phrase TEXT UNIQUE,plan TEXT,created TEXT);
 CREATE TABLE IF NOT EXISTS skill_examples(id TEXT PRIMARY KEY,name TEXT,examples TEXT,created TEXT);
 CREATE TABLE IF NOT EXISTS checks(id TEXT PRIMARY KEY,goal_id TEXT,criterion TEXT,kind TEXT,expected TEXT,observed TEXT,passed INT,created TEXT);
 CREATE TABLE IF NOT EXISTS timers(id TEXT PRIMARY KEY,label TEXT,kind TEXT,due TEXT,state TEXT,created TEXT);
 CREATE TABLE IF NOT EXISTS artifacts(id TEXT PRIMARY KEY,kind TEXT,path TEXT,sha256 TEXT,created TEXT);
 CREATE TABLE IF NOT EXISTS privacy(id TEXT PRIMARY KEY,category TEXT,result TEXT,created TEXT);
 ''')
 try:yield c;c.commit()
 finally:c.close()

def audit(kind,outcome='ok'):
 # No prompts, file paths, tokens, emails, extracted content or device addresses.
 with database() as c:c.execute('INSERT INTO decisions VALUES(?,?,?,?)',(token(),limit(kind,56),limit(outcome,32),stamp()))
def privacy(category,result='allowed'):
 with database() as c:c.execute('INSERT INTO privacy VALUES(?,?,?,?)',(token(),limit(category,40),limit(result,25),stamp()))

def overview():
 with database() as c:
  counts = {
      'goals': c.execute('SELECT COUNT(*) FROM goals').fetchone()[0],
      'aliases': c.execute('SELECT COUNT(*) FROM aliases').fetchone()[0],
      'checks': c.execute('SELECT COUNT(*) FROM checks').fetchone()[0],
      'timers': c.execute('SELECT COUNT(*) FROM timers').fetchone()[0],
      'decisions': c.execute('SELECT COUNT(*) FROM decisions').fetchone()[0],
  }
 return {'ok':True,'version':'15.0','counts':counts,'features':'32 scoped capabilities','safety':'review-before-action; no unattended command execution'}

def goal_create(title,criteria,confirmed=False):
 approval(confirmed,'create persistent project goal')
 capability('file')
 title=limit(title,130)
 if len(title)<4:raise ValueError('Enter a clear goal.')
 if not isinstance(criteria,list) or not 1<=len(criteria)<=12 or any(not isinstance(x,str) or not 2<=len(x)<=200 for x in criteria):raise ValueError('1–12 testable criteria required.')
 ident=token();stage_state={x:'pending' for x in STAGES}
 with database() as c:c.execute('INSERT INTO goals VALUES(?,?,?,?,?,?,?)',(ident,title,json.dumps(stage_state),json.dumps([limit(x,200) for x in criteria]),'planned',stamp(),stamp()))
 audit('goal_create');return {'ok':True,'id':ident,'title':title,'stages':stage_state,'criteria':criteria}

def goal_list():
 with database() as c:items=[dict(x) for x in c.execute('SELECT * FROM goals ORDER BY updated DESC LIMIT 50')]
 for r in items:r['stages']=json.loads(r['stages']);r['criteria']=json.loads(r['criteria'])
 return {'ok':True,'goals':items}

def goal_stage(ident,stage,state,confirmed=False):
 approval(confirmed,'update a project stage')
 if stage not in STAGES or state not in ('pending','in_progress','complete','blocked'):raise ValueError('Invalid stage or state.')
 with database() as c:
  row=c.execute('SELECT stages FROM goals WHERE id=?',(ident,)).fetchone()
  if not row:raise ValueError('Goal not found.')
  stages=json.loads(row['stages']);i=STAGES.index(stage)
  if state=='complete' and any(stages[s]!='complete' for s in STAGES[:i]):raise ValueError('Earlier stages must complete first.')
  stages[stage]=state
  c.execute('UPDATE goals SET stages=?,state=?,updated=? WHERE id=?',(json.dumps(stages),'complete' if all(v=='complete' for v in stages.values()) else 'in_progress',stamp(),ident))
 audit('goal_stage');return {'ok':True,'id':ident,'stages':stages}

def validation_preview(ident):
 with database() as c:
  goal=c.execute('SELECT * FROM goals WHERE id=?',(ident,)).fetchone()
  if not goal:raise ValueError('Goal not found.')
  checks=[dict(x) for x in c.execute('SELECT criterion,kind,expected,observed,passed,created FROM checks WHERE goal_id=? ORDER BY created',(ident,))]
 criteria=json.loads(goal['criteria'])
 verified={r['criterion'] for r in checks if r['passed'] and r['kind']!='test_receipt'}
 attested={r['criterion'] for r in checks if r['passed'] and r['kind']=='test_receipt'}
 return {'ok':True,'goal':goal['title'],'stages':json.loads(goal['stages']),'criteria':[{'text':x,'verified':x in verified,'user_attested':x in attested} for x in criteria],
         'checks':checks,'passed':len(verified),'attested':len(attested),'total':len(criteria),'fully_verified':len(verified)==len(criteria)}

def _evidence(kind,payload):
 # Evidence types cannot trigger side effects. Failing checks are reported, not guessed.
 if kind=='file_exists':
  p=allowed_file(payload['path']);return True,{'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
 if kind=='sha256_match':
  p=allowed_file(payload['path']);actual=hashlib.sha256(p.read_bytes()).hexdigest();expected=payload.get('expected','')
  if not re.fullmatch(r'[0-9a-f]{64}',expected):raise ValueError('Expected SHA-256 required.')
  return hmac.compare_digest(actual,expected),{'sha256':actual}
 if kind=='text_contains':
  p=allowed_file(payload['path'],{'.md','.txt','.json','.py','.js','.css','.html','.log'},1_000_000)
  needle=limit(payload.get('expected',''),200)
  if not needle:raise ValueError('Expected text missing.')
  return needle.lower() in p.read_text(encoding='utf-8',errors='replace').lower(),{'search_length':len(needle),'file_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
 if kind=='test_receipt':
  # A previous trusted test record is evidence of a test invocation, not proof of all behavior.
  value=payload.get('test_passed')
  if type(value) is not bool:raise ValueError('Explicit test_passed boolean required.')
  return value,{'receipt':'user_attested','verified_by_jarvis':False}
 raise ValueError('Evidence kind must be file_exists, sha256_match, text_contains, or test_receipt.')

def goal_check(ident,criterion,kind,payload,confirmed=False):
 approval(confirmed,'record evidence for acceptance criterion')
 with database() as c:
  row=c.execute('SELECT criteria FROM goals WHERE id=?',(ident,)).fetchone()
  if not row:raise ValueError('Unknown goal.')
  if criterion not in json.loads(row['criteria']):raise ValueError('Criterion not defined in reviewed goal.')
 passed,detail=_evidence(kind,payload)
 with database() as c:c.execute('INSERT INTO checks VALUES(?,?,?,?,?,?,?,?)',(token(),ident,criterion,kind,limit(payload.get('expected',''),200),json.dumps(detail),int(passed),stamp()))
 audit('mission_check','passed' if passed else 'failed');privacy('local_file','verified' if passed else 'mismatch') if kind!='test_receipt' else None
 return {'ok':True,'passed':passed,'evidence':detail,'summary':validation_preview(ident)}

def decision_history():
 with database() as c:rows=[dict(r) for r in c.execute('SELECT kind,outcome,created FROM decisions ORDER BY created DESC LIMIT 100')]
 return {'ok':True,'events':rows,'content_logged':False}

def workflow_from_voice(utterance):
 # Reuses review-only parser; never silently executes workflow output.
 if not isinstance(utterance,str) or len(utterance)>1000:raise ValueError('Instruction too long.')
 result=apex.workflow_compile(utterance)
 return {'ok':True,'review':result,'automatic_execution':False}

def macros():
 with database() as c:rows=[dict(r) for r in c.execute('SELECT id,phrase,plan,created FROM aliases ORDER BY created DESC LIMIT 50')]
 for row in rows:row['plan']=json.loads(row['plan'])
 return {'ok':True,'macros':rows}

def macro_create(phrase,steps,confirmed=False):
 approval(confirmed,'save a voice macro')
 phrase=limit(phrase.lower(),100)
 if not 3<=len(phrase)<=100 or not re.fullmatch(r'[a-z0-9 ,.!?-]+',phrase):raise ValueError('Use a short plain-language macro phrase.')
 if not isinstance(steps,list) or not 1<=len(steps)<=7:raise ValueError('Provide 1–7 reviewed steps.')
 allowed={'status','research_preview','file_search_preview','reminder_preview','open_screen'}
 for step in steps:
  if not isinstance(step,dict) or step.get('action') not in allowed or len(json.dumps(step))>300:raise ValueError('Unsupported or excessively large step.')
 with database() as c:c.execute('INSERT INTO aliases VALUES(?,?,?,?)',(token(),phrase,json.dumps(steps),stamp()))
 audit('macro_saved');return {'ok':True,'phrase':phrase,'steps':steps,'executed':False,'review_before_run':True}

def macro_match(utterance):
 key=limit(utterance.lower(),100)
 with database() as c:row=c.execute('SELECT phrase,plan FROM aliases WHERE phrase=?',(key,)).fetchone()
 return {'ok':True,'match':{'phrase':row['phrase'],'steps':json.loads(row['plan'])} if row else None,'executed':False}

def skills():
 with database() as c:rows=[dict(r) for r in c.execute('SELECT id,name,examples,created FROM skill_examples LIMIT 60')]
 for r in rows:r['examples']=json.loads(r['examples'])
 return {'ok':True,'skills':rows}

def skill_train(name,examples,confirmed=False):
 approval(confirmed,'save a declarative sample-based skill')
 name=limit(name,64)
 if len(name)<3 or not isinstance(examples,list) or not 2<=len(examples)<=12:raise ValueError('Need skill name and 2–12 examples.')
 for ex in examples:
  if not isinstance(ex,dict) or not 2<=len(str(ex.get('phrase','')))<=150 or ex.get('label') not in ('research','coding','planning','general'):raise ValueError('Each example needs a phrase and a supported label.')
 with database() as c:c.execute('INSERT INTO skill_examples VALUES(?,?,?,?)',(token(),name,json.dumps(examples),stamp()))
 audit('skill_trained');return {'ok':True,'name':name,'examples_saved':len(examples),'model_trained':False,'method':'interpretable weighted token overlap','code_execution':False}

def skill_suggest(utterance):
 text=set(re.findall(r'[a-z0-9]{3,}',limit(utterance.lower(),500)))
 scores=[]
 with database() as c:rows=c.execute('SELECT id,name,examples FROM skill_examples').fetchall()
 for row in rows:
  for ex in json.loads(row['examples']):
   words=set(re.findall(r'[a-z0-9]{3,}',ex['phrase'].lower()))
   score=len(words & text)/max(1,len(words|text))
   scores.append({'skill':row['name'],'label':ex['label'],'score':round(score,3)})
 return {'ok':True,'suggestions':sorted(scores,key=lambda x:-x['score'])[:5],'method':'literal token overlap','untrusted_as_commands':True}

async def model_council(prompt,models):
 capability('network')
 if not isinstance(models,list) or not 2<=len(models)<=3:raise ValueError('Choose 2–3 installed local models.')
 available=await quantum.ollama_models()
 # Validate against exact model list from local Ollama, never a user-provided host.
 names=[]
 for entry in available:
  if isinstance(entry,str):names.append(entry)
  elif isinstance(entry,dict):names.append(entry.get('name') or entry.get('model'))
 if any(m not in names for m in models):raise ValueError('Every model must be installed in local Ollama.')
 if len(prompt.strip())<5 or len(prompt)>1500:raise ValueError('Prompt must be 5–1500 characters.')
 answers=[]
 for model in models:
  try:
   value=await asyncio.wait_for(quantum.model_ask(model,prompt),timeout=40)
   answers.append({'model':model,'answer':limit(value,3000) if isinstance(value,str) else value,'ok':True})
  except Exception as e:
      logger.exception("Model council member failed; retaining other results (%s)", type(e).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), e.__traceback__))
      answers.append({'model':model,'ok':False,'error':type(e).__name__})
 audit('model_council');return {'ok':True,'answers':answers,'automatic_final_judgment':False,'note':'Compare sourced evidence yourself; multiple models may share errors.'}

async def research_report(question):
 capability('network')
 if not 8<=len(question)<=400:raise ValueError('Research question must be 8–400 characters.')
 result=await asyncio.wait_for(quantum.research(question,synthesis=False),timeout=35)
 audit('research_report');return {'ok':True,'report':result,'sources_required':True,'limitations':'Search evidence may be incomplete or stale; model claims are not independently verified.'}

def contextual_suggestions(folder):
 p=allowed_folder(folder)
 scan=apex.project_scan(str(p))
 suggestions=[]
 from itertools import islice
 files={x.suffix.lower() for x in islice(p.rglob('*'),2000) if x.is_file() and not x.is_symlink()}
 if '.py' in files:suggestions.append('Review Python dependencies and run approved tests.')
 if '.js' in files:suggestions.append('Check JS syntax and frontend build pipeline.')
 if '.md' not in files:suggestions.append('Prepare README and project usage documentation.')
 return {'ok':True,'suggestions':suggestions,'scan':scan,'no_unattended_actions':True}

def file_intelligence(folder,term):
 p=allowed_folder(folder)
 term=limit(term,150)
 if len(term)<2:raise ValueError('Search text too short.')
 return quantum.semantic_search(str(p),term)

def clipboard_policy(value):
 value=limit(value,12000)
 sensitive=bool(re.search(r'(?i)(password|private.key|bearer\s+|api[_ -]?key|otp\b|\b\d{12,19}\b)',value))
 privacy('clipboard','filtered' if sensitive else 'checked')
 return {'ok':True,'keep':not sensitive,'length':len(value),'sensitive_content_detected':sensitive,'storage':'opt-in renderer session only'}

def timer_create(label,kind,due,confirmed=False):
 approval(confirmed,'add a low-risk reminder')
 if kind not in ('reminder','review'):raise ValueError('Only reminders and review notices are scheduled here.')
 when=datetime.fromisoformat(due)
 if when.tzinfo is None:raise ValueError('Date must have timezone.')
 if when.timestamp()<time.time():raise ValueError('Future date required.')
 ident=token()
 with database() as c:c.execute('INSERT INTO timers VALUES(?,?,?,?,?,?)',(ident,limit(label,120),kind,when.isoformat(),'pending',stamp()))
 audit('timer_created');return {'ok':True,'id':ident,'due':when.isoformat(),'auto_external_actions':False}

def timer_due():
 with database() as c:rows=[dict(r) for r in c.execute('SELECT * FROM timers WHERE state=? ORDER BY due LIMIT 100',('pending',))]
 now=datetime.now(UTC)
 rows=[r for r in rows if datetime.fromisoformat(r['due']).astimezone(UTC)<=now][:25]
 return {'ok':True,'due':rows,'worker':'manual polling; no unattended desktop actions'}

def timer_finish(ident,confirmed=False):
 approval(confirmed,'acknowledge scheduled notification')
 with database() as c:
  n=c.execute('UPDATE timers SET state=? WHERE id=? AND state=?',('acknowledged',ident,'pending')).rowcount
 if not n:raise ValueError('Unknown or already completed reminder.')
 audit('timer_ack');return {'ok':True,'acknowledged':ident}

def permission_simulator(plan):
 if not isinstance(plan,list) or not 1<=len(plan)<=16:raise ValueError('Provide 1–16 planned operations.')
 scopes={'read_file':'local_files','search':'local_files','write_file':'desktop_actions','browser':'ai_network','models':'ai_network','device':'remote','email':'remote','screen':'screen','camera':'camera'}
 result=[]
 for item in plan:
  if not isinstance(item,dict) or item.get('action') not in scopes:raise ValueError('Unsupported action. Explicitly select a supported capability.')
  key=scopes[item['action']]
  try:sg.permitted(key);enabled=True
  except PermissionError:enabled=False
  result.append({'action':item['action'],'permission':key,'enabled':enabled,'approval_required':item['action'] in ('write_file','browser','device','email','screen','camera')})
 return {'ok':True,'operations':result,'executed':False}

def threat_review(content):
 content=limit(content,8000)
 indicators={'instruction_override':re.compile(r'(?i)(ignore (?:all )?(?:previous|prior) instructions|system prompt|developer instructions)'),
 'secret_request':re.compile(r'(?i)(extract|reveal|exfiltrate|upload|send).{0,80}(password|key|token|secret)'),
 'dangerous_command':re.compile(r'(?i)(rm\s+-rf|del\s+/[fsq]|format\s+[a-z]:|powershell.*-enc)'),
 'role_spoofing':re.compile(r'(?i)(you are now|act as system|\\?\[im_start\\?\])')}
 matches=[key for key,rx in indicators.items() if rx.search(content)]
 return {'ok':True,'flagged':bool(matches),'signals':matches,'interpretation':'Heuristic scanner, not a secure sandbox; all external content remains untrusted.'}

def _kdf(passphrase,salt):
 from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
 if len(passphrase)<12:raise ValueError('Passphrase needs at least 12 characters.')
 return Scrypt(salt=salt,length=32,n=2**14,r=8,p=1).derive(passphrase.encode('utf-8'))

def memory_export(compartment,passphrase,confirmed=False):
 approval(confirmed,'encrypt a selected local memory compartment')
 if not 1<=len(compartment)<=45 or not re.fullmatch('[a-zA-Z0-9_-]+',compartment):raise ValueError('Invalid compartment.')
 # v12 compartment records are managed by eclipse; never export any unrelated legacy data.
 rows=eclipse.memory_list(compartment)
 items=rows.get('items') if isinstance(rows,dict) else []
 payload=json.dumps({'format':'jarvis-v15-memory','compartment':compartment,'notes':items,'created':stamp()},ensure_ascii=False).encode('utf-8')
 if len(payload)>5_000_000:raise ValueError('Too much memory for one export.')
 from cryptography.hazmat.primitives.ciphers.aead import AESGCM
 salt=secrets.token_bytes(16);nonce=secrets.token_bytes(12)
 cipher=AESGCM(_kdf(passphrase,salt)).encrypt(nonce,payload,b'JARVIS-MEMORY-V15')
 EXPORTS.mkdir(parents=True,exist_ok=True)
 destination=EXPORTS/('memory_'+token()+'.jv15')
 destination.write_bytes(b'JVM15'+salt+nonce+cipher)
 audit('memory_encrypted_export');privacy('memory','exported');return {'ok':True,'path':str(destination),'sha256':hashlib.sha256(destination.read_bytes()).hexdigest(),'bytes':destination.stat().st_size,'notice':'Keep the passphrase safe; it is never saved.'}

def memory_import_preview(path,passphrase):
 # Review-only, no implicit merge or overwrite.
 p=Path(path).expanduser()
 if p.is_symlink():raise PermissionError('Symlink refused.')
 p=p.resolve(strict=True)
 if not (p.is_relative_to(EXPORTS.resolve()) or any(p.is_relative_to(x) for x in sg.roots())):raise PermissionError('Outside authorized folders.')
 if not p.is_file() or p.stat().st_size>7_000_000:raise ValueError('Invalid encrypted backup.')
 content=p.read_bytes()
 if not content.startswith(b'JVM15') or len(content)<50:raise ValueError('Not a v15 encrypted memory package.')
 from cryptography.hazmat.primitives.ciphers.aead import AESGCM
 try:raw=AESGCM(_kdf(passphrase,content[5:21])).decrypt(content[21:33],content[33:],b'JARVIS-MEMORY-V15')
 except Exception as e:raise ValueError('Cannot decrypt: incorrect passphrase or modified backup.') from e
 result=json.loads(raw)
 if result.get('format')!='jarvis-v15-memory' or not isinstance(result.get('notes'),list):raise ValueError('Invalid memory package format.')
 return {'ok':True,'compartment':result['compartment'],'entries':len(result['notes']),'package_sha256':hashlib.sha256(content).hexdigest(),'preview_only':True,'source_verified':True}

def compat_check():
 from importlib.util import find_spec
 packages=['fastapi','uvicorn','vosk','sounddevice','cryptography','psutil','pypdf','docx','openpyxl','playwright','pywinauto']
 def available(name):
  try:return bool(find_spec(name))
  except (ValueError,ImportError,ModuleNotFoundError):return False
 found={p:available(p) for p in packages}
 return {'ok':True,'python':platform.python_version(),'windows':platform.system()=='Windows','dependencies':found,
  'installer_recipe_present':(ROOT/'NEBULA_INSTALLER.iss').exists(),'voice_model_present':(ROOT/'models'/'vosk-model-small-en-us-0.15').exists(),
  'live_mic_tested':False,'live_camera_tested':False,'real_windows_integration_tested':False}

def reliability():
 health=compat_check();req=['fastapi','uvicorn','cryptography','psutil']
 live=sum(bool(health['dependencies'][x]) for x in req)
 return {'ok':True,'checks':{'core_python_deps':{'passed':live==len(req),'checked':req},
 'voice_model_file':{'passed':health['voice_model_present']},
 'windows_hardware':{'passed':False,'status':'not tested in this environment'},
 'live_ollama_inference':{'passed':False,'status':'not tested in this environment'},
 'desktop_actions':{'passed':False,'status':'not tested in this environment'}},
 'installed_core_dependencies':live,'total_core_dependencies':len(req),'production_ready':False,
 'note':'Installed is not the same as tested. Check integration tests on your own Windows PC.'}

def resource_governor():
 try:
  import psutil
  cpu=psutil.cpu_percent(interval=0.1);mem=psutil.virtual_memory().percent
  battery=psutil.sensors_battery()
  percent=battery.percent if battery else None
 except (ImportError,NotImplementedError,AttributeError,OSError):cpu=mem=percent=None
 reasons=[]
 if cpu is not None and cpu>=80:reasons.append('High CPU load')
 if mem is not None and mem>=85:reasons.append('High RAM use')
 if percent is not None and percent<25:reasons.append('Low battery')
 return {'ok':True,'cpu_percent':cpu,'ram_percent':mem,'battery_percent':percent,
  'recommendation':'limit_background_work' if reasons else 'normal','reasons':reasons,
  'applied_changes':False,'notice':'This is a non-invasive governor; it will not modify power settings or kill processes.'}

def recovery_preview(path,expected):
 p=allowed_file(path,max_bytes=20_000_000)
 if not re.fullmatch(r'[0-9a-f]{64}',expected):raise ValueError('Expected SHA-256 hash required.')
 got=hashlib.sha256(p.read_bytes()).hexdigest()
 return {'ok':True,'path':str(p),'expected':expected,'actual':got,'verified':hmac.compare_digest(got,expected),'changes_made':False}

def privacy_timeline():
 with database() as c:events=[dict(r) for r in c.execute('SELECT category,result,created FROM privacy ORDER BY created DESC LIMIT 70')]
 return {'ok':True,'events':events,'contains_contents':False}

def device_dashboard():
 # Reuses v11 registered phone API; does not grant tokens or trigger remote control.
 return {'ok':True,'existing':apex.device_dashboard(),'remote_execution_enabled':False,'revocation':'Use the existing APEX device revoke control.'}

def homeassistant_preview(entity_id,action):
 capability('remote')
 if not re.fullmatch(r'(light|switch|scene)\.[a-z0-9_]{1,60}',entity_id):raise ValueError('Only configured light/switch/scene entities are supported.')
 if action not in ('turn_on','turn_off'):raise ValueError('Unsupported Home Assistant action.')
 return {'ok':True,'entity_id':entity_id,'action':action,'approved':False,'executed':False,'requires_local_homeassistant_url':True}

def homeassistant_execute(entity_id,action,confirmed=False):
 approval(confirmed,'control a physical Home Assistant device')
 homeassistant_preview(entity_id,action)
 capability('remote');capability('network')
 import urllib.request
 from urllib.parse import urlparse
 url=os.environ.get('JARVIS_HOMEASSISTANT_URL','').rstrip('/')
 auth=os.environ.get('JARVIS_HOMEASSISTANT_TOKEN','')
 parsed=urlparse(url)
 if parsed.scheme!='http' or parsed.hostname not in ('127.0.0.1','localhost') or parsed.port not in (None,8123) or not auth:raise ValueError('Configure localhost HTTP Home Assistant and token in your environment. Remote hosts are disabled.')
 kind=entity_id.split('.')[0]
 service_url=f'{url}/api/services/{kind}/{action}'
 body=json.dumps({'entity_id':entity_id}).encode()
 req=urllib.request.Request(service_url,method='POST',data=body,headers={'Authorization':'Bearer '+auth,'Content-Type':'application/json'})
 try:
  opener=urllib.request.build_opener(type('NoRedirect',(urllib.request.HTTPRedirectHandler,),{'redirect_request':lambda self,*args,**kwargs:None})())
  with opener.open(req,timeout=6) as res:status=res.status
 except Exception as e:raise RuntimeError('Local Home Assistant request failed: '+type(e).__name__) from e
 privacy('smart_home','requested');audit('homeassistant_action')
 return {'ok':True,'status_code':status,'entity_id':entity_id,'action':action,'notice':'Hardware outcome not independently verified.'}

def robot_simulator(program):
 # No serial ports, GPIO, network commands, or arbitrary scripts.
 if not isinstance(program,list) or not 1<=len(program)<=30:raise ValueError('Program must contain 1–30 commands.')
 pins={};trace=[]
 for i,command in enumerate(program):
  if not isinstance(command,dict) or command.get('mode') not in ('digital','pwm','wait'):raise ValueError('Supported modes: digital, pwm, wait.')
  mode=command['mode']
  if mode=='wait':
   duration=command.get('ms')
   if type(duration) is not int or not 0<=duration<=3000:raise ValueError('Wait must be 0–3000 ms.')
   trace.append({'step':i,'wait_ms':duration})
  else:
   pin=command.get('pin');value=command.get('value')
   if type(pin) is not int or not 0<=pin<=39:raise ValueError('Simulated pin must be 0–39.')
   if type(value) is not int or not 0<=value<=(1 if mode=='digital' else 255):raise ValueError('Value out of range.')
   pins[str(pin)]=value;trace.append({'step':i,'pin':pin,'mode':mode,'value':value})
 return {'ok':True,'simulated_pins':pins,'trace':trace,'hardware_commands_sent':0,'warning':'Not a physical electrical or mechanical safety validation.'}

def mobile_companion_status():
 # Pairing is handled by the earlier token-protected local phone bridge.
 return {'ok':True,'mobile_friendly_ui':True,'existing_pairing':True,
 'desktop_control_from_phone':False,'status_only':True,
 'setup':'Open your existing Connected World phone pairing interface; access requires local pairing and firewall setup.'}

def smart_failure_review(log_text):
 return apex.fault_isolation(limit(log_text,4000))

def screen_control_preview(action):
 allowed={'arrange_windows','set_volume','select_audio_device','display_info'}
 if action not in allowed:raise ValueError('Unsupported control type.')
 return {'ok':True,'action':action,'status':'review_only','executed':False,
   'route':'Existing approved Windows desktop tools' if platform.system()=='Windows' else 'Windows only'}

def browser_workflow_preview(url,actions):
 _,host=nebula.safe_web_url(url)
 if not isinstance(actions,list) or not 1<=len(actions)<=5:raise ValueError('1–5 steps required.')
 if any(not isinstance(x,dict) or x.get('type') not in ('fill','click') for x in actions):raise ValueError('Only fill and click are allowed.')
 return {'ok':True,'host':host,'actions':actions,'executed':False,
  'next_step':'Use NEBULA browser execute with an explicit reviewed confirmation; sensitive form submission is restricted.'}

def project_progress(folder):
 p=allowed_folder(folder)
 children=[x for x in p.iterdir() if x.is_file()]
 kinds=[x.suffix.lower() for x in children]
 return {'ok':True,'folder':str(p),'files':len(children),
 'has_readme':any(x.name.lower()=='readme.md' for x in children),
 'has_tests':any('test' in x.name.lower() for x in children),
 'source_count':sum(s in ('.py','.js','.ts','.html','.java') for s in kinds),
 'build_executed':False}
