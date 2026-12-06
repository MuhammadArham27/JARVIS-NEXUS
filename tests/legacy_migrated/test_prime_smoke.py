"""Migrated offline assertions from test_prime_smoke.py; run only via isolated legacy audit."""

import hashlib
import json
import os
import pathlib
import tempfile
import zipfile
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from backend import memory
from backend import nexus_cosmos as c
from backend import nexus_prime as p
from backend import nexus_quantum as q
from backend import nexus_singularity as sg
from backend.main import app


def test_migrated_workflow():
    cli = TestClient(app)
    with tempfile.TemporaryDirectory() as tmp:
        t = pathlib.Path(tmp)
        ws = t / 'workspace'
        ws.mkdir()
        data = t / 'data'
        data.mkdir()
        source = ws / 'example.py'
        source.write_text('def square(x):\n    return x * x\n')
        (ws / 'requirements.txt').write_text('fastapi\npydantic>=2\n')
        (ws / 'package.json').write_text('{"dependencies":{"sample":"*"}}')
        outsider = t / 'external.py'
        outsider.write_text('print("private")')
        with patch.dict(os.environ, {'JARVIS_WORKSPACE': str(ws)}), patch.object(p, 'DATA', data), patch.object(p, 'DB', data / 'prime.db'), patch.object(c, 'DATA', data), patch.object(c, 'DB', data / 'cosmos.db'), patch.object(q, 'DATA', data), patch.object(q, 'DB', data / 'quantum.db'), patch.object(sg, 'DB', data / 'singularity.db'), patch.object(memory, 'DB_PATH', data / 'memory.db'):
            assert cli.get('/nexus/prime/policies').status_code == 200
            assert cli.get('/nexus/prime/status').status_code == 200
            assert cli.post('/nexus/prime/policies', json={'tool': 'release', 'mode': 'deny', 'confirmed': False}).status_code == 403
            assert cli.post('/nexus/prime/policies', json={'tool': 'nonsense', 'mode': 'allow', 'confirmed': True}).status_code == 400
            goal = cli.post('/nexus/prime/goals', json={'title': 'Build project', 'acceptance': 'All tests green', 'milestones': [{'title': 'Inspect code', 'depends': []}, {'title': 'Verify release', 'depends': [1]}]})
            assert goal.status_code == 200, goal.text
            gid = goal.json()['goal']['id']
            mid = goal.json()['milestones'][0]['id']
            mid2 = goal.json()['milestones'][1]['id']
            assert cli.post(f'/nexus/prime/goals/{gid}/milestones/{mid2}/verify', json={'confirmed': True, 'evidence': {'kind': 'file_sha256', 'file': str(source), 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()}}).status_code == 400
            assert cli.post(f'/nexus/prime/goals/{gid}/milestones/{mid}/verify', json={'confirmed': False, 'evidence': {'kind': 'file_sha256', 'file': str(source)}}).status_code == 403
            assert cli.post(f'/nexus/prime/goals/{gid}/milestones/{mid}/verify', json={'confirmed': True, 'evidence': {'kind': 'file_sha256', 'file': str(outsider), 'sha256': 'x' * 64}}).status_code in (400, 403)
            wrong = cli.post(f'/nexus/prime/goals/{gid}/milestones/{mid}/verify', json={'confirmed': True, 'evidence': {'kind': 'file_sha256', 'file': str(source), 'sha256': '0' * 64}})
            assert wrong.status_code == 200 and wrong.json()['verified'] is False
            test = cli.post('/nexus/prime/projects/tests', json={'folder': str(ws)})
            assert test.status_code == 200, test.text
            test_id = test.json()['test_id']
            assert test.json()['pass'] > 0 and test.json()['fail'] == 0
            v = cli.post(f'/nexus/prime/goals/{gid}/milestones/{mid}/verify', json={'confirmed': True, 'evidence': {'kind': 'test_result', 'test_id': test_id}})
            assert v.status_code == 200 and v.json()['verified'] is True
            v2 = cli.post(f'/nexus/prime/goals/{gid}/milestones/{mid2}/verify', json={'confirmed': True, 'evidence': {'kind': 'file_sha256', 'file': str(source), 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()}})
            assert v2.status_code == 200 and v2.json()['goal']['goal']['status'] == 'verified'
            assert cli.post('/nexus/prime/goals/dependencies/preview', json={'steps': [{'id': 'a', 'minutes': 10, 'depends': ['b']}, {'id': 'b', 'depends': ['a']}]}).status_code == 400
            order = cli.post('/nexus/prime/goals/dependencies/preview', json={'steps': [{'id': 'a', 'minutes': 10, 'depends': []}, {'id': 'b', 'minutes': 20, 'depends': ['a']}]}).json()
            assert order['estimated_person_minutes'] == 30 and order['order'][0]['id'] == 'a'
            assert cli.get('/nexus/prime/memory/review').status_code == 200
            assert cli.post('/nexus/prime/projects/pulse', json={'folder': str(outsider.parent)}).status_code in (400, 403)
            assert cli.post('/nexus/prime/projects/pulse', json={'folder': str(ws)}).json()['python_files_checked'] == 1
            doctor = cli.post('/nexus/prime/projects/doctor', json={'folder': str(ws)}).json()
            assert len(doctor['warnings']) == 2, doctor
            assert cli.post('/nexus/prime/projects/git-recovery', json={'folder': str(ws)}).json()['status']['available'] is False
            workflow = cli.post('/nexus/prime/workflows/preview', json={'nodes': [{'kind': 'notice', 'message': 'start'}, {'kind': 'repeat', 'count': 3}]}).json()
            assert not workflow['executed']
            assert cli.post('/nexus/prime/workflows/preview', json={'nodes': [{'kind': 'shell', 'command': 'del C:\\'}]}).status_code == 400
            assert cli.post('/nexus/prime/workflows/preview', json={'nodes': [{'kind': 'repeat', 'count': 1000}]}).status_code == 400
            preview = cli.post('/nexus/prime/tests/isolated-preview', json={'language': 'python', 'code': 'print(1+1)'})
            assert preview.status_code == 200 and preview.json()['preview']['network'] == 'disabled'
            assert cli.post('/nexus/prime/tests/isolated-preview', json={'language': 'powershell', 'code': 'remove'}).status_code == 400
            assert cli.post('/nexus/prime/releases/preview', json={'folder': str(ws), 'name': 'v9_demo'}).status_code == 200
            release = cli.post('/nexus/prime/releases/preview', json={'folder': str(ws), 'name': 'v9_demo'}).json()
            assert cli.post('/nexus/prime/releases/build', json={'token': release['token'], 'confirmed': False}).status_code == 403
            success = cli.post('/nexus/prime/releases/build', json={'token': release['token'], 'confirmed': True})
            assert success.status_code == 200, success.text
            zp = pathlib.Path(success.json()['path'])
            assert zp.is_file()
            with zipfile.ZipFile(zp) as z:
                assert 'example.py' in z.namelist() and 'SHA256_MANIFEST.json' in z.namelist()
                assert json.loads(z.read('SHA256_MANIFEST.json'))['example.py'] == hashlib.sha256(source.read_bytes()).hexdigest()
            assert cli.post('/nexus/prime/releases/build', json={'token': release['token'], 'confirmed': True}).status_code == 400
            stale = cli.post('/nexus/prime/releases/preview', json={'folder': str(ws), 'name': 'stale'}).json()
            source.write_text('print("edited")')
            assert cli.post('/nexus/prime/releases/build', json={'token': stale['token'], 'confirmed': True}).status_code == 400
            assert cli.post('/nexus/prime/evidence', json={'path': str(source), 'sha256': hashlib.sha256(source.read_bytes()).hexdigest()}).json()['match'] is True
            assert cli.post('/nexus/prime/evidence', json={'path': str(outsider)}).status_code in (400, 403)
            assert cli.post('/nexus/prime/budgets', json={'category': 'model_calls', 'max_units': 3, 'confirmed': True}).status_code == 200
            with patch.object(q, 'ollama_models', new_callable=AsyncMock, return_value=['llama3.2:3b', 'qwen2.5:7b']), patch.object(q, 'model_ask', new_callable=AsyncMock, return_value={'answer': 'Safe answer'}):
                got = cli.post('/nexus/prime/models/debate', json={'question': 'Compare two designs', 'models': ['llama3.2:3b', 'qwen2.5:7b']})
                assert got.status_code == 200, got.text
                assert len(got.json()['answers']) == 2
                assert cli.post('/nexus/prime/models/debate', json={'question': 'Another debate', 'models': ['llama3.2:3b', 'qwen2.5:7b']}).status_code == 403
            assert cli.post('/nexus/prime/budgets/reset', json={'category': 'model_calls', 'confirmed': True}).status_code == 200
            with patch.object(q, 'check_public_url', return_value='https://example.com'):
                assert cli.post('/nexus/prime/integrations/preview', json={'name': 'Example', 'url': 'https://example.com/docs'}).status_code == 200
                assert cli.post('/nexus/prime/integrations', json={'name': 'Example', 'url': 'https://example.com/docs', 'confirmed': False}).status_code == 403
                assert cli.post('/nexus/prime/integrations', json={'name': 'Example', 'url': 'https://example.com/docs', 'confirmed': True}).status_code == 200
            assert cli.post('/nexus/prime/integrations/preview', json={'name': 'unsafe', 'url': 'http://127.0.0.1:8000'}).status_code == 400
            from PIL import Image
            img = ws / 'one.png'
            img2 = ws / 'two.png'
            Image.new('RGB', (10, 10), 'red').save(img)
            Image.new('RGB', (10, 10), 'blue').save(img2)
            assert cli.post('/nexus/prime/visual/compare', json={'first': str(img), 'second': str(img2), 'confirmed': False}).status_code == 403
            assert cli.post('/nexus/prime/visual/compare', json={'first': str(img), 'second': str(img2), 'confirmed': True}).json()['difference_percent_approx'] > 0
            inc = cli.post('/nexus/prime/incidents', json={'kind': 'test_failure', 'summary': 'A test needs review'}).json()
            assert cli.post('/nexus/prime/incidents/' + inc['id'] + '/resolve', json={'confirmed': False}).status_code == 403
            assert cli.post('/nexus/prime/incidents/' + inc['id'] + '/resolve', json={'confirmed': True}).status_code == 200
            assert cli.get('/nexus/prime/quality').json()['test_runs']
            assert cli.get('/nexus/prime/timeline').json()['events']
            assert cli.get('/nexus/prime/secrets/status').status_code == 200
            assert cli.post('/nexus/prime/secrets', json={'name': 'demo', 'value': 'password123', 'confirmed': True}).status_code == 403
            assert cli.post('/nexus/prime/policies', json={'tool': 'credentials', 'mode': 'allow', 'confirmed': True}).status_code == 200
            with patch.object(p, 'secret_status', return_value={'available': False, 'reason': 'No safe OS keyring'}):
                assert cli.post('/nexus/prime/secrets', json={'name': 'demo', 'value': 'password123', 'confirmed': True}).status_code == 400
            assert cli.post('/nexus/prime/projects/pulse', json={'folder': str(ws)}, headers={'Origin': 'https://evil.example'}).status_code == 403
