"""Migrated offline assertions from test_singularity_smoke.py; run only via isolated legacy audit."""

import os
import pathlib
import sqlite3
import tempfile
from contextlib import closing
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import nexus_singularity as s
from backend.main import app


def test_migrated_workflow():
    client = TestClient(app)
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        ws = root / 'allowed'
        ws.mkdir()
        (root / 'Downloads').mkdir()
        extension_root = root / 'fixture-extensions'
        (extension_root / 'extensions').mkdir(parents=True)
        (extension_root / 'extensions' / 'demo.json').write_text(
            '{"schema_version":1,"name":"Demo","steps":[{"action":"wait","seconds":1}]}',
            encoding='utf-8',
        )
        with patch.dict(os.environ, {'JARVIS_WORKSPACE': str(ws)}), patch.object(s, 'DB', root / 's.db'), patch.object(s.Path, 'home', return_value=root):
            assert client.get('/nexus/singularity/health').json()['version'] == '6.0.0'
            perms = client.get('/nexus/singularity/permissions').json()['items']
            assert len(perms) == 7
            assert client.put('/nexus/singularity/permissions/local_files', json={'enabled': False}).status_code == 200
            assert client.post('/nexus/singularity/project/preview', json={'name': 'My app', 'template': 'web'}).status_code == 403
            client.put('/nexus/singularity/permissions/local_files', json={'enabled': True})
            assert client.post('/nexus/singularity/project/preview', json={'name': '../breakout', 'template': 'web'}).status_code == 400
            p = client.post('/nexus/singularity/project/preview', json={'name': 'My app', 'template': 'web'})
            assert p.status_code == 200, p.text
            token = p.json()['token']
            assert client.post('/nexus/singularity/project/create', json={'token': token}).status_code == 403
            created = client.post('/nexus/singularity/project/create', json={'token': token, 'confirmed': True})
            assert created.status_code == 200, created.text
            assert (ws / 'My app' / 'index.html').exists()
            assert client.post('/nexus/singularity/project/create', json={'token': token, 'confirmed': True}).status_code == 400
            assert client.post('/nexus/singularity/project/preview', json={'name': 'My app', 'template': 'web'}).status_code == 400
            f = ws / 'notes.txt'
            f.write_text('This document contains project notes.')
            c = client.post('/nexus/singularity/context', json={'path': str(f)})
            assert 'project notes' in c.json()['excerpt'], c.text
            bad = root / 'outside.txt'
            bad.write_text('sensitive')
            assert client.post('/nexus/singularity/context', json={'path': str(bad)}).status_code == 400
            twin = client.post('/nexus/singularity/twin', json={'steps': [{'action': 'open_app', 'app': 'notepad'}]})
            assert twin.status_code == 200 and twin.json()['executed'] is False
            assert client.post('/nexus/singularity/twin', json={'steps': [{'action': 'shell', 'command': 'rm -rf /'}]}).status_code == 400
            db = ws / 'records.sqlite'
            with closing(sqlite3.connect(db)) as cx, cx:
                cx.execute('CREATE TABLE people(name TEXT,age INTEGER)')
                cx.execute('INSERT INTO people VALUES (?,?)', ('Ada', 37))
            assert client.post('/nexus/singularity/database/schema', json={'path': str(db)}).json()['schema'][0]['table'] == 'people'
            assert client.post('/nexus/singularity/database/query', json={'path': str(db), 'query': 'SELECT * FROM people'}).status_code == 403
            assert client.post('/nexus/singularity/database/query', json={'path': str(db), 'query': 'UPDATE people SET age=1', 'confirmed': True}).status_code == 400
            rows = client.post('/nexus/singularity/database/query', json={'path': str(db), 'query': 'SELECT * FROM people', 'confirmed': True}).json()['rows']
            assert rows == [['Ada', 37]], rows
            slides = client.post('/nexus/singularity/slides/preview', json={'title': 'My presentation', 'topics': 'Intro\nMethod\nResults'}).json()
            assert client.post('/nexus/singularity/slides/create', json={'token': slides['token']}).status_code == 403
            made = client.post('/nexus/singularity/slides/create', json={'token': slides['token'], 'confirmed': True})
            assert made.status_code == 200, made.text
            assert pathlib.Path(made.json()['file']).exists()
            docs = client.post('/nexus/singularity/documentation/preview', json={'path': str(ws / 'My app')}).json()
            assert client.post('/nexus/singularity/documentation/create', json={'token': docs['token'], 'confirmed': True}).json()['ok']
            assert (ws / 'My app' / 'JARVIS_PROJECT_GUIDE.md').exists()
            assert client.post('/nexus/singularity/documentation/create', json={'token': docs['token'], 'confirmed': True}).status_code == 400
            assert len(client.post('/nexus/singularity/study', json={'notes': 'HTML: HyperText Markup Language\nCSS: Cascading Style Sheets'}).json()['cards']) == 2
            quiz = client.post('/nexus/singularity/study/quiz', json={'notes': 'HTML: HyperText Markup Language\nCSS: Cascading Style Sheets\nHTTP: Hypertext Transfer Protocol'})
            assert quiz.status_code == 200 and len(quiz.json()['questions']) == 3, quiz.text
            with patch('backend.nexus_singularity.generate', return_value='SELECT name FROM people'):
                suggestion = client.post('/nexus/singularity/database/suggest', json={'path': str(db), 'query': 'List the names'})
                assert suggestion.status_code == 200 and suggestion.json()['suggested_sql'] == 'SELECT name FROM people', suggestion.text
            with patch('backend.nexus_singularity.generate', return_value='DROP TABLE people'):
                assert client.post('/nexus/singularity/database/suggest', json={'path': str(db), 'query': 'Delete everything'}).status_code == 400
            (ws / 'lookup-one.txt').write_text('x')
            assert any(x['name'] == 'lookup-one.txt' for x in client.post('/nexus/singularity/universal-search', json={'query': 'lookup'}).json()['files'])
            (root / 'Downloads' / 'picture.png').write_bytes(b'PNG bytes')
            preview = client.get('/nexus/singularity/organizer/preview').json()
            assert len(preview['items']) == 1
            assert client.post('/nexus/singularity/organizer/apply', json={'token': preview['token'], 'confirmed': False}).status_code == 403
            moved = client.post('/nexus/singularity/organizer/apply', json={'token': preview['token'], 'confirmed': True})
            assert moved.status_code == 200, moved.text
            assert moved.json()['moved'] == 1
            assert (root / 'Downloads' / 'JARVIS_Sorted' / 'Images' / 'picture.png').exists()
            undone = client.post('/nexus/singularity/organizer/undo', json={'receipt': moved.json()['receipt'], 'confirmed': True})
            assert undone.json()['restored'] == 1, undone.text
            assert (root / 'Downloads' / 'picture.png').exists()
            assert client.get('/nexus/singularity/diagnostics').json()['ok']
            assert client.get('/nexus/singularity/analytics').json()['ok']
            assert client.get('/nexus/singularity/history').json()['events']
            with patch.object(s, 'ROOT', extension_root):
                assert client.get('/nexus/singularity/extensions').json()['extensions']
            assert client.post('/nexus/singularity/device-notes', json={'title': 'phone', 'body': 'Call later'}).status_code == 200
            assert client.get('/nexus/singularity/device-notes').json()['notes'][0]['body'] == 'Call later'
            assert client.post('/nexus/singularity/video/frame', json={'image': 'data:image/jpeg;base64,' + 'A' * 700, 'question': 'What?', 'confirmed': False}).status_code == 403
            assert client.post('/nexus/singularity/project/preview', json={'name': 'bad<>name', 'template': 'web'}).status_code == 400
