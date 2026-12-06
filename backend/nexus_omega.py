"""NEXUS OMEGA: local workflows, privacy-preserving activity history, and model check.
All desktop execution requires confirmation. No chat text, documents, email or tokens logged.
"""
from __future__ import annotations

import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path
from urllib.parse import urlparse

import httpx

from backend.automation import APP_ALLOWLIST, HOTKEY_ALLOWLIST, run_workflow
from backend.core.sqlite_connection import ClosingConnection

DB = Path(__file__).resolve().parent.parent / 'data' / 'nexus_omega.db'

def setup():
    DB.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(DB, factory=ClosingConnection) as c:
        c.execute('CREATE TABLE IF NOT EXISTS blueprints (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, steps TEXT NOT NULL, created_at TEXT NOT NULL)')
        c.execute('CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY AUTOINCREMENT, action TEXT NOT NULL, timestamp TEXT NOT NULL, outcome TEXT NOT NULL)')

def stamp(): return datetime.now(UTC).isoformat()

ALLOWED = {'open_app','open_website','search_files','hotkey','wait','screenshot'}
def validate_steps(steps):
    if not isinstance(steps,list) or not 1 <= len(steps) <= 8:
        raise ValueError('Blueprint needs 1–8 approved steps.')
    cleaned=[]
    for idx, raw in enumerate(steps,1):
        if not isinstance(raw, dict) or not isinstance(raw.get('action'), str) or raw['action'] not in ALLOWED:
            raise ValueError(f'Step {idx}: unsupported action.')
        action=raw['action']; step={'action':action}
        if action=='open_app':
            name=str(raw.get('app','')).strip().lower()
            if name not in APP_ALLOWLIST: raise ValueError(f'Step {idx}: app is not allowed.')
            step['app']=name
        elif action=='hotkey':
            name=str(raw.get('name','')).strip().lower()
            if name not in HOTKEY_ALLOWLIST: raise ValueError(f'Step {idx}: shortcut is not allowed.')
            step['name']=name
        elif action=='open_website':
            url=str(raw.get('url','')).strip(); p=urlparse(url)
            if len(url)>500 or p.scheme not in ('http','https') or not p.hostname or p.username or p.password:
                raise ValueError(f'Step {idx}: provide an http(s) URL with no credentials.')
            step['url']=url
        elif action=='search_files':
            query=str(raw.get('query','')).strip()
            if not 1<=len(query)<=120: raise ValueError(f'Step {idx}: search query must be 1–120 characters.')
            step.update(query=query,limit=10)
        elif action=='wait':
            if isinstance(raw.get('seconds'), bool):
                raise ValueError(f'Step {idx}: invalid delay.')
            try: seconds=float(raw.get('seconds',1))
            except (ValueError,TypeError): raise ValueError(f'Step {idx}: invalid delay.')
            if not 0 <= seconds <= 5: raise ValueError(f'Step {idx}: delay must be 0–5 seconds.')
            step['seconds']=seconds
        cleaned.append(step)
    return cleaned

def list_blueprints():
    setup()
    with sqlite3.connect(DB, factory=ClosingConnection) as c:
        c.row_factory=sqlite3.Row
        rows=c.execute('SELECT * FROM blueprints ORDER BY id DESC LIMIT 100').fetchall()
    return [{**dict(row),'steps':json.loads(row['steps'])} for row in rows]

def add_blueprint(name,steps):
    name=name.strip()
    if not 2<=len(name)<=70: raise ValueError('Name must be 2–70 characters.')
    clean=validate_steps(steps);setup()
    with sqlite3.connect(DB, factory=ClosingConnection) as c:
        cur=c.execute('INSERT INTO blueprints(name,steps,created_at) VALUES(?,?,?)',(name,json.dumps(clean),stamp()))
    record('blueprint_saved')
    return {'ok':True,'id':cur.lastrowid,'name':name,'steps':clean}

def delete_blueprint(id):
    setup()
    with sqlite3.connect(DB, factory=ClosingConnection) as c: changed=c.execute('DELETE FROM blueprints WHERE id=?',(id,)).rowcount
    if changed: record('blueprint_deleted')
    return {'ok':bool(changed)}

def run_blueprint(id):
    setup()
    with sqlite3.connect(DB, factory=ClosingConnection) as c: row=c.execute('SELECT steps FROM blueprints WHERE id=?',(id,)).fetchone()
    if row is None: raise ValueError('Blueprint not found.')
    result=run_workflow(validate_steps(json.loads(row[0])))
    record('blueprint_executed','success' if result.get('ok') else 'failed')
    return result

KNOWN={'blueprint_saved','blueprint_deleted','blueprint_executed','screen_review',
 'document_analysis','code_assistance','online_search','agent_plan','agent_execute',
 'agent_schedule','reminder_created','reminder_completed','email_send','inbox_check',
 'camera_face_enroll','camera_face_check','camera_face_delete','gesture_recognition',
 'phone_bridge_start','phone_bridge_stop','automation_action','memory_change'}

def record(action,outcome='success'):
    if action not in KNOWN: return
    try:
        setup()
        with sqlite3.connect(DB, factory=ClosingConnection) as c:
            c.execute('INSERT INTO events(action,timestamp,outcome) VALUES(?,?,?)',(action,stamp(),outcome))
            c.execute('DELETE FROM events WHERE id NOT IN (SELECT id FROM events ORDER BY id DESC LIMIT 300)')
    except (OSError,sqlite3.Error): pass

def list_events():
    setup()
    with sqlite3.connect(DB, factory=ClosingConnection) as c:
        c.row_factory=sqlite3.Row
        return [dict(r) for r in c.execute('SELECT * FROM events ORDER BY id DESC LIMIT 80')]

def clear_events():
    setup()
    with sqlite3.connect(DB, factory=ClosingConnection) as c: c.execute('DELETE FROM events')
    return {'ok':True}

async def local_models():
    from backend.models import OLLAMA_URL
    base=str(OLLAMA_URL).rstrip('/')
    for suffix in ('/api/generate','/api/chat'):
        base = base.removesuffix(suffix)
    try:
        async with httpx.AsyncClient(timeout=3) as c:
            result=await c.get(base+'/api/tags');result.raise_for_status()
        models=[{'name':str(m.get('name',''))[:100], 'size_gb':round(int(m.get('size',0))/1024**3,2)} for m in result.json().get('models',[])[:40]]
        return {'ok':True,'online':True,'models':models,'message':'Local Ollama connected.'}
    except (httpx.HTTPError,ValueError,KeyError,TypeError):
        return {'ok':True,'online':False,'models':[], 'message':'Ollama is unavailable. Start Ollama to enable local AI.'}
