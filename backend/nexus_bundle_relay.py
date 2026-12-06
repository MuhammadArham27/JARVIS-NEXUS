"""Ephemeral encrypted backup relay; NEVER reads plaintext, never auto-imports.

Only exposed by the optional phone bridge when TLS is enabled. Shared pairing
credentials are a limitation: use only on a private trusted network.
"""
from __future__ import annotations

import base64
import hashlib
import re
import secrets
import threading
import time
from typing import TypedDict

LOCK=threading.Lock()
class RelayEntry(TypedDict):
    id: str
    sequence: int
    device: str
    created_monotonic: float
    sha256: str
    bundle: str

ENTRIES: list[RelayEntry]=[]
SEQ=0
TTL=1800
MAX_BYTES=10_000_000
MAX_ENTRIES=4

def _cleanup():
    now=time.monotonic()
    ENTRIES[:]=[e for e in ENTRIES if now-e['created_monotonic']<TTL]
    del ENTRIES[:-MAX_ENTRIES]

def publish(device:str,payload:str,sha256:str):
    global SEQ
    if not isinstance(device,str) or not re.fullmatch('[A-Za-z0-9_-]{1,32}',device):raise ValueError('Device label must contain 1–32 safe characters.')
    if not isinstance(payload,str) or len(payload)>14_000_000:raise ValueError('Bundle exceeds transfer limit.')
    if not isinstance(sha256,str) or not re.fullmatch('[a-f0-9]{64}',sha256):raise ValueError('Invalid SHA-256 hash.')
    try:raw=base64.b64decode(payload,validate=True)
    except Exception as e:raise ValueError('Invalid base64 encrypted package.') from e
    if not 40<=len(raw)<=MAX_BYTES or not raw.startswith(b'JV-SYNC-153\0'):
        raise ValueError('Relay accepts only JARVIS encrypted snapshot packages.')
    if not secrets.compare_digest(hashlib.sha256(raw).hexdigest(),sha256):raise ValueError('Encrypted package checksum mismatch.')
    with LOCK:
        _cleanup();SEQ+=1
        item: RelayEntry={'id':secrets.token_hex(8),'sequence':SEQ,'device':device,
              'created_monotonic':time.monotonic(),'sha256':sha256,'bundle':payload}
        ENTRIES.append(item);del ENTRIES[:-MAX_ENTRIES]
    return {'ok':True,'sequence':item['sequence'],'id':item['id'],'sha256':sha256,
            'notice':'Ciphertext queued only; recipient must preview and approve import.'}

def pull(after:int,device:str):
    if not isinstance(after,int) or after<0:raise ValueError('Invalid sequence.')
    if not isinstance(device,str) or not re.fullmatch('[A-Za-z0-9_-]{1,32}',device):raise ValueError('Invalid device label.')
    with LOCK:
        _cleanup()
        # One large encrypted package per response to bound memory pressure.
        result=next((e for e in ENTRIES if e['sequence']>after and e['device']!=device),None)
        last=ENTRIES[-1]['sequence'] if ENTRIES else after
        if not result:return {'ok':True,'entries':[],'last_sequence':last,'encrypted_only':True}
        visible={'id':result['id'],'sequence':result['sequence'],'device':result['device'],'sha256':result['sha256'],'bundle':result['bundle']}
        return {'ok':True,'entries':[visible],'last_sequence':result['sequence'],'encrypted_only':True}

def status():
    with LOCK:
        _cleanup();return {'ok':True,'queued_ciphertext_packages':len(ENTRIES),
                           'lifetime_seconds':TTL,'max_bytes':MAX_BYTES,'auto_apply':False}

def reset():
    global SEQ
    with LOCK:ENTRIES.clear();SEQ=0
