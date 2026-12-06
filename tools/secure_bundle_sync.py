#!/usr/bin/env python3
"""Push/pull 15.3 encrypted JARVIS snapshots via certificate-pinned HTTPS.

Never decrypts or imports a received snapshot. Users inspect the bundle using
Integration Completion -> Preview, then explicitly approve any additive merge.
"""
from __future__ import annotations
import argparse
import base64
import getpass
import hashlib
import json
import os
import re
import sys
import urllib.parse
from pathlib import Path
from secure_note_sync import fingerprint_context

sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from backend.nexus_bundle_relay import MAX_BYTES
from urllib.request import Request


def request(context,url,token,path,body=None):
    data=json.dumps(body).encode() if body is not None else None
    if data is not None and len(data)>14_000_512:raise ValueError('Oversized request.')
    headers={'X-Jarvis-Token':token,'Content-Type':'application/json'}
    req=Request(url.rstrip('/')+path,data=data,headers=headers,method='POST' if data else 'GET')
    with context.open(req,timeout=35) as response:
        return json.loads(response.read(15_000_512))


def send(path,device,url,token,ctx):
    p=Path(path).expanduser().resolve(strict=True)
    if not p.is_file() or p.suffix.lower()!='.jvpack':raise ValueError('Select a JARVIS .jvpack encrypted bundle.')
    raw=p.read_bytes()
    if len(raw)>MAX_BYTES or not raw.startswith(b'JV-SYNC-153\0'):raise ValueError('Not a valid 15.3 encrypted package.')
    payload={'device':device,'sha256':hashlib.sha256(raw).hexdigest(),'bundle':base64.b64encode(raw).decode('ascii')}
    return request(ctx,url,token,'/sync/bundle/push',payload)


def receive(device,url,token,ctx,outdir,after=0):
    q=urllib.parse.urlencode({'device':device,'after':after})
    data=request(ctx,url,token,'/sync/bundle/pull?'+q)
    out=Path(outdir).expanduser().resolve();out.mkdir(parents=True,exist_ok=True)
    outputs=[]
    for item in data.get('entries',[]):
        raw=base64.b64decode(item['bundle'],validate=True)
        if len(raw)>MAX_BYTES or not raw.startswith(b'JV-SYNC-153\0'):raise ValueError('Invalid received package.')
        if hashlib.sha256(raw).hexdigest()!=item['sha256']:raise ValueError('Received bundle checksum mismatch.')
        dest=out/('encrypted_backup_'+str(item['sequence'])+'_'+item['id']+'.jvpack')
        with dest.open('xb') as fp:fp.write(raw)
        try:os.chmod(dest,0o600)
        except OSError:pass
        outputs.append(str(dest))
    return {'saved_encrypted_files':outputs,'last_sequence':data.get('last_sequence',after),
            'next_step':'In JARVIS, review each package before importing. Nothing is applied automatically.'}


def main():
    p=argparse.ArgumentParser(description='Encrypted JARVIS memory snapshot transfer, opt-in and review-only')
    p.add_argument('mode',choices=['send','receive'])
    p.add_argument('--url',required=True,help='https://HOST:8765 URL with no token or query')
    p.add_argument('--cert-sha256',required=True)
    p.add_argument('--device',required=True)
    p.add_argument('--input',help='Encrypted .jvpack file for sending')
    p.add_argument('--outdir',default='received-jarvis-backups')
    p.add_argument('--after',type=int,default=0)
    args=p.parse_args()
    if not re.fullmatch('[A-Za-z0-9_-]{1,32}',args.device):p.error('Invalid device name.')
    ctx=fingerprint_context(args.url,args.cert_sha256)
    token=getpass.getpass('JARVIS phone pairing token (hidden): ')
    if not token:p.error('Missing pairing token.')
    if args.mode=='send':
        if not args.input:p.error('--input is required for send')
        print(send(args.input,args.device,args.url,token,ctx))
    else:print(receive(args.device,args.url,token,ctx,args.outdir,args.after))

if __name__=='__main__':main()
