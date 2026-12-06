#!/usr/bin/env python3
"""TITAN local command-line interface; stdlib only, no arbitrary code execution."""
import argparse
import json
import urllib.request
import urllib.error

BASE='http://127.0.0.1:8000'

def call(path,payload=None):
    data=json.dumps(payload).encode('utf8') if payload is not None else None
    req=urllib.request.Request(BASE+path,data=data,headers={'Content-Type':'application/json'} if data else {},method='POST' if data else 'GET')
    with urllib.request.urlopen(req,timeout=10) as response:
        return json.load(response)

def main():
    p=argparse.ArgumentParser(description='Local JARVIS NEXUS TITAN tools')
    sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('status');sub.add_parser('profiles');sub.add_parser('skills');sub.add_parser('widgets');sub.add_parser('activity')
    for cmd in ('scan','compress','uncertainty'):
        q=sub.add_parser(cmd);q.add_argument('text',help='Input text; quoted at shell (avoid putting secrets in history).')
    args=p.parse_args()
    commands={'status':'/nexus/titan/status','profiles':'/nexus/titan/profiles','skills':'/nexus/titan/skills','widgets':'/nexus/titan/widgets','activity':'/nexus/titan/security/activity'}
    payload={'text':args.text} if hasattr(args,'text') else None
    if args.command=='scan':path='/nexus/titan/security/injection-scan'
    elif args.command=='compress':path='/nexus/titan/context/compress'
    elif args.command=='uncertainty':path='/nexus/titan/uncertainty'
    else:path=commands[args.command]
    try:print(json.dumps(call(path,payload),indent=2))
    except (urllib.error.URLError,TimeoutError,ValueError) as exc:
        raise SystemExit('JARVIS CLI error: '+str(exc)) from exc
if __name__=='__main__':main()
