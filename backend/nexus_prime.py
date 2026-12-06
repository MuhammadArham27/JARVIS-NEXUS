"""OMEGA PRIME v9: explicit, local-first AI engineering and trust services.

The service never executes code from model output without isolation; git operations are
read-only, memory suggestions never delete records, and sensitive writes use a
short-lived preview and an explicit desktop confirmation. This is an augmentation
of COSMOS v8, not a replacement for its working routes.
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import re
import secrets
import sqlite3
import subprocess  # nosec B404
import threading
import time
import uuid
import zipfile
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path

from backend import memory
from backend import nexus_cosmos as c
from backend import nexus_quantum as q
from backend import nexus_singularity as sg
from backend.core.executables import resolve_executable

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
DB = DATA / 'nexus_prime.db'
MUTEX = threading.RLock()
PROPOSALS: dict[str, dict] = {}
TTL = 600
MAX_ARCHIVE_SIZE = 22_000_000
SAFE_EXT = {'.py', '.js', '.jsx', '.tsx', '.ts', '.html', '.css', '.json', '.md', '.txt', '.yaml', '.yml', '.toml', '.ini', '.cfg', '.java', '.c', '.cpp', '.csv', '.xml'}
SKIP = {'.git', 'node_modules', '.venv', 'venv', '__pycache__', 'dist', 'build', '.next', 'models', 'data', 'coverage'}
POLICY_DEFAULT = {'files': 'review', 'models': 'review', 'diagnostics': 'allow', 'automation': 'review',
                  'release': 'review', 'credentials': 'deny', 'network': 'review', 'screen': 'review'}


def now(): return datetime.now(UTC).isoformat(timespec='seconds')


@contextmanager
def database():
    DATA.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA busy_timeout=10000')
    conn.executescript('''
    CREATE TABLE IF NOT EXISTS goals(id TEXT PRIMARY KEY,title TEXT,acceptance TEXT,created TEXT,status TEXT);
    CREATE TABLE IF NOT EXISTS milestones(id TEXT PRIMARY KEY,goal TEXT,title TEXT,depends TEXT,status TEXT,evidence TEXT,created TEXT);
    CREATE TABLE IF NOT EXISTS policies(tool TEXT PRIMARY KEY,mode TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS incidents(id TEXT PRIMARY KEY,at TEXT,kind TEXT,status TEXT,summary TEXT);
    CREATE TABLE IF NOT EXISTS tests(id TEXT PRIMARY KEY,at TEXT,kind TEXT,passed INTEGER,failed INTEGER,duration_ms INTEGER);
    CREATE TABLE IF NOT EXISTS receipts(id TEXT PRIMARY KEY,at TEXT,action TEXT,outcome TEXT,metadata TEXT);
    CREATE TABLE IF NOT EXISTS budgets(category TEXT PRIMARY KEY,max_units INTEGER,spent INTEGER);
    CREATE TABLE IF NOT EXISTS integrations(id TEXT PRIMARY KEY,name TEXT,host TEXT,created TEXT);
    ''')
    conn.commit()
    try:
        yield conn
        conn.commit()
    except BaseException:
        conn.rollback(); raise
    finally:
        conn.close()


def receipt(action, outcome='ok', metadata=None):
    # Never store request text, secrets, private paths, screenshots, or response bodies.
    safe = {k: v for k, v in (metadata or {}).items() if k in {'count', 'duration_ms', 'status', 'pass', 'fail', 'capability'}}
    with MUTEX, database() as db:
        db.execute('INSERT INTO receipts VALUES (?,?,?,?,?)', (uuid.uuid4().hex, now(), action[:55], outcome[:24], json.dumps(safe)))
        db.execute('DELETE FROM receipts WHERE id NOT IN (SELECT id FROM receipts ORDER BY at DESC LIMIT 500)')


def timeline():
    with database() as db:
        rows = [dict(x) for x in db.execute('SELECT * FROM receipts ORDER BY at DESC LIMIT 90')]
    for row in rows: row['metadata'] = json.loads(row['metadata'])
    return {'ok': True, 'events': rows, 'privacy': 'Only action type, outcome and non-sensitive counts; no content or screen recordings.'}


def policy_list():
    with database() as db:
        saved = {r['tool']: r['mode'] for r in db.execute('SELECT * FROM policies')}
    return {'ok': True, 'rules': [{'tool': k, 'mode': saved.get(k, v)} for k, v in POLICY_DEFAULT.items()],
            'notice': 'Localhost is not authenticated against other processes on your computer; do not expose its port externally.'}


def policy_mode(tool):
    if tool not in POLICY_DEFAULT: raise ValueError('Unsupported policy capability.')
    with database() as db: row = db.execute('SELECT mode FROM policies WHERE tool=?', (tool,)).fetchone()
    return row['mode'] if row else POLICY_DEFAULT[tool]


def check(tool, confirmed=False):
    mode = policy_mode(tool)
    if mode == 'deny': raise PermissionError(f'{tool} capability is blocked in Prime Guardian.')
    if mode == 'review' and confirmed is not True: raise PermissionError(f'{tool} requires an explicit local confirmation.')
    return True


def set_policy(tool, mode, confirmed):
    if confirmed is not True: raise PermissionError('Confirm policy changes locally.')
    if tool not in POLICY_DEFAULT or mode not in ('deny', 'review', 'allow'):raise ValueError('Unknown policy rule.')
    with MUTEX, database() as db:
        db.execute('INSERT INTO policies VALUES (?,?) ON CONFLICT(tool) DO UPDATE SET mode=excluded.mode', (tool, mode))
    receipt('policy_change')
    return policy_list()


def preview(kind, payload):
    token = secrets.token_hex(16)
    with MUTEX:
        for k, p in list(PROPOSALS.items()):
            if time.monotonic() > p['expiry']: PROPOSALS.pop(k, None)
        PROPOSALS[token] = {'kind': kind, 'payload': payload, 'expiry': time.monotonic()+TTL}
    return token


def consume(token, kind):
    with MUTEX:
        item = PROPOSALS.pop(token, None)
    if not item or item['kind'] != kind or item['expiry'] < time.monotonic():
        raise ValueError('Approval expired or already used; preview again.')
    return item['payload']


def scope(path, folder=True):
    return c.selected_folder(path) if folder else c.selected(path)


def goal_create(title, acceptance, milestones):
    if len(milestones) not in range(1, 13):raise ValueError('Provide 1–12 milestones.')
    titles = []
    for m in milestones:
        s = str(m.get('title', '')).strip()[:140]
        if not s or s in titles:raise ValueError('Each milestone needs a unique title.')
        titles.append(s)
    # Client dependency references are one-based milestone indices; every edge must be earlier.
    clean = []
    for i, m in enumerate(milestones):
        deps = m.get('depends', [])
        if not isinstance(deps, list) or any(not isinstance(n, int) or n<1 or n>i for n in deps):
            raise ValueError('Dependencies must refer to earlier milestone numbers.')
        clean.append({'id': uuid.uuid4().hex, 'title': titles[i], 'depends': sorted(set(deps))})
    goal = uuid.uuid4().hex
    with MUTEX, database() as db:
        db.execute('INSERT INTO goals VALUES (?,?,?,?,?)', (goal, title[:180].strip(), acceptance[:1600].strip(), now(), 'planned'))
        for m in clean:
            db.execute('INSERT INTO milestones VALUES (?,?,?,?,?,?,?)',
                       (m['id'], goal, m['title'], json.dumps([clean[j-1]['id'] for j in m['depends']]), 'pending', '', now()))
    receipt('goal_created', metadata={'count': len(clean)})
    return goal_get(goal)


def goal_get(goal):
    with database() as db:
        obj = db.execute('SELECT * FROM goals WHERE id=?', (goal,)).fetchone()
        if not obj:raise ValueError('Goal not found.')
        ms = [dict(r) for r in db.execute('SELECT * FROM milestones WHERE goal=? ORDER BY rowid', (goal,))]
    for item in ms:item['depends'] = json.loads(item['depends']);item['evidence'] = json.loads(item['evidence']) if item['evidence'] else None
    return {'ok': True, 'goal': dict(obj), 'milestones': ms}


def goals():
    with database() as db: items = [dict(r) for r in db.execute('SELECT * FROM goals ORDER BY created DESC LIMIT 50')]
    return {'ok': True, 'items': items}


def goal_verify(goal, milestone, evidence, confirmed):
    check('automation', confirmed)
    if not isinstance(evidence, dict):raise TypeError('Provide structured evidence.')
    kind = evidence.get('kind')
    note = str(evidence.get('note', ''))[:500]
    if kind == 'file_sha256':
        file = scope(str(evidence.get('file', '')), folder=False)
        actual = hashlib.sha256(file.read_bytes()).hexdigest()
        expected = str(evidence.get('sha256', ''))
        verified = len(expected)==64 and secrets.compare_digest(actual, expected.lower())
        proof = {'kind': kind, 'file': file.name, 'verified': verified, 'sha256': actual, 'note': note}
    elif kind == 'test_result':
        test_id = str(evidence.get('test_id', ''))
        with database() as db: test = db.execute('SELECT * FROM tests WHERE id=?', (test_id,)).fetchone()
        verified = bool(test and test['passed']>0 and test['failed']==0)
        proof = {'kind': kind, 'test_id': test_id, 'verified': verified, 'note': note}
    else:
        raise ValueError('Verification requires a file SHA-256 or a recorded passing test; a note alone is not proof.')
    with MUTEX, database() as db:
        current = db.execute('SELECT * FROM milestones WHERE id=? AND goal=?', (milestone, goal)).fetchone()
        if not current:raise ValueError('Milestone not found.')
        dependencies=json.loads(current['depends'])
        if dependencies:
            verified_ids = {row["id"] for row in db.execute(
                "SELECT id FROM milestones WHERE goal=? AND status=?", (goal, "verified")
            )}
            if len(set(dependencies)) != len(dependencies) or not set(dependencies).issubset(verified_ids):
                raise ValueError('Verify prerequisite milestones first.')
        db.execute('UPDATE milestones SET status=?,evidence=? WHERE id=?', ('verified' if verified else 'needs_review',json.dumps(proof),milestone))
        unfinished=db.execute('SELECT count(*) FROM milestones WHERE goal=? AND status!="verified"',(goal,)).fetchone()[0]
        db.execute('UPDATE goals SET status=? WHERE id=?',('verified' if not unfinished else 'in_progress',goal))
    receipt('milestone_verification', 'ok' if verified else 'unverified')
    return {'ok': True, 'verified': verified, 'evidence': proof, 'goal': goal_get(goal)}


def dependency_forecast(steps):
    if not steps or len(steps)>30:raise ValueError('1–30 tasks required.')
    completed=set();order=[];cost=0
    remaining={str(x['id']):x for x in steps}
    if len(remaining)!=len(steps):raise ValueError('Task ids must be unique.')
    for x in steps:
        duration=int(x.get('minutes',15))
        if not 1<=duration<=480:raise ValueError('Duration must be 1–480 minutes.')
        if any(d not in remaining or d==x['id'] for d in x.get('depends',[])):raise ValueError('Unknown dependency.')
    while remaining:
        ready=[x for x in remaining.values() if all(d in completed for d in x.get('depends',[]))]
        if not ready:raise ValueError('Circular dependencies detected.')
        for x in ready:
            completed.add(x['id']);order.append({'id':x['id'],'name':str(x.get('name',x['id']))[:90], 'minutes':int(x.get('minutes',15)), 'risk':'review' if len(x.get('depends',[]))>2 else 'normal'});cost+=int(x.get('minutes',15));del remaining[x['id']]
    return {'ok':True,'order':order,'estimated_person_minutes':cost,'note':'Rough user-provided estimates; not a guaranteed schedule.'}


def memory_review():
    items=memory.list_memories(400)
    groups={};stale=[]
    cutoff=datetime.now(UTC)-timedelta(days=180)
    for row in items:
        normalized=' '.join(re.findall(r'\w+',row['content'].casefold()))
        groups.setdefault(normalized,[]).append({'id':row['id'], 'excerpt':row['content'][:200]})
        try:
            if datetime.fromisoformat(row['updated_at'])<cutoff:stale.append({'id':row['id'],'excerpt':row['content'][:180]})
        except (ValueError,KeyError):pass
    receipt('memory_review',metadata={'count':len(items)})
    return {'ok':True,'total':len(items),'potential_duplicates':[v for v in groups.values() if len(v)>1], 'older_than_180_days':stale[:40], 'notice':'Review suggestions only: no memory is deleted or altered.'}


async def debate(question, models):
    check('models', confirmed=True) # user initiates explicitly, no background calls
    models=list(dict.fromkeys([str(x).strip() for x in models]))
    if not 2<=len(models)<=3:raise ValueError('Select two or three distinct local models.')
    installed=await q.ollama_models()
    names={str(x) if isinstance(x,str) else str(x.get('name') or x.get('model') or '') for x in installed}
    if any(name not in names for name in models):raise ValueError('Install and select models returned by your local Ollama registry.')
    budget_use('model_calls',len(models))
    answers=[]
    for model in models:
        t=time.monotonic()
        answer=await q.model_ask(model, 'Provide a concise evidence-aware answer; identify assumptions. Question: '+question[:1200])
        answers.append({'model':model,'answer':str(answer.get('answer',''))[:2500],'elapsed_ms':int((time.monotonic()-t)*1000)})
    return {'ok':True,'answers':answers,'evaluation':'Compare the responses and independently verify claims. This does not certify factual correctness.'}


async def goal_draft(goal):
    check('models',confirmed=True)
    q.permitted('models','ai_network')
    budget_use('model_calls',1)
    text=await q.local_generate('Provide a 3–7 step practical milestone plan with acceptance criteria for: '+goal[:1500]+
               '\nDo not execute anything. Number the steps; identify prerequisites and risks.',max_tokens=900)
    return {'ok':True,'draft':text,'notice':'Locally generated suggestion only; verify all steps before saving the goal.'}


def _files(folder, limit=300):
    root=scope(folder)
    out=[];total=0
    for p in root.rglob('*'):
        if len(out)>=limit:break
        if any(z in SKIP for z in p.relative_to(root).parts):continue
        if p.is_symlink() or not p.is_file() or p.suffix.lower() not in SAFE_EXT:continue
        size=p.stat().st_size
        if size>350_000:continue
        total+=size
        if total>5_000_000:break
        out.append(p)
    return root,out


def _safe_git(folder, args):
    # Fixed command arguments; never invoke a shell and never mutate the repository.
    root=scope(folder)
    if not (root/'.git').exists():return {'available':False,'notice':'Not a Git repository.'}
    executable=resolve_executable('git')
    if not executable:return {'available':False,'notice':'Git is not installed in an absolute PATH directory.'}
    r=subprocess.run([executable,'-c','core.fsmonitor=false','-c','diff.external=','-c','core.hooksPath='+os.devnull,'-C',str(root),*args],shell=False,capture_output=True,text=True,timeout=8,env={**os.environ,'GIT_TERMINAL_PROMPT':'0','GIT_OPTIONAL_LOCKS':'0'},check=False)  # nosec B603
    return {'available':True,'ok':r.returncode==0,'output':(r.stdout or r.stderr)[:3500]}


def project_pulse(folder):
    root,files=_files(folder)
    errors=[];code_files=0
    for path in files:
        if path.suffix=='.py':
            code_files+=1
            try:compile(path.read_text(encoding='utf8'),'[project source]','exec')
            except (SyntaxError,UnicodeError) as exc:errors.append({'file':path.relative_to(root).as_posix(),'error':str(exc)[:160]})
    git=_safe_git(str(root),['status','--short'])
    receipt('project_pulse',metadata={'count':len(files)})
    return {'ok':True,'files_scanned':len(files),'python_files_checked':code_files,'syntax_errors':errors[:30], 'git_status':git,
            'notice':'On-demand only; checks syntax and Git status, not an always-running project monitor.'}


def dependency_doctor(folder):
    root=scope(folder);issues=[];packages=[]
    req=root/'requirements.txt'
    if req.exists() and req.stat().st_size<100_000:
        for line in req.read_text('utf8',errors='replace').splitlines():
            line=line.strip()
            if not line or line.startswith(('#','-')):continue
            name=re.split(r'[<>=!~\[]',line)[0].strip()
            if not re.match(r'^[\w.-]+$',name):continue
            packages.append(name)
            if not re.search(r'[<>=!~]',line):issues.append({'package':name,'kind':'unbounded_version'})
    npm=root/'package.json'
    if npm.exists() and npm.stat().st_size<150_000:
        info=json.loads(npm.read_text('utf8'))
        for sec in ('dependencies','devDependencies'):
            for name,version in (info.get(sec) or {}).items():
                packages.append(name)
                if version in ('*','latest') or str(version).startswith('git+'):
                    issues.append({'package':name,'kind':'floating_version'})
    return {'ok':True,'packages':packages[:120],'warnings':issues[:60],
            'notice':'Offline pinning/compatibility review only. It does not claim to scan vulnerability databases.'}


def git_recovery(folder):
    root=scope(folder)
    return {'ok':True,'status':_safe_git(str(root),['status','--short']),
            'recent_commits':_safe_git(str(root),['log','-5','--format=%h %s']),
            'unstaged_diff_summary':_safe_git(str(root),['diff','--stat']),
            'notice':'Read-only inspection; no reset, checkout, rebase or force operations.'}


def visual_compare(first, second):
    check('screen',confirmed=True)
    from PIL import Image, ImageChops
    paths=[Path(x).expanduser() for x in (first,second)]
    for p in paths:
        if p.suffix.lower() not in {'.png','.jpg','.jpeg','.webp'} or p.is_symlink():raise ValueError('Choose local PNG/JPEG/WebP images.')
        p=p.resolve(strict=True)
        if not any(p.is_relative_to(z) for z in sg.roots()) or p.stat().st_size>8_000_000:raise PermissionError('Images must be under an approved workspace and <=8MB.')
    with Image.open(paths[0]) as a,Image.open(paths[1]) as b:
        if a.width*a.height>3_500_000 or b.width*b.height>3_500_000:raise ValueError('Image resolution too high.')
        if a.size!=b.size:return {'ok':True,'same_size':False,'expected_size':a.size,'actual_size':b.size,'notice':'Use equal-size captures to compare pixels.'}
        a=a.convert('RGB');b=b.convert('RGB');diff=ImageChops.difference(a,b)
        from PIL import ImageStat
        rms=ImageStat.Stat(diff).rms
        score=round(sum(rms)/ (3*255)*100,2)
    receipt('visual_comparison')
    return {'ok':True,'same_size':True,'difference_percent_approx':score,'similarity_percent_approx':round(100-score,2),
            'notice':'Pixel-difference metric, not semantic design quality or accessibility verification.'}


def workflow_design(nodes):
    if not 1<=len(nodes)<=16:raise ValueError('Provide 1–16 nodes.')
    transcript=[];iterations=0
    for node in nodes:
        kind=node.get('kind','')
        if kind=='notice':transcript.append({'kind':kind,'message':str(node.get('message',''))[:100]})
        elif kind=='condition':
            field=node.get('field');comp=node.get('is')
            if field not in ('online','battery_present') or not isinstance(comp,bool):raise ValueError('Unsupported condition.')
            transcript.append({'kind':kind,'expression':f'{field} == {comp}','behavior':'Manual review required'})
        elif kind=='repeat':
            count=node.get('count')
            if not isinstance(count,int) or count>5 or count<1:raise ValueError('Repeat count must be 1–5.')
            iterations+=count
            transcript.append({'kind':kind,'count':count,'behavior':'Bounded preview only'})
        elif kind=='diagnostic':transcript.append({'kind':kind,'behavior':'Local diagnostic can be manually invoked'})
        else:raise ValueError('Unsupported workflow step; arbitrary execution is not allowed.')
    return {'ok':True,'steps':transcript,'repeat_budget':iterations,'executed':False,'notice':'Visual workflow validation and preview; not unrestricted action execution.'}


def budget_get():
    with database() as db: saved={r['category']:dict(r) for r in db.execute('SELECT * FROM budgets')}
    return {'ok':True,'budgets':[saved.get(k,{'category':k,'max_units':limit,'spent':0}) for k,limit in [('model_calls',40),('tool_calls',100),('test_seconds',300)]]}


def budget_set(category, max_units, confirmed):
    if confirmed is not True:raise PermissionError('Confirm budget change locally.')
    if category not in ('model_calls','tool_calls','test_seconds') or not 1<=max_units<=10000:raise ValueError('Unsupported budget.')
    with database() as db:
        db.execute('INSERT INTO budgets VALUES (?,?,0) ON CONFLICT(category) DO UPDATE SET max_units=excluded.max_units', (category,max_units))
    return budget_get()


def budget_use(category, units):
    with MUTEX,database() as db:
        row=db.execute('SELECT max_units,spent FROM budgets WHERE category=?',(category,)).fetchone()
        limit,used=(row['max_units'],row['spent']) if row else ({'model_calls':40,'tool_calls':100,'test_seconds':300}[category],0)
        if used+units>limit: raise PermissionError(f'{category} daily-session budget exceeded. Reset explicitly in Guardian.')
        db.execute('INSERT INTO budgets VALUES (?,?,?) ON CONFLICT(category) DO UPDATE SET spent=excluded.spent', (category,limit,used+units))


def budget_reset(category,confirmed):
    if confirmed is not True or category not in ('model_calls','tool_calls','test_seconds'):raise PermissionError('Confirm budget reset locally.')
    with database() as db:db.execute('UPDATE budgets SET spent=0 WHERE category=?',(category,))
    return budget_get()


def integration_preview(name,url):
    from urllib.parse import urlparse
    parsed=urlparse(url)
    if parsed.scheme!='https' or parsed.username or parsed.password or not parsed.hostname:
        raise ValueError('Only explicit public HTTPS URLs are supported.')
    # q checks DNS / private hosts, including redirects at request time.
    q.check_public_url(url)
    return {'ok':True,'name':name[:90], 'domain':parsed.hostname,'url':url,'notice':'No API tokens stored. Public read-only preview; no third-party writes.'}


def integration_save(name,url,confirmed):
    check('network',confirmed)
    info=integration_preview(name,url)
    ident=uuid.uuid4().hex
    with database() as db:db.execute('INSERT INTO integrations VALUES (?,?,?,?)',(ident,name[:90],info['domain'],now()))
    receipt('integration_registered')
    return {'ok':True,'id':ident,'domain':info['domain'],'notice':'Endpoint host metadata only. No credentials stored.'}


def integration_list():
    with database() as db:items=[dict(r) for r in db.execute('SELECT * FROM integrations ORDER BY created DESC LIMIT 50')]
    return {'ok':True,'items':items}


def test_record(kind, passed, failed, duration_ms):
    ident=uuid.uuid4().hex
    with database() as db:db.execute('INSERT INTO tests VALUES (?,?,?,?,?,?)',(ident,now(),kind[:50],passed,failed,duration_ms))
    receipt('test_run','ok' if failed==0 else 'fail',metadata={'pass':passed,'fail':failed,'duration_ms':duration_ms})
    return ident


def isolated_test(language, code):
    check('automation',confirmed=True)
    if language not in ('python','javascript'):raise ValueError('Supported languages: python and javascript.')
    result=q.sandbox_preview(language,code)
    # An earlier Quantum tool strictly requires Docker and enforces no network, mounts or privileges.
    return {'ok':True,'preview':result,'note':'To execute, use the existing Quantum Lab Docker-isolated runner with a separate confirmation.'}


def test_project(folder):
    start=time.monotonic()
    result=project_pulse(folder)
    passed=result['python_files_checked']-len(result['syntax_errors'])
    failed=len(result['syntax_errors'])
    ident=test_record('static_project_checks',passed,failed,round((time.monotonic()-start)*1000))
    return {'ok':True,'test_id':ident,'pass':passed,'fail':failed,'report':result,
            'notice':'Syntax checks only; to execute tests use an isolated Docker runtime and review each command.'}


def resource_advice():
    import psutil
    cpu=psutil.cpu_percent(interval=0.1);ram=psutil.virtual_memory().percent
    try: battery=psutil.sensors_battery()
    except (OSError, RuntimeError, ValueError): battery=None
    constrained=cpu>=80 or ram>=85 or bool(battery and not battery.power_plugged and battery.percent<=30)
    return {'ok':True,'cpu_percent':cpu,'ram_percent':ram,'battery_percent':battery.percent if battery else None,
            'mode':'conserve' if constrained else 'normal','recommendation':'Defer long AI jobs' if constrained else 'Resources appear available',
            'notice':'Snapshot advice only. No background CPU/GPU scheduling or jobs are changed.'}


def release_preview(folder,name):
    check('release',confirmed=True) # explicitly clicked preview
    root,files=_files(folder,limit=500)
    # don't distribute private .env, secrets, DB or local images/model files
    excluded=('secret','token','credential','.env','private')
    files=[p for p in files if not any(t in p.name.lower() for t in excluded)]
    total=sum(p.stat().st_size for p in files)
    if not files or total>MAX_ARCHIVE_SIZE:raise ValueError('No eligible source files or archive is over the 22MB limit.')
    safe_name=re.sub(r'[^a-zA-Z0-9._-]+','_',name.strip())[:50].strip('._') or 'release'
    token=preview('release',{'folder':str(root),'files':[str(p.relative_to(root)) for p in files],'hashes':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'name':safe_name})
    return {'ok':True,'token':token,'name':safe_name,'file_count':len(files),'source_bytes':total,
            'notice':'Review before release. Skips data, models, credentials, virtual environments and binaries.'}


def release_build(token,confirmed):
    check('release',confirmed)
    payload=consume(token,'release')
    root=scope(payload['folder'])
    export=root/'jarvis_releases'
    if export.is_symlink():raise PermissionError('Release directory must not be a symbolic link.')
    export.mkdir(exist_ok=True)
    if not export.resolve().is_relative_to(root):raise PermissionError('Output directory must remain inside your chosen project.')
    target=export/(payload['name']+'_'+datetime.now(UTC).strftime('%Y%m%dT%H%M%SZ')+'_'+uuid.uuid4().hex[:6]+'.zip')
    tmp=export/('.'+uuid.uuid4().hex+'.partial')
    manifest={}
    try:
        with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
            for rel in payload['files']:
                original=root/rel
                if original.is_symlink():raise PermissionError('Source became a symbolic link; review again.')
                p=original.resolve(strict=True)
                if not p.is_relative_to(root) or p.stat().st_size>350_000 or p.suffix.lower() not in SAFE_EXT:
                    raise PermissionError('Source changed after preview; abort.')
                content=p.read_bytes()
                actual_hash=hashlib.sha256(content).hexdigest()
                if actual_hash!=payload['hashes'][rel]:raise ValueError('Source changed since preview; no release generated.')
                manifest[rel]=actual_hash
                z.writestr(rel,content)
            z.writestr('SHA256_MANIFEST.json',json.dumps(manifest,indent=2))
        os.replace(tmp,target)
    finally:tmp.unlink(missing_ok=True)
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    receipt('release_created',metadata={'count':len(manifest)})
    return {'ok':True,'path':str(target),'sha256':digest,'file_count':len(manifest),'manifest':'SHA256_MANIFEST.json'}


def evidence_inspect(path, expected=''):
    selected=c.selected(path,max_bytes=1_500_000)
    actual=hashlib.sha256(selected.read_bytes()).hexdigest()
    return {'ok':True,'file':selected.name,'sha256':actual,'match':bool(expected and secrets.compare_digest(actual,expected.lower())),
            'bytes':selected.stat().st_size,'notice':'Cryptographic file evidence, not proof that narrative claims are true.'}


def incident_open(kind, summary):
    if kind not in ('crash','latency','permission','integration','test_failure'):raise ValueError('Unknown incident type.')
    ident=uuid.uuid4().hex
    with database() as db:db.execute('INSERT INTO incidents VALUES (?,?,?,?,?)',(ident,now(),kind,'open',summary[:500]))
    receipt('incident_opened')
    return {'ok':True,'id':ident,'advice':{'crash':'Check service health and Windows Event Viewer; restart only after saving work.',
        'latency':'Inspect memory/CPU and Ollama model size.','permission':'Review Quantum Guard and Prime policy rules.',
        'integration':'Verify offline/credentials and host settings.','test_failure':'Inspect the failing test and compare with the last known-good release.'}[kind]}


def incident_list():
    with database() as db:items=[dict(r) for r in db.execute('SELECT * FROM incidents ORDER BY at DESC LIMIT 80')]
    return {'ok':True,'items':items}


def incident_close(ident,confirmed):
    if confirmed is not True:raise PermissionError('Confirm incident resolution.')
    with database() as db:
        r=db.execute('UPDATE incidents SET status="resolved" WHERE id=? AND status="open"',(ident,))
        if not r.rowcount:raise ValueError('Open incident not found.')
    receipt('incident_closed');return {'ok':True}


def quality():
    with database() as db:
        rows=[dict(r) for r in db.execute('SELECT * FROM tests ORDER BY at DESC LIMIT 70')]
        incident_count=db.execute('SELECT count(*) FROM incidents WHERE status="open"').fetchone()[0]
    return {'ok':True,'test_runs':rows,'open_incidents':incident_count,
            'pass_rate_percent':round(sum(r['passed'] for r in rows)/max(1,sum(r['passed']+r['failed'] for r in rows))*100,1),
            'notice':'Recorded checks only, not evidence of all-hardware compatibility.'}


def secret_status():
    try:
        import keyring
        backend=keyring.get_keyring()
        # Fail closed if no secure backend is configured; plaintext or fallback is unacceptable.
        if 'fail' in backend.__class__.__name__.lower() or 'plaintext' in str(backend).lower():
            return {'ok':True,'available':False,'reason':'No supported OS credential vault.'}
        return {'ok':True,'available':True,'backend':type(backend).__name__,'notice':'Uses the OS credential manager; secrets are never returned to the UI.'}
    except Exception as boundary_error:
        logger.exception("OS credential vault probe failed; disabling access (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
        return {'ok':True,'available':False,'reason':'Install optional keyring with a secure OS keychain backend.'}


def secret_set(name,value,confirmed):
    check('credentials',confirmed)
    if not re.fullmatch('[a-zA-Z0-9_.-]{1,64}',name):raise ValueError('Secret name must be 1–64 letters, digits, dots, underscores or hyphens.')
    if not 1<=len(value)<=2000:raise ValueError('Secret must be 1–2000 characters.')
    status=secret_status()
    if not status['available']:raise RuntimeError(status['reason'])
    import keyring
    keyring.set_password('jarvis-omega-prime-v9',name,value)
    receipt('secret_saved')
    return {'ok':True,'name':name,'stored':True,'notice':'Value not returned.'}


def secret_delete(name,confirmed):
    check('credentials',confirmed)
    if not re.fullmatch('[a-zA-Z0-9_.-]{1,64}',name):raise ValueError('Invalid key name.')
    status=secret_status()
    if not status['available']:raise RuntimeError(status['reason'])
    import keyring
    try:keyring.delete_password('jarvis-omega-prime-v9',name)
    except keyring.errors.PasswordDeleteError:raise ValueError('Credential not present.')
    receipt('secret_deleted');return {'ok':True}


def system_status():
    return {'ok':True,'version':'9.0','diagnostics':q.diagnostics(), 'budget':budget_get(), 'policies':policy_list(),
            'secrets':secret_status(),'resource':resource_advice(),
            'limits':'Hardware-dependent UI, actual Electron fullscreen, remote services and installed models require Windows verification.'}
