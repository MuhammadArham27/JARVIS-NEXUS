"""JARVIS APEX v11 — bounded, local-first intelligence/engineering utilities.

All file operations are read-only except storing explicitly requested plans and reports in
JARVIS's own data directory. No autonomous action runs through this module.
"""
from __future__ import annotations

import ast
import difflib
import hashlib
import importlib.util
import json
import os
import re
import shutil
import sqlite3
import sys
import uuid
from collections import Counter, defaultdict, deque
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

from backend import nexus_cosmos as cosmos

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
DB = DATA / 'nexus_apex.db'
SOURCE_EXT = {'.py','.js','.jsx','.ts','.tsx','.css','.html','.json','.md','.txt','.toml','.yaml','.yml','.java','.xml','.csv'}
SKIP = {'node_modules','.git','.venv','venv','__pycache__','models','data','dist','build','.next','coverage'}
MAX_FILE = 180_000


def utcnow():
    return datetime.now(UTC).isoformat(timespec='seconds')

@contextmanager
def database():
    DATA.mkdir(exist_ok=True,parents=True)
    db=sqlite3.connect(DB,timeout=8)
    db.row_factory=sqlite3.Row
    db.executescript('''
    CREATE TABLE IF NOT EXISTS missions (id TEXT PRIMARY KEY, created TEXT, goal TEXT, criteria TEXT, stages TEXT, status TEXT);
    CREATE TABLE IF NOT EXISTS verification (id TEXT PRIMARY KEY, created TEXT, mission TEXT, criterion TEXT, evidence TEXT, result TEXT);
    CREATE TABLE IF NOT EXISTS evidence (id TEXT PRIMARY KEY, created TEXT, operation TEXT, source TEXT, sha256 TEXT);
    CREATE TABLE IF NOT EXISTS checks (id TEXT PRIMARY KEY, created TEXT, family TEXT, state TEXT, details TEXT);
    ''')
    try:
        yield db
        db.commit()
    finally:db.close()


def approved_folder(folder):
    return cosmos.selected_folder(folder)


def files_in(folder,limit=240):
    base=approved_folder(folder)
    entries=[]
    for current, dirs, names in os.walk(base,followlinks=False):
        dirs[:]=[d for d in dirs if d not in SKIP and not (Path(current)/d).is_symlink()]
        for name in names:
            path=Path(current)/name
            try:
                if path.is_symlink() or path.suffix.lower() not in SOURCE_EXT or path.stat().st_size>MAX_FILE:continue
                entries.append(path)
            except OSError:continue
            if len(entries)>=limit:return base,sorted(entries)
    return base,sorted(entries)


def source(path):
    p=cosmos.selected(path,allow_ext=SOURCE_EXT,max_bytes=MAX_FILE)
    return p,p.read_text('utf-8',errors='replace')


def short(text,n=180):
    return str(text).replace('\0','')[:n]


def sha(data):return hashlib.sha256(data).hexdigest()


def preview_mission(goal,criteria,stages=None):
    if not goal or len(goal)>800 or not criteria or len(criteria)>2500:raise ValueError('A goal and acceptance criteria are required.')
    if stages is None:
        parts=[s.strip(' -\t.') for s in re.split(r'\b(?:then|after that|next|finally)\b|[;\n]',goal,flags=re.IGNORECASE) if s.strip()]
        if len(parts)<2:parts=['Gather relevant context','Prepare a reviewable plan','Run approved actions using existing tools','Verify each acceptance criterion']
        stages=[{'title':short(s,160),'depends':[i] if i else []} for i,s in enumerate(parts[:10])]
    if not isinstance(stages,list) or not 1<=len(stages)<=12:raise ValueError('Provide 1–12 stages.')
    clean=[]
    for i,item in enumerate(stages):
        title=short(item.get('title','')).strip()
        if not title:raise ValueError('Stage requires a title.')
        deps=item.get('depends',[])
        if not isinstance(deps,list) or any(type(x)!=int or x<1 or x>i for x in deps):raise ValueError('Dependencies must reference earlier stages using one-based indices.')
        clean.append({'id':i+1,'title':title,'depends':sorted(set(deps)),'state':'review_required'})
    return {'ok':True,'goal':goal,'criteria':criteria,'stages':clean,'mode':'plan-only','notice':'No desktop task executes automatically; each action requires a separate approved tool.'}


def store_mission(goal,criteria,stages,confirmed=False):
    if confirmed is not True:raise PermissionError('Confirm saving this mission.')
    obj=preview_mission(goal,criteria,stages)
    ident=uuid.uuid4().hex
    with database() as db:
        db.execute('INSERT INTO missions VALUES (?,?,?,?,?,?)',(ident,utcnow(),goal,criteria,json.dumps(obj['stages']),'planned'))
    return {'ok':True,'id':ident,'mission':obj,'notice':'Saved local plan; no automation executed.'}


def missions():
    with database() as db:rows=[dict(x) for x in db.execute('SELECT * FROM missions ORDER BY created DESC LIMIT 50')]
    for x in rows:x['stages']=json.loads(x['stages'])
    return {'ok':True,'items':rows}


def verify_mission(ident,criterion,evidence,confirmed=False):
    if confirmed is not True:raise PermissionError('Verify this evidence manually before recording it.')
    if not criterion.strip() or not evidence.strip():raise ValueError('Criterion and evidence required.')
    with database() as db:
        row=db.execute('SELECT id FROM missions WHERE id=?',(ident,)).fetchone()
        if not row:raise ValueError('Unknown mission')
        record=uuid.uuid4().hex
        db.execute('INSERT INTO verification VALUES (?,?,?,?,?,?)',(record,utcnow(),ident,criterion[:400],evidence[:1600],'user_attested'))
    return {'ok':True,'id':record,'status':'user_attested','notice':'A user attestation is not an independent automated test.'}


def dependency_graph(steps):
    if not isinstance(steps,list) or len(steps)>35:raise ValueError('Up to 35 tasks supported.')
    titles={str(s.get('id','')):s for s in steps}
    if len(titles)!=len(steps) or '' in titles:raise ValueError('Each task requires a unique ID.')
    incoming={k:set(v.get('depends',[])) for k,v in titles.items()}
    if any(not isinstance(k,str) or d not in titles or d==k for k,ds in incoming.items() for d in ds):raise ValueError('Unknown or circular self dependency.')
    todo=sorted(k for k,deps in incoming.items() if not deps)
    order=[]
    while todo:
        k=todo.pop(0);order.append(k)
        for t, dependencies in incoming.items():
            dependencies.discard(k)
            if not dependencies and t not in order and t not in todo:todo.append(t)
        todo.sort()
    if len(order)!=len(titles):raise ValueError('Dependency cycle detected.')
    return {'ok':True,'order':order,'edges':[{'from':d,'to':k} for k,v in titles.items() for d in v.get('depends',[])], 'ready':[x for x in order if not titles[x].get('depends')], 'notice':'Static dependency order; estimates require user-supplied durations.'}


def workflow_compile(instruction):
    if len(instruction)>1000 or not instruction.strip():raise ValueError('Supply a shorter workflow instruction.')
    # Intentionally narrow rule compiler: not an unrestricted natural-language command interpreter.
    parts=[s.strip() for s in re.split(r'\bthen\b|[;\n]',instruction,flags=re.IGNORECASE) if s.strip()]
    if len(parts)>10:raise ValueError('Maximum ten workflow steps.')
    steps=[];unparsed=[]
    for phrase in parts:
        s=phrase.lower().strip('. ')
        if re.fullmatch(r'(?:wait|pause)\s+(\d{1,2})\s*(?:seconds?|s)?',s):
            n=int(re.findall(r'\d+',s)[0]);
            if n>30:raise ValueError('Wait capped at 30 seconds.')
            steps.append({'action':'wait','seconds':n})
        elif re.fullmatch(r'(?:notify|remind me|show notification)\s+.+',s):
            steps.append({'action':'notify','message':phrase.split(' ',1)[1][:160]})
        elif re.fullmatch(r'(?:open|launch)\s+(notepad|calculator|browser)',s):
            app=s.split(' ')[-1];steps.append({'action':'open_app','app':app})
        else:unparsed.append(phrase)
    return {'ok':True,'steps':steps,'unparsed':unparsed,'executable':False,'approval_required':True,'notice':'Review in the existing approved workflow runner. Unrecognized instructions are never executed.'}


def workspace_context(folder,patterns=None):
    base,paths=files_in(folder,150)
    patterns=patterns or ['README.md','requirements.txt','package.json','pyproject.toml']
    rel={str(p.relative_to(base)):p for p in paths}
    selected=[]
    for relpath,path in rel.items():
        if path.name in patterns:
            selected.append({'file':relpath,'bytes':path.stat().st_size,'preview':path.read_text('utf-8',errors='replace')[:900]})
        if len(selected)>=8:break
    return {'ok':True,'root':str(base),'files_seen':len(paths),'selected':selected,'consent':'Only the explicitly chosen workspace; no active-window capture.'}


def project_scan(folder):
    base,paths=files_in(folder)
    findings=[];code=[]
    for p in paths:
        rel=str(p.relative_to(base))
        if p.suffix=='.py':
            try:ast.parse(p.read_text('utf-8',errors='replace'),filename=rel)
            except SyntaxError as e:findings.append({'file':rel,'kind':'python_syntax','line':e.lineno,'detail':short(e.msg)})
        if p.name=='package.json':
            try:json.loads(p.read_text('utf-8'))
            except ValueError:findings.append({'file':rel,'kind':'invalid_json'})
        if p.suffix.lower() in {'.py','.js','.ts','.tsx','.jsx'}:code.append(rel)
    if not any(p.name.lower()=='readme.md' for p in paths):findings.append({'kind':'missing_readme'})
    return {'ok':True,'files_checked':len(paths),'code_files':len(code),'findings':findings[:60],'risk':'static_findings_not_predictions','notice':'No test suite executed and no dependency advisories fetched.'}


def architectural_graph(folder):
    base,paths=files_in(folder,220)
    nodes={str(p.relative_to(base)).replace('\\','/'):p for p in paths if p.suffix in {'.py','.js','.ts','.jsx','.tsx'}}
    module_index={p.relative_to(base).with_suffix('').as_posix().replace('/','.'):name for name,p in nodes.items() if p.suffix=='.py'}
    edges=[]
    for name,p in nodes.items():
        try:content=p.read_text('utf-8',errors='replace')
        except OSError:continue
        if p.suffix=='.py':
            try:tree=ast.parse(content)
            except SyntaxError:continue
            for item in ast.walk(tree):
                targets=[]
                if isinstance(item,ast.Import):targets=[alias.name for alias in item.names]
                if isinstance(item,ast.ImportFrom):targets=[item.module or '']
                for target in targets:
                    for mod,to in module_index.items():
                        if (target==mod or target.startswith(mod+'.')) and to!=name:
                            edges.append({'from':name,'to':to})
        else:
            for target in re.findall(r'(?:from\s*[\'\"]|import\s*\(\s*[\'\"])(\.[^\'\"]+)',content):
                dest=(p.parent/target).resolve()
                for suffix in ('','.js','.ts','.jsx','.tsx'):
                    candidate=str(dest)+suffix
                    if candidate in {str(x):x for x in nodes.values()}:
                        to=next(k for k,v in nodes.items() if str(v)==candidate)
                        edges.append({'from':name,'to':to});break
    uniq=list({(a['from'],a['to']):a for a in edges}.values())
    return {'ok':True,'nodes':list(nodes)[:210],'edges':uniq[:500],'note':'Static imports only. Dynamic runtime coupling is not analyzed.'}


def change_impact(folder,changed):
    graph=architectural_graph(folder)
    changed=changed.replace('\\','/')
    if changed not in graph['nodes']:raise ValueError('File is not a recognized source file in this workspace.')
    reverse=defaultdict(list)
    for e in graph['edges']:reverse[e['to']].append(e['from'])
    visited={changed};queue=deque([changed])
    while queue:
        for nxt in reverse[queue.popleft()]:
            if nxt not in visited:visited.add(nxt);queue.append(nxt)
    return {'ok':True,'changed':changed,'potentially_affected':sorted(visited-{changed})[:90],'method':'static_reverse_imports','note':'A candidate list, not proof that a module or test will fail.'}


def fusion(folder,question):
    if not question.strip() or len(question)>600:raise ValueError('A question is required.')
    base,paths=files_in(folder,150)
    stop={'what','why','when','where','which','this','with','that','from','have','into','does','there','about','project','please','show','tell'}
    terms=[t for t in set(re.findall(r'[a-z0-9_]{3,}',question.lower())) if t not in stop][:12]
    if not terms:raise ValueError('Provide specific keywords in your question.')
    hits=[]
    for p in paths:
        content=p.read_text('utf-8',errors='replace')
        for line_no,line in enumerate(content.splitlines()[:2400],1):
            score=sum(1 for t in terms if t in line.lower())
            if score:
                identifier=sha(f'{p.relative_to(base)}:{line_no}:{line}'.encode())[:12]
                hits.append({'id':identifier,'file':str(p.relative_to(base)),'line':line_no,'text':short(line.strip(),240),'score':score})
    hits.sort(key=lambda x:(-x['score'],x['file'],x['line']))
    return {'ok':True,'query':question,'evidence':hits[:18],'answer':'Evidence excerpts found in selected workspace; review linked lines rather than treating snippets as a synthesized factual answer.','source_count':len(hits),'note':'Offline lexical retrieval; no external website or private memory is automatically searched.'}


def provenance(evidence):
    if not isinstance(evidence,list) or len(evidence)>25:raise ValueError('Up to 25 evidence records.')
    cleaned=[]
    for item in evidence:
        ident=short(item.get('id',''),64)
        origin=short(item.get('file',item.get('source','')),240)
        if not ident or not origin:raise ValueError('Evidence must have an id and a source.')
        cleaned.append({'id':ident,'origin':origin,'line':item.get('line'),'verified':'user_selected_source'})
    return {'ok':True,'sources':cleaned,'notice':'Provenance labels reflect selected source data, not independently verified truth.'}


def compare_images(first,second):
    from PIL import Image, ImageChops, ImageStat
    def load(path):
        p=Path(path).expanduser()
        if p.is_symlink():raise PermissionError('Symlink images are not accepted.')
        p=p.resolve(strict=True)
        from backend import nexus_singularity as sg
        if not p.is_file() or p.suffix.lower() not in {'.png','.jpg','.jpeg','.webp'} or p.stat().st_size>10_000_000 or not any(p.is_relative_to(r) for r in sg.roots()):raise PermissionError('Choose a supported image from an approved workspace.')
        img=Image.open(p);img.load()
        if img.width*img.height>7_000_000:raise ValueError('Image dimensions too large.')
        return p,img.convert('RGB')
    a,im1=load(first);b,im2=load(second)
    same=im1.size==im2.size
    im2=im2.resize(im1.size) if not same else im2
    diff=ImageChops.difference(im1,im2)
    stat=ImageStat.Stat(diff)
    mean=round(sum(stat.mean)/3,2)
    box=diff.getbbox()
    return {'ok':True,'images':[a.name,b.name],'same_dimensions':same,'mean_rgb_difference':mean,'changed_bbox':box,'likely_change':mean>7,'notice':'Pixel difference, not an AI interpretation of the screen or a diagnosis of CSS.'}


def ui_repair_advice(first,second):
    obj=compare_images(first,second)
    steps=[]
    if not obj['same_dimensions']:steps.append('Match viewport dimensions before visual comparison.')
    if obj['changed_bbox']:steps.extend(['Inspect the changed region in browser developer tools.','Review layout width, fonts, overflow, and CSS breakpoint rules.','Apply changes through the existing review-and-rollback patch workflow.'])
    return {'ok':True,'comparison':obj,'suggestions':steps,'writes':0,'notice':'General inspection hints; no screenshot-to-CSS reverse engineering claimed.'}


def meeting_search(path,query):
    p=cosmos.selected(path,allow_ext={'.txt','.md','.srt','.vtt','.json'},max_bytes=1_500_000)
    if not query.strip():raise ValueError('Search term required.')
    lines=p.read_text('utf-8',errors='replace').splitlines();keys=[k for k in re.findall(r'\w+',query.lower()) if len(k)>2][:8]
    hits=[]
    for n,line in enumerate(lines):
        if any(word in line.lower() for word in keys):
            start=max(0,n-2)
            hits.append({'line':n+1,'excerpt':short(' '.join(lines[start:min(n+2,len(lines))]),330)})
        if len(hits)==35:break
    return {'ok':True,'file':p.name,'matches':hits,'format':'text/transcript','notice':'Speaker labels and timestamps are shown only if present in the source transcript.'}


def release_readiness(folder):
    base,paths=files_in(folder,300);names=[str(p.relative_to(base)) for p in paths]
    checks={'readme':any(x.lower()=='readme.md' for x in names),'dependency_manifest':any(Path(x).name in ('requirements.txt','package.json','pyproject.toml') for x in names),'tests':any('test' in Path(x).name.lower() for x in names),'license':any(Path(x).name.lower().startswith('license') for x in names),'gitignore':(base/'.gitignore').is_file()}
    errors=project_scan(folder)['findings']
    return {'ok':True,'checks':checks,'static_findings':errors,'ready_for_review':all(checks[k] for k in ('readme','dependency_manifest','tests')) and not errors,'notice':'Checklist only; no project tests or builds were run.'}


def dry_run(path,replacement):
    p,before=source(path)
    if not replacement or len(replacement)>MAX_FILE:raise ValueError('Invalid replacement.')
    diff=''.join(difflib.unified_diff(before.splitlines(True),replacement.splitlines(True),fromfile=p.name+' (current)',tofile=p.name+' (proposed)'))
    return {'ok':True,'file':p.name,'before_sha256':sha(before.encode()),'after_sha256':sha(replacement.encode()),'diff':diff[:22000],'truncated':len(diff)>22000,'changed':before!=replacement,'writes':0,'notice':'Dry run only. Use the existing COSMOS patch preview + explicit approval to apply.'}


def model_integrity(path,expected=''):
    model_dir=(ROOT/'models').resolve()
    p=Path(path).resolve(strict=True)
    if p.is_symlink() or not p.is_file() or not p.is_relative_to(model_dir):raise PermissionError('Only model files inside bundled JARVIS models/ are allowed.')
    if p.stat().st_size>2_000_000_000:raise ValueError('Model too large for interactive hash check.')
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    digest=h.hexdigest()
    if expected and not re.fullmatch(r'[0-9a-fA-F]{64}',expected):raise ValueError('Expected SHA-256 must contain 64 hex characters.')
    return {'ok':True,'file':str(p.relative_to(model_dir)),'sha256':digest,'match':digest.lower()==expected.lower() if expected else None,'notice':'A match is meaningful only if you obtained the expected hash from a trusted publisher.'}


def compatibility(before,after):
    if not isinstance(before,dict) or not isinstance(after,dict) or len(before)>150 or len(after)>150:raise ValueError('Provide two small JSON settings objects.')
    old=set(before);new=set(after)
    changed=[k for k in old&new if type(before[k])!=type(after[k])]
    return {'ok':True,'removed_keys':sorted(old-new),'added_keys':sorted(new-old),'changed_value_types':sorted(changed),'changes_require_review':bool(old-new or changed),'values_excluded':True,'notice':'Compares key names and value types only; does not modify either configuration.'}


def fault_isolation(text):
    if len(text)>60000:raise ValueError('Log too long.')
    signatures=Counter()
    for line in text.splitlines():
        if any(k in line.lower() for k in ('traceback','error:','exception','failed','cannot import','module not found')):
            signatures[short(re.sub(r'\b\d+\b','#',line.strip()),220)]+=1
    suspects=[{'signature':s,'occurrences':n} for s,n in signatures.most_common(15)]
    return {'ok':True,'suspects':suspects,'recommendations':['Use TITAN safe mode before troubleshooting repeated startup failures.','Disable third-party extensions one at a time, then rerun the failing test.','Review the earliest failure in the application logs.'],'isolated':False,'notice':'Log heuristics only; no services/extensions stopped.'}


def first_run():
    required=['fastapi','pydantic','vosk','sounddevice','psutil','cryptography']
    modules={}
    for k in required:
        try:modules[k]=importlib.util.find_spec(k) is not None
        except (ValueError,ImportError):modules[k]=k in sys.modules
    exe={'node':bool(shutil.which('node')),'npm':bool(shutil.which('npm')),'docker':bool(shutil.which('docker'))}
    model=ROOT/'models'/'vosk-model-small-en-us-0.15'
    try:
        from backend.core.loopback import get_local
        get_local(11434, "/api/version", .7)
        ollama=True
    except (OSError, ValueError):ollama=False
    return {'ok':True,'python':sys.version.split()[0],'platform':sys.platform,'modules':modules,'executables':exe,'vosk_model_present':model.is_dir(),'ollama_loopback_online':ollama,'microphone':'not_tested','camera':'not_tested','windows_integration':'not_tested' if sys.platform!='win32' else 'present_not_tested','notice':'Dependency availability is not the same as tested hardware functionality.'}


def reality_check():
    health=first_run(); checks=[
      ('Source code / UI','verified_by_static_checks','Python/JS parsing and structural tests bundled; run the validation script for current results.'),
      ('Local API','available_not_live_tested','Backend endpoints included; run tests or start backend to confirm.'),
      ('Microphone','untested','Device permission and audio capture need user testing.'),
      ('Camera / vision','untested','Requires hardware, permissions and optional OpenCV.'),
      ('Ollama model inference','available_not_live_tested' if health['ollama_loopback_online'] else 'dependency_missing','Local Ollama availability checked; inference itself is not validated.'),
      ('Docker code sandbox','available_not_live_tested' if health['executables']['docker'] else 'dependency_missing','Requires Docker daemon and isolated execution test.'),
      ('Electron GUI','available_not_live_tested' if health['executables']['node'] else 'dependency_missing','Source included; live Electron launch not verified.'),
      ('Windows PC controls','untested','Requires Windows machine testing and explicit approvals.'),
      ('Phone bridge','untested','Pairing is opt-in; requires a trusted LAN and consent.'),
      ('Internet research','untested','Depends on network access and service availability.'),
    ]
    return {'ok':True,'version':'11.0','features':[{'name':name,'status':status,'detail':detail} for name,status,detail in checks],'environment':health,'status_semantics':{'verified_by_static_checks':'Code/test artifacts available; not a real-device certificate','available_not_live_tested':'Dependency or route exists, but full operation not verified','dependency_missing':'Required local component not detected','untested':'No hardware/end-to-end validation here'}}


def device_dashboard():
    from backend import nexus_phone as phone
    # Existing bridge supports one rotating pairing token; no multi-device identity ledger.
    with phone._lock:enabled=phone._server is not None;queued=len(phone._commands)
    return {'ok':True,'bridge_enabled':enabled,'pending_requests':queued,'known_devices':[],'limitation':'One shared LAN token, not individually registered devices. Stop the bridge to revoke all existing pairings.'}


def device_revoke_all(confirmed=False):
    if confirmed is not True:raise PermissionError('Confirm revoking the current phone bridge token.')
    from backend import nexus_phone as phone
    phone.stop()
    return {'ok':True,'revoked':'all_current_pairings','notice':'LAN listener stopped; no device or desktop action executed.'}


def voice_task(text):
    clean=text.strip()
    if not clean or len(clean)>1000:raise ValueError('Provide a short voice transcript.')
    lower=clean.lower()
    category='reminder' if 'remind' in lower else 'workflow' if any(x in lower for x in ('open ','launch ','then ')) else 'note'
    return {'ok':True,'category':category,'raw_transcript':clean,'suggested_title':short(re.sub(r'^(?:hey jarvis[, ]*)','',clean,flags=re.IGNORECASE),120),'requires_approval':True,'executed':False}


def doc_refresh(folder):
    # Existing COSMOS watcher records folder metadata, but does not perform a background embedding rebuild.
    obj=cosmos.watcher_create(folder)
    return {'ok':True,'watcher':obj,'search_index_refreshed':False,'notice':'Watcher registered. Re-run local search on changed content; no silent background indexing.'}


def correction_review(expected,observed,error=''):
    """Non-executing feedback comparison; explicitly avoids fabricated self-verification."""
    expected=expected.strip()[:2000];observed=observed.strip()[:2000];error=error.strip()[:7000]
    if not expected or not observed:raise ValueError('Expected and observed outcomes are required.')
    exact=expected==observed
    hints=[] if exact else ['Inspect the supporting test or tool output, not the model response alone.',
                            'Revisit the first mismatching requirement and prepare a narrower change.',
                            'Retest the changed step before claiming the outcome succeeded.']
    if any(w in error.lower() for w in ('timeout','connection refused','unreachable')):
        hints.insert(0,'Check dependency readiness and retry only the failed network operation after approval.')
    if any(w in error.lower() for w in ('syntaxerror','indentationerror','parse error')):
        hints.insert(0,'Run a parser or static test on the changed file before the next attempt.')
    return {'ok':True,'exact_text_match':exact,'verification':'exact_comparison_only',
            'next_review_steps':hints,'executed_fixes':0,'notice':'Text matching is not proof of correctness. No code or desktop action was performed.'}


def migration_preview(folder,target):
    """A migration checklist grounded in existing dependency manifests, not automatic upgrades."""
    base,paths=files_in(folder)
    selected=[p for p in paths if p.name in {'requirements.txt','package.json','pyproject.toml'}]
    result=[]
    for p in selected[:8]:
        content=p.read_text('utf-8',errors='replace')
        if p.name=='package.json':
            try:
                manifest=json.loads(content)
                names=list((manifest.get('dependencies') or {}).keys())+list((manifest.get('devDependencies') or {}).keys())
            except ValueError:names=[]
        elif p.name=='requirements.txt':
            names=[m.group(1) for line in content.splitlines() if (m:=re.match(r'^\s*([a-z0-9_-]+)\s*(?:[<>=!~]|$)',line,re.IGNORECASE))]
        else:names=[m.group(1) for m in re.finditer(r'^\s*([A-Za-z0-9_.-]+)\s*[=<>]',content,re.MULTILINE)]
        result.append({'file':str(p.relative_to(base)),'dependency_count':len(names),'packages':names[:45]})
    return {'ok':True,'target':short(target,120),'manifests':result,'checklist':['Create a backup and pin current versions.','Inspect official migration guides for the named target.','Upgrade one dependency group at a time in a separate branch.','Run approved regression suites and review generated diffs before merging.'],
            'downloads':0,'files_changed':0,'notice':'Dependency names only; does not claim advisory freshness or determine a safe target version.'}


async def vision_objects(path,prompt='Describe the visible objects and text.',model=None):
    """Optional local-Ollama image description. Does not operate a camera or send to a cloud host."""
    import base64
    import io
    from urllib.parse import urlparse

    import httpx
    from PIL import Image

    from backend import nexus_singularity as sg
    from backend.models import OLLAMA_URL
    url=urlparse(OLLAMA_URL)
    if url.hostname not in {'127.0.0.1','localhost','::1'}:
        raise PermissionError('APEX local vision cannot send images to an external model server.')
    p=Path(path).expanduser()
    if p.is_symlink():raise PermissionError('Symlink files rejected.')
    p=p.resolve(strict=True)
    if not p.is_file() or p.suffix.lower() not in {'.jpg','.jpeg','.png','.webp'} or p.stat().st_size>8_000_000:
        raise ValueError('Select a supported local image up to 8 MB.')
    if not any(p.is_relative_to(r) for r in sg.roots()):raise PermissionError('Choose an image in an approved workspace.')
    im=Image.open(p)
    im.load()
    im.thumbnail((1200,900))
    out=io.BytesIO();im.convert('RGB').save(out,format='JPEG',quality=80)
    encoded=base64.b64encode(out.getvalue()).decode('ascii')
    chosen=model or os.getenv('VISION_MODEL','llava:7b')
    if len(chosen)>80 or not re.fullmatch(r'[a-zA-Z0-9_.:/-]+',chosen):raise ValueError('Invalid local model name.')
    async with httpx.AsyncClient(timeout=100,trust_env=False) as client:
        res=await client.post(OLLAMA_URL.rstrip('/')+'/api/generate',json={'model':chosen,'prompt':'Describe only features visible in this explicitly selected image. Do not identify real people. '+prompt[:700], 'images':[encoded],'stream':False})
        res.raise_for_status()
        result=res.json()
    return {'ok':True,'model':chosen,'description':short(result.get('response',''),8000),
            'cloud_upload':False,'image_retained':False,'notice':'Local Ollama image interpretation; actual accuracy depends on installed vision model.'}
