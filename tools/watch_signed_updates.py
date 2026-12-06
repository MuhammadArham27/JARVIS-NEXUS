#!/usr/bin/env python3
"""Opt-in signed release feed monitor: HTTPS pinning, bounded download, signature
verification and staging. Never installs a release while JARVIS is running.
"""
import argparse,json,os,re,sys,time,urllib.parse,urllib.request
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend import nexus_complete as core,nexus_release_v19 as release
from secure_note_sync import fingerprint_context

MAX_ARCHIVE=180_000_000

def check_once(url,cert_sha256,publisher_public_key):
    opener=fingerprint_context(url,cert_sha256)
    base=url.rstrip('/')+'/'
    with opener.open(urllib.request.Request(urllib.parse.urljoin(base,'manifest.json')),timeout=15) as response:
        manifest=response.read(12000)
    if len(manifest)>11000:raise ValueError('Release manifest is too large.')
    obj=json.loads(manifest)
    filename=obj.get('filename')
    if not isinstance(filename,str) or not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,95}\.zip',filename):
        raise PermissionError('Untrusted release archive file name.')
    if not isinstance(obj.get('sha256'),str) or not re.fullmatch('[a-f0-9]{64}',obj['sha256']):
        raise PermissionError('Invalid signed release digest.')
    workspace=core.workspace_root()
    folder=workspace/'v19_updates';folder.mkdir(parents=True,exist_ok=True)
    stamp=folder/'last-staged.json'
    if stamp.is_file() and not stamp.is_symlink():
        try:
            previous=json.loads(stamp.read_text(encoding='utf8'))
            if previous.get('sha256')==obj['sha256'] and previous.get('version')==obj.get('version'):
                return {'ok':True,'version':obj.get('version'),'stage_id':previous.get('stage_id'),
                        'unchanged':True,'automatic_install':False}
        except (ValueError,OSError):pass
    if folder.is_symlink():raise PermissionError('Update folder cannot be a symbolic link.')
    destination=folder/filename
    manifest_path=folder/'manifest.json'
    temp=destination.with_suffix('.download')
    try:
        with opener.open(urllib.request.Request(urllib.parse.urljoin(base,filename)),timeout=45) as response, temp.open('wb') as out:
            total=0
            while True:
                chunk=response.read(1024*1024)
                if not chunk:break
                total+=len(chunk)
                if total>MAX_ARCHIVE:raise PermissionError('Release download exceeds size limit.')
                out.write(chunk)
        if destination.is_symlink() or manifest_path.is_symlink():raise PermissionError('Release workspace contains a symbolic link.')
        os.replace(temp,destination)
        manifest_path.write_bytes(manifest)
        # Existing signature verifier checks both the signed ZIP digest and Ed25519 signature.
        result=release.stage_signed('v19_updates/manifest.json',f'v19_updates/{filename}',publisher_public_key,confirmed=True)
        stamp.write_text(json.dumps({'sha256':obj['sha256'],'version':result['version'],'stage_id':result['id']}),encoding='utf8')
        return {'ok':True,'version':result['version'],'stage_id':result['id'],'files':result['files'],
           'automatic_install':False,'message':'Signed update staged. Close JARVIS and manually approve apply to install.'}
    finally:temp.unlink(missing_ok=True)

def main():
    p=argparse.ArgumentParser(description='Watch a pinned-HTTPS signed JARVIS release feed and stage verified updates')
    p.add_argument('--feed',required=True,help='https://HOST/updates/ (no tokens, path under trusted server)')
    p.add_argument('--cert-sha256',required=True)
    p.add_argument('--publisher-key',required=True,help='Independently trusted .pub file relative to JARVIS_WORKSPACE')
    p.add_argument('--mode',choices=['once','watch'],default='once')
    p.add_argument('--interval',type=int,default=3600,help='Watch poll seconds, minimum 900')
    args=p.parse_args()
    if args.interval<900:p.error('Poll interval must be at least 900 seconds.')
    previous=None
    while True:
        try:
            answer=check_once(args.feed,args.cert_sha256,args.publisher_key)
            if answer['version']!=previous:
                print(json.dumps(answer,indent=2));previous=answer['version']
        except (PermissionError,ValueError,OSError) as exc:
            print('Update check rejected:',str(exc)[:160],file=sys.stderr)
            if args.mode!='watch':raise SystemExit(1)
        if args.mode!='watch':break
        try:time.sleep(args.interval)
        except KeyboardInterrupt:break
if __name__=='__main__':main()
