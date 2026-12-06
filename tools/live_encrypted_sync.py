#!/usr/bin/env python3
"""JARVIS v19 opt-in bi-directional memory sync over pinned HTTPS ciphertext relay.

Pair token and encryption passphrase live only in this process's memory. No key or
passphrase is stored on disk. Only legacy memories, compartments and selected
non-secret preferences can merge; no executable tasks or authorizations sync.
"""
from __future__ import annotations
import argparse
import getpass
import hashlib
import json
import re
import sys
import time
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from secure_bundle_sync import send,receive
from secure_note_sync import fingerprint_context


def _snapshots():
    from backend import nexus_completion_plus
    return nexus_completion_plus

def content_digest():
    payload=_snapshots()._payload(include_legacy=True)
    # Exclude unstable local export timestamps, source IDs, and non-data metadata.
    content={'legacy':sorted({r['content'] for r in payload['legacy_memories']}),
             'compartments':sorted((r['id'],r['compartment'],r['content']) for r in payload['compartment_memories']),
             'preferences':sorted((r['key'],r['value']) for r in payload['preferences'])}
    return hashlib.sha256(json.dumps(content,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()

class SyncSession:
    def __init__(self,url,fingerprint,device,token,passphrase,auto_import=False,apply_preferences=False):
        if not re.fullmatch('[A-Za-z0-9_-]{1,32}',device):raise ValueError('Device name must be 1–32 letters/numbers/_/-.')
        if len(passphrase)<14:raise ValueError('Use an encryption passphrase of at least 14 characters.')
        if not token or len(token)>256:raise ValueError('Invalid pairing token.')
        self.url=url;self.context=fingerprint_context(url,fingerprint)
        self.device=device;self.token=token;self.passphrase=passphrase
        self.auto_import=bool(auto_import);self.apply_preferences=bool(apply_preferences)
        if self.apply_preferences and not self.auto_import:raise ValueError('Preference sync requires --auto-import.')
        self.after=0;self.last_sent=None

    def cycle(self):
        snapshots=_snapshots()
        inbox=snapshots.EXPORTS/'received'
        result=receive(self.device,self.url,self.token,self.context,inbox,self.after)
        saved=result.get('saved_encrypted_files',[])
        accepted=0;added=0;conflicts=0
        for path in saved:
            # Ciphertext is stored in a local package folder; preview checks tag before any import.
            if self.auto_import:
                preview=snapshots.import_preview(path,self.passphrase)
                # Additive merge, never overwrite local differing records.
                report=snapshots.import_apply(path,self.passphrase,preview['sha256'],
                    confirmed=True,apply_preferences=self.apply_preferences)
                accepted+=1;added+=report['legacy_added']+report['compartment_added'];conflicts+=report['conflicts_skipped']
        self.after=result['last_sequence']
        digest=content_digest()
        sent=False
        if digest!=self.last_sent:
            exported=snapshots.export_bundle(self.passphrase,confirmed=True)
            try:
                send(exported['path'],self.device,self.url,self.token,self.context)
                self.last_sent=digest;sent=True
            finally:
                # Export is a temporary transfer copy. Local vault data remains unchanged.
                Path(exported['path']).unlink(missing_ok=True)
        return {'sent':sent,'encrypted_received':len(saved),'imported_packages':accepted,
            'memories_added':added,'conflicts_skipped':conflicts,'cursor':self.after,
            'preferences_enabled':self.apply_preferences,
            'scope':'non-secret preferences and additive memory only'}

def main():
    p=argparse.ArgumentParser(description='Opt-in encrypted JARVIS v19 memory syncing. Run on each paired computer.')
    p.add_argument('--url',required=True,help='https://HOST:8765 (no query string or token)')
    p.add_argument('--cert-sha256',required=True,help='Pinned SHA-256 TLS certificate fingerprint')
    p.add_argument('--device',required=True,help='Unique name on each computer')
    p.add_argument('--mode',choices=['once','watch'],default='once')
    p.add_argument('--interval',type=int,default=90,help='Watch polling seconds, 30–3600')
    p.add_argument('--auto-import',action='store_true',help='Explicitly allow automatic additive memory import while running')
    p.add_argument('--sync-preferences',action='store_true',help='Also apply non-secret display preferences')
    args=p.parse_args()
    if not 30<=args.interval<=3600:p.error('Interval must be 30–3600 seconds.')
    token=getpass.getpass('Pairing token (not stored): ')
    phrase=getpass.getpass('Encryption passphrase (not stored): ')
    s=SyncSession(args.url,args.cert_sha256,args.device,token,phrase,args.auto_import,args.sync_preferences)
    print('Sync process started. TLS is certificate-pinned. No permissions, commands, or credentials are synced.')
    while True:
        try:print(json.dumps(s.cycle(),sort_keys=True))
        except (OSError,ValueError,PermissionError) as e:
            print('Sync cycle failed without switching to insecure transport:',type(e).__name__,str(e)[:130],file=sys.stderr)
            if args.mode!='watch':raise SystemExit(1)
        if args.mode!='watch':break
        try:time.sleep(args.interval)
        except KeyboardInterrupt:break
    print('Sync process stopped; in-memory pairing secrets are discarded.')
if __name__=='__main__':main()
