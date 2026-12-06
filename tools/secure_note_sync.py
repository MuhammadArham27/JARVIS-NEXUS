#!/usr/bin/env python3
"""Opt-in, E2E-encrypted, short-lived note relay between two paired devices.

Works with existing phone bridge. Use pinned HTTPS. No settings, code, files, or
AI commands are ever applied. Both devices must know the same passphrase.
"""
from __future__ import annotations
import argparse
import base64
import getpass
import hashlib
import http.client
import hmac
import json
import os
import ssl
import time
import urllib.request
import urllib.parse
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt


def encrypt_note(note: str, passphrase: str) -> dict:
    if len(passphrase)<12:raise ValueError('Use a shared passphrase of at least 12 characters.')
    raw=note.encode('utf-8')
    if len(raw)>16000:raise ValueError('Note exceeds 16KB.')
    salt=os.urandom(16);nonce=os.urandom(12)
    key=Scrypt(salt=salt,length=32,n=2**14,r=8,p=1).derive(passphrase.encode())
    cipher=AESGCM(key).encrypt(nonce,raw,b'JARVIS-SYNC-v1')
    return {k:base64.b64encode(v).decode('ascii') for k,v in [('salt',salt),('nonce',nonce),('ciphertext',cipher)]}


def decrypt_note(envelope:dict, passphrase:str) -> str:
    if len(passphrase)<12:raise ValueError('Shared passphrase is too short.')
    salt=base64.b64decode(envelope['salt'],validate=True);nonce=base64.b64decode(envelope['nonce'],validate=True)
    cipher=base64.b64decode(envelope['ciphertext'],validate=True)
    if len(salt)!=16 or len(nonce)!=12:raise ValueError('Invalid envelope')
    key=Scrypt(salt=salt,length=32,n=2**14,r=8,p=1).derive(passphrase.encode())
    return AESGCM(key).decrypt(nonce,cipher,b'JARVIS-SYNC-v1').decode('utf-8')


class PinnedHTTPSHandler(urllib.request.HTTPSHandler):
    """Pins every TLS connection; does not silently trust a changed certificate."""
    def __init__(self, expected):
        super().__init__()
        self.expected=expected.lower().replace(':','')
        if len(self.expected)!=64 or any(c not in '0123456789abcdef' for c in self.expected):
            raise ValueError('Expected a 64-character SHA-256 certificate fingerprint.')

    def https_open(self, req):
        expected=self.expected
        class PinnedConnection(http.client.HTTPSConnection):
            def __init__(self, host, **kw):
                kw['context']=ssl._create_unverified_context()
                super().__init__(host,**kw)
            def connect(self):
                super().connect()
                actual=hashlib.sha256(self.sock.getpeercert(binary_form=True)).hexdigest()
                if not hmac.compare_digest(actual,expected):
                    self.close()
                    raise ssl.SSLError('The server TLS certificate fingerprint changed.')
        return self.do_open(PinnedConnection,req)


def fingerprint_context(url, expected):
    parts=urllib.parse.urlsplit(url)
    if parts.scheme!='https' or parts.hostname not in (parts.netloc or ''):
        raise ValueError('Require an https:// LAN URL without embedded credentials.')
    if parts.username or parts.password or parts.query or parts.fragment:
        raise ValueError('Pairing URL must not contain a token or query string.')
    return urllib.request.build_opener(PinnedHTTPSHandler(expected))


def request(url,token,route,body=None,context=None):
    target=url.rstrip('/')+route
    data=json.dumps(body).encode() if body is not None else None
    headers={'X-Jarvis-Token':token}
    if data is not None:headers['Content-Type']='application/json'
    r=urllib.request.Request(target,data=data,headers=headers,method='POST' if data is not None else 'GET')
    with context.open(r,timeout=9) as ans:
        return json.loads(ans.read(150000).decode())


def run():
    parser=argparse.ArgumentParser(description='E2E-encrypted opt-in JARVIS note synchronization')
    parser.add_argument('mode',choices=['send','pull','watch'])
    parser.add_argument('--url',required=True,help='HTTPS pairing base URL, without token')
    parser.add_argument('--cert-sha256',required=True,help='SHA256 fingerprint of verified server certificate')
    parser.add_argument('--device',required=True,help='Unique device name (e.g. laptop1)')
    parser.add_argument('--input',help='UTF-8 note file for send mode')
    parser.add_argument('--outdir',default='received-notes',help='For incoming notes; no files are automatically opened')
    parser.add_argument('--interval',type=int,default=10,help='Polling interval in watch mode (min 5 seconds)')
    args=parser.parse_args()
    if not (1<=len(args.device)<=32) or not all(c.isalnum() or c in '-_' for c in args.device):
        parser.error('Invalid device name')
    context=fingerprint_context(args.url,args.cert_sha256)
    token=getpass.getpass('JARVIS phone pairing token (input hidden): ').strip()
    phrase=getpass.getpass('Shared encryption passphrase (min 12 chars): ')
    if len(phrase)<12:parser.error('Passphrase too short')
    if args.mode=='send':
        if not args.input:parser.error('send requires --input')
        file=Path(args.input)
        if file.stat().st_size>16000:parser.error('Input too large')
        encrypted=encrypt_note(file.read_text('utf-8'),phrase)
        result=request(args.url,token,'/sync/push',{'device':args.device,'envelope':encrypted},context)
        print('Encrypted note sent:',result.get('sequence'))
        return
    after=0
    out=Path(args.outdir).resolve();out.mkdir(parents=True,exist_ok=True)
    while True:
        q=urllib.parse.urlencode({'after':after,'device':args.device})
        results=request(args.url,token,'/sync/pull?'+q,context=context)
        for e in results['entries']:
            try:plaintext=decrypt_note(e['envelope'],phrase)
            except Exception:print('Could not decrypt a note (wrong passphrase or tampered data).');continue
            target=out/f"note_{e['sequence']:08d}_{e['id']}.txt"
            target.write_text(plaintext,encoding='utf-8')
            try:os.chmod(target,0o600)
            except OSError:pass
            print('Decrypted received note:',target)
        after=results.get('last_sequence',after)
        if args.mode!='watch':break
        time.sleep(max(5,args.interval))

if __name__=='__main__':run()
