"""Verified offline JARVIS release staging, atomic per-file apply and conditional rollback.

This is a stopped-app updater. Key trust originates outside the archive.
NO zip path traversal, symlinks, data folders, credentials, or launch commands.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import secrets
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
STAGES=ROOT/'data'/'v19_update_stages'
BACKUPS=ROOT/'data'/'v19_update_backups'
ALLOWED_ROOTS={'backend','desktop','tools','models'}
ALLOWED_ROOT_FILES={'requirements.txt','jarvis.env.example','START_JARVIS.bat','SETUP_WINDOWS.bat'}
MAX_FILES=500
MAX_EXPANDED=240_000_000

def _digest(blob):return hashlib.sha256(blob).hexdigest()

def _rel(name):
    if not isinstance(name,str) or not name or len(name)>300 or '\\' in name or '\x00' in name or name.startswith('/'):
        raise PermissionError('Invalid update archive path.')
    parts=name.split('/')
    if len(parts)>16 or any(p in {'','.','..'} or p.startswith('.') or ':' in p for p in parts):raise PermissionError('Unsafe update path.')
    if parts[0] not in ALLOWED_ROOTS and name not in ALLOWED_ROOT_FILES:raise PermissionError('Updates cannot modify private data, settings, or unknown top-level files.')
    if any(p.casefold() in {'data','node_modules','__pycache__','private','credentials','secrets'} for p in parts):raise PermissionError('Update contains runtime/private folders.')
    for part in parts:
        stem=part.split('.')[0].upper()
        if part.endswith((' ','.')) or any(ord(c)<32 or c in '<>"|?*' for c in part):
            raise PermissionError('Unsafe Windows update filename.')
        if stem in {'CON','PRN','AUX','NUL','CONIN$','CONOUT$'} or re.fullmatch(r'(COM|LPT)[1-9¹²³]',stem):
            raise PermissionError('Reserved Windows update filename.')
    return '/'.join(parts)

def _stage_dir(stage_id):
    if not re.fullmatch('[a-f0-9]{24}',str(stage_id)):raise ValueError('Invalid staging identifier.')
    return STAGES/stage_id

def stage_signed(manifest,archive,public_key,confirmed=False):
    if confirmed is not True:raise PermissionError('Confirm staging the signed update.')
    from backend.nexus_complete import _update_file, verify_signed_update
    verification=verify_signed_update(manifest,archive,public_key)
    archive_file=_update_file(archive,{'.zip'})
    stage_id=secrets.token_hex(12);stage_dir=_stage_dir(stage_id)
    files=[];total=0
    with zipfile.ZipFile(archive_file) as z:
        members=[x for x in z.infolist() if not x.is_dir()]
        if not 1<=len(members)<=MAX_FILES:raise ValueError('Signed archive has an unsupported number of files.')
        seen=set()
        for info in members:
            name=_rel(info.filename)
            if name.casefold() in seen:raise PermissionError('Duplicate update file paths are prohibited.')
            seen.add(name.casefold())
            if (info.external_attr >> 16) & 0o170000 == stat.S_IFLNK:raise PermissionError('Symbolic links are not permitted in release ZIPs.')
            if info.file_size>MAX_EXPANDED or info.file_size>max(1,info.compress_size)*200:
                raise PermissionError('Oversized or suspicious update archive content.')
            total+=info.file_size
            if total>MAX_EXPANDED:raise ValueError('Uncompressed release exceeds safety budget.')
            files.append((info,name))
        stage_dir.mkdir(parents=True,exist_ok=False)
        try:
            items=[]
            for info,name in files:
                target=stage_dir/'payload'/name
                target.parent.mkdir(parents=True,exist_ok=True)
                with z.open(info) as src, target.open('xb') as out:
                    shutil.copyfileobj(src,out,1024*1024)
                items.append({'path':name,'sha256':_digest(target.read_bytes())})
            (stage_dir/'stage.json').write_text(json.dumps({'id':stage_id,'version':verification['version'],
                'signed_archive_sha256':verification['sha256'],'files':items,'state':'staged'},indent=2),encoding='utf-8')
        except BaseException:
            shutil.rmtree(stage_dir,ignore_errors=True)
            raise
    return {'ok':True,'id':stage_id,'version':verification['version'],'files':len(items),
       'state':'verified_staged_not_installed','next_step':'Exit JARVIS, then run tools/apply_signed_release.py with this stage ID.'}

def stage_status(stage_id):
    p=_stage_dir(stage_id)
    if not p.is_dir() or (p/'stage.json').is_symlink():raise ValueError('Update stage does not exist.')
    info=json.loads((p/'stage.json').read_text(encoding='utf8'))
    if info.get('id')!=stage_id or info.get('state') not in {'staged','applied'}:raise ValueError('Invalid stage record.')
    for item in info['files']:
        name=_rel(item['path']);path=p/'payload'/name
        if path.is_symlink() or not path.is_file() or not secrets.compare_digest(_digest(path.read_bytes()),item['sha256']):
            raise PermissionError('Staged update content was altered.')
    return info

def apply_stopped(stage_id,app_root=None,confirmed=False):
    if confirmed is not True:raise PermissionError('Explicit stopped-app installation approval required.')
    base=(Path(app_root) if app_root is not None else ROOT).resolve(strict=True)
    stage=stage_status(stage_id)
    if stage['state']!='staged':raise PermissionError('This update was already applied.')
    back=BACKUPS/stage_id
    if back.exists():raise PermissionError('Existing rollback record: refusing to overwrite.')
    back.mkdir(parents=True,exist_ok=False)
    records=[]
    try:
        # Preflight all source/destination paths before any file replacement.
        for item in stage['files']:
            name=_rel(item['path']);dst=base/name
            if dst.is_symlink() or any(p.is_symlink() for p in list(dst.parents) if p==base or base in p.parents):
                raise PermissionError('A destination is a symbolic link.')
            if dst.exists() and not dst.is_file():raise PermissionError('Destination must be a regular file.')
            records.append({'path':name,'existed':dst.is_file(),
                            'before':_digest(dst.read_bytes()) if dst.is_file() else None,
                            'after':item['sha256']})
        (back/'rollback.json').write_text(json.dumps({'id':stage_id,'state':'prepared','files':records},indent=2),encoding='utf8')
        for record in records:
            dst=base/record['path']
            if record['existed']:
                target=back/'old'/record['path'];target.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(dst,target)
                if _digest(target.read_bytes())!=record['before']:raise PermissionError('Could not verify update rollback backup.')
        (back/'rollback.json').write_text(json.dumps({'id':stage_id,'state':'applying','files':records},indent=2),encoding='utf8')
        for record in records:
            dst=base/record['path'];dst.parent.mkdir(parents=True,exist_ok=True)
            data=(_stage_dir(stage_id)/'payload'/record['path']).read_bytes()
            if _digest(data)!=record['after']:raise PermissionError('Staged content changed while applying update.')
            with tempfile.NamedTemporaryFile(dir=dst.parent,prefix='.jarvis-update-',delete=False) as tmp:
                tmp.write(data);tmp_path=Path(tmp.name)
            try:os.replace(tmp_path,dst)
            finally:tmp_path.unlink(missing_ok=True)
        (back/'rollback.json').write_text(json.dumps({'id':stage_id,'state':'applied','files':records},indent=2),encoding='utf8')
        path=_stage_dir(stage_id)/'stage.json';meta=json.loads(path.read_text(encoding='utf8'))
        meta['state']='applied';path.write_text(json.dumps(meta,indent=2),encoding='utf8')
        return {'ok':True,'id':stage_id,'state':'applied','rollback_available':True,'files':len(records)}
    except BaseException:
        # Restore original bytes on any error, including partially written updates.
        for rec in reversed(records):
            dst=base/rec['path']
            old=back/'old'/rec['path']
            if old.is_file():
                dst.parent.mkdir(parents=True,exist_ok=True)
                shutil.copyfile(old,dst)
            elif not rec['existed'] and dst.is_file():dst.unlink()
        shutil.rmtree(back,ignore_errors=True)
        raise

def rollback_stopped(stage_id,app_root=None,confirmed=False):
    if confirmed is not True:raise PermissionError('Explicit rollback approval required.')
    base=(Path(app_root) if app_root is not None else ROOT).resolve(strict=True)
    back=BACKUPS/_stage_dir(stage_id).name
    recordfile=back/'rollback.json'
    if not recordfile.is_file() or recordfile.is_symlink():raise ValueError('No rollback record found.')
    record=json.loads(recordfile.read_text(encoding='utf8'))
    if record.get('state')!='applied':raise PermissionError('Rollback is not available for this state.')
    for item in record['files']:
        name=_rel(item['path']);p=base/name
        if p.is_symlink() or not p.is_file() or not secrets.compare_digest(_digest(p.read_bytes()),item['after']):
            raise PermissionError('A file changed after update installation; refusing destructive rollback.')
        if item['existed']:
            previous=back/'old'/name
            if previous.is_symlink() or not previous.is_file() or _digest(previous.read_bytes())!=item['before']:
                raise PermissionError('Rollback backup missing or altered.')
    for item in record['files']:
        dst=base/item['path']
        if item['existed']:
            with tempfile.NamedTemporaryFile(dir=dst.parent,delete=False) as tmp:
                tmp.write((back/'old'/item['path']).read_bytes());tmp_path=Path(tmp.name)
            os.replace(tmp_path,dst)
        else:dst.unlink()
    record['state']='rolled_back';recordfile.write_text(json.dumps(record,indent=2),encoding='utf8')
    p=_stage_dir(stage_id)/'stage.json'
    if p.exists():
        meta=json.loads(p.read_text(encoding='utf8'));meta['state']='rolled_back';p.write_text(json.dumps(meta,indent=2),encoding='utf8')
    return {'ok':True,'id':stage_id,'state':'rolled_back','files':len(record['files'])}
