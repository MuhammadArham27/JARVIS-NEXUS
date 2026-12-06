"""JARVIS QUANTUM v7: bounded, permissioned local tools.

Sensitive operations are explicit and never automatically promoted from a plan
or a phone message to OS execution. SQLite keeps local metadata only. The local
AI, internet, Docker, and microphone services are optional, not simulated.
"""
from __future__ import annotations

import asyncio
import hashlib
import html
import io
import ipaddress
import json
import logging
import math
import os
import re
import shutil
import socket
import sqlite3
import subprocess  # nosec B404
import tempfile
import threading
import time
import uuid
import zipfile
from collections import Counter
from contextlib import closing
from datetime import UTC, datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse

import httpx

from backend import nexus_singularity as sg
from backend.core.executables import resolve_executable
from backend.models import LOCAL_MODEL, OLLAMA_URL

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT/'data'
DB = DATA/'nexus_quantum.db'
LOCK = threading.RLock()
MAX_RESULTS = 40
REDACTIONS = [
 (r'(?i)\b(?:sk-[a-z0-9_-]{16,}|gh[pousr]_[a-z0-9]{20,}|github_pat_[a-z0-9_]{20,})\b','[REDACTED_API_TOKEN]'),
 (r'(?i)\b(?:bearer\s+)[a-z0-9_.~+/-]{12,}\b','[REDACTED_BEARER]'),
 (r'(?i)\b(?:password|passwd|api[_-]?key|secret|token)\s*[:=]\s*["\']?[^\s"\';,]{5,}', '[REDACTED_CREDENTIAL]'),
 (r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b','[REDACTED_EMAIL]'),
 (r'\b(?:\+?\d[\d\s().-]{8,}\d)\b','[REDACTED_PHONE]'),
]
PERMISSIONS = {
 'research': 'Web research and public page reading',
 'files': 'Explicit selected local workspace files',
 'models': 'Local AI model and embeddings queries',
 'browser': 'Public HTTPS browser preview',
 'desktop': 'Desktop windows and visual overlays',
 'sandbox': 'Isolated code execution through Docker',
 'tasks': 'Local task queue and workflow replay',
 'meeting': 'User-provided transcripts or opt-in WAV audio',
 'backup': 'Local encrypted backup and recovery',
 'extensions': 'Read-only extension permission review',
}
DEFAULT_POLICY = {k: k not in {'sandbox','browser','desktop','backup','meeting'} for k in PERMISSIONS}
ALLOWED_SUFFIX = {'.py','.js','.ts','.jsx','.tsx','.html','.css','.json','.md','.txt','.java','.c','.cpp','.csv','.log'}
SKIP_DIRS = {'node_modules','.git','.venv','venv','dist','build','__pycache__','.next','.idea','models','data'}
ALLOWED_QUEUED = {'research','file_search','diagnostics','model_list','workflow_review'}


def now(): return datetime.now(UTC).isoformat()
class ClosingConnection(sqlite3.Connection):
 def __exit__(self,exception_type,exception_value,traceback):
  try:return super().__exit__(exception_type,exception_value,traceback)
  finally:self.close()

def connection():
 DATA.mkdir(parents=True,exist_ok=True)
 c=sqlite3.connect(DB,timeout=10,factory=ClosingConnection)
 c.row_factory=sqlite3.Row
 c.execute('PRAGMA busy_timeout=10000')
 c.execute('CREATE TABLE IF NOT EXISTS permissions (key TEXT PRIMARY KEY, enabled INTEGER NOT NULL)')
 c.execute('CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, at TEXT NOT NULL, capability TEXT NOT NULL, outcome TEXT NOT NULL, notes TEXT NOT NULL)')
 c.execute('CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, kind TEXT NOT NULL, payload TEXT NOT NULL, status TEXT NOT NULL, created TEXT NOT NULL, result TEXT NOT NULL DEFAULT "")')
 c.execute('CREATE TABLE IF NOT EXISTS benchmark (id TEXT PRIMARY KEY, at TEXT NOT NULL, task TEXT NOT NULL, duration_ms INTEGER NOT NULL, ok INTEGER NOT NULL)')
 return c

def audit(capability,outcome='ok',notes=''):
 # No prompts, personal paths, vault entries, token contents or transcripts in journal.
 safe = re.sub(r'[^a-zA-Z0-9_ .:-]', '', notes)[:75]
 with LOCK, connection() as c:
  c.execute('INSERT INTO events VALUES (?,?,?,?,?)',(uuid.uuid4().hex,now(),capability[:45],outcome[:25],safe))
  c.execute('DELETE FROM events WHERE id NOT IN (SELECT id FROM events ORDER BY at DESC LIMIT 250)')

def permissions():
 with connection() as c: data={r['key']:bool(r['enabled']) for r in c.execute('SELECT key,enabled FROM permissions')}
 return {'ok':True,'items':[{'key':k,'name':v,'enabled':data.get(k,DEFAULT_POLICY[k])} for k,v in PERMISSIONS.items()]}

def permitted(key, v6=None):
 if key not in PERMISSIONS:raise ValueError('Unknown Quantum capability.')
 with connection() as c:row=c.execute('SELECT enabled FROM permissions WHERE key=?',(key,)).fetchone()
 if (bool(row['enabled']) if row else DEFAULT_POLICY[key]) is False:raise PermissionError(f'{PERMISSIONS[key]} is disabled in Quantum Security.')
 if v6:sg.permitted(v6)

def permission_set(key,enabled):
 if key not in PERMISSIONS:raise ValueError('Unknown Quantum capability.')
 with connection() as c:c.execute('INSERT OR REPLACE INTO permissions VALUES (?,?)',(key,int(enabled)))
 audit('permission','updated',key+(' enabled' if enabled else ' disabled'))
 return permissions()

def timeline():
 with connection() as c:rows=[dict(r) for r in c.execute('SELECT * FROM events ORDER BY at DESC LIMIT 100')]
 return {'ok':True,'events':rows,'notice':'Operation metadata only; no document/chat/secret bodies.'}

def redact(text):
 count=0; cleaned=str(text)
 for pattern,replacement in REDACTIONS:
  cleaned,n=re.subn(pattern,replacement,cleaned);count+=n
 return {'ok':True,'text':cleaned,'redactions':count,'notice':'Pattern-based only; review manually before cloud uploads.'}

async def ollama_models():
 permitted('models','ai_network')
 try:
  async with httpx.AsyncClient(timeout=4) as client:r=await client.get(OLLAMA_URL.rstrip('/')+'/api/tags');r.raise_for_status();data=r.json()
  return [m.get('name') or m.get('model') for m in data.get('models',[]) if (m.get('name') or m.get('model'))]
 except (httpx.HTTPError, ValueError, TypeError, AttributeError):return []

def suggested_model(task, names):
 if not names:return {'ok':True,'model':LOCAL_MODEL,'available':False,'reason':'Configured fallback (not verified installed)'}
 t=task.lower(); prefs=(('code','coder','qwen'),('vision','llava','vision'),('research','qwen','llama'),('fast','3b','mini'),('reason','deepseek','qwen'))
 candidates=[]
 for item in prefs:
  if item[0] in t:candidates.extend(item[1:])
 if not candidates:candidates=['qwen','llama','mistral']
 chosen=next((n for key in candidates for n in names if key in n.lower()),names[0])
 return {'ok':True,'model':chosen,'available':True,'alternatives':names,'reason':f'Heuristic match for {task[:80]}; not a measured quality ranking.'}

async def model_route(task):return suggested_model(task,await ollama_models())

async def local_generate(prompt,model=None,max_tokens=650):
 permitted('models','ai_network')
 # Explicit local Ollama URL only. Users control it through their jarvis.env.
 name=model or LOCAL_MODEL
 async with httpx.AsyncClient(timeout=75) as client:
  r=await client.post(OLLAMA_URL.rstrip('/')+'/api/generate',json={'model':name,'prompt':prompt[:11500],'stream':False,'options':{'num_predict':min(1100,max(50,max_tokens))}})
  r.raise_for_status();return r.json().get('response','').strip()

async def _research_search(query):
 from backend import nexus_services
 result=await nexus_services.internet_search(query[:140],limit=5)
 items=result.get('results') or result.get('items') or []
 cleaned=[]
 for x in items:
  u=x.get('url') or x.get('href') or x.get('link') or ''
  if u.startswith(('https://','http://')):
   cleaned.append({'title':str(x.get('title','Untitled'))[:160], 'url':u, 'snippet':str(x.get('snippet') or x.get('body') or '')[:500]})
 return cleaned

async def research(question, synthesis=True, model=None):
 permitted('research','ai_network')
 question=question.strip()[:360]
 if not question:raise ValueError('Enter a research question.')
 # Search is source-backed; generation never turns missing sources into fabricated citations.
 sources=await _research_search(question)
 unique=list({x['url']:x for x in sources}.values())[:8]
 if not unique:return {'ok':False,'sources':[],'summary':'No source results were available. Connect search dependencies and retry.'}
 summary='\n'.join(f"[{i+1}] {x['title']}: {x['snippet']}" for i,x in enumerate(unique))
 if synthesis:
  try:
   summary=await local_generate('Use ONLY the following snippets to answer the question. Cite as [1], [2]. State uncertainties and conflicts.\nQUESTION: '+question+'\nSOURCES:\n'+summary, model=model, max_tokens=750)
  except Exception as boundary_error:
      logger.exception("Research synthesis unavailable; returning source snippets (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
      summary='AI synthesis unavailable; source snippets:\n'+summary
 audit('research','ok',f'{len(unique)} sources')
 return {'ok':True,'sources':unique,'summary':summary,'notice':'Research uses public search snippets, not full independent fact-checking.'}


def workspace_files(directory,limit=150):
 permitted('files','local_files')
 folder=Path(directory).expanduser().resolve(strict=True)
 if not folder.is_dir():raise ValueError('Choose a folder.')
 if not any(folder.is_relative_to(r) for r in sg.roots()):raise PermissionError('Workspace must be in an approved Documents/Desktop/Downloads/custom workspace folder.')
 out=[]
 for base,dirs,files in os.walk(folder):
  dirs[:]=[d for d in dirs if d not in SKIP_DIRS and not (Path(base)/d).is_symlink()]
  for name in files:
   p=Path(base)/name
   try:
    if p.is_symlink() or p.suffix.lower() not in ALLOWED_SUFFIX or p.stat().st_size>160_000:continue
    out.append(p)
   except OSError:continue
   if len(out)>=limit:return out
 return out

def _tokens(text):return re.findall(r'[a-z0-9_]{2,}',text.lower())

def semantic_search(folder,query):
 files=workspace_files(folder,100)
 query=query.strip()[:500];words=_tokens(query)
 if not words:raise ValueError('Type a search question or phrase.')
 # BM25-style weighted text retrieval; private content never leaves this device.
 docs=[];freq=Counter();lengths=[]
 for p in files:
  try:source=p.read_text('utf-8',errors='replace')[:140000]
  except OSError:continue
  t=_tokens(p.name+' '+source);words_count=Counter(t)
  docs.append((p,source,words_count));freq.update(set(words_count));lengths.append(len(t))
 N=len(docs);avg=max(1,sum(lengths)/max(1,N));ranking=[]
 for (p,source,cnt),length in zip(docs,lengths):
  score=0
  for word in set(words):
   tf=cnt[word]
   if tf:
    idf=math.log(1+(N-freq[word]+.5)/(freq[word]+.5))
    score+=idf*tf*2.2/(tf+1.2*(.25+.75*length/avg))
  if query.lower() in p.name.lower():score+=5
  if score>0:
   first=min((source.lower().find(w) for w in words if w in source.lower()),default=0)
   ranking.append({'path':str(p),'title':p.name,'score':round(score,3),'excerpt':source[max(0,first-80):first+250].replace('\n',' ')})
 audit('workspace_search','ok',f'{N} examined')
 return {'ok':True,'results':sorted(ranking,key=lambda r:r['score'],reverse=True)[:15],'scanned':N,
         'mode':'Local BM25 text search (lexical fallback); no embeddings or cloud indexing.'}

def static_test(path):
 p=sg.selected_file(path,max_size=500_000)
 if p.suffix.lower() not in {'.py','.js','.ts','.json','.html','.css','.jsx','.tsx'}:raise ValueError('Select code or JSON files for inspection.')
 code=p.read_text('utf-8',errors='replace');problems=[]
 if p.suffix.lower()=='.py':
  try:compile(code,p.name,'exec')
  except SyntaxError as ex:problems.append({'line':ex.lineno,'severity':'error','message':ex.msg})
 elif p.suffix.lower()=='.json':
  try:json.loads(code)
  except json.JSONDecodeError as ex:problems.append({'line':ex.lineno,'severity':'error','message':ex.msg})
 for i,line in enumerate(code.splitlines(),1):
  if re.search(r'\b(?:eval|exec)\s*\(',line):problems.append({'line':i,'severity':'warning','message':'Dynamic code evaluation needs review.'})
  if re.search(r'(?i)\b(?:password|secret|api_key)\s*=\s*["\'][^"\']{5,}',line):problems.append({'line':i,'severity':'warning','message':'Possible hardcoded secret; avoid committing.'})
  if len(problems)>50:break
 return {'ok':True,'filename':p.name,'checks':problems,'mode':'Static checks only; no user code executed.'}

class _PublicReader(HTMLParser):
 def __init__(self):super().__init__();self.title='';self.headings=[];self.links=[];self._tag=None;self._skip=0
 def handle_starttag(self,tag,attrs):
  if tag in ('script','style','svg'):self._skip+=1
  if tag in ('title','h1','h2','h3'):self._tag=tag
  if tag=='a':
   attrs=dict(attrs);href=attrs.get('href','');
   if href and len(self.links)<60:self.links.append({'text':'','href':href[:600]})
 def handle_endtag(self,tag):
  if tag in ('script','style','svg'):self._skip=max(0,self._skip-1)
  if tag==self._tag:self._tag=None
 def handle_data(self,data):
  if self._skip:return
  d=html.unescape(data).strip()
  if not d:return
  if self._tag=='title':self.title=(self.title+' '+d)[:200]
  if self._tag in ('h1','h2','h3') and len(self.headings)<32:self.headings.append(d[:250])
  if self.links and len(self.links[-1]['text'])<160:self.links[-1]['text']+=d[:160]

def check_public_url(url):
 u=urlparse(url.strip())
 if u.scheme!='https' or not u.hostname or u.username or u.password or u.port not in (None,443):raise ValueError('Only public HTTPS URLs on port 443 are supported.')
 hostname=u.hostname.lower()
 if hostname in {'localhost','local','metadata.google.internal'} or hostname.endswith(('.local','.internal','.localhost')):raise PermissionError('Local/private browser destinations are blocked.')
 try:
  addresses=socket.getaddrinfo(hostname,443,type=socket.SOCK_STREAM)
  if not addresses:raise PermissionError('No public IP found.')
  for item in addresses:
   ip=ipaddress.ip_address(item[4][0])
   if not ip.is_global:raise PermissionError('Private, reserved and loopback addresses are blocked.')
 except socket.gaierror as exc:raise ValueError('Could not resolve public site.') from exc
 return u.geturl()

async def browser_preview(url):
 permitted('browser')
 checked=await asyncio.to_thread(check_public_url,url)
 async with httpx.AsyncClient(timeout=10,follow_redirects=False,trust_env=False,headers={'User-Agent':'JARVIS-NEXUS/7.0 (manual browser preview)'}) as client, client.stream('GET',checked) as response:
  response.raise_for_status()
  if response.status_code>=300:raise ValueError('Redirects are not followed; inspect the destination manually.')
  if 'text/html' not in response.headers.get('content-type',''):raise ValueError('Preview supports HTML only.')
  data=b''
  async for chunk in response.aiter_bytes():
   data+=chunk
   if len(data)>450000:break
 p=_PublicReader();p.feed(data.decode('utf-8','replace'))
 links=[]
 for a in p.links:
  link=urljoin(checked,a['href'])
  if link.startswith('https://'):links.append({'text':a['text'][:120],'url':link[:800]})
 audit('browser_preview','ok','HTML metadata')
 return {'ok':True,'title':p.title,'headings':p.headings,'links':links[:25],'url':checked,
         'notice':'Read-only HTML preview. Does not fill forms, click, execute JavaScript or sign into accounts.'}

def docker_available():return resolve_executable('docker') is not None

def sandbox_preview(language,source):
 if language not in {'python','javascript'}:raise ValueError('Only Python and JavaScript supported.')
 if len(source)>15000:raise ValueError('Source exceeds 15 KB.')
 executable='python:3.12-alpine' if language=='python' else 'node:22-alpine'
 return {'ok':True,'available':docker_available(),'image':executable,'network':'disabled','filesystem':'read-only',
         'runtime_limit_seconds':8,'memory_limit_mb':128,'notice':'Requires installed Docker image and explicit confirmation; no host file mounts.'}

def sandbox_run(language,source):
 permitted('sandbox')
 plan=sandbox_preview(language,source)
 if not plan['available']:raise RuntimeError('Docker not found. Secure execution is disabled; no host-language fallback.')
 executable=resolve_executable('docker')
 if not executable:raise RuntimeError('Docker executable unavailable; secure execution is disabled.')
 image=plan['image']
 # Avoid implicit docker pull, network access or privileges. Program input is stdin.
 probe=subprocess.run([executable,'image','inspect',image],capture_output=True,timeout=5,check=False)  # nosec B603
 if probe.returncode!=0:raise RuntimeError('Pull the container image manually first: '+image)
 cmd=[executable,'run','--pull=never','--rm','-i','--network','none','--read-only','--pids-limit','40','--memory','128m',
      '--cpus','0.5','--cap-drop','ALL','--security-opt','no-new-privileges','--user','65534:65534',
      '--tmpfs','/tmp:rw,nosuid,nodev,noexec,size=8m,mode=1777','--env','PYTHONDONTWRITEBYTECODE=1',image]  # nosec B108
 if language=='python':cmd+=['python','-I','-c','import sys;exec(compile(sys.stdin.read(),"<reviewed>","exec"))']
 else:cmd+=['node','-e','eval(require("fs").readFileSync(0,"utf8"))']
 try:
  result=subprocess.run(cmd,input=source,text=True,capture_output=True,timeout=10,check=False)  # nosec B603
 except subprocess.TimeoutExpired as exc:raise RuntimeError('Execution exceeded the 10-second host timeout.') from exc
 audit('sandbox_run','ok' if result.returncode==0 else 'failed','reviewed container job')
 return {'ok':result.returncode==0,'exit_code':result.returncode,'stdout':result.stdout[:6000],
         'stderr':result.stderr[:5000],'isolated':True,'note':'Docker isolation reduces risk but is not a formal security guarantee.'}

def task_create(kind,payload):
 permitted('tasks')
 if kind not in ALLOWED_QUEUED:raise ValueError('Only approved read-only tasks can be queued. Desktop workflows are review-only.')
 if not isinstance(payload,dict) or len(json.dumps(payload))>1800:raise ValueError('Task payload invalid or too long.')
 identifier=uuid.uuid4().hex
 with LOCK,connection() as c:c.execute('INSERT INTO tasks VALUES (?,?,?,?,?,?)',(identifier,kind,json.dumps(payload), 'pending',now(),''))
 audit('task_created','ok',kind)
 return {'ok':True,'id':identifier,'status':'pending','notice':'Tasks run only while JARVIS is open and only after pressing RUN.'}

def task_list():
 with connection() as c:items=[dict(r) for r in c.execute('SELECT id,kind,status,created,result FROM tasks ORDER BY created DESC LIMIT 60')]
 return {'ok':True,'tasks':items}

async def task_run(identifier):
 permitted('tasks')
 with LOCK,connection() as c:
  item=c.execute('SELECT * FROM tasks WHERE id=?',(identifier,)).fetchone()
  if not item:raise ValueError('Task not found.')
  if item['status']!='pending':raise ValueError('Task already processed; cannot replay without creating a new one.')
  c.execute('UPDATE tasks SET status="running" WHERE id=?',(identifier,))
 kind=item['kind'];payload=json.loads(item['payload'])
 try:
  if kind=='research':r=await research(str(payload.get('query','')),False)
  elif kind=='file_search':r=semantic_search(str(payload.get('folder','')),str(payload.get('query','')))
  elif kind=='diagnostics':r=diagnostics()
  elif kind=='model_list':r={'ok':True,'models':await ollama_models()}
  elif kind=='workflow_review':r=sg.simulate(payload.get('steps',[]))
  else:raise ValueError('Unrecognized task type.')
  outcome='done' if r.get('ok',False) else 'failed'
  result=json.dumps(r,ensure_ascii=False)[:12000]
 except Exception as ex:
     logger.exception("Queued task failed; recording terminal state (%s)", type(ex).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), ex.__traceback__))
     outcome='failed';result=str(ex)[:300]
 with LOCK,connection() as c:c.execute('UPDATE tasks SET status=?,result=? WHERE id=?',(outcome,result,identifier))
 audit('task_finished',outcome,kind)
 return {'ok':outcome=='done','status':outcome,'result':result}

def diagnostics():
 import psutil
 ram=psutil.virtual_memory()
 try:battery=psutil.sensors_battery()
 except (OSError,FileNotFoundError,NotImplementedError):battery=None
 disk=psutil.disk_usage(str(Path.home()))
 return {'ok':True,'cpu_percent':psutil.cpu_percent(interval=.1),'ram_percent':ram.percent,'ram_available_gb':round(ram.available/1e9,2),
         'disk_percent':disk.percent,'battery_percent':battery.percent if battery else None,
         'energy_mode':'battery_saver' if battery and not battery.power_plugged and battery.percent<30 else 'normal',
         'docker_installed':docker_available(),'ollama_configured':bool(OLLAMA_URL),'notice':'Local readings only.'}

def doctor():
 d=diagnostics();warnings=[]
 if d['ram_percent']>90:warnings.append('High RAM pressure; pause expensive models.')
 if d['disk_percent']>90:warnings.append('Low disk space; inspect large files before cleanup.')
 if d['battery_percent'] is not None and d['battery_percent']<25:warnings.append('Battery low; switch off nonessential holographic effects.')
 if not d['docker_installed']:warnings.append('Docker sandbox unavailable; do not execute untrusted code on host.')
 return {'ok':True,'diagnostics':d,'suggestions':warnings or ['No urgent local resource warnings.'],
         'automatic_repairs':False}

def benchmark_record(task,elapsed,ok):
 with connection() as c:c.execute('INSERT INTO benchmark VALUES (?,?,?,?,?)',(uuid.uuid4().hex,now(),task[:70],int(elapsed),int(ok)))

def metrics():
 with connection() as c:rows=[dict(x) for x in c.execute('SELECT * FROM benchmark ORDER BY at DESC LIMIT 80')]
 return {'ok':True,'runs':rows,'average_ms':round(sum(r['duration_ms'] for r in rows)/len(rows)) if rows else None,
         'successful_runs':sum(r['ok'] for r in rows)}

async def benchmark_model(question):
 start=time.perf_counter();status=False;answer=''
 try:
  answer=await local_generate(question[:700],max_tokens=130);status=True
  return {'ok':True,'latency_ms':round((time.perf_counter()-start)*1000),'preview':redact(answer[:280])['text'],
          'note':'Single local response timing only; not an accuracy or security evaluation.'}
 finally:benchmark_record('local_llm', (time.perf_counter()-start)*1000,status)


def inspect_skills():
 permitted('extensions','extensions')
 known={'open_app','open_website','shortcut','search_files','screenshot','pause'}
 result=[]
 for folder in (ROOT/'extensions',ROOT/'skills'):
  if not folder.is_dir():continue
  for file in sorted(folder.glob('*.json'))[:30]:
   try:
    obj=json.loads(file.read_text('utf-8'));steps=obj.get('steps',[])
    types=[str(s.get('action') or s.get('type') or '') for s in steps if isinstance(s,dict)]
    high_risk=[t for t in types if t not in known]
    result.append({'filename':file.name,'steps':len(steps),'permissions':sorted(set(types)),
                   'warnings':['Unrecognized action: '+x for x in high_risk]+(['Too many steps'] if len(steps)>8 else []),
                   'review':'manual only'})
   except (ValueError,OSError,TypeError):result.append({'filename':file.name,'warnings':['Invalid JSON']})
 return {'ok':True,'extensions':result,'note':'A permission scanner, not a malware detector or sandbox.'}


def speaker_summary(transcript):
 permitted('meeting')
 if len(transcript)>20000:raise ValueError('Transcript too long (20,000 characters maximum).')
 utterances=[];speakers=Counter()
 for raw in transcript.splitlines():
  m=re.match(r'^\s*(?:\[([^\]]+)\]|([^:]{2,32}))\s*:\s*(.+)$',raw)
  if not m:continue
  name=(m.group(1) or m.group(2)).strip()[:32];content=m.group(3).strip()[:650]
  speakers[name]+=1;utterances.append({'speaker':name,'text':content})
 actions=[u for u in utterances if re.search(r'\b(todo|action|will|deadline|assigned|follow up|need to|by monday|by friday)\b',u['text'],re.IGNORECASE)]
 return {'ok':True,'speakers':dict(speakers),'utterances':len(utterances),
         'action_candidates':actions[:25],'note':'Speaker labels must be supplied. No automatic diarization or accuracy claim.'}

async def interpret(text,language):
 permitted('models','ai_network')
 if not language or len(language)>45:raise ValueError('Choose a target language.')
 prompt='Translate the following utterance to '+language+'. Return only the translation without inventing content.\n'+text[:2000]
 return {'ok':True,'translation':await local_generate(prompt,max_tokens=350),'language':language,'note':'Text turn translation. Live mic capture uses original voice engine.'}


def _fernet(passphrase,salt):
 import base64

 from cryptography.fernet import Fernet
 return Fernet(base64.urlsafe_b64encode(hashlib.pbkdf2_hmac('sha256',passphrase.encode(),salt,600000,32)))

BACKUP_FILES=['nexus_quantum.db','nexus_singularity.db','nexus_infinity.db','nexus_omega.db','nexus_tasks.db']

def backup_status():
 permitted('backup','local_files')
 items=[]
 for name in BACKUP_FILES:
  file=DATA/name
  if file.exists():items.append({'name':name,'bytes':file.stat().st_size})
 return {'ok':True,'files':items,'notice':'Database files only; may include sensitive notes. Encryption is required.'}

def make_backup(passphrase):
 permitted('backup','local_files')
 if len(passphrase)<12:raise ValueError('Use a passphrase of 12+ characters.')
 total=sum((DATA/n).stat().st_size for n in BACKUP_FILES if (DATA/n).exists())
 if total>25_000_000:raise ValueError('Backup is larger than the 25 MB limit.')
 archive=io.BytesIO()
 with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED) as z:
  for name in BACKUP_FILES:
   file=DATA/name
   if file.exists():
    with closing(sqlite3.connect(file)) as source:
     temp=DATA/(uuid.uuid4().hex+'.snapshot.tmp')
     try:
      with closing(sqlite3.connect(temp)) as dest:source.backup(dest)
      z.write(temp,name)
     finally:temp.unlink(missing_ok=True)
 salt=os.urandom(16);cipher=_fernet(passphrase,salt).encrypt(archive.getvalue())
 output=sg.workspace_dir()/'JARVIS_Exports';output.mkdir(parents=True,exist_ok=True)
 filename='jarvis_backup_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'_'+uuid.uuid4().hex[:5]+'.jv7'
 path=output/filename
 path.write_bytes(b'JARVIS7'+salt+cipher)
 audit('encrypted_backup','ok',f'{len(BACKUP_FILES)} database types')
 return {'ok':True,'path':str(path),'bytes':path.stat().st_size,'notice':'Keep your passphrase safe: it cannot be recovered.'}

def restore_preview(path,passphrase):
 permitted('backup','local_files')
 # Restore only backups from the approved workspace and only our known database filenames.
 p=Path(path).expanduser().resolve(strict=True)
 if not p.is_file() or p.suffix!='.jv7' or not any(p.is_relative_to(r) for r in sg.roots()):raise ValueError('Select a .jv7 backup from an approved workspace.')
 if p.stat().st_size>32_000_000:raise ValueError('Backup too large.')
 raw=p.read_bytes()
 if raw[:7]!=b'JARVIS7':raise ValueError('Invalid JARVIS v7 backup.')
 try:content=_fernet(passphrase,raw[7:23]).decrypt(raw[23:])
 except Exception as e:raise ValueError('Invalid backup passphrase or corrupt file.') from e
 with zipfile.ZipFile(io.BytesIO(content)) as z:
  names=z.namelist()
  if len(names)>len(BACKUP_FILES) or any(n not in BACKUP_FILES for n in names):raise ValueError('Unexpected backup contents.')
  if sum(i.file_size for i in z.infolist())>25_000_000:raise ValueError('Backup archive too large.')
  content_map={n:z.read(n) for n in names}
  for name,buf in content_map.items():
   if not buf.startswith(b'SQLite format 3\x00'):raise ValueError('Invalid SQLite data for '+name)
 return content_map

def restore_backup(path,passphrase):
 items=restore_preview(path,passphrase)
 # No automatic restoration. Copy current files aside; use atomic per-file writes.
 DATA.mkdir(parents=True,exist_ok=True)
 paths=[]
 for name,data in items.items():
  dest=DATA/name
  if dest.exists():
   old=dest.with_suffix('.db.before_quantum_'+uuid.uuid4().hex[:7]);shutil.copy2(dest,old);paths.append(old.name)
  with tempfile.NamedTemporaryFile(dir=DATA,delete=False) as f:f.write(data);temp=Path(f.name)
  try:os.replace(temp,dest)
  finally:temp.unlink(missing_ok=True)
 audit('backup_restore','ok',f'{len(items)} database files')
 return {'ok':True,'restored':list(items),'safety_copies':paths,'notice':'Restart JARVIS after restore to reload databases.'}

# Additional optional, truly semantic local retrieval using an installed embedding model.
async def embedding_search(folder,query):
 fallback=await asyncio.to_thread(semantic_search,folder,query)
 if urlparse(OLLAMA_URL).hostname not in {'127.0.0.1','localhost','::1'}:
  fallback['notice']='Embeddings disabled for non-local Ollama URL to protect private workspace data.';return fallback
 files=workspace_files(folder,40)
 chunks=[]
 for f in files:
  try:chunks.append(f.name+'\n'+f.read_text('utf-8',errors='replace')[:2000])
  except OSError:chunks.append(f.name)
 if not chunks:return fallback
 name=os.getenv('JARVIS_EMBED_MODEL','nomic-embed-text')
 try:
  permitted('models','ai_network')
  async with httpx.AsyncClient(timeout=55) as client:
   resp=await client.post(OLLAMA_URL.rstrip('/')+'/api/embed',json={'model':name,'input':[query[:600]]+chunks});resp.raise_for_status()
  vectors=resp.json()['embeddings']
  if len(vectors)!=len(chunks)+1:raise ValueError('Unexpected embedding batch size.')
  query_vector=vectors[0];entries=[]
  norm=lambda v: math.sqrt(sum(float(x)*float(x) for x in v))
  qnorm=norm(query_vector)
  for p,txt,vec in zip(files,chunks,vectors[1:]):
   n=norm(vec)
   similarity=sum(a*b for a,b in zip(query_vector,vec))/(qnorm*n) if n*qnorm else 0
   entries.append({'path':str(p),'title':p.name,'score':round(similarity,4),'excerpt':txt[:330]})
  return {'ok':True,'mode':f'On-device semantic embeddings ({name})','results':sorted(entries,key=lambda x:x['score'],reverse=True)[:15],
          'scanned':len(entries),'notice':'Only manually selected folder content, sent to the configured local Ollama.'}
 except (httpx.HTTPError, OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
  fallback['notice']='Embedding model not ready: '+type(exc).__name__+'. Showing local lexical retrieval instead.';return fallback

async def test_suggestions(path):
 permitted('models','ai_network')
 f=sg.selected_file(path,max_size=300_000)
 if f.suffix.lower() not in {'.py','.js','.ts','.java','.c','.cpp'}:raise ValueError('Choose a supported source-code file.')
 text=f.read_text('utf-8',errors='replace')[:8500]
 result=await local_generate('You are a testing engineer. Suggest deterministic unit tests and edge cases for this program. Do not run code. Be specific about inputs, assertions, and limitations.\nFILE: '+f.name+'\nCODE:\n'+text,max_tokens=650)
 return {'ok':True,'suggestions':result,'notice':'Test ideas are AI-generated and require review; no code executed or files modified.'}

async def browser_summary(url):
 d=await browser_preview(url)
 content='\n'.join([d['title']]+d['headings'])
 if not content.strip():return {'ok':True,'summary':'Page has no text headings in the fetched HTML.','url':d['url']}
 output=await local_generate('Summarize only this PUBLIC webpage title/headings. Do not invent article content.\n'+content[:2800],max_tokens=200)
 return {'ok':True,'summary':output,'url':d['url'],'notice':'Title and headings only, not a complete page reading.'}

async def transcribe_wav(audio_b64):
 permitted('meeting')
 import base64
 import wave
 if ',' in audio_b64:audio_b64=audio_b64.split(',',1)[1]
 try:raw=base64.b64decode(audio_b64,validate=True)
 except Exception as exc:raise ValueError('Invalid base64 WAV data.') from exc
 if len(raw)>3_000_000:raise ValueError('Audio exceeds 3 MB.')
 try:
  with wave.open(io.BytesIO(raw),'rb') as wav:
   if wav.getnchannels()!=1 or wav.getsampwidth()!=2 or wav.getframerate()!=16000 or wav.getcomptype()!='NONE':
    raise ValueError('WAV must be uncompressed mono 16-bit 16 kHz PCM.')
   frames=wav.readframes(min(wav.getnframes(),16000*120))
 except (wave.Error,EOFError) as exc:raise ValueError('Invalid WAV audio.') from exc
 from vosk import KaldiRecognizer

 from backend.main import voice_model
 rec=KaldiRecognizer(voice_model,16000)
 words=[]
 for i in range(0,len(frames),4000):
  if rec.AcceptWaveform(frames[i:i+4000]):
   text=json.loads(rec.Result()).get('text','')
   if text:words.append(text)
 text=json.loads(rec.FinalResult()).get('text','')
 if text:words.append(text)
 audit('meeting_wav','ok','local Vosk transcription')
 return {'ok':True,'transcript':' '.join(words),'language':'English (bundled Vosk model)',
         'speaker_labels':False,'notice':'Local 16kHz WAV transcription. No speaker diarization; verify accuracy manually.'}

# Optional read-only worker. Never run OS workflows, arbitrary code or remote actions.
_QUEUE_WORKER=None
_QUEUE_ACTIVE=False
async def _queue_loop():
 try:
  while _QUEUE_ACTIVE:
   with connection() as c:pending=c.execute('SELECT id FROM tasks WHERE status="pending" ORDER BY created LIMIT 1').fetchone()
   if pending:await task_run(pending['id'])
   await asyncio.sleep(2)
 except asyncio.CancelledError:pass

async def auto_queue(enabled):
 global _QUEUE_ACTIVE,_QUEUE_WORKER
 permitted('tasks')
 _QUEUE_ACTIVE=bool(enabled)
 if _QUEUE_ACTIVE and (_QUEUE_WORKER is None or _QUEUE_WORKER.done()):_QUEUE_WORKER=asyncio.create_task(_queue_loop())
 if not _QUEUE_ACTIVE and _QUEUE_WORKER and not _QUEUE_WORKER.done():_QUEUE_WORKER.cancel()
 audit('queue_mode','updated','automatic read-only processing '+('on' if enabled else 'off'))
 return {'ok':True,'active':_QUEUE_ACTIVE,'notice':'While the app is running, read-only queued tasks may run automatically. Never desktop execution.'}

def queue_status():return {'ok':True,'active':_QUEUE_ACTIVE,'tasks':task_list()['tasks']}

async def model_ask(model,prompt):
 permitted('models','ai_network')
 installed=await ollama_models()
 if model not in installed:raise ValueError('Select an installed local Ollama model.')
 start=time.perf_counter()
 answer=await local_generate(prompt,model=model,max_tokens=650)
 audit('model_ask','ok','local model query')
 return {'ok':True,'model':model,'answer':answer,'latency_ms':round((time.perf_counter()-start)*1000),
         'notice':'Uses the explicitly selected installed local model; does not change the default chat setting.'}
