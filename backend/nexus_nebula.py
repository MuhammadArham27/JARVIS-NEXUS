"""NEBULA v14 local-first integrations.

This file intentionally does not create a remote-control service, run arbitrary shell
commands, scrape credentials, or auto-submit forms. Calls that can change anything
require explicit approval and are restricted to JARVIS approved local roots.
"""
from __future__ import annotations

import asyncio
import difflib
import hashlib
import html
import importlib.util
import ipaddress
import json
import platform
import re
import shutil
import socket
import sqlite3
import subprocess  # nosec B404
import sys
import tempfile
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

from backend import nexus_horizon as horizon
from backend import nexus_singularity as sg
from backend import nexus_titan as titan
from backend.core.executables import node_syntax_env, resolve_executable

ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/'data'; DB=DATA/'nebula.db'; EXPORT=DATA/'nebula_exports'
LOCK=threading.RLock()
PLANS={}
BROWSERS: dict[str, object]={}
ALLOWED_MISSION_STEPS={'system_check','network_summary','learning_summary','storage_scan','file_compare','notification_list'}
PLUGINS={
 'semantic-search':{'description':'Read-only workspace search','permissions':['local_files'],'module':'backend.nexus_quantum'},
 'calendar-drafts':{'description':'Local calendar export','permissions':['local_files'],'module':'backend.nexus_horizon'},
 'research-reader':{'description':'Source-cited public page reading','permissions':['ai_network'],'module':'backend.nexus_quantum'},
 'vision-local':{'description':'Optional local Ollama frame analysis','permissions':['camera'],'module':'backend.nexus_apex'},
}

def utc():return datetime.now(UTC).isoformat(timespec='seconds')
def uid():return uuid.uuid4().hex
def clean(value,n=240):return str(value).strip().replace('\x00','')[:n]

def approval(flag,purpose='this action'):
 if flag is not True:raise PermissionError('Explicit approval required for '+purpose+'.')
 if titan.setting('safe_mode')=='1':raise PermissionError('TITAN safe mode blocks actions.')

def allowed_file(path,ext=None,limit=15_000_000):
 sg.permitted('local_files')
 original=Path(path).expanduser()
 if original.is_symlink():raise PermissionError('Symlink source refused.')
 p=original.resolve(strict=True)
 if not p.is_file() or p.stat().st_size>limit:raise ValueError('Invalid file or file too large.')
 if ext and p.suffix.lower() not in ext:raise ValueError('Unsupported extension.')
 if not any(p.is_relative_to(r) for r in sg.roots()):raise PermissionError('File outside authorized folders.')
 return p

def allowed_folder(path):
 sg.permitted('local_files')
 p=Path(path).expanduser()
 if p.is_symlink():raise PermissionError('Symlink directory refused.')
 p=p.resolve(strict=True)
 if not p.is_dir() or not any(p.is_relative_to(root) for root in sg.roots()):raise PermissionError('Folder outside authorized workspace.')
 return p

@contextmanager
def db():
 DATA.mkdir(parents=True,exist_ok=True)
 conn=sqlite3.connect(DB,timeout=8,check_same_thread=False)
 conn.row_factory=sqlite3.Row
 conn.executescript('''
 CREATE TABLE IF NOT EXISTS missions(id TEXT PRIMARY KEY,title TEXT,steps TEXT,status TEXT,created TEXT,updated TEXT);
 CREATE TABLE IF NOT EXISTS mission_steps(id TEXT PRIMARY KEY,mission_id TEXT,step_index INT,kind TEXT,status TEXT,result TEXT,created TEXT);
 CREATE TABLE IF NOT EXISTS events(id TEXT PRIMARY KEY,kind TEXT,summary TEXT,created TEXT);
 CREATE TABLE IF NOT EXISTS media(id TEXT PRIMARY KEY,filename TEXT,source_hash TEXT,segments TEXT,created TEXT);
 CREATE TABLE IF NOT EXISTS plugin_reviews(id TEXT PRIMARY KEY,slug TEXT,permissions TEXT,approved INT,created TEXT);
 ''')
 try:yield conn;conn.commit()
 finally:conn.close()

def audit(kind,summary=''):
 # Only type/status/short sanitized metadata. Never record prompts, tokens, paths, emails or extracted content.
 with db() as conn:conn.execute('INSERT INTO events VALUES(?,?,?,?)',(uid(),clean(kind,60),clean(summary,100),utc()))

def status():
 with db() as c:
  missions=c.execute('SELECT COUNT(*) AS n FROM missions').fetchone()['n']
  media=c.execute('SELECT COUNT(*) AS n FROM media').fetchone()['n']
 return {'ok':True,'version':'14.0','missions':missions,'media_indexes':media,
  'browser_python_module_detected':bool(importlib.util.find_spec('playwright')),'browser_runtime_tested':False,
  'windows_uia_module_detected':platform.system()=='Windows' and bool(importlib.util.find_spec('pywinauto')),'windows_uia_runtime_tested':False,
  'secure_remote_control':False,'voice_authentication':False,'auto_email_send':False,
  'notice':'Local approval-gated controls. Windows, model and external-service integrations need device testing.'}

def safe_web_url(value):
 sg.permitted('ai_network')
 if titan.setting('airgap')=='1':raise PermissionError('Airgap mode blocks browser access.')
 u=urlparse(value)
 if u.scheme!='https' or not u.hostname or u.username or u.password or u.port not in (None,443):raise ValueError('Only public HTTPS URLs without credentials or nonstandard ports.')
 hostname=u.hostname.rstrip('.').lower()
 if hostname in ('localhost',) or hostname.endswith(('.local','.internal','.localhost')):raise ValueError('Private hosts not allowed.')
 try:
  info=socket.getaddrinfo(hostname,443,type=socket.SOCK_STREAM)
 except OSError as exc:raise ValueError('Host could not be resolved.') from exc
 for row in info:
  addr=ipaddress.ip_address(row[4][0].split('%')[0]);
  if not addr.is_global:raise ValueError('Private or reserved network target refused.')
 return u.geturl(),hostname

def browser_inspect(url):
 url,host=safe_web_url(url)
 try:
  from playwright.sync_api import sync_playwright
 except ImportError as exc:raise RuntimeError('Install optional Playwright and its Chromium browser to use browser inspection.') from exc
 # A fresh, unprivileged context with no login cookies or stored browser data.
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True)
  context=browser.new_context(ignore_https_errors=False,accept_downloads=False)
  context.route('**/*',lambda route:(route.continue_() if urlparse(route.request.url).scheme=='https' and urlparse(route.request.url).hostname==host else route.abort()))
  page=context.new_page();page.set_default_timeout(8000)
  try:
   response=page.goto(url,wait_until='domcontentloaded',timeout=15000)
   if not response or response.status>=400:raise ValueError('Page did not load successfully.')
   title=page.title()[:180]
   headings=page.locator('h1,h2').all_text_contents()[:14]
   # DOM only; untrusted website text never becomes executable tool instructions.
   buttons=page.locator('button').all_text_contents()[:18]
   inputs=page.locator('input').count()
   result={'ok':True,'title':title,'headings':[clean(x,160) for x in headings], 'buttons':[clean(x,90) for x in buttons], 'inputs':min(inputs,100),'status':response.status,'host':host,'read_only':True}
   audit('browser_inspect','public_https_read')
   return result
  finally:context.close();browser.close()

def browser_form_preview(url,selector,text):
 # Returns a reviewed action plan. It does not fill, click or submit any website.
 _,host=safe_web_url(url)
 if not selector or len(selector)>140 or any(x in selector.lower() for x in [':has(', 'script','iframe']):raise ValueError('Provide a short CSS selector.')
 if len(text)>1200:raise ValueError('Input is too long.')
 return {'ok':True,'host':host,'selector':selector,'length':len(text),'action':'fill','requires_external_browser_confirmation':True,'executed':False,
 'reason':'The embedded reader is deliberately read-only. Use the existing Electron open-external control to complete forms manually.'}


def browser_execute(url,actions,confirmed):
 """One fresh isolated public-site Playwright session; no cookies or credential forms.

 A human must choose each action. The whole short sequence requires explicit approval.
 In a fresh context this is useful for public demos and public-site interactions, not
 authenticated personal accounts. Redirects and subresources stay same-host HTTPS.
 """
 approval(confirmed,'interactive public browser actions');sg.permitted('ai_network')
 url,host=safe_web_url(url)
 if not isinstance(actions,list) or not 1<=len(actions)<=5:raise ValueError('Provide 1–5 reviewed actions.')
 reviewed=[]
 for action in actions:
  if not isinstance(action,dict) or action.get('type') not in {'fill','click'}:raise ValueError('Only explicit fill and click actions are supported.')
  selector=action.get('selector','')
  if not isinstance(selector,str) or not 1<=len(selector)<=140 or any(x in selector.lower() for x in ['script',':has(',':contains(','iframe','[type=password]']):raise ValueError('Unsupported selector.')
  if action['type']=='fill' and (not isinstance(action.get('text'),str) or len(action['text'])>1000):raise ValueError('Fill requires up to 1000 characters.')
  reviewed.append((action['type'],selector,action.get('text','')))
 try:
  from playwright.sync_api import sync_playwright
 except ImportError as exc:raise RuntimeError('Install optional Playwright and Chromium first.') from exc
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True)
  context=browser.new_context(ignore_https_errors=False,accept_downloads=False)
  context.route('**/*',lambda route:(route.continue_() if urlparse(route.request.url).scheme=='https' and urlparse(route.request.url).hostname==host else route.abort()))
  page=context.new_page();page.set_default_timeout(8000)
  page.on('popup',lambda popup:popup.close())
  results=[]
  try:
   page.goto(url,wait_until='domcontentloaded',timeout=15000)
   for kind,selector,text in reviewed:
    el=page.locator(selector)
    if el.count()!=1:raise ValueError('Each selector must match exactly one element.')
    if kind=='fill':
     field_type=(el.get_attribute('type') or '').lower()
     if field_type in {'password','hidden','file','email','tel'} or el.get_attribute('autocomplete') in {'current-password','new-password','cc-number','cc-csc'}:raise PermissionError('Sensitive or credential fields are blocked.')
     el.fill(text,timeout=5000)
    else:
     tag=el.evaluate('(e) => e.tagName.toLowerCase()')
     if tag not in ('button','a','input'):raise ValueError('Click only buttons and links.')
     label=(el.inner_text(timeout=2000) if tag!='input' else el.get_attribute('value') or '')[:100]
     if re.search(r'(?i)\b(delete|purchase|pay|send|submit|confirm|unsubscribe|transfer|checkout|buy)\b',label):raise PermissionError('High-impact buttons require manual website confirmation; NEBULA refuses automatic click.')
     el.click(timeout=5000)
    results.append({'action':kind,'selector':selector,'completed':True})
   if urlparse(page.url).hostname!=host or urlparse(page.url).scheme!='https':raise ValueError('Navigation left the approved public site.')
   audit('browser_execute','public_actions_'+str(len(reviewed)))
   return {'ok':True,'title':page.title()[:160],'url':page.url[:400],'steps':results,'authenticated':False,'browser_closed':True,'notice':'Fresh no-cookie session. Do not treat this as trusted authenticated browser automation.'}
  finally:context.close();browser.close()

def desktop_apps():
 if platform.system()!='Windows':return {'ok':True,'available':False,'message':'Windows UI Automation requires Windows and optional pywinauto.'}
 try:
  from pywinauto import Desktop
 except ImportError:return {'ok':True,'available':False,'message':'Install pywinauto on Windows.'}
 out=[]
 unreadable=0
 for win in Desktop(backend='uia').windows()[:100]:
  try:
   title=win.window_text()
   if title:out.append({'title':clean(title,120),'handle':int(win.handle)})
  except (OSError, RuntimeError, AttributeError, TypeError, ValueError):
   # A window can disappear or be inaccessible during enumeration.
   unreadable+=1
 return {'ok':True,'available':True,'windows':out[:50],'read_only':True,'unreadable':unreadable}

def desktop_click(handle,control_title,confirmed):
 approval(confirmed,'Windows UIA click');sg.permitted('desktop_actions')
 if platform.system()!='Windows':raise RuntimeError('Windows UI Automation only works on Windows.')
 from pywinauto import Desktop
 if not isinstance(handle,int) or handle<=0 or not (1<=len(control_title)<=100):raise ValueError('Invalid target.')
 target=Desktop(backend='uia').window(handle=handle)
 if not target.exists(timeout=1) or not target.is_visible():raise ValueError('Window not available.')
 child=target.child_window(title=control_title,control_type='Button')
 if not child.exists(timeout=1):raise ValueError('Visible target button not found.')
 child.invoke();audit('windows_uia_click','confirmed_button')
 return {'ok':True,'clicked':True,'target':'explicitly selected visible button'}

def app_template(name,kind):
 name=clean(name,60)
 if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{2,49}',name):raise ValueError('App name needs 3–50 safe characters.')
 if name.upper() in {'CON','PRN','AUX','NUL',*(f'COM{i}' for i in range(1,10)),*(f'LPT{i}' for i in range(1,10))}:raise ValueError('Reserved Windows filename.')
 if kind!='web':raise ValueError('Supported project type: web only.')
 title=html.escape(name)
 return {'index.html':f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title><link rel="stylesheet" href="style.css"></head><body><main><h1>{title}</h1><p>A working starter generated by JARVIS NEBULA.</p><form id="task"><label>New task<input id="text" required maxlength="100"></label><button>Add task</button></form><ul id="tasks" aria-live="polite"></ul></main><script src="app.js"></script></body></html>''',
 'style.css':'''*{box-sizing:border-box}body{margin:0;background:#06111f;color:#e0f7ff;font:17px system-ui;display:grid;place-items:center;min-height:100vh}main{max-width:620px;width:95%;padding:2rem;background:#102336;border:1px solid #347996;border-radius:20px}label{display:block}input,button{padding:.9rem;border-radius:9px;margin:.6rem;border:0}button{cursor:pointer;background:#1de4e8}li{padding:.5rem}''',
 'app.js':'''const list=document.querySelector('#tasks');document.querySelector('#task').addEventListener('submit',e=>{e.preventDefault();const input=document.querySelector('#text');const li=document.createElement('li');li.textContent=input.value;list.append(li);input.value='';});''',
 'README.md':f'# {name}\n\nAccessible static task-list starter by JARVIS NEBULA.\n\nOpen `index.html` in a modern browser. No arbitrary code is executed during generation.\n'}

def create_app(name,kind,confirmed):
 approval(confirmed,'create a new starter app');sg.permitted('local_files')
 files=app_template(name,kind)
 dest=sg.workspace_dir()/name
 if dest.exists():raise ValueError('App directory already exists; choose a different name.')
 dest.mkdir(parents=True)
 try:
  for filename,body in files.items():(dest/filename).write_text(body,encoding='utf8')
  if not all((dest/f).is_file() for f in files):
   raise RuntimeError('Generated project is incomplete.')
 except Exception:
  shutil.rmtree(dest,ignore_errors=True);raise
 audit('app_created','starter_files_4')
 return {'ok':True,'folder':str(dest),'files':list(files),'generated':'static working task-list starter','tests':'Files created and structure validated; not a general autonomous app builder.'}


async def ai_app_preview(name,requirements):
 """Generate a bounded local-model JavaScript customization. No generated code is run."""
 from urllib.parse import urlsplit

 from backend import nexus_quantum as q
 if urlsplit(q.OLLAMA_URL).hostname not in ('127.0.0.1','localhost','::1'):
  raise PermissionError('NEBULA AI app generation requires a localhost Ollama instance.')
 files=app_template(name,'web')
 if not 5<=len(requirements.strip())<=1200:raise ValueError('Describe the application behavior in 5–1200 characters.')
 sg.permitted('ai_network')
 prompt=('You are a cautious frontend developer. Return ONLY the complete JavaScript source file for the supplied '
  'HTML task-list page. No markdown fences, imports, external network calls, analytics, cookies, credentials, '
  'eval, dynamic scripts or third-party dependencies. Output working code; the user will review before applying. '
  '\nUSER REQUIREMENTS: '+requirements+'\nCURRENT HTML:\n'+files['index.html']+'\nCURRENT JS:\n'+files['app.js'])
 answer=(await q.local_generate(prompt,max_tokens=1050)).strip()
 if answer.startswith('```'):answer='\n'.join(answer.splitlines()[1:]).rsplit('```',1)[0].strip()
 if not answer or len(answer)>8000:raise ValueError('Generated code missing or exceeds size limit.')
 disallowed=['fetch(', 'xmlhttprequest', 'websocket(', 'document.cookie','new function(', 'eval(', 'window.location', 'import(', 'navigator.sendbeacon', '<script']
 if any(x in answer.lower() for x in disallowed):raise ValueError('Generated code requests unsupported network or dynamic execution capabilities.')
 node=resolve_executable('node')
 if node:
  with tempfile.TemporaryDirectory() as td:
   fp=Path(td)/'app.js';fp.write_text(answer,encoding='utf8')
   check=await asyncio.to_thread(subprocess.run,[node,'--check',str(fp)],capture_output=True,text=True,timeout=5,check=False,env=node_syntax_env())
   if check.returncode:raise ValueError('Generated JavaScript did not pass syntax checking.')
 files['app.js']=answer
 token=uid()
 with LOCK:PLANS[token]={'kind':'ai_app','name':name,'files':files,'expiry':time.monotonic()+600}
 diff=''.join(difflib.unified_diff(app_template(name,'web')['app.js'].splitlines(True),answer.splitlines(True),fromfile='starter.js',tofile='ai_suggested.js'))
 return {'ok':True,'review_token':token,'file':'app.js','diff':diff[:12000],'source':answer[:8000],'expires_in_seconds':600,
  'generated_by':'configured localhost Ollama model','executed':False,'review_required':True,'security_note':'Generated code may contain errors; open only after reviewing.'}


def ai_app_create(token,confirmed):
 approval(confirmed,'save AI-generated source after reviewing the full patch')
 sg.permitted('local_files')
 with LOCK:
  plan=PLANS.pop(token,None)
 if not plan or plan.get('kind')!='ai_app' or plan['expiry']<time.monotonic():raise ValueError('AI app preview expired or not found.')
 files=plan['files'];name=plan['name'];dest=sg.workspace_dir()/name
 if dest.exists():raise ValueError('Project already exists; choose another name.')
 dest.mkdir(parents=True)
 try:
  for filename,text in files.items():(dest/filename).write_text(text,encoding='utf8')
  (dest/'README.md').write_text(files['README.md']+'\nGenerated JS was suggested by a local AI model and has not been executed or behaviorally tested. Review before opening.\n',encoding='utf8')
 except Exception:
  shutil.rmtree(dest,ignore_errors=True);raise
 audit('ai_app_created','approved_source')
 return {'ok':True,'folder':str(dest),'files':list(files),'executed':False,'reviewed_by_user':True,'note':'Source files created only; runtime behavior unverified.'}

def code_review(path):
 p=allowed_file(path,{'.py','.js','.ts','.jsx','.tsx','.html','.css','.java'},1_000_000)
 source=p.read_text('utf8',errors='replace')
 issues=[]
 if source.count('TODO')>0:issues.append('Unresolved TODO markers.')
 if 'eval(' in source:issues.append('Review eval() for injection risks.')
 if re.search(r'(?i)(api[_-]?key|password)\s*=\s*[\'\"][^\'\"]{5,}',source):issues.append('Potential literal secret; review without sending source externally.')
 if p.suffix=='.py':
  try:compile(source,str(p),'exec')
  except SyntaxError as e:issues.append(f'Syntax error near line {e.lineno}: {e.msg}')
 return {'ok':True,'name':p.name,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'lines':len(source.splitlines()),'issues':issues,'readonly':True,'next_step':'Use existing COSMOS code patch preview + approval to apply changes.'}

def mission_plan(title, steps):
 sg.permitted('local_files')
 title=clean(title,120)
 if len(title)<3 or not isinstance(steps,list) or not 1<=len(steps)<=8:raise ValueError('A title and 1–8 steps are required.')
 normalized=[]
 for step in steps:
  kind=step.get('kind') if isinstance(step,dict) else ''
  if kind not in ALLOWED_MISSION_STEPS:raise ValueError('Unsupported workflow step: '+str(kind))
  options=step.get('options',{})
  if not isinstance(options,dict):raise TypeError('Step options must be an object.')
  if kind=='storage_scan':allowed_folder(str(options.get('folder','')))
  if kind=='file_compare':
   for field in ('left','right'):allowed_file(str(options.get(field,'')),{'.txt','.md','.pdf','.docx','.xlsx','.csv','.html','.json','.log'})
  normalized.append({'kind':kind,'options':options})
 token=uid()
 with LOCK:PLANS[token]={'title':title,'steps':normalized,'expiry':time.monotonic()+600}
 return {'ok':True,'review_token':token,'title':title,'steps':[{'kind':s['kind'],'options_required':sorted(s['options'])} for s in normalized],'dry_run':True,'ttl_seconds':600,'executed':False}

def mission_create(review_token,confirmed):
 approval(confirmed,'create reviewed mission')
 with LOCK:plan=PLANS.pop(review_token,None)
 if not plan or plan['expiry']<time.monotonic():raise ValueError('Plan not found or expired. Review again.')
 ident=uid()
 with db() as c:c.execute('INSERT INTO missions VALUES(?,?,?,?,?,?)',(ident,plan['title'],json.dumps(plan['steps']),'pending',utc(),utc()))
 audit('mission_created','steps_'+str(len(plan['steps'])))
 return {'ok':True,'id':ident,'steps':len(plan['steps']),'state':'pending','note':'Every step requires separate user approval.'}

def missions():
 with db() as c:
  rows=c.execute('SELECT id,title,steps,status,created,updated FROM missions ORDER BY created DESC LIMIT 35').fetchall()
  return {'ok':True,'missions':[{'id':r['id'],'title':r['title'],'steps':len(json.loads(r['steps'])),'status':r['status'],'created':r['created']} for r in rows]}

def mission_step(ident,index,confirmed):
 approval(confirmed,'execute one reviewed mission step')
 with LOCK, db() as c:
  row=c.execute('SELECT * FROM missions WHERE id=?',(ident,)).fetchone()
  if not row:raise ValueError('Unknown mission.')
  steps=json.loads(row['steps'])
  if not 0<=index<len(steps):raise ValueError('Step outside mission.')
  completed=c.execute('SELECT step_index FROM mission_steps WHERE mission_id=?',(ident,)).fetchall()
  done={r['step_index'] for r in completed}
  if index in done:raise ValueError('Step already executed; repeated actions are blocked.')
  if index!=len(done) or (done and done!=set(range(index))):raise ValueError('Complete earlier steps first.')
  spec=steps[index];kind=spec['kind'];args=spec['options']
  if kind=='system_check':result=horizon.install_check()
  elif kind=='network_summary':result=horizon.network_snapshot()
  elif kind=='learning_summary':result=horizon.learning_summary()
  elif kind=='storage_scan':result=horizon.storage_scan(str(args.get('folder')),max(1,min(250,int(args.get('min_mb',5)))))
  elif kind=='file_compare':result=horizon.compare_documents(str(args['left']),str(args['right']))
  elif kind=='notification_list':result=horizon.notification_list()
  else:raise ValueError('Unsupported step.')
  # Store only metadata, not the potentially sensitive document contents.
  c.execute('INSERT INTO mission_steps VALUES(?,?,?,?,?,?,?)',(uid(),ident,index,kind,'completed',json.dumps({'ok':True,'result_type':kind}),utc()))
  c.execute('UPDATE missions SET status=?,updated=? WHERE id=?',('completed' if index==len(steps)-1 else 'in_progress',utc(),ident))
 audit('mission_step','completed_'+kind)
 return {'ok':True,'mission_id':ident,'step':index,'result':result,'remaining':len(steps)-index-1,'verified':True}

def mission_trace(ident):
 with db() as c:
  m=c.execute('SELECT * FROM missions WHERE id=?',(ident,)).fetchone()
  if not m:raise ValueError('Unknown mission.')
  steps=json.loads(m['steps']);records=c.execute('SELECT step_index,kind,status,created FROM mission_steps WHERE mission_id=? ORDER BY step_index',(ident,)).fetchall()
  finished={r['step_index'] for r in records}
  return {'ok':True,'title':m['title'],'status':m['status'],'steps':[{'index':i,'kind':s['kind'],'state':'completed' if i in finished else 'pending'} for i,s in enumerate(steps)],'verified':len(finished)==len(steps)}

def media_add(path,confirmed):
 approval(confirmed,'index explicitly selected transcript')
 p=allowed_file(path,{'.srt','.vtt','.txt'},8_000_000)
 text=p.read_text('utf8',errors='replace')
 segments=[]
 for piece in re.split(r'\n\s*\n',text):
  times=re.search(r'(\d\d:\d\d:\d\d[,.]\d{3})\s*-->\s*(\d\d:\d\d:\d\d[,.]\d{3})',piece)
  if times:body=re.sub(r'^\d+\s*\n','',piece.strip());body=body[times.end()-times.start():].strip();stamp=times.group(1)
  else:body=piece.strip();stamp='unknown'
  body=re.sub(r'<[^>]+>','',body).strip()
  if body:segments.append({'time':stamp,'text':body[:500]})
 if not segments:raise ValueError('No transcript text found.')
 digest=hashlib.sha256(p.read_bytes()).hexdigest()
 with db() as c:
  c.execute('INSERT OR REPLACE INTO media VALUES(?,?,?,?,?)',(digest,p.name,digest,json.dumps(segments[:1500]),utc()))
 audit('media_index','segments_'+str(min(len(segments),1500)))
 return {'ok':True,'id':digest,'segments':min(len(segments),1500),'file':p.name,'local_only':True}

def media_find(query):
 query=clean(query,120)
 if len(query)<2:raise ValueError('Enter at least two search characters.')
 found=[]
 with db() as c:
  for row in c.execute('SELECT filename,segments FROM media LIMIT 100'):
   for item in json.loads(row['segments']):
    if query.casefold() in item['text'].casefold():found.append({'file':row['filename'],'time':item['time'],'text':item['text']})
 return {'ok':True,'results':found[:35],'matches':len(found)}

def document_preview(path,find,replacement):
 p=allowed_file(path,{'.docx','.xlsx'},10_000_000)
 find=clean(find,200);replacement=clean(replacement,300)
 if not find:raise ValueError('Find text required.')
 matches=0
 if p.suffix=='.docx':
  from docx import Document
  d=Document(p)
  for par in d.paragraphs:
   for run in par.runs:matches+=run.text.count(find)
 elif p.suffix=='.xlsx':
  from openpyxl import load_workbook
  w=load_workbook(p,read_only=True)
  for sheet in w:
   for row in sheet.iter_rows():
    for cell in row:
     if isinstance(cell.value,str):matches+=cell.value.count(find)
  w.close()
 return {'ok':True,'file':p.name,'matches':matches,'output_format':p.suffix,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'writes_copy_only':True,'pdf_editing':False}

def document_export(path,find,replacement,expected_sha256,confirmed):
 approval(confirmed,'export a revised document copy');sg.permitted('local_files')
 p=allowed_file(path,{'.docx','.xlsx'},10_000_000)
 if hashlib.sha256(p.read_bytes()).hexdigest()!=expected_sha256:raise ValueError('Source changed after preview. Review again.')
 if not (1<=len(find)<=200) or len(replacement)>300:raise ValueError('Invalid replacement.')
 EXPORT.mkdir(parents=True,exist_ok=True)
 out=EXPORT/(p.stem+'_nebula_'+uid()[:8]+p.suffix)
 matches=0
 if p.suffix=='.docx':
  from docx import Document
  d=Document(p)
  # Preserve run formatting where match lies entirely in a run.
  for par in d.paragraphs:
   for run in par.runs:
    matches+=run.text.count(find);run.text=run.text.replace(find,replacement)
  d.save(out)
 else:
  from openpyxl import load_workbook
  w=load_workbook(p)
  for sheet in w:
   for row in sheet.iter_rows():
    for cell in row:
     if isinstance(cell.value,str):matches+=cell.value.count(find);cell.value=cell.value.replace(find,replacement)
  w.save(out)
 audit('document_export','copy_only_'+p.suffix)
 return {'ok':True,'output':str(out),'replacements':matches,'original_unchanged':True}

def scene_preview(name,topic,payload):
 name=clean(name,100);topic=clean(topic,160);payload=clean(payload,100)
 if not re.fullmatch(r'[A-Za-z0-9/_-]{1,160}',topic) or '+' in topic or '#' in topic or topic.startswith('/') or '..' in topic:raise ValueError('MQTT topic must be explicit and not contain wildcards.')
 if topic.lower().startswith(('homeassistant/command','system/','jarvis/security')):raise ValueError('Reserved topic.')
 return {'ok':True,'name':name,'broker':'127.0.0.1:1883','topic':topic,'payload':payload,'run':False}

def scene_execute(name,topic,payload,confirmed):
 approval(confirmed,'publish to localhost smart-home broker');sg.permitted('remote')
 if titan.setting('airgap')=='1':raise PermissionError('Airgap mode blocks MQTT.')
 scene_preview(name,topic,payload)
 try:
  from paho.mqtt import publish
 except ImportError as exc:raise RuntimeError('Optional paho-mqtt package is required.') from exc
 # No remote MQTT broker or wildcard message routing.
 publish.single(topic,payload=payload,hostname='127.0.0.1',port=1883,qos=1,retain=False)
 audit('smart_scene','localhost_mqtt_publish')
 return {'ok':True,'published':True,'broker':'localhost'}

def communication_center():
 # No email credentials or private remote inbox access. Reuse local HORIZON drafts & notifications.
 return {'ok':True,'notifications':horizon.notification_list(),'channels':{
  'local_email_drafts':'available','calendar_ics_export':'available','phone_pending_intents':'existing authorized phone bridge',
  'live_email_inbox':'requires account connector','auto_send':'not enabled'}}

def plugins():return {'ok':True,'catalog':[{'id':slug,**data,'installation':'integrated' if importlib.util.find_spec(data['module']) else 'unavailable'} for slug,data in PLUGINS.items()], 'external_marketplace':'not enabled','policy':'No remote executable packages are installed.'}

def readiness():
 checks={
  'backend_python':{'state':'detected','detail':sys.version.split()[0]},
  'electron_source':{'state':'detected' if (ROOT/'desktop/main.js').is_file() else 'missing'},
  'voice_model_bundle':{'state':'detected' if any((ROOT/'models').glob('vosk-model*')) else 'missing'},
  'ollama':{'state':'detected' if shutil.which('ollama') else 'unverified','detail':'Local model inference not tested'},
  'playwright_python':{'state':'detected' if importlib.util.find_spec('playwright') else 'missing'},
  'pywinauto':{'state':'detected' if importlib.util.find_spec('pywinauto') else 'missing','detail':'Windows-only'},
  'ffmpeg':{'state':'detected' if shutil.which('ffmpeg') else 'missing'},
  'windows':{'state':'detected' if platform.system()=='Windows' else 'not_applicable'},
  'phone_sync_tls':{'state':'not_implemented','detail':'Existing phone intent bridge is not encrypted live device sync'},
  'voice_biometrics':{'state':'not_implemented','detail':'No sufficiently secure speaker-verification model'},
  'multispeaker_diarization':{'state':'not_implemented','detail':'Existing transcripts do not reliably identify voices'},
  'camera_hardware':{'state':'unverified','detail':'Requires local permission and device test'},
  'windows_installer':{'state':'unverified','detail':'Inno Setup required on Windows'},
 }
 return {'ok':True,'release':'14.0','checks':checks,'production_ready':False,'blocking_items':[k for k,v in checks.items() if v['state'] in {'missing','unverified','not_implemented'}], 'note':'Detection is not a successful Windows or microphone integration test.'}

def integration_lab():
 return {'ok':True,'software':readiness(),'preflight':{'loopback_app':True,'remote_execution':False,'arbitrary_shell':False,'sensitive_actions_require_confirmation':True},'automatic_hardware_tests':False,
 'manual_tests':['Start Ollama and test one response','Confirm Hey JARVIS microphone recognition','Request and stop webcam permissions','Approve one safe Windows UI action','Run a local Playwright public webpage read','Build an Inno Setup installer on Windows']}

def activity():
 with db() as c:
  return {'ok':True,'events':[dict(x) for x in c.execute('SELECT kind,summary,created FROM events ORDER BY created DESC LIMIT 35')]}

def plugin_scan(manifest):
 if not isinstance(manifest,dict):raise TypeError('Manifest must be a JSON object.')
 permissions=manifest.get('permissions',[])
 if not isinstance(permissions,list) or len(permissions)>20:raise ValueError('Invalid permissions.')
 dangerous=sorted(set(map(str,permissions))&{'shell','network_unrestricted','keylogging','screen_record_always','credentials','remote_exec','file_delete'})
 return {'ok':True,'name':clean(manifest.get('name','Unnamed'),100),'safe_declarative':not dangerous and 'command' not in manifest and 'script' not in manifest,'blocked_permissions':dangerous,'installed':False,
  'notice':'This is a manifest review, not a digital signature or code security audit.'}

def windows_packager():
 return {'ok':True,'recipe':str(ROOT/'HORIZON_INSTALLER.iss'),'available':platform.system()=='Windows' and bool(shutil.which('ISCC')),
  'build_script':str(ROOT/'BUILD_NEBULA_INSTALLER_WINDOWS.bat'),'executable_generated':False,'note':'Requires Windows Inno Setup; packaging alone does not bundle Python/Node runtimes or sign binaries.'}

def voice_auth():
 return {'ok':True,'enabled':False,'state':'not_implemented','reason':'Voice alone is not accepted as identity verification. Optional speaker recognition would require consent, anti-spoofing and local device tests.'}

def phone_remote():
 return {'ok':True,'existing_phone_bridge':True,'remote_desktop_control':False,'remote_vote_executes_action':False,'note':'Phone votes are intent only; local approval is still mandatory.'}
