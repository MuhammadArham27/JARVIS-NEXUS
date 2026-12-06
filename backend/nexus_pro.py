"""JARVIS PRO v18: explicit, local-first integration and reliability tools.

No background recording, silent device sync, or unapproved desktop actions.
Old legacy endpoints are NOT universally authenticated by this module.
"""
from __future__ import annotations

import collections
import importlib.util
import logging
import os
import platform
import re
import shutil
import sqlite3
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import UTC, datetime
from pathlib import Path

logger = logging.getLogger(__name__)

ROOT=Path(__file__).resolve().parent.parent
DATA=ROOT/'data'
DB=DATA/'nexus_pro.db'
LOCK=threading.RLock()
PERMISSIONS=('camera','microphone','screen','automation','network','files')
METRICS: collections.deque[tuple[float, str, float, bool]]=collections.deque(maxlen=600)
METRICS_LOCK=threading.Lock()
PATH_PERMISSIONS=(
 ('camera',('/nexus/face','/nexus/gesture','/nexus/vision/camera')),
 ('screen',('/nexus/screen','/nexus/vision/screen')),
 ('automation',('/automation/','/nexus/agent/execute','/nexus/nebula/mission')),
 ('files',('/nexus/complete/missions/','/nexus/complete/sync/import','/nexus/completion-plus/sync/import')),
 ('network',('/nexus/email','/nexus/phone/','/nexus/search')),
)


def stamp():return datetime.now(UTC).isoformat(timespec='seconds')

@contextmanager
def database():
 DATA.mkdir(parents=True,exist_ok=True)
 with LOCK:
  c=sqlite3.connect(DB,timeout=8)
  c.row_factory=sqlite3.Row
  try:
   c.execute('CREATE TABLE IF NOT EXISTS consent (tool TEXT PRIMARY KEY, enabled INTEGER NOT NULL)')
   c.execute('CREATE TABLE IF NOT EXISTS audit (id TEXT PRIMARY KEY, time TEXT, category TEXT, decision TEXT)')
   c.execute('CREATE TABLE IF NOT EXISTS quality (id TEXT PRIMARY KEY, time TEXT, component TEXT, status TEXT, duration_ms INTEGER)')
   c.commit();yield c;c.commit()
  except BaseException:
   c.rollback();raise
  finally:c.close()


def audit(category,decision):
 with database() as c:
  c.execute('INSERT INTO audit VALUES (?,?,?,?)',(uuid.uuid4().hex,stamp(),category[:35],decision[:35]))
  c.execute('DELETE FROM audit WHERE rowid NOT IN (SELECT rowid FROM audit ORDER BY rowid DESC LIMIT 250)')


def permissions():
 with database() as c:flags={r['tool']:bool(r['enabled']) for r in c.execute('SELECT * FROM consent')}
 return {'ok':True,'tools':{k:flags.get(k,True) for k in PERMISSIONS},
         'scope':'Selected legacy route gates only; not OS-wide sandbox or universal authentication.',
         'default':'Enabled for backwards compatibility. Disable each sensitive tool explicitly.'}


def set_permission(tool,enabled,confirmed=False):
 if tool not in PERMISSIONS or type(enabled) is not bool:raise ValueError('Unknown permission setting.')
 if not confirmed:raise PermissionError('Explicitly approve the permission change.')
 with database() as c:c.execute('INSERT OR REPLACE INTO consent VALUES (?,?)',(tool,int(enabled)))
 audit('permission_'+tool,'enabled' if enabled else 'disabled')
 return permissions()


def check_legacy_permission(path,method):
 """A narrow guard on existing tool endpoints: no scanning of user content."""
 if method not in {'POST','PUT','PATCH','DELETE'}:return None
 p=permissions()['tools']
 for tool,prefixes in PATH_PERMISSIONS:
  if not p[tool] and any(path.startswith(x) for x in prefixes):return tool
 return None


def measure(route,method,duration_ms,code):
 if not route.startswith(('/nexus/','/chat','/automation/')):return
 # Never record the URL or request body: just safe category and timing.
 category='pro' if route.startswith('/nexus/pro') else 'legacy'
 with METRICS_LOCK:METRICS.append((time.monotonic(),category,round(duration_ms,2),code>=400))


def perf():
 with METRICS_LOCK:
  samples=[m for m in METRICS if time.monotonic()-m[0]<1800]
 try:
  import psutil
  res={'cpu_percent':psutil.cpu_percent(interval=None),'ram_percent':psutil.virtual_memory().percent,
       'battery_percent':None if psutil.sensors_battery() is None else psutil.sensors_battery().percent}
 except Exception as boundary_error:
     logger.exception("Performance telemetry unavailable (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
     res={'cpu_percent':None,'ram_percent':None,'battery_percent':None}
 latency=sorted(m[2] for m in samples)
 return {'ok':True,'requests_sampled':len(samples),'error_responses':sum(m[3] for m in samples),
         'p50_ms':latency[len(latency)//2] if latency else None,
         'p95_ms':latency[min(len(latency)-1,int(len(latency)*.95))] if latency else None,
         'resources':res,'window_minutes':30,'warning':'Backend response timing only; no live Windows workload benchmark.'}


def capability(name,detected,detail,verified=False):
 return {'name':name,'state':('verified_here' if verified else 'detected_unverified' if detected else 'not_available'), 'detail':detail}


def readiness():
 from backend import nexus_complete
 checks=[]
 for name,module,desc in [
  ('speech_recognition','vosk','Bundled model can exist without a working microphone'),
  ('microphone_driver','sounddevice','Device permissions and capture need Windows testing'),
  ('camera_vision','cv2','Requires compatible camera and permission'),
  ('face_or_gesture','mediapipe','Optional vision library; matching is not OS authentication'),
  ('encryption','cryptography','AES-GCM package encryption dependency'),
  ('system_metrics','psutil','OS process metrics dependency'),
  ('windows_hello_adapter','winsdk','Optional WinRT user-consent adapter, Windows only'),
  ('local_speech','pyttsx3','Optional local speech synthesis'),
  ('desktop_automation','pyautogui','Never execute desktop actions from health checks')]:
  try:available=importlib.util.find_spec(module) is not None
  except (ImportError,ValueError):available=False
  checks.append(capability(name,available,desc))
 model=ROOT/'models'/'vosk-model-small-en-us-0.15'
 checks.append(capability('offline_voice_model',model.is_dir(),'Model files detected; no speech recognition performed'))
 checks.append(capability('desktop_platform',platform.system()=='Windows','Windows-specific paths require on-device tests'))
 checks.append(capability('node_runtime',shutil.which('node') is not None,'Desktop Node runtime detected, not installer-validated'))
 checks.append(capability('python_packager',importlib.util.find_spec('PyInstaller') is not None,'PyInstaller required for Windows backend packaging'))
 checks.append(capability('windows_hello',platform.system()=='Windows' and importlib.util.find_spec('winsdk') is not None,
   'Windows Hello prompt requires WinRT and user consent; never tested here'))
 try:auth=nexus_complete.auth_status()['enrolled']
 except Exception as boundary_error:
     logger.exception("Authentication status unavailable; reporting unenrolled (%s)", type(boundary_error).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), boundary_error.__traceback__))
     auth=False
 return {'ok':True,'version':'18.0-development','checks':checks,'auth_v17_enrolled':auth,'strict_legacy_auth':os.getenv('JARVIS_PRO_STRICT_AUTH','0')=='1','permissions':permissions()['tools'],
         'metrics':perf(),'limitations':['Legacy API routes do not all require authentication','No Windows Hello assertion without a Windows prompt',
         'Encrypted sync is reviewed transfer, not unattended universal sync','Real hardware and installer remain unverified']}


def voice_devices():
 """Enumerate only; never starts or records a microphone."""
 try:
  import sounddevice as sd
  return {'ok':True,'devices':[{'name':d['name'][:100], 'input_channels':d['max_input_channels'],
    'output_channels':d['max_output_channels']} for d in list(sd.query_devices())[:35]],
   'recorded':False,'verified':False,'note':'Enumerating devices is not a speech-recognition test.'}
 except Exception as ex:
     logger.exception("Audio device enumeration failed (%s)", type(ex).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), ex.__traceback__))
     return {'ok':False,'error_type':type(ex).__name__,'recorded':False}


def search_workspace(query,limit=25,include_memory=True):
 if not isinstance(query,str) or not 2<=len(query.strip())<=120:raise ValueError('Search query must have 2–120 characters.')
 limit=max(1,min(int(limit),40));needle=query.casefold()
 ws=os.getenv('JARVIS_WORKSPACE','').strip()
 root=Path(ws).expanduser().resolve() if ws else ROOT/'workspace'
 results=[];total_scanned=0
 if root.is_dir() and not root.is_symlink():
  for path in root.rglob('*'):
   if total_scanned>=500 or len(results)>=limit:break
   if any(x in {'.git','node_modules','data','private','secrets','.venv','credentials'} or x.startswith('.') for x in path.relative_to(root).parts):continue
   if path.is_symlink() or not path.is_file() or path.suffix.lower() not in {'.md','.txt','.py','.js','.ts','.json','.html','.css','.csv','.java'}:continue
   if path.stat().st_size>180000:continue
   total_scanned+=1
   name=path.relative_to(root).as_posix()
   if needle in name.casefold():results.append({'source':'workspace_filename','path':name,'excerpt':'File name match'});continue
   try:
    for no,line in enumerate(path.read_text(encoding='utf8').splitlines()[:1000],1):
     if needle in line.casefold():
      results.append({'source':'workspace_content','path':name,'line':no,'excerpt':line[:220]});break
   except (UnicodeError,OSError):pass
 if include_memory and len(results)<limit:
  from backend import nexus_complete
  results.extend(nexus_complete.memory_search(query,limit-len(results))['items'])
 return {'ok':True,'items':results[:limit],'files_scanned':total_scanned,'scope':str(root),
         'note':'Local authorized workspace and existing memory only. No internet search or indexing service.'}


def audit_history():
 with database() as c:rows=[dict(r) for r in c.execute('SELECT time,category,decision FROM audit ORDER BY rowid DESC LIMIT 80')]
 return {'ok':True,'items':rows,'metadata_only':True}


def sync_status():
 # Read-only status without importing older desktop automation and requiring X11.
 # This is safe on headless Windows/Linux service startup too.
 from backend.nexus_bundle_relay import status
 exports=DATA/'exports'
 count=sum(1 for p in exports.glob('*.jvpack') if p.is_file() and not p.is_symlink()) if exports.is_dir() else 0
 return {'ok':True,'encrypted_snapshot':{'format':'jarvis-sync-15.3','local_package_count':count,
         'contents':['saved memories','selected compartments','non-secret preferences'],
         'excluded':['credentials','biometrics','auth tokens','conversation history']},
         'relay':status(),'mode':'manual_or_explicitly_reviewed',
         'note':'Full unattended two-way synchronization is not enabled. Credentials and private keys are excluded.'}


def release_status():
 return {'ok':True,'installation':'Windows build recipe available, no native executable built in this container',
         'update':'Offline Ed25519 signature and hash verification available; installation remains manual',
         'auto_update':False,'windows_hello':'WinRT consent adapter is optional and must be tested on Windows',
         'safe_recovery':'Original v17 file-workflow rollback is available after reviewed execution'}


async def request_windows_hello():
 """Optional real WinRT UserConsentVerifier prompt. No success in non-Windows environments."""
 if platform.system()!='Windows':raise RuntimeError('Windows Hello requires Windows 10/11.')
 try:
  from winsdk.windows.security.credentials.ui import (
   UserConsentVerificationResult,
   UserConsentVerifier,
   UserConsentVerifierAvailability,
  )
 except ImportError as ex:raise RuntimeError('Install the optional winsdk package to enable Windows Hello prompts.') from ex
 availability=await UserConsentVerifier.check_availability_async()
 if availability!=UserConsentVerifierAvailability.AVAILABLE:raise PermissionError('Windows Hello is not configured or is unavailable for this user.')
 status=await UserConsentVerifier.request_verification_async('Approve access to JARVIS PRO local tools')
 if status!=UserConsentVerificationResult.VERIFIED:raise PermissionError('Windows Hello was not verified.')
 import secrets

 from backend import nexus_complete
 token=secrets.token_urlsafe(36)
 nexus_complete.TOKENS[token]=time.monotonic()+300
 audit('windows_hello','os_verified')
 return {'ok':True,'token':token,'expires_in_seconds':300,'scope':'v17 and v18 session-gated operations only',
         'note':'Windows consent verification is local; legacy routes are not retroactively authenticated.'}


def quality_record(component,status,duration_ms):
 if not re.fullmatch('[A-Za-z0-9_-]{2,48}',component) or status not in {'pass','fail','skipped'}:raise ValueError('Invalid quality record.')
 if not isinstance(duration_ms,int) or not 0<=duration_ms<=300000:raise ValueError('Invalid duration.')
 with database() as c:
  c.execute('INSERT INTO quality VALUES (?,?,?,?,?)',(uuid.uuid4().hex,stamp(),component,status,duration_ms))
  c.execute('DELETE FROM quality WHERE rowid NOT IN (SELECT rowid FROM quality ORDER BY rowid DESC LIMIT 100)')
 audit('quality',status)
 return {'ok':True}


def quality_report():
 with database() as c:rows=[dict(r) for r in c.execute('SELECT time,component,status,duration_ms FROM quality ORDER BY rowid DESC LIMIT 50')]
 return {'ok':True,'items':rows,'scope':'Tests executed by explicit local invocation, not inferred from dependency presence.'}


def strict_auth_required(path,method,flag=None):
 """Opt-in backwards-compatible migration mode; never implicitly enabled."""
 enabled = os.getenv('JARVIS_PRO_STRICT_AUTH','0')=='1' if flag is None else bool(flag)
 if not enabled or method not in {'POST','PUT','PATCH','DELETE'}:return False
 if not (path.startswith(('/nexus/','/automation/','/memory/')) or path=='/chat'):return False
 return path not in {'/nexus/complete/auth/enroll','/nexus/complete/auth/login','/nexus/pro/auth/windows-hello'}
