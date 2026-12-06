"""Migrated advanced integration checks on synthetic data."""
import os
import sqlite3
import ssl
import tempfile
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import httpx
from fastapi.testclient import TestClient

from backend import nexus_services as svc
from backend.main import app


def test_migrated_advanced(legacy_https):
    assigned_target, _fingerprint, cert_dir = legacy_https
    cli = TestClient(app)
    with tempfile.TemporaryDirectory() as d:
        workspace = Path(d)
        pdf = workspace / 'sample.pdf'
        py = workspace / 'example.py'
        py.write_text('print("hi")')
        from reportlab.pdfgen import canvas
        c = canvas.Canvas(str(pdf))
        c.drawString(80, 730, 'JARVIS verified PDF integration')
        c.save()
        with patch.dict(os.environ, {'JARVIS_WORKSPACE': d}):
            read = svc.read_document(str(pdf))
            assert 'JARVIS verified' in read['content'], read
            code = svc.read_document(str(py))
            assert 'print(' in code['content']
            print('PDF extraction:', read['content'].strip())
            with patch.object(svc, 'generate', return_value='Verified content summary'):
                summary = cli.post('/nexus/document', json={'path': str(pdf), 'question': 'What is mentioned?'}).json()
                assert summary['answer'] == 'Verified content summary'
            assert cli.post('/nexus/document', json={'path': '/etc/passwd', 'question': 'Read this'}).status_code == 400
        with patch.object(svc, 'DATA', workspace), patch.object(svc, 'DB', workspace / 'schedule.db'):
            with closing(sqlite3.connect(svc.DB)) as conn, conn:
                conn.execute('CREATE TABLE reminders(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,due_at TEXT,completed INTEGER DEFAULT 0,delivered INTEGER DEFAULT 0,created_at TEXT)')
            svc.setup_db()
            with closing(sqlite3.connect(svc.DB)) as conn, conn:
                columns = [r[1] for r in conn.execute('PRAGMA table_info(reminders)')]
            assert 'action_steps' in columns
            with patch.object(svc, 'generate', return_value='{"steps":[{"action":"screenshot"}]}'):
                planned = cli.post('/nexus/agent/plan', json={'task': 'Save a screenshot'}).json()
            assert planned['steps'] == [{'action': 'screenshot'}]
            scheduled = cli.post('/nexus/schedules', json={'plan_id': planned['plan_id'], 'title': 'Screenshot demo', 'due_at': '2032-04-01T10:00:00+05:30', 'confirmed': True})
            assert scheduled.status_code == 200, scheduled.text
            schedule = scheduled.json()
            print('Schedule:', schedule['message'])
            assert cli.post('/nexus/schedules/' + str(schedule['id']) + '/run', json={'confirmed': True}).status_code == 400
            with closing(sqlite3.connect(svc.DB)) as conn, conn:
                conn.execute("UPDATE reminders SET due_at='2020-01-01T00:00:00+00:00' WHERE id=?", (schedule['id'],))
            assert len(cli.get('/nexus/reminders/due').json()['due']) == 1
            with patch('backend.automation.run_workflow', return_value={'ok': True, 'message': 'Simulated screenshot'}):
                executed = cli.post('/nexus/schedules/' + str(schedule['id']) + '/run', json={'confirmed': True})
                assert executed.status_code == 200 and executed.json()['ok'], executed.text
            assert not cli.get('/nexus/reminders').json()['reminders']
    try:
        status = cli.post('/nexus/phone/start', json={'confirmed': True})
        assert status.status_code == 200, status.text
        link = status.json()['url']
        assert '?token=' in link
        token = link.split('token=')[1]
        with httpx.Client(timeout=3, verify=ssl.create_default_context(cafile=str(cert_dir / 'cert.pem')), trust_env=False) as client:
            endpoint = assigned_target
            unauth = client.post(endpoint + '/request', json={'command': 'open calc'})
            assert unauth.status_code == 403
            authorized = client.post(endpoint + '/request', headers={'X-Jarvis-Token': token}, json={'command': 'open calc'})
            assert authorized.status_code == 200
            queued = cli.get('/nexus/phone/requests').json()['requests']
            assert len(queued) == 1 and queued[0]['command'] == 'open calc'
            print('Phone pairing and approval queue:', queued)
    finally:
        cli.post('/nexus/phone/stop')
