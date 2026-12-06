"""JARVIS Stable Edition: truthful feature probes, read-only supervised missions and receipts.

Security scope: local development service, NOT OS-user authentication. All task
steps are restricted to allowlisted read-only operations. No arbitrary shell,
code execution, browser submission, camera, microphone or network device action.
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
import logging
import os
import platform
import shutil
import sqlite3
import threading
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / 'data'
DB = DATA / 'nexus_stable.db'
_LOCK = threading.RLock()
STEPS = {'health_check', 'model_check', 'workspace_scan', 'file_hash', 'read_excerpt', 'resource_check'}
MAX_STEPS = 8
MAX_TASKS = 200


def now() -> str:
    return datetime.now(UTC).isoformat(timespec='seconds')


@contextmanager
def db():
    DATA.mkdir(parents=True, exist_ok=True)
    with _LOCK:
        conn = sqlite3.connect(DB, timeout=10)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute('''CREATE TABLE IF NOT EXISTS missions(
              id TEXT PRIMARY KEY, created TEXT, updated TEXT, state TEXT,
              digest TEXT, steps TEXT, results TEXT, error TEXT)''')
            conn.execute('''CREATE TABLE IF NOT EXISTS receipts(
              id TEXT PRIMARY KEY, created TEXT, mission TEXT, operation TEXT, outcome TEXT)''')
            conn.commit()
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()


def receipt(mission: str, operation: str, outcome: str):
    # Deliberately omit file names, user text, environment settings and credentials.
    with db() as c:
        c.execute('INSERT INTO receipts VALUES (?,?,?,?,?)',
                  (uuid.uuid4().hex, now(), mission[:36], operation[:45], outcome[:50]))
        c.execute('''DELETE FROM receipts WHERE id NOT IN
          (SELECT id FROM receipts ORDER BY created DESC, rowid DESC LIMIT 250)''')


def receipts(limit=40):
    with db() as c:
        rows = c.execute('SELECT created,mission,operation,outcome FROM receipts ORDER BY created DESC,rowid DESC LIMIT ?',
                         (min(max(int(limit), 1), 100),)).fetchall()
    return {'ok': True, 'items': [dict(r) for r in rows], 'metadata_only': True}




def guard_flags():
    """Read existing TITAN safety settings without importing desktop hardware modules."""
    settings = {'safe_mode': False, 'airgap': False}
    path = DATA / 'nexus_titan.db'
    if not path.is_file(): return settings
    try:
        # Read only: health checks must never create or mutate the old database.
        conn = sqlite3.connect('file:' + str(path) + '?mode=ro', uri=True, timeout=2)
        try:
            for key in settings:
                row = conn.execute('SELECT val FROM config WHERE key=?', (key,)).fetchone()
                settings[key] = bool(row and row[0] == '1')
        finally:conn.close()
    except sqlite3.Error:
        # If safety policy cannot be inspected, the safe choice is to deny actions.
        return {'safe_mode': True, 'airgap': True}
    return settings

def _probe(name: str, installed: bool, explanation: str, category='local') -> dict:
    return {'id': name, 'state': 'detected' if installed else 'unavailable',
            'detail': explanation, 'category': category}


def _module(name):
    try: return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError, AttributeError): return False


def model_probe():
    """One loopback request, no AI prompt and no remote host."""
    if guard_flags()['airgap']:
        return {'connected':False,'models':[],'detail':'TITAN airgap mode: network probe skipped.'}
    try:
        from backend.core.loopback import get_local
        data = json.loads(get_local(11434, "/api/tags", 1.25, 250_000))
        if not isinstance(data, dict) or not isinstance(data.get("models", []), list):
            raise TypeError("Invalid Ollama model inventory")
        models = [m.get('name','') for m in data.get('models',[]) if isinstance(m,dict)]
        return {'connected': True, 'models': models[:30], 'detail':'Ollama API responded on local loopback; inference was not tested.'}
    except (OSError, ValueError, TypeError):
        return {'connected': False, 'models': [], 'detail':'No Ollama response on 127.0.0.1:11434.'}


def resource_probe():
    if not _module('psutil'):
        return {'available': False, 'detail':'Install psutil for CPU, memory and battery measurements.'}
    import psutil
    mem=psutil.virtual_memory()
    cpu=psutil.cpu_percent(interval=0.05)
    try: battery=psutil.sensors_battery()
    except (FileNotFoundError,PermissionError,OSError):battery=None
    return {'available': True,'cpu_percent':cpu, 'ram_percent':round(mem.percent,1),
            'ram_available_gb':round(mem.available/(1024**3),2),
            'battery_percent': None if battery is None else battery.percent,
            'on_ac_power': None if battery is None else bool(battery.power_plugged),
            'source':'local psutil snapshot (CPU sampling is approximate)'}


def health(include_models=True):
    flags=guard_flags()
    win=platform.system()=='Windows'
    model_path=ROOT/'models'/'vosk-model-small-en-us-0.15'
    items=[
      _probe('python_backend', True, f'Python {platform.python_version()}; route available.'),
      _probe('voice_model_files', model_path.is_dir() and (model_path/'am').is_dir(),
             'Vosk model files present; microphone input not tested.', 'voice'),
      _probe('speech_recognition_library', _module('vosk'), 'Vosk Python library importable; speech transcription not tested.', 'voice'),
      _probe('microphone_library', _module('sounddevice'), 'sounddevice installed; device availability and permission not tested.', 'voice'),
      _probe('vision_library', _module('cv2'), 'OpenCV available; camera permission and accuracy not tested.', 'vision'),
      _probe('gesture_library', _module('mediapipe'), 'MediaPipe importable; hand tracking not tested.', 'vision'),
      _probe('desktop_automation', win and _module('pyautogui'),
             'Windows and pyautogui detected; actual desktop actions require user review.', 'windows'),
      _probe('windows_accessibility', win and _module('uiautomation'),
             'Optional Windows UI Automation package detected; no app has been controlled.', 'windows'),
      _probe('os_credential_store', win and _module('keyring'),
             'Windows and keyring library detected; Windows Hello authentication NOT implemented.', 'security'),
      _probe('docker_runtime', bool(shutil.which('docker')),
             'Docker command found; container isolation has not been executed or verified.', 'developer'),
      _probe('playwright_library', _module('playwright'),
             'Playwright Python library detected; browser installation and actions not verified.', 'developer'),
      _probe('app_packager', bool(shutil.which('iscc')) if win else False,
             'Inno Setup command detected; installer build requires Windows testing.', 'windows'),
    ]
    if include_models:
        m=model_probe()
        items.append(_probe('ollama_service', m['connected'], m['detail'],'ai'))
    else: m={'connected':False,'models':[],'detail':'Not probed.'}
    test_report=ROOT/'VALIDATION_STABLE_RUNTIME.json'
    regression={'state':'not_run_here','note':'Run RUN_STABLE_VALIDATION.bat on Windows for an actual device test.'}
    if test_report.is_file():
        try:
            report=json.loads(test_report.read_text(encoding='utf8'))
            regression={'state': report.get('status','unknown'),'note':'Offline automated tests; not a hardware certification.',
                        'checks':report.get('checks',[])}
        except (OSError,ValueError):pass
    resource=resource_probe()
    if resource.get('available'):
        r=resource
        conserve=r['ram_percent']>=87 or r['cpu_percent']>=90 or (r['battery_percent'] is not None and r['battery_percent']<25 and not r['on_ac_power'])
    else:conserve=False
    return {'ok':True,'version':'16.0-stable','timestamp':now(),'platform':platform.platform(),
            'features':items,'models':m,'resources':resource,'conserve_motion_recommended':conserve,
            'safe_mode':flags['safe_mode'],'airgap':flags['airgap'],
            'regression':regression,'caution':'Dependency detection is NOT proof of Windows hardware functionality, security or successful AI inference.'}


def command_route(text: str):
    """Explain a supported action; never secretly perform it."""
    normalized=' '.join(text.lower().split())[:400]
    if not normalized: raise ValueError('Enter a command.')
    rules=(
      (('test','diagnostic','check status','health'), 'stable', 'Run dependency and feature health checks.'),
      (('remember','memory','knowledge'), 'memory','Open memory vault and review selected records.'),
      (('remind','schedule','plan'), 'productivity','Use saved reminders and review-before-run schedules.'),
      (('write code','debug','bug','program','coding'), 'intelligence','Use coding and document analysis tools.'),
      (('camera','screen','image','vision'), 'vision','Review camera or screen permission before use.'),
      (('backup','synchroniz','sync'), 'completion','Use encrypted export, review and approved import.'),
      (('website','browser','search web'), 'nebula-tools','Review a bounded browser workflow.'),
      (('agent','workflow','automation'), 'omega','Create a reviewable workflow blueprint.'),
      (('help','feature'), 'showcase','Search the complete Feature Atlas.'),
    )
    for keywords,view,note in rules:
        if any(x in normalized for x in keywords):
            return {'ok':True,'kind':'navigate','view':view,'note':note,'executed':False,'requires_review':True}
    return {'ok':True,'kind':'chat','view':'chat','note':'Ask the existing JARVIS chat assistant. Offline tools cannot generate unrestricted AI answers.',
            'executed':False,'requires_review':False}


def offline_help(question: str):
    route=command_route(question)
    return {'ok':True,'mode':'deterministic_offline_router','response':route['note'],
            'next_view':route['view'],'generated_by_llm':False,
            'notice':'This is a local menu suggestion, not an AI-generated answer.'}


def _allowed_root():
    custom=os.getenv('JARVIS_WORKSPACE','').strip()
    if not custom: return ROOT.resolve()
    p=Path(custom).expanduser().resolve(strict=True)
    if not p.is_dir(): raise ValueError('JARVIS_WORKSPACE must name an existing folder.')
    return p


def workspace_path(relative: str, *, file_required=False):
    root=_allowed_root()
    if not isinstance(relative,str) or len(relative)>700 or not relative.strip():
        raise ValueError('Enter a path relative to your JARVIS workspace.')
    q=Path(relative)
    if q.is_absolute() or '..' in q.parts or any(p.startswith('.') for p in q.parts) or any(p.lower() in {'data','node_modules','.venv','secrets','credentials'} for p in q.parts):
        raise PermissionError('Absolute paths, traversal, hidden, runtime and secret folders are blocked.')
    candidate=root.joinpath(q)
    if candidate.is_symlink():raise PermissionError('Symbolic links are not permitted.')
    blocked_names={'jarvis.env','credentials.json','secrets.json','token.json','id_rsa','id_ed25519'}
    if any(part.lower() in blocked_names or part.lower().endswith(('.pem','.pfx','.key','.p12')) for part in q.parts):
        raise PermissionError('Credential and private-key paths cannot be inspected.')
    resolved=candidate.resolve(strict=True)
    if not (resolved==root or root in resolved.parents):raise PermissionError('Path outside authorized workspace.')
    if any(part in {'data','node_modules','.venv'} or part.startswith('.') for part in resolved.relative_to(root).parts):
        raise PermissionError('Runtime and hidden paths cannot be inspected.')
    if file_required:
        if not resolved.is_file() or resolved.stat().st_size>1_000_000:
            raise ValueError('File must exist and be at most 1 MB.')
    elif not resolved.is_dir():raise ValueError('Folder does not exist.')
    return resolved


def validate_steps(steps):
    if not isinstance(steps,list) or not 1<=len(steps)<=MAX_STEPS:
        raise ValueError('Choose 1–8 supported steps.')
    clean=[]
    for step in steps:
        if not isinstance(step,dict) or step.get('kind') not in STEPS:
            raise ValueError('Only explicitly allowlisted, read-only steps are supported.')
        kind=step['kind'];p=step.get('path','')
        if kind in {'workspace_scan','file_hash','read_excerpt'}:
            if not isinstance(p,str) or len(p)>700 or not p.strip():raise ValueError('File operations require a workspace-relative path.')
            workspace_path(p,file_required=(kind != 'workspace_scan'))
        else:p=''
        clean.append({'kind':kind,'path':p})
    return clean


def create_mission(steps):
    if guard_flags()['safe_mode']:raise PermissionError('Safe mode blocks new missions.')
    steps=validate_steps(steps)
    raw=json.dumps(steps,sort_keys=True,separators=(',',':'))
    digest=hashlib.sha256(raw.encode()).hexdigest()
    id_=uuid.uuid4().hex
    with db() as c:
        c.execute('INSERT INTO missions VALUES (?,?,?,?,?,?,?,?)',
                  (id_,now(),now(),'awaiting_review',digest,raw,'[]',''))
        c.execute('''DELETE FROM missions WHERE id NOT IN
          (SELECT id FROM missions ORDER BY created DESC LIMIT ?)''',(MAX_TASKS,))
    receipt(id_,'mission_preview','awaiting_review')
    return {'ok':True,'id':id_,'state':'awaiting_review','steps':steps,'sha256':digest,
            'scope':'read-only and local; no shell, hardware, network write or file modifications'}


def mission(id_):
    with db() as c:row=c.execute('SELECT * FROM missions WHERE id=?',(id_,)).fetchone()
    if row is None:raise FileNotFoundError('Mission not found.')
    return {'ok':True,'id':row['id'],'created':row['created'],'updated':row['updated'],
            'state':row['state'],'sha256':row['digest'],'steps':json.loads(row['steps']),
            'results':json.loads(row['results']),'error':row['error']}


def list_missions():
    with db() as c:rows=c.execute('SELECT id,state,created,updated FROM missions ORDER BY updated DESC LIMIT 40').fetchall()
    return {'ok':True,'items':[dict(row) for row in rows]}


def _execute_step(step):
    kind=step['kind']
    if kind=='health_check':
        h=health(include_models=False)
        return {'platform':h['platform'],'dependency_checks':len(h['features']),
                'detected':sum(f['state']=='detected' for f in h['features'])}
    if kind=='model_check':return model_probe()
    if kind=='resource_check':return resource_probe()
    if kind=='workspace_scan':
        p=workspace_path(step['path']);items=[]
        for child in sorted(p.iterdir(),key=lambda x:x.name.lower()):
            if child.name.startswith('.') or child.name.lower() in {'data','node_modules','.venv'} or child.is_symlink():continue
            items.append({'name':child.name[:90],'kind':'folder' if child.is_dir() else 'file'})
            if len(items)>=30:break
        return {'entries':items,'truncated':len(items)>=30}
    if kind=='file_hash':
        p=workspace_path(step['path'],file_required=True)
        return {'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'bytes':p.stat().st_size}
    if kind=='read_excerpt':
        p=workspace_path(step['path'],file_required=True)
        if p.suffix.lower() not in {'.md','.txt','.py','.js','.ts','.json','.html','.css','.csv'}:
            raise PermissionError('Only selected non-binary source and text formats can be read.')
        return {'excerpt':p.read_text(encoding='utf8',errors='replace')[:1500],
                'truncated':p.stat().st_size>1500}
    raise ValueError('Unrecognized step.')


def execute_mission(id_,digest,confirmed=False):
    if not confirmed:raise PermissionError('Review the mission and confirm once before running.')
    if guard_flags()['safe_mode']:raise PermissionError('Safe mode blocks execution.')
    # Reserve mission synchronously so duplicate requests cannot start it twice.
    with db() as c:
        row=c.execute('SELECT * FROM missions WHERE id=?',(id_,)).fetchone()
        if row is None:raise FileNotFoundError('Mission not found.')
        if row['state']!='awaiting_review':raise PermissionError('Mission already executed or locked. Create a new review.')
        if row['digest']!=digest:raise PermissionError('Mission digest differs from the reviewed plan.')
        steps=json.loads(row['steps'])
        validate_steps(steps)   # Workspace permissions may have changed.
        c.execute('UPDATE missions SET state=?,updated=? WHERE id=?',('running',now(),id_))
    receipt(id_,'mission_execute','approved')
    completed=[]
    try:
        for i,step in enumerate(steps):
            result=_execute_step(step)
            completed.append({'index':i,'kind':step['kind'],'ok':True,'result':result})
            with db() as c:
                c.execute('UPDATE missions SET results=?,updated=? WHERE id=?',
                          (json.dumps(completed),now(),id_))
        with db() as c:c.execute('UPDATE missions SET state=?,updated=? WHERE id=?',('verified',now(),id_))
        receipt(id_,'mission_finish','verified')
    except Exception as exc:
        logger.exception("Reviewed mission failed; recording needs-review state (%s)", type(exc).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), exc.__traceback__))
        completed.append({'index':len(completed),'kind':'error','ok':False,'message':str(exc)[:220]})
        with db() as c:c.execute('UPDATE missions SET state=?,results=?,error=?,updated=? WHERE id=?',
            ('needs_review',json.dumps(completed),str(exc)[:220],now(),id_))
        receipt(id_,'mission_finish','needs_review')
    return mission(id_)


def recovery_report():
    files=['jarvis_memory.db','nexus_titan.db','nexus_stable.db']
    data=[]
    for name in files:
        p=DATA/name
        data.append({'name':name,'exists':p.is_file(),'size':p.stat().st_size if p.is_file() else None})
    return {'ok':True,'local_db':data,
            'encrypted_backup':'Use Completion Hub -> Encrypted memory export and preview before import.',
            'rollback':'Code/file snapshot tools remain in COSMOS, INFINITY and ECLIPSE; nothing is restored automatically.',
            'supervisor':'Optional backend watchdog script is provided. It never repeats unfinished actions.'}


def integration_contract():
    return {'ok':True,'controls':[
      {'name':'Local AI','mode':'existing Ollama integration','status':'requires local model and inference test'},
      {'name':'Device sync','mode':'encrypted snapshot, approved import and pinned TLS relay','status':'not continuous full-DB sync'},
      {'name':'OS identity','mode':'Windows account context / optional keyring presence','status':'Windows Hello user authentication not integrated'},
      {'name':'Desktop automation','mode':'approval-gated existing tools','status':'real Windows tests required'},
      {'name':'Installer','mode':'Windows build recipe, dependency manifest and validator','status':'not a tested self-contained installer'},
      {'name':'Live hardware','mode':'optional diagnostics script','status':'unverified on this machine'},
      {'name':'Offline mode','mode':'local deterministic navigation and installed Ollama model','status':'not full reasoning without a model'},
    ]}
