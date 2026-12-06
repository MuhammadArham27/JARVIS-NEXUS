"""JARVIS 15.3: local-first, review-before-import encrypted memory and settings.

No camera/mic use. This module never opens a network connection and does not
perform remote actions. Transfer the encrypted .jvpack yourself or via the
existing pinned-HTTPS ciphertext relay. Copies are opt-in and additive only.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import sqlite3
import subprocess  # nosec B404
import time
import zipfile
from datetime import UTC, datetime
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from backend import memory
from backend import nexus_eclipse as eclipse
from backend import nexus_titan as titan
from backend.core.executables import node_syntax_env, resolve_executable
from backend.core.sqlite_connection import ClosingConnection

ROOT=Path(__file__).resolve().parent.parent
EXPORTS=ROOT/'data'/'exports'
MAGIC=b'JV-SYNC-153\0'
AAD=b'JARVIS-PRIVATE-MEMORY-AND-PREFERENCES-V15.3'
ALLOWED_PREFERENCES={'theme','voice_speed','preferred_language','reduced_motion','voice_style','accessibility_mode'}
ALLOWED_COMPARTMENTS=set(eclipse.KNOWN_PARTITIONS)
MAX_PACKAGE=12_000_000

def _need(confirmed,why):
    if confirmed is not True:raise PermissionError('Explicit approval required to '+why)
    if titan.setting('safe_mode')=='1':raise PermissionError('TITAN safe mode is enabled.')

def _key(password,salt):
    if not isinstance(password,str) or len(password)<14 or len(password)>512:
        raise ValueError('Use a unique encryption passphrase between 14 and 512 characters.')
    return hashlib.scrypt(password.encode('utf-8'),salt=salt,n=2**14,r=8,p=1,dklen=32)

def _now():return datetime.now(UTC).isoformat(timespec='seconds')

def _safe_file(path):
    path=Path(path).expanduser()
    if path.is_symlink():raise PermissionError('Symbolic link paths are not allowed.')
    resolved=path.resolve(strict=True)
    roots=[EXPORTS.resolve()]
    ws=os.getenv('JARVIS_WORKSPACE','').strip()
    if ws:roots.append(Path(ws).expanduser().resolve(strict=True))
    if not any(resolved==p or p in resolved.parents for p in roots):
        raise PermissionError('Encrypted package must be inside JARVIS_WORKSPACE or JARVIS data/exports.')
    if not resolved.is_file() or resolved.suffix.lower()!='.jvpack' or resolved.stat().st_size>MAX_PACKAGE:
        raise ValueError('Invalid or oversized encrypted JARVIS package.')
    return resolved

def _preferences_conn():
    EXPORTS.mkdir(parents=True,exist_ok=True)
    p=ROOT/'data'/'completion_preferences.db'
    c=sqlite3.connect(p,timeout=10,factory=ClosingConnection)
    c.execute('CREATE TABLE IF NOT EXISTS preferences (key TEXT PRIMARY KEY,value TEXT NOT NULL,updated TEXT NOT NULL)')
    return c

def _validate_preference(key,value):
    if not isinstance(key,str) or key not in ALLOWED_PREFERENCES:raise ValueError('Only non-secret display and voice preferences can sync.')
    if not isinstance(value,str) or not 1<=len(value)<=80 or any(ord(x)<32 for x in value):
        raise ValueError('Preference value must be 1–80 printable characters.')
    if key=='theme' and value not in ('default','cyan','crimson','ice','white','purple','emerald'):
        raise ValueError('Theme must be a supported preset.')
    if key=='reduced_motion' and value not in ('true','false'):raise ValueError('Reduced motion must be true or false.')
    if key=='voice_speed':
        try:
            if not .6<=float(value)<=1.6:raise ValueError()
        except ValueError:raise ValueError('Voice speed must be 0.6–1.6.')
def preference_set(key,value,confirmed=False):
    _need(confirmed,'save a synchronizable display preference')
    _validate_preference(key,value)
    with _preferences_conn() as c:
        c.execute('INSERT OR REPLACE INTO preferences VALUES(?,?,?)',(key,value,_now()))
    return {'ok':True,'key':key,'value':value,'note':'Non-secret settings only. Device permissions and tokens never sync.'}

def preference_list():
    with _preferences_conn() as c:items=[dict(zip(('key','value','updated'),r)) for r in c.execute('SELECT key,value,updated FROM preferences ORDER BY key')]
    return {'ok':True,'items':items,'allowed':sorted(ALLOWED_PREFERENCES)}

def _payload(include_legacy=True, compartments=None):
    compartments=ALLOWED_COMPARTMENTS if compartments is None else set(compartments)
    if not compartments.issubset(ALLOWED_COMPARTMENTS):raise ValueError('Unknown memory compartment.')
    notes=[]
    for name in sorted(compartments):
        for note in eclipse.memory_list(name)['items'][:500]:
            notes.append({'id':note['id'],'compartment':name,'content':note['content'],'created':note['created']})
    legacy=[]
    if include_legacy:
        for note in memory.list_memories(limit=500):
            legacy.append({'content':note['content'],'created_at':note['created_at'],'updated_at':note['updated_at']})
    return {'format':'jarvis-sync-15.3','created':_now(),'source_id':secrets.token_hex(8),
            'legacy_memories':legacy,'compartment_memories':notes,
            'preferences':preference_list()['items'],
            'excludes':['conversation history','credentials','auth tokens','device permissions','private keys','biometric templates']}

def export_bundle(passphrase,confirmed=False,include_legacy=True,compartments=None):
    _need(confirmed,'encrypt a selected JARVIS memory and preference snapshot')
    payload=_payload(include_legacy,compartments)
    plain=json.dumps(payload,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    if len(plain)>7_000_000:raise ValueError('Snapshot too large (7 MB maximum).')
    salt,nonce=secrets.token_bytes(16),secrets.token_bytes(12)
    cipher=AESGCM(_key(passphrase,salt)).encrypt(nonce,plain,AAD)
    blob=MAGIC+salt+nonce+cipher
    EXPORTS.mkdir(parents=True,exist_ok=True)
    target=EXPORTS/('sync_'+secrets.token_hex(8)+'.jvpack')
    with target.open('xb') as fp:fp.write(blob)
    return {'ok':True,'path':str(target),'sha256':hashlib.sha256(blob).hexdigest(),
            'bytes':len(blob),'legacy_memories':len(payload['legacy_memories']),
            'compartment_memories':len(payload['compartment_memories']),
            'preferences':len(payload['preferences']),
            'note':'Encrypted local snapshot. Move it manually or through pinned HTTPS; no data automatically leaves this PC.'}

def _decode(path,passphrase):
    p=_safe_file(path);blob=p.read_bytes()
    if not blob.startswith(MAGIC) or len(blob)<len(MAGIC)+16+12+16:raise ValueError('Unknown encrypted bundle format.')
    i=len(MAGIC)
    try:raw=AESGCM(_key(passphrase,blob[i:i+16])).decrypt(blob[i+16:i+28],blob[i+28:],AAD)
    except Exception as exc:raise ValueError('Incorrect passphrase or modified encrypted package.') from exc
    try:content=json.loads(raw)
    except Exception as exc:raise ValueError('Encrypted package contains invalid JSON.') from exc
    if not isinstance(content,dict) or content.get('format')!='jarvis-sync-15.3':raise ValueError('Unsupported encrypted payload.')
    legacy=content.get('legacy_memories');notes=content.get('compartment_memories');prefs=content.get('preferences')
    if not isinstance(legacy,list) or not isinstance(notes,list) or not isinstance(prefs,list) or len(legacy)>500 or len(notes)>2500 or len(prefs)>15:
        raise ValueError('Malformed or oversized package records.')
    for row in legacy:
        if not isinstance(row,dict) or not isinstance(row.get('content'),str) or not 1<=len(row['content'])<=1000 or not row['content'].strip():raise ValueError('Malformed memory entry.')
    for row in notes:
        if not isinstance(row,dict) or not isinstance(row.get('id'),str) or not re.fullmatch('[a-f0-9]{32}',row['id']) or row.get('compartment') not in ALLOWED_COMPARTMENTS or not isinstance(row.get('content'),str) or not 1<=len(row['content'])<=1500:
            raise ValueError('Malformed compartment entry.')
    for row in prefs:
        if not isinstance(row,dict):raise TypeError('Malformed preference entry.')
        _validate_preference(row.get('key'),row.get('value'))
    return content,hashlib.sha256(blob).hexdigest()

def import_preview(path,passphrase):
    content,digest=_decode(path,passphrase)
    memory.initialize_memory()
    with memory._connect() as c:
        existing={r['content'].casefold() for r in c.execute('SELECT content FROM memories')}
    with eclipse.db() as c:
        old={r['id']:(r['compartment'],r['content']) for r in c.execute('SELECT id,compartment,content FROM memories')}
    prefs={r['key']:r['value'] for r in preference_list()['items']}
    fresh_legacy=sum(r['content'].casefold() not in existing for r in content['legacy_memories'])
    fresh_notes=sum(r['id'] not in old for r in content['compartment_memories'])
    conflicts=sum(r['id'] in old and old[r['id']]!=(r['compartment'],r['content']) for r in content['compartment_memories'])
    pref_changes=sum(prefs.get(r['key'])!=r['value'] for r in content['preferences'])
    return {'ok':True,'sha256':digest,'format':'jarvis-sync-15.3','source_id':content.get('source_id'),
            'add_legacy':fresh_legacy,'add_compartment':fresh_notes,'conflicts':conflicts,
            'preference_changes':pref_changes,'review_only':True,
            'policy':'Never delete or silently overwrite memories. Conflicting IDs are skipped; settings require separate opt-in.'}

def import_apply(path,passphrase,expected_sha256,confirmed=False,apply_preferences=False):
    _need(confirmed,'import memory records from a reviewed encrypted package')
    content,digest=_decode(path,passphrase)
    if not isinstance(expected_sha256,str) or not secrets.compare_digest(digest,expected_sha256):
        raise PermissionError('Package checksum changed since preview. Review again.')
    if apply_preferences not in (True,False):raise ValueError('Invalid preference choice.')
    added_legacy=0;added_notes=0;conflicts=0;updated_prefs=0
    memory.initialize_memory()
    with memory._connect() as c:
        existing={r['content'].casefold() for r in c.execute('SELECT content FROM memories')}
        for row in content['legacy_memories']:
            value=row['content'].strip()
            if value.casefold() not in existing:
                now=_now()
                c.execute('INSERT OR IGNORE INTO memories(content,created_at,updated_at) VALUES(?,?,?)',(value,now,now))
                added_legacy+=1;existing.add(value.casefold())
    with eclipse.db() as c:
        old={r['id']:(r['compartment'],r['content']) for r in c.execute('SELECT id,compartment,content FROM memories')}
        for row in content['compartment_memories']:
            if row['id'] in old:
                if old[row['id']]!=(row['compartment'],row['content']):conflicts+=1
                continue
            c.execute('INSERT INTO memories(id,compartment,content,created) VALUES(?,?,?,?)',
                      (row['id'],row['compartment'],row['content'],str(row.get('created') or _now())[:40]))
            added_notes+=1;old[row['id']]=(row['compartment'],row['content'])
    if apply_preferences:
        with _preferences_conn() as c:
            for row in content['preferences']:
                # Cannot modify network, safety, privacy, or permission switches.
                c.execute('INSERT OR REPLACE INTO preferences VALUES(?,?,?)',(row['key'],row['value'],_now()))
                updated_prefs+=1
    return {'ok':True,'legacy_added':added_legacy,'compartment_added':added_notes,
            'conflicts_skipped':conflicts,'preferences_updated':updated_prefs,
            'note':'Additive merge only; no legacy memories or permissions were deleted. Sync is not automatic or account-wide.'}

def app_release_verify(folder,confirmed=False):
    """Analyze and package explicitly selected static app project, no code execution."""
    _need(confirmed,'package a reviewed local static application')
    ws=os.getenv('JARVIS_WORKSPACE','').strip()
    if not ws:raise ValueError('Configure JARVIS_WORKSPACE first.')
    base=Path(ws).expanduser().resolve(strict=True)
    path=Path(folder).expanduser().resolve(strict=True)
    if base not in path.parents or not path.is_dir():raise PermissionError('Project must be a subfolder of JARVIS_WORKSPACE.')
    allowed={'.html','.css','.js','.json','.md','.txt','.svg','.png','.jpg','.jpeg'}
    files=[];total=0;issues=[]
    node=resolve_executable('node')
    for file in sorted(path.rglob('*')):
        if file.is_symlink():raise PermissionError('Project contains a symbolic link.')
        if not file.is_file():continue
        rel=file.relative_to(path).as_posix()
        if len(files)>=150:raise ValueError('Project file count exceeds 150.')
        if file.suffix.lower() not in allowed:raise ValueError(f'Unsupported release file: {rel}')
        data=file.read_bytes();total+=len(data)
        if total>8_000_000:raise ValueError('Project exceeds 8 MB.')
        files.append({'path':rel,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
        if file.suffix.lower()=='.js' and node:
            try:
                check=subprocess.run([node,'--check',str(file)],capture_output=True,text=True,timeout=5,check=False,env=node_syntax_env())  # nosec B603
                if check.returncode:issues.append({'file':rel,'error':check.stderr[-400:]})
            except (subprocess.TimeoutExpired,OSError):issues.append({'file':rel,'error':'Unable to finish JavaScript syntax test'})
    if not any(f['path']=='index.html' for f in files):issues.append({'file':'index.html','error':'Required entry page missing'})
    if issues:return {'ok':False,'verified':False,'issues':issues,'files_checked':len(files),'executed':False}
    EXPORTS.mkdir(parents=True,exist_ok=True)
    release=EXPORTS/('verified_static_'+secrets.token_hex(6)+'.zip')
    with zipfile.ZipFile(release,'w',compression=zipfile.ZIP_DEFLATED) as z:
        for item in files:z.write(path/item['path'],item['path'])
        z.writestr('jarvis-release-manifest.json',json.dumps({'project':path.name,'files':files,'created':_now(),'checks':'file hashes; optional JS syntax; index.html exists'},indent=2))
    return {'ok':True,'verified':True,'zip':str(release),'sha256':hashlib.sha256(release.read_bytes()).hexdigest(),
            'files_checked':len(files),'issues':[],'executed':False,
            'limitation':'Static structure and JavaScript syntax only; actual browser behavior, dependencies and deployment not tested.'}

def status():
    return {'ok':True,'version':'15.3','encrypted_sync':'local export, preview and additive import',
            'synced_sources':['legacy saved memories','ECLIPSE memory compartments','non-secret JARVIS display preferences'],
            'not_synced':['conversation history','auth tokens','API credentials','biometric templates','other plugin databases'],
            'satellite':'optional continuous local wake-word listener; queued text requests only',
            'voice_identity':'advisory comparison only, never security authorization',
            'app_build':'supervised static app release verification, not unrestricted autonomous development',
            'hardware':'requires tests on real Windows device'}

# A short-lived voice challenge is advisory ONLY. It NEVER unlocks tools or
# verifies legal identity. Neural audio synthesis/replay can defeat voice checks.
_VOICE_CHALLENGES: dict[str, dict[str, str | int | float]]={}
_CHALLENGE_WORDS=('silver','comet','forest','harbor','planet','copper','window','orbit','river','yellow','violet','signal')

def voice_challenge_start(confirmed=False):
    _need(confirmed,'create a temporary speaker-comparison challenge')
    for k,v in list(_VOICE_CHALLENGES.items()):
        if v['deadline']<time.monotonic():_VOICE_CHALLENGES.pop(k,None)
    challenge=' '.join(secrets.choice(_CHALLENGE_WORDS) for _ in range(4))
    token=secrets.token_hex(12)
    _VOICE_CHALLENGES[token]={'phrase':challenge,'deadline':time.monotonic()+90,'attempts':0}
    return {'ok':True,'challenge_id':token,'spoken_phrase':challenge,'expires_in_seconds':90,
            'notice':'Advisory speaker exercise only. No identity authentication, no authorization or biometric template storage.'}

def voice_challenge_check(challenge_id,reference,sample,model_dir,confirmed=False):
    _need(confirmed,'analyze this consented speaker challenge')
    record=_VOICE_CHALLENGES.get(challenge_id)
    if not record or record['deadline']<time.monotonic():
        _VOICE_CHALLENGES.pop(challenge_id,None)
        raise ValueError('Challenge expired or missing; request a new one.')
    record['attempts']+=1
    if record['attempts']>=3:_VOICE_CHALLENGES.pop(challenge_id,None)
    # Inspect audio and strict local model directory BEFORE loading any models.
    from backend.nexus_completion import allowed_audio, voice_similarity
    ref=allowed_audio(reference);wav=allowed_audio(sample)
    local_model=Path(model_dir).expanduser().resolve(strict=True)
    if not local_model.is_dir():raise ValueError('Expected a local Vosk model folder.')
    import wave
    with wave.open(str(wav),'rb') as f:
        if f.getnchannels()!=1 or f.getframerate()!=16000 or f.getsampwidth()!=2:
            raise ValueError('Challenge WAV must be 16kHz, mono, 16-bit PCM.')
    try:
        import vosk
    except ImportError as exc:raise RuntimeError('Install Vosk first.') from exc
    from difflib import SequenceMatcher
    recognizer=vosk.KaldiRecognizer(vosk.Model(str(local_model)),16000)
    with wave.open(str(wav),'rb') as f:
        while True:
            chunk=f.readframes(4000)
            if not chunk:break
            recognizer.AcceptWaveform(chunk)
    result=json.loads(recognizer.FinalResult())
    transcript=str(result.get('text','')).strip().casefold()
    transcript_match=SequenceMatcher(None,record['phrase'],transcript).ratio()
    similarity=voice_similarity(str(ref),str(wav),consent=True)['similarity']
    return {'ok':True,'challenge_phrase_detected':transcript_match>=.9,
            'transcript_similarity':round(transcript_match,4),'speaker_similarity':similarity,
            'authentication':False,'authorized_to_act':False,
            'warning':'Even matching speech is NOT proof of identity. No anti-spoof calibration or security decision is made.'}
