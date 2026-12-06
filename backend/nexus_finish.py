"""JARVIS NEXUS v19: approval-bound Windows desktop workflow planning.

Planning is headless. Running is local only, one-time, time-limited and session-gated
at the API. It does not promise rollback for external actions. Never used by LAN peers.
"""
from __future__ import annotations

import hashlib
import ipaddress
import json
import logging
import os
import re
import secrets
import sqlite3
import threading
import time
from contextlib import contextmanager
from pathlib import Path
from urllib.parse import urlsplit

logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / 'data' / 'nexus_finish.db'
_LOCK = threading.RLock()
_CANCEL = threading.Event()
VALID_HOTKEYS = {'copy','paste','select_all','save','undo','new_tab','switch_window','volume_up','volume_down','volume_mute','play_pause'}
VALID_APPS = {'notepad','calculator','paint','file_explorer'}
KINDS = {'open_app','open_website','hotkey','type_text','click','wait','screenshot','search_files'}
TTL = 600

@contextmanager
def database():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK:
        c = sqlite3.connect(DB, timeout=10)
        c.row_factory = sqlite3.Row
        c.execute("PRAGMA secure_delete=ON")
        c.execute('''CREATE TABLE IF NOT EXISTS workflow(id TEXT PRIMARY KEY, created REAL NOT NULL,
            state TEXT NOT NULL, digest TEXT NOT NULL, steps TEXT NOT NULL, output TEXT NOT NULL)''')
        try:
            yield c
            c.commit()
        except BaseException:
            c.rollback(); raise
        finally: c.close()

def normalize(steps):
    if not isinstance(steps,list) or not 1<=len(steps)<=8:raise ValueError('Supply 1–8 reviewed steps.')
    approved=[]
    for row in steps:
        if not isinstance(row,dict):raise TypeError('Invalid automation step.')
        kind=row.get('action')
        if kind not in KINDS:raise PermissionError('Unapproved action. Shell commands, arbitrary apps, passwords, and hidden scripts are unavailable.')
        if kind=='open_app':
            name=row.get('app')
            if name not in VALID_APPS:raise PermissionError('Only approved desktop applications can open.')
            approved.append({'action':kind,'app':name})
        elif kind=='open_website':
            url=row.get('url')
            if not isinstance(url,str) or len(url)>500 or any(ord(c)<32 for c in url):raise ValueError('Invalid website URL.')
            u=urlsplit(url)
            if u.scheme!='https' or not u.hostname or u.username or u.password or u.fragment:raise PermissionError('Only plain public HTTPS website addresses are allowed.')
            try:
                ip=ipaddress.ip_address(u.hostname)
                if not ip.is_global:raise PermissionError('Non-public IP URLs are blocked.')
            except ValueError:pass
            if u.hostname.lower() in {'localhost','localhost.localdomain'} or u.hostname.lower().endswith(('.localhost','.local','.internal')):raise PermissionError('Private network URLs are blocked.')
            if u.port not in (None,443):raise PermissionError('Only standard HTTPS port 443 is supported.')
            approved.append({'action':kind,'url':url})
        elif kind=='hotkey':
            if row.get('name') not in VALID_HOTKEYS:raise PermissionError('Hotkey is not approved.')
            approved.append({'action':kind,'name':row['name']})
        elif kind=='type_text':
            text=row.get('text')
            if not isinstance(text,str) or len(text)>500 or any(ord(c)<32 and c not in '\t\n' for c in text):raise ValueError('Type-text requires up to 500 visible characters.')
            # Keeping actual reviewed text in the on-device plan is necessary to show exact intent;
            # it is never returned in receipts or logs.
            approved.append({'action':kind,'text':text})
        elif kind=='click':
            x,y=row.get('x'),row.get('y')
            if isinstance(x,bool) or isinstance(y,bool) or not isinstance(x,int) or not isinstance(y,int) or not 0<=x<16000 or not 0<=y<16000:raise ValueError('Click coordinates must be on the physical screen.')
            approved.append({'action':kind,'x':x,'y':y})
        elif kind=='wait':
            seconds=row.get('seconds',1)
            if isinstance(seconds,bool) or not isinstance(seconds,(int,float)) or not 0<=seconds<=3:raise ValueError('Wait may be 0–3 seconds.')
            approved.append({'action':kind,'seconds':float(seconds)})
        elif kind=='search_files':
            query=row.get('query')
            if not isinstance(query,str) or not 2<=len(query)<=80:raise ValueError('Search requires 2–80 characters.')
            approved.append({'action':kind,'query':query,'limit':min(10,max(1,int(row.get('limit',5))))})
        else:approved.append({'action':kind})
    return approved

def digest_for(steps):return hashlib.sha256(json.dumps(steps,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()

def preview(steps):
    planned=normalize(steps);digest=digest_for(planned);ref=secrets.token_hex(12)
    with database() as c:c.execute('INSERT INTO workflow VALUES (?,?,?,?,?,?)',(ref,time.time(),'reviewed',digest,json.dumps(planned), '[]'))
    return {'ok':True,'id':ref,'sha256':digest,'expires_in_seconds':TTL,'steps':planned,
        'scope':'Only allowlisted local desktop actions. Explicit confirmation required. External effects cannot be rolled back.',
        'recording':False,'remote_execution':False}

def allowed():
    # Apply the same safety and user-selected privacy policies when called from CLI.
    from backend import nexus_pro, nexus_stable
    if nexus_stable.guard_flags()['safe_mode']:raise PermissionError('Safe mode prevents desktop actions.')
    if not nexus_pro.permissions()['tools'].get('automation',False):raise PermissionError('PRO automation privacy switch is disabled.')
    if os.getenv('JARVIS_ALLOW_DESKTOP_ACTIONS','0')!='1':raise PermissionError('Desktop actions are disabled until JARVIS_ALLOW_DESKTOP_ACTIONS=1 is set for this process.')

def run(ref,sha256,confirmed=False,driver=None):
    if confirmed is not True:raise PermissionError('Explicit desktop workflow confirmation is required.')
    allowed()
    if not isinstance(ref,str) or not re.fullmatch('[a-f0-9]{24}',ref) or not isinstance(sha256,str):raise ValueError('Invalid workflow ID or hash.')
    with database() as c:
        row=c.execute('SELECT * FROM workflow WHERE id=?',(ref,)).fetchone()
        if not row:raise ValueError('Reviewed workflow not found.')
        if row['state']!='reviewed':raise PermissionError('This workflow has already been claimed or finished.')
        if time.time()-row['created']>TTL:raise PermissionError('Review expired; preview a new workflow.')
        if not secrets.compare_digest(row['digest'],sha256):raise PermissionError('Approved hash differs from the preview.')
        steps=json.loads(row['steps'])
        if not secrets.compare_digest(digest_for(steps),sha256):raise PermissionError('Stored workflow was modified after review.')
        # Claim before effects; concurrent or repeated attempts are refused.
        c.execute("UPDATE workflow SET state='running' WHERE id=? AND state='reviewed'",(ref,))
    _CANCEL.clear()
    if driver is None:
        from backend import (
            automation as driver,  # GUI imported only after permission/approval.
        )
    receipts=[];failed=False
    try:
        for i,step in enumerate(steps,1):
            if _CANCEL.is_set():raise RuntimeError('User canceled the workflow between steps.')
            kind=step['action']
            if kind=='open_app':result=driver.open_app(step['app'])
            elif kind=='open_website':result=driver.open_website(step['url'])
            elif kind=='hotkey':result=driver.press_hotkey(step['name'])
            elif kind=='type_text':result=driver.type_text(step['text'])
            elif kind=='click':result=driver.click_screen(step['x'],step['y'])
            elif kind=='wait':time.sleep(step['seconds']);result={'ok':True}
            elif kind=='screenshot':result=driver.save_screenshot()
            elif kind=='search_files':result=driver.search_files(step['query'],step['limit'])
            else:raise RuntimeError('Unexpected workflow action.')
            # Never persist or return typed text, file matches, URLs, or screenshots.
            receipts.append({'step':i,'action':kind,'ok':result.get('ok') is True})
            if result.get('ok') is not True:raise RuntimeError(f'Action {i} was not successful.')
    except Exception as exc:
        logger.exception("Reviewed workflow action failed; recording receipt (%s)", type(exc).__name__, exc_info=(RuntimeError, RuntimeError("Original exception message redacted."), exc.__traceback__))
        failed=True
        receipts.append({'step':len(receipts)+1,'ok':False,'error_type':type(exc).__name__})
    finally:
        with database() as c:c.execute("UPDATE workflow SET state=?,output=?,steps=\'[]\' WHERE id=?",('failed' if failed else 'completed',json.dumps(receipts),ref))
    return {'ok':not failed,'id':ref,'state':'failed' if failed else 'completed','receipts':receipts,
        'note':'Only the named approved desktop steps were attempted; effects in other apps cannot be undone.'}

def cancel():
    _CANCEL.set()
    return {'ok':True,'note':'Stops at the next step boundary; it cannot reverse a click or text already entered.'}

def status():
    with database() as c:
        rows=c.execute('SELECT state,COUNT(*) AS total FROM workflow GROUP BY state').fetchall()
    return {'ok':True,'counts':{r['state']:r['total'] for r in rows},'enabled':os.getenv('JARVIS_ALLOW_DESKTOP_ACTIONS')=='1',
       'limitations':'External applications are not transactional. Approval expires in 10 minutes; no remote desktop execution.'}
