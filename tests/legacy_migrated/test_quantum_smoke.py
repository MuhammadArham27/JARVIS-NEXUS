"""Migrated offline assertions from test_quantum_smoke.py; run only via isolated legacy audit."""

import os
import pathlib
import tempfile
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import nexus_quantum as q
from backend import nexus_singularity as s
from backend.main import app


def test_migrated_workflow():
    client = TestClient(app)
    with tempfile.TemporaryDirectory() as tmp:
        r = pathlib.Path(tmp)
        ws = r / 'workspace'
        ws.mkdir()
        data = r / 'data'
        data.mkdir()
        (ws / 'project.py').write_text('API_KEY = "abcxyzlongsecret"\n# a python project that searches data\nprint("ok")')
        (ws / 'notes.md').write_text('Personal assistant quantum research notes')
        (r / 'outside.py').write_text('Super secret outside')
        with patch.dict(os.environ, {'JARVIS_WORKSPACE': str(ws)}), patch.object(q, 'DATA', data), patch.object(q, 'DB', data / 'quantum.db'), patch.object(s, 'DB', data / 'singularity.db'), patch.object(s.Path, 'home', return_value=r):
            assert client.get('/nexus/quantum/health').json()['version'] == '7.0.0'
            perms = client.get('/nexus/quantum/permissions').json()['items']
            assert len(perms) == 10
            assert client.post('/nexus/quantum/browser/preview', json={'url': 'http://localhost'}).status_code == 403
            assert client.post('/nexus/quantum/browser/preview', json={'url': 'https://127.0.0.1/'}).status_code == 403
            assert client.post('/nexus/quantum/sandbox/run', json={'language': 'python', 'source': 'print(1)', 'confirmed': False}).status_code == 403
            assert client.post('/nexus/quantum/sandbox/run', json={'language': 'python', 'source': 'print(1)', 'confirmed': True}).status_code == 403
            assert client.put('/nexus/quantum/permissions/sandbox', json={'enabled': True}).status_code == 200
            # Offline QA must never depend on host Docker availability.
            with patch.object(q, 'docker_available', return_value=False) as available:
                response = client.post('/nexus/quantum/sandbox/run', json={'language': 'python', 'source': 'print(1)', 'confirmed': True})
                assert response.status_code in (400, 503), response.text
                available.assert_called_once()
            assert client.post('/nexus/quantum/files/search', json={'folder': str(ws), 'query': 'python project'}).json()['results'][0]['title'] == 'project.py'
            assert client.post('/nexus/quantum/files/search', json={'folder': str(r), 'query': 'secret'}).status_code == 403
            assert client.post('/nexus/quantum/files/inspect', json={'path': str(ws / 'project.py')}).json()['checks']
            assert client.post('/nexus/quantum/files/inspect', json={'path': str(r / 'outside.py')}).status_code in (400, 403)
            clean = client.post('/nexus/quantum/redact', json={'text': 'My email is test@example.com; password=LONGSECRETPASS'}).json()
            assert clean['redactions'] >= 2 and 'test@example.com' not in clean['text']
            queue = client.post('/nexus/quantum/tasks', json={'kind': 'diagnostics', 'payload': {}}).json()
            identifier = queue['id']
            assert client.post('/nexus/quantum/tasks/' + identifier + '/run', json={'confirmed': False}).status_code == 403
            result = client.post('/nexus/quantum/tasks/' + identifier + '/run', json={'confirmed': True})
            assert result.status_code == 200, result.text
            assert result.json()['status'] == 'done'
            assert client.post('/nexus/quantum/tasks/' + identifier + '/run', json={'confirmed': True}).status_code == 400
            assert client.post('/nexus/quantum/tasks', json={'kind': 'shell', 'payload': {'command': 'rm -rf /'}}).status_code == 400
            assert client.post('/nexus/quantum/meeting/extract', json={'transcript': 'Ava: I will prepare the demo by Friday.\nBen: We need tests.'}).status_code == 403
            client.put('/nexus/quantum/permissions/meeting', json={'enabled': True})
            speakers = client.post('/nexus/quantum/meeting/extract', json={'transcript': 'Ava: I will prepare the demo by Friday.\nBen: We need tests.'}).json()
            assert speakers['utterances'] == 2 and len(speakers['action_candidates']) == 1, speakers
            assert client.get('/nexus/quantum/doctor').json()['ok']
            assert client.get('/nexus/quantum/skills/scan').json()['ok']
            assert client.get('/nexus/quantum/backup/status').status_code == 403
            client.put('/nexus/quantum/permissions/backup', json={'enabled': True})
            assert client.post('/nexus/quantum/backup/create', json={'password': 'passwordpassword', 'confirmed': False}).status_code == 403
            b = client.post('/nexus/quantum/backup/create', json={'password': 'passwordpassword', 'confirmed': True})
            assert b.status_code == 200, b.text
            encrypted = pathlib.Path(b.json()['path'])
            assert encrypted.is_file() and encrypted.read_bytes().startswith(b'JARVIS7')
            assert client.post('/nexus/quantum/backup/preview', json={'password': 'incorrect-password', 'path': str(encrypted)}).status_code == 400
            plan = client.post('/nexus/quantum/backup/preview', json={'password': 'passwordpassword', 'path': str(encrypted)})
            assert plan.status_code == 200, plan.text
            assert client.post('/nexus/quantum/backup/restore', json={'password': 'passwordpassword', 'path': str(encrypted), 'confirmed': False}).status_code == 403
            restored = client.post('/nexus/quantum/backup/restore', json={'password': 'passwordpassword', 'path': str(encrypted), 'confirmed': True})
            assert restored.status_code == 200, restored.text
            with patch.object(q, '_research_search', return_value=[{'title': 'Example', 'url': 'https://example.com/', 'snippet': 'The project is useful'}]):
                research = client.post('/nexus/quantum/research', json={'query': 'project usefulness', 'synthesis': False})
                assert research.status_code == 200 and research.json()['sources']
            with patch.object(q, 'ollama_models', return_value=['qwen2.5-coder:7b', 'llava:7b']):
                routed = client.post('/nexus/quantum/models/route', json={'task': 'coding and debugging'})
                assert routed.status_code == 200 and 'coder' in routed.json()['model']
            assert client.get('/nexus/quantum/timeline').json()['events']
