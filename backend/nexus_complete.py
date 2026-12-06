"""JARVIS COMPLETE v17: opt-in scoped tools, with real state and explicit limits.

This module intentionally does not drive a browser, mouse, microphone or OS authentication.
The PIN gate applies only to v17 modifying operations. Earlier routes are NOT secured by it.
"""
from __future__ import annotations

import difflib
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import sys
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path, PureWindowsPath

from backend import nexus_stable
from backend.core.sqlite_connection import ClosingConnection

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
DB = DATA / 'nexus_complete.db'
BACKUPS = DATA / 'complete_rollback'
LOCK = threading.RLock()
TOKENS: dict[str, float] = {}
MAX_STEPS = 6
ALLOWED_KINDS = {'mkdir', 'write_text', 'copy_file', 'verify_file', 'read_excerpt'}
ALLOWED_EXT = {'.txt','.md','.py','.js','.ts','.css','.html','.json','.yaml','.yml','.csv','.xml','.toml'}
BLOCKED = {'data','node_modules','.git','.venv','secrets','credentials','private','__pycache__'}
PREFS = {'theme': {'cyan','purple','amber','ice'}, 'layout': {'mission','focus','operations'},
         'motion': {'normal','reduced'}, 'voice_mode': {'manual','wakeword'}}


def now(): return datetime.now(UTC).isoformat(timespec='seconds')


@contextmanager
def db():
    DATA.mkdir(parents=True,exist_ok=True)
    with LOCK:
        con = sqlite3.connect(DB, timeout=8)
        con.row_factory = sqlite3.Row
        try:
            con.execute('''CREATE TABLE IF NOT EXISTS tasks(
              id TEXT PRIMARY KEY, created TEXT, state TEXT, digest TEXT,
              steps TEXT, output TEXT, backup TEXT, error TEXT)''')
            con.execute('''CREATE TABLE IF NOT EXISTS auth(
              id INTEGER PRIMARY KEY CHECK(id=1), salt BLOB, digest BLOB,
              failures INTEGER DEFAULT 0, locked_until REAL DEFAULT 0)''')
            con.execute('CREATE TABLE IF NOT EXISTS preferences(key TEXT PRIMARY KEY, value TEXT)')
            con.execute('''CREATE TABLE IF NOT EXISTS events(
              id TEXT PRIMARY KEY,created TEXT,category TEXT,outcome TEXT)''')
            con.execute('''CREATE TABLE IF NOT EXISTS notifications(
              id TEXT PRIMARY KEY, created TEXT, title TEXT, message TEXT, seen INTEGER)''')
            con.commit()
            yield con
            con.commit()
        except BaseException:
            con.rollback()
            raise
        finally: con.close()


def event(category, outcome):
    with db() as c:
        c.execute('INSERT INTO events VALUES (?,?,?,?)',(uuid.uuid4().hex,now(),category[:32],outcome[:32]))
        c.execute('DELETE FROM events WHERE rowid NOT IN (SELECT rowid FROM events ORDER BY rowid DESC LIMIT 500)')


def auth_status():
    with db() as c:r=c.execute('SELECT failures,locked_until FROM auth WHERE id=1').fetchone()
    return {'enrolled':bool(r),'temporarily_locked':bool(r and r['locked_until']>time.time()),
            'windows_hello':'not_integrated', 'scope':'v17 modifying routes only; older APIs are not protected by this PIN'}


def enroll(passphrase, confirmed):
    if confirmed is not True:raise PermissionError('Confirm local PIN enrollment.')
    if not isinstance(passphrase,str) or len(passphrase)<12 or len(passphrase)>128:
        raise ValueError('Use a unique passphrase with at least 12 characters.')
    salt=secrets.token_bytes(16)
    derived=hashlib.scrypt(passphrase.encode(),salt=salt,n=2**14,r=8,p=1,dklen=32)
    with db() as c:
        if c.execute('SELECT 1 FROM auth WHERE id=1').fetchone():
            raise PermissionError('PIN already enrolled. Reset requires local manual recovery.')
        c.execute('INSERT INTO auth(id,salt,digest) VALUES (1,?,?)',(salt,derived))
    event('auth','enrolled')
    return {'ok':True,'message':'Local v17 passphrase enrolled. This is NOT Windows Hello or biometric authentication.'}


def authenticate(passphrase):
    if not isinstance(passphrase,str) or len(passphrase)>128:raise PermissionError('Invalid credentials.')
    with db() as c:
        r=c.execute('SELECT * FROM auth WHERE id=1').fetchone()
        if not r:raise PermissionError('Enroll a local v17 passphrase first.')
        if r['locked_until']>time.time():raise PermissionError('Locked following repeated failures. Try later.')
        derived=hashlib.scrypt(passphrase.encode(),salt=r['salt'],n=2**14,r=8,p=1,dklen=32)
        good=hmac.compare_digest(r['digest'],derived)
        if not good:
            errors=r['failures']+1
            c.execute('UPDATE auth SET failures=?,locked_until=? WHERE id=1',
                      (errors, time.time()+300 if errors>=5 else 0))
        else:c.execute('UPDATE auth SET failures=0,locked_until=0 WHERE id=1')
    if not good:
        event('auth','denied')
        raise PermissionError('Invalid credentials.')
    token=secrets.token_urlsafe(36)
    TOKENS[token]=time.monotonic()+600
    event('auth','session_issued')
    return {'ok':True,'token':token,'expires_in_seconds':600,'notice':'Short-lived in-memory v17 session. Never place this token in URLs.'}


def need_session(token):
    if nexus_stable.guard_flags()['safe_mode']:
        raise PermissionError('Safe mode blocks changes.')
    expire=TOKENS.get(token or '',0)
    if expire<time.monotonic():
        TOKENS.pop(token or '',None)
        raise PermissionError('Unlock v17 first. Session expired or missing.')


def logout(token):
    TOKENS.pop(token or '',None)
    return {'ok':True}


def workspace_root():
    raw=os.environ.get('JARVIS_WORKSPACE')
    base=Path(raw).expanduser() if raw else ROOT/'workspace'
    base.mkdir(parents=True,exist_ok=True)
    if base.is_symlink():raise PermissionError('Workspace root cannot be a symlink.')
    return base.resolve(strict=True)


def safe_path(relative, *, may_not_exist=False, directory=False):
    if not isinstance(relative,str) or not relative or len(relative)>300 or '\\' in relative or '\x00' in relative:
        raise ValueError('Provide a short workspace-relative path using / separators.')
    if PureWindowsPath(relative).is_absolute() or re.match(r'^[A-Za-z]:',relative):
        raise PermissionError('Absolute paths are not permitted.')
    parts=Path(relative).parts
    if len(parts)>12 or any(not p or p in {'.','..'} or p.startswith('.') or p.lower() in BLOCKED or ':' in p for p in parts):
        raise PermissionError('Hidden, private and traversal paths are blocked.')
    if any(p.lower().endswith(('.pem','.key','.pfx','.p12','.env','.sqlite','.db')) for p in parts):
        raise PermissionError('Credential and runtime database files are blocked.')
    base=workspace_root()
    path=base.joinpath(*parts)
    # Prevent existing symlink parents; unlike basic Path.resolve check this also
    # rejects symlinks pointing *within* the workspace.
    parent=base
    for seg in parts:
        parent=parent/seg
        if parent.is_symlink():raise PermissionError('Symlink paths are blocked.')
    candidate=path.resolve(strict=not may_not_exist)
    if not candidate.is_relative_to(base) or candidate==base:
        raise PermissionError('Path is outside the approved workspace.')
    if not directory and path.suffix.lower() not in ALLOWED_EXT:
        raise PermissionError('This file type is not approved for v17 edits.')
    if not may_not_exist and (not path.is_dir() if directory else not path.is_file()):
        raise ValueError('Target is not the expected file/folder.')
    return path


def sha(data: bytes):return hashlib.sha256(data).hexdigest()


def validate_steps(steps):
    if not isinstance(steps,list) or not 1<=len(steps)<=MAX_STEPS:
        raise ValueError('Choose 1–6 workflow steps.')
    result=[]
    for s in steps:
        if not isinstance(s,dict) or s.get('kind') not in ALLOWED_KINDS:
            raise ValueError('Unknown operation; shell execution is not supported.')
        kind=s['kind']; path=s.get('path');
        if not isinstance(path,str):raise TypeError('Every step needs a workspace-relative path.')
        p=safe_path(path,may_not_exist=kind in {'mkdir','write_text','copy_file'},directory=kind=='mkdir')
        if kind=='mkdir' and p.exists() and not p.is_dir():raise ValueError('Directory conflicts with existing file.')
        if kind=='write_text':
            content=s.get('content')
            if not isinstance(content,str) or len(content)>100_000:raise ValueError('Text must be at most 100,000 characters.')
            if p.exists() and (not p.is_file() or p.stat().st_size>1_000_000):raise ValueError('Cannot overwrite this file.')
            result.append({'kind':kind,'path':path,'content':content})
        elif kind=='copy_file':
            src=s.get('source'); src_path=safe_path(src)
            if src_path.stat().st_size>1_000_000:raise ValueError('Source too large.')
            if p.exists() and (not p.is_file() or p.stat().st_size>1_000_000):raise ValueError('Destination is not editable.')
            result.append({'kind':kind,'path':path,'source':src})
        else:result.append({'kind':kind,'path':path})
    return result


def _diff(steps):
    previews=[]
    for s in steps:
        kind=s['kind'];p=safe_path(s['path'],may_not_exist=kind in {'mkdir','write_text','copy_file'},directory=kind=='mkdir')
        if kind=='write_text':
            old=p.read_text('utf-8',errors='replace') if p.exists() else ''
            d=list(difflib.unified_diff(old.splitlines(),s['content'].splitlines(),fromfile='before',tofile='proposed',lineterm=''))
            previews.append({'kind':kind,'path':s['path'],'diff':'\n'.join(d[:100])[:6500],'previous_hash':sha(old.encode()) if p.exists() else None})
        elif kind=='copy_file':previews.append({'kind':kind,'path':s['path'],'source':s['source'],'will_replace':p.exists()})
        else:previews.append({'kind':kind,'path':s['path']})
    return previews


def _preconditions(steps):
    states=[]
    for s in steps:
        kind=s['kind']
        p=safe_path(s['path'],may_not_exist=kind in {'mkdir','write_text','copy_file'},directory=kind=='mkdir')
        state={'path':s['path'],'exists':p.exists()}
        if p.is_file():state['sha256']=sha(p.read_bytes())
        if kind=='copy_file':
            src=safe_path(s['source'])
            state['source_sha256']=sha(src.read_bytes())
        states.append(state)
    return states


def preview_mission(steps):
    if nexus_stable.guard_flags()['safe_mode']:raise PermissionError('Safe mode blocks mission creation.')
    clean=validate_steps(steps)
    payload={'steps':clean,'preconditions':_preconditions(clean)}
    raw=json.dumps(payload,sort_keys=True,separators=(',',':'),ensure_ascii=False)
    digest=sha(raw.encode())
    mission_id=uuid.uuid4().hex
    with db() as c:
        c.execute('INSERT INTO tasks VALUES (?,?,?,?,?,?,?,?)',
                  (mission_id,now(),'awaiting_approval',digest,raw,'[]','{}',''))
    event('mission','previewed')
    return {'ok':True,'id':mission_id,'sha256':digest,'state':'awaiting_approval',
            'steps':_diff(clean),'notice':'Review every proposed modification. A v17 session and explicit confirmation are required.'}


def list_missions():
    with db() as c:
        rows=c.execute('SELECT id,created,state,digest,error FROM tasks ORDER BY created DESC LIMIT 70').fetchall()
    return {'ok':True,'items':[dict(r) for r in rows]}


def _safe_temp_write(p,blob):
    p.parent.mkdir(parents=True,exist_ok=True)
    temporary=p.parent/('.jarvis_complete_'+secrets.token_hex(8)+'.tmp')
    try:
        with temporary.open('xb') as f:f.write(blob)
        os.replace(temporary,p)
    finally:temporary.unlink(missing_ok=True)


def execute_mission(mission_id,digest,confirmed=False):
    if not confirmed:raise PermissionError('Explicit confirmation required.')
    if not re.fullmatch(r'[a-f0-9]{32}',mission_id or ''):raise ValueError('Invalid mission ID.')
    with LOCK:
        with db() as c:
            row=c.execute('SELECT * FROM tasks WHERE id=?',(mission_id,)).fetchone()
            if not row:raise FileNotFoundError('Mission not found.')
            if row['state']!='awaiting_approval':raise PermissionError('Mission already executed or no longer pending.')
            if not isinstance(digest,str) or not hmac.compare_digest(digest,row['digest']):
                raise PermissionError('The reviewed plan digest does not match.')
            payload=json.loads(row['steps']);steps=payload['steps']
            # Refuse a stale preview when files changed or copy sources moved.
            validate_steps(steps)
            if _preconditions(steps)!=payload['preconditions']:
                raise PermissionError('Workspace files changed after preview. Review a fresh plan.')
            c.execute('UPDATE tasks SET state=? WHERE id=?',('running',mission_id))
        backup_dir=BACKUPS/mission_id
        backup_dir.mkdir(parents=True,exist_ok=True)
        undo=[]; results=[]
        try:
            for index,s in enumerate(steps):
                kind=s['kind'];p=safe_path(s['path'],may_not_exist=kind in {'mkdir','write_text','copy_file'},directory=kind=='mkdir')
                if kind in {'mkdir','write_text','copy_file'}:
                    if not p.parent.exists():raise ValueError('Parent folder must exist. Add a mkdir step first.')
                    if p.exists() and p.is_file():
                        prior=p.read_bytes()
                        if len(prior)>1_000_000:raise ValueError('File too large for rollback.')
                        (backup_dir/f'{index}.bak').write_bytes(prior)
                        undo.append({'kind':'file','path':s['path'],'backup':f'{index}.bak','original_sha':sha(prior)})
                    elif p.exists() and p.is_dir() and kind=='mkdir':
                        undo.append({'kind':'noop','path':s['path']})
                    else:undo.append({'kind':'created','path':s['path']})
                if kind=='mkdir':p.mkdir(parents=False,exist_ok=True)
                elif kind=='write_text':_safe_temp_write(p,s['content'].encode('utf-8'))
                elif kind=='copy_file':
                    blob=safe_path(s['source']).read_bytes()
                    _safe_temp_write(p,blob)
                elif kind in ('verify_file','read_excerpt') and p.stat().st_size>1_000_000:
                    raise ValueError('File too large.')
                result={'step':index+1,'kind':kind,'status':'verified','path':s['path']}
                if p.is_file():result['sha256']=sha(p.read_bytes())
                if kind=='read_excerpt':result['excerpt']=p.read_text('utf8',errors='replace')[:500]
                results.append(result)
            manifest={'steps':undo,'result_hashes':{r['path']:r['sha256'] for r in results if 'sha256' in r}}
            with db() as c:c.execute('UPDATE tasks SET state=?,output=?,backup=?,error=? WHERE id=?',
                                      ('verified',json.dumps(results),json.dumps(manifest),'',mission_id))
            event('mission','verified')
            return {'ok':True,'id':mission_id,'state':'verified','steps':results,'rollback_available':bool(undo)}
        except BaseException as exc:
            _undo(undo,backup_dir,verify_current=False)
            with db() as c:c.execute('UPDATE tasks SET state=?,output=?,backup=?,error=? WHERE id=?',
                                     ('failed_rolled_back',json.dumps(results),'{}',type(exc).__name__,mission_id))
            event('mission','rolled_back_on_error')
            raise


def _undo(undo,backup_dir,verify_current):
    # reverse order, so a mkdir is only removed after its files are restored/removed
    for item in reversed(undo):
        kind=item['kind'];p=safe_path(item['path'],may_not_exist=True,directory=kind=='created' and not Path(item['path']).suffix)
        if kind=='file':
            old=(backup_dir/item['backup']).read_bytes()
            if sha(old)!=item['original_sha']:raise ValueError('Rollback backup corrupted.')
            _safe_temp_write(p,old)
        elif kind=='created' and p.is_file():p.unlink()
        elif kind=='created' and p.is_dir():p.rmdir()


def rollback_mission(mission_id,confirmed=False):
    if not confirmed:raise PermissionError('Confirm rollback after reviewing changes.')
    with LOCK:
        with db() as c:
            r=c.execute('SELECT * FROM tasks WHERE id=?',(mission_id,)).fetchone()
            if not r or r['state']!='verified':raise PermissionError('Only a completed, non-rolled-back mission can be restored.')
            manifest=json.loads(r['backup'])
            for name,digest in manifest['result_hashes'].items():
                p=safe_path(name,may_not_exist=True)
                if not p.is_file() or sha(p.read_bytes())!=digest:
                    raise PermissionError('A file changed after execution. Refusing to overwrite it during rollback.')
            # Refuse removing a newly created directory that now contains user files.
            created={safe_path(i['path'],may_not_exist=True,directory=bool(i['kind']=='created' and not Path(i['path']).suffix)) for i in manifest['steps'] if i['kind']=='created'}
            for folder in created:
                if folder.is_dir() and any(child not in created for child in folder.iterdir()):
                    raise PermissionError('A directory now contains new files. Refusing rollback.')
            for item in manifest['steps']:
                if item['kind']=='file':
                    p=BACKUPS/mission_id/item['backup']
                    if not p.is_file() or sha(p.read_bytes())!=item['original_sha']:
                        raise PermissionError('Rollback backup is missing or has changed.')
            _undo(manifest['steps'],BACKUPS/mission_id,verify_current=True)
            c.execute('UPDATE tasks SET state=? WHERE id=?',('rolled_back',mission_id))
        event('mission','user_rollback')
    return {'ok':True,'id':mission_id,'state':'rolled_back'}


def memory_search(query,limit=20):
    clean=(query or '').strip()
    if not 2<=len(clean)<=120:raise ValueError('Search requires 2–120 characters.')
    limit=max(1,min(int(limit),40))
    like='%'+clean.replace('\\','\\\\').replace('%','\\%').replace('_','\\_')+'%'
    out=[]
    path=ROOT/'data'/'jarvis_memory.db'
    if path.is_file():
        with sqlite3.connect(path.as_uri()+'?mode=ro',uri=True,timeout=4,factory=ClosingConnection) as c:
            queries=(
                ('memory',"SELECT content FROM memories WHERE content LIKE ? ESCAPE '\\' LIMIT ?"),
                ('conversation',"SELECT content FROM conversation_turns WHERE content LIKE ? ESCAPE '\\' LIMIT ?"),
            )
            for kind,sql in queries:
                try:
                    rows=c.execute(sql,(like,limit)).fetchall()
                    out.extend({'source':kind,'excerpt':x[0][:320]} for x in rows)
                except sqlite3.Error:
                    # Older optional tables may be missing; keep other sources searchable.
                    continue
    epath=ROOT/'data'/'eclipse.db'
    if epath.is_file():
        with sqlite3.connect(epath.as_uri()+'?mode=ro',uri=True,timeout=4,factory=ClosingConnection) as c:
            try:
                for part,content in c.execute("SELECT compartment,content FROM memories WHERE content LIKE ? ESCAPE '\\' LIMIT ?",(like,limit)):
                    out.append({'source':'compartment:'+part,'excerpt':content[:320]})
            except sqlite3.Error:
                # An older compartment schema may not be present.
                return {'ok':True,'items':out[:limit],'source_count':len({x['source'] for x in out}),
                        'notice':'Local memory search; optional compartment database unavailable.'}
    return {'ok':True,'items':out[:limit],'source_count':len({x['source'] for x in out}),
            'notice':'Searches local memory and conversation text; no files or network accessed.'}

def save_preference(key,value):
    if key not in PREFS or value not in PREFS[key]:raise ValueError('Unsupported preference or value.')
    with db() as c:c.execute('INSERT OR REPLACE INTO preferences VALUES (?,?)',(key,value))
    event('preference','updated')
    return {'ok':True,'key':key,'value':value}


def preferences():
    with db() as c:items={r['key']:r['value'] for r in c.execute('SELECT key,value FROM preferences')}
    return {'ok':True,'settings':{k:items.get(k, next(iter(sorted(v)))) for k,v in PREFS.items()},'allowed':{k:sorted(v) for k,v in PREFS.items()}}


def notifications(limit=30):
    with db() as c:rows=c.execute('SELECT id,created,title,message,seen FROM notifications ORDER BY created DESC LIMIT ?',(max(1,min(limit,100)),)).fetchall()
    return {'ok':True,'items':[dict(x) for x in rows],'local_only':True,'notice':'Phone push delivery is not configured.'}


def notify(title,message):
    if not isinstance(title,str) or not isinstance(message,str) or not 1<=len(title)<=100 or not 1<=len(message)<=500:
        raise ValueError('Notification title or message is invalid.')
    ident=uuid.uuid4().hex
    with db() as c:c.execute('INSERT INTO notifications VALUES (?,?,?,?,0)',(ident,now(),title,message))
    event('notification','queued')
    return {'ok':True,'id':ident,'delivery':'local_inbox_only'}


def activity(limit=60):
    with db() as c:rows=c.execute('SELECT created,category,outcome FROM events ORDER BY created DESC LIMIT ?',(max(1,min(limit,100)),)).fetchall()
    return {'ok':True,'events':[dict(x) for x in rows],'metadata_only':True}


def readiness():
    stable=nexus_stable.health(include_models=True)
    auth=auth_status()
    checks=[
        {'id':'python_api','state':'detected','detail':'Backend imported; this does not prove all routes work.'},
        {'id':'local_password_gate','state':'configured' if auth['enrolled'] else 'needs_setup','detail':'Local v17 PIN only. Not Windows Hello.'},
        {'id':'windows_hello','state':'not_implemented','detail':'Windows Hello platform authentication has not been integrated.'},
        {'id':'automatic_full_sync','state':'partial','detail':'v15.3 encrypted memory+settings snapshots and manual approved merge; not every database.'},
        {'id':'agent_execution','state':'available_with_approval','detail':'Scoped file create/edit/copy, verification and rollback only; no arbitrary OS/browser commands.'},
        {'id':'windows_installer','state':'requires_windows','detail':'Inno Setup recipe. Not a self-contained installer; Windows build unverified.'},
        {'id':'signed_update','state':'available_with_key','detail':'Ed25519 verification and hash checks; installation remains manual.'},
        {'id':'phone_notifications','state':'partial','detail':'Local inbox ready; live push on a paired phone requires an external integration.'},
        {'id':'microphone_camera','state':'hardware_unverified','detail':'Hardware tests must be run with your consent on Windows.'},
        {'id':'app_recovery','state':'partial','detail':'Optional Python watchdog; frontend and third-party apps not fully recovered.'},
    ]
    return {'ok':True,'release':'17.0-development','checked_at':now(),'checks':checks,
            'dependency_probes':stable['features'],'resources':stable['resources'],'local_models':stable['models'],
            'safe_mode':stable['safe_mode'], 'airgap':stable['airgap'],
            'warning':'Detection is not equivalent to successful real-device testing.'}


def _update_file(relative,extensions):
    # Validates public signed-update inputs independently of editable text allowlist.
    if not isinstance(relative,str) or len(relative)>300 or not relative or '\\' in relative or '\x00' in relative:
        raise ValueError('Use an existing workspace-relative update file.')
    parts=Path(relative).parts
    if (PureWindowsPath(relative).is_absolute() or re.match(r'^[A-Za-z]:',relative)
        or any(x in {'.','..'} or x.startswith('.') or x.lower() in BLOCKED for x in parts)):
        raise PermissionError('Invalid update file path.')
    p=workspace_root().joinpath(*parts)
    if any(x.is_symlink() for x in [p,*p.parents]):raise PermissionError('Symlink update path not allowed.')
    if not p.is_file() or not p.resolve().is_relative_to(workspace_root()) or p.suffix.lower() not in extensions:
        raise ValueError('Invalid update file type or location.')
    if p.stat().st_size>180_000_000:raise ValueError('File exceeds update limit.')
    return p


def verify_signed_update(manifest,archive,public_key):
    """Verify a signed update *without installing* or running the archive.

    Manifest must contain: version, sha256, filename, signature (base64).
    Signature covers canonical JSON of version,sha256,filename with domain separation.
    Public key PEM must be supplied separately and pinned by the user.
    """
    import base64

    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    from cryptography.hazmat.primitives.serialization import load_pem_public_key
    target=_update_file(archive,{'.zip'})
    if target.stat().st_size>180_000_000:raise ValueError('Archive too large.')
    signed=_update_file(manifest,{'.json'})
    keyfile=_update_file(public_key,{'.pub','.pem'})
    obj=json.loads(signed.read_text(encoding='utf8'))
    if not isinstance(obj,dict) or not all(k in obj for k in ('version','sha256','filename','signature')):
        raise ValueError('Missing or malformed signed manifest fields.')
    fields={k:obj[k] for k in ('version','sha256','filename')}
    if not all(isinstance(v,str) for v in fields.values()):raise ValueError('Invalid manifest fields.')
    if target.name!=fields['filename']:raise ValueError('Archive name differs from the signed manifest.')
    if not re.fullmatch('[a-f0-9]{64}',fields['sha256']):raise ValueError('Invalid checksum.')
    with target.open('rb') as f:
        digest=hashlib.file_digest(f,'sha256').hexdigest() if sys.version_info>=(3,11) else sha(f.read())
    if not hmac.compare_digest(digest,fields['sha256']):raise PermissionError('Update hash does not match.')
    key=load_pem_public_key(keyfile.read_bytes())
    if not isinstance(key,Ed25519PublicKey):raise TypeError('Only Ed25519 public keys are supported.')
    canonical=json.dumps(fields,sort_keys=True,separators=(',',':')).encode()
    try:key.verify(base64.b64decode(obj['signature'],validate=True),b'JARVIS-COMPLETE-UPDATE-V17\n'+canonical)
    except Exception as exc:raise PermissionError('Update signature verification failed.') from exc
    event('update','signature_valid')
    return {'ok':True,'status':'verified_not_installed','version':fields['version'],'sha256':digest,
            'notice':'Nothing was installed. Use only an out-of-band trusted public key.'}
