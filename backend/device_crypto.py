"""Opaque, bounded encrypted device-note relay. The relay never receives plaintext."""
from __future__ import annotations

import base64
import secrets
import threading
import time
from collections import deque
from typing import TypedDict

MAX_ENVELOPE = 48_000
TTL_SECONDS = 3600
_lock = threading.RLock()
class EncryptedNote(TypedDict):
    sequence: int
    id: str
    device: str
    created: int
    envelope: dict

_messages: deque[EncryptedNote] = deque(maxlen=100)
_cursor = 0


def _check_b64(value: str, minimum: int = 0, maximum: int = MAX_ENVELOPE) -> bytes:
    if not isinstance(value, str) or not (minimum <= len(value) <= maximum):
        raise ValueError('Invalid encrypted envelope length.')
    try:
        return base64.b64decode(value, validate=True)
    except Exception as exc:
        raise ValueError('Invalid base64 payload.') from exc


def _expire(now: float) -> None:
    # Called with the relay lock held.
    while _messages and _messages[0]["created"] < now - TTL_SECONDS:
        _messages.popleft()


def publish(device: str, envelope: dict) -> dict:
    global _cursor
    if not isinstance(device,str) or not (1 <= len(device) <= 32) or not all(c.isalnum() or c in '-_' for c in device):
        raise ValueError('Invalid device identifier.')
    if not isinstance(envelope,dict) or set(envelope) != {'salt','nonce','ciphertext'}:
        raise ValueError('Envelope must contain salt, nonce and ciphertext only.')
    if len(_check_b64(envelope['salt'])) != 16 or len(_check_b64(envelope['nonce'])) != 12:
        raise ValueError('Invalid salt/nonce size.')
    payload = _check_b64(envelope['ciphertext'],24)
    if len(payload) > 32000:
        raise ValueError('Encrypted note exceeds 32 KB.')
    now=time.time()
    with _lock:
        _expire(now)
        _cursor += 1
        item: EncryptedNote={'sequence':_cursor,'id':secrets.token_hex(8),'device':device,'created':int(now),
              'envelope':dict(envelope)}
        _messages.append(item)
        return {'ok':True,'sequence':item['sequence'],'stored_ciphertext_only':True}


def pull(after: int=0, receiver: str='') -> dict:
    if not isinstance(after,int) or after<0 or after > 2**63:
        raise ValueError('Invalid sync cursor.')
    now=time.time()
    with _lock:
        _expire(now)
        results=[{**x, "envelope": dict(x["envelope"])} for x in _messages
                 if x["sequence"] > after and x["device"] != receiver]
        return {'ok':True,'entries':results[:100], 'last_sequence':_cursor,
                'retention_seconds':TTL_SECONDS,'plaintext_on_relay':False}


def status() -> dict:
    with _lock:
        _expire(time.time())
        return {'ok':True,'message_count':len(_messages),'stored_ciphertext_only':True,
                'retention_seconds':TTL_SECONDS,'persistent':False,
                'security_note':'LAN HTTP pairing token can be intercepted. Use the pinned-HTTPS option on untrusted networks.'}


def reset():
    global _cursor
    with _lock:
        _messages.clear();_cursor=0
