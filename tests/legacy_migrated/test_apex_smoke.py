"""Migrated offline assertions from test_apex_smoke.py; run only via isolated legacy audit."""

import tempfile
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import nexus_apex as a
from backend import nexus_quantum as q
from backend import nexus_singularity as sg
from backend.main import app


def test_apex_endpoints():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        project = root / 'project'
        project.mkdir()
        (project / 'README.md').write_text('Project voice recognition with API integration.')
        (project / 'requirements.txt').write_text('fastapi>=0.1')
        (project / 'main.py').write_text('from util import greet\nprint(greet())\n')
        (project / 'util.py').write_text('def greet():\n    return "hello"\n')
        (project / 'broken.py').write_text('def oops(:\n')
        (project / 'test_main.py').write_text('def test_main(): assert True\n')
        (project / 'meeting.srt').write_text('00:00:12,000 --> 00:00:15,000\nWe discussed the deadline next Friday.\n')
        (root / 'outside.py').write_text('hello')
        (project / 'before.png').write_bytes(b'bad image')
        with patch.object(a, 'DATA', root / 'data'), patch.object(a, 'DB', root / 'data' / 'apex.db'), patch.object(sg, 'roots', return_value=[root.resolve()]), patch.object(q, 'permitted', return_value=None):
            client = TestClient(app)

            def post(route, body, expected=200):
                res = client.post('/nexus/apex' + route, json=body)
                assert res.status_code == expected, (route, res.status_code, res.text[:700])
                return res.json()

            def get(route):
                res = client.get('/nexus/apex' + route)
                assert res.status_code == 200, (route, res.text)
                return res.json()
            assert get('/status')['version'] == '11.0'
            reality = get('/reality')
            assert len(reality['features']) >= 9
            assert reality['environment']['camera'] == 'not_tested'
            assert get('/health/first-run')['vosk_model_present']
            goal = {'goal': 'Analyze code then review changes', 'criteria': 'Syntax issues identified'}
            plan = post('/missions/preview', goal)
            assert len(plan['stages']) == 2 and all(x['state'] == 'review_required' for x in plan['stages'])
            post('/missions', goal, 403)
            saved = post('/missions', dict(goal, stages=plan['stages'], confirmed=True))
            assert saved['id'] in str(get('/missions'))
            post('/missions/' + saved['id'] + '/verify', {'criterion': 'Test', 'evidence': 'Screenshot'}, 403)
            assert post('/missions/' + saved['id'] + '/verify', {'criterion': 'Syntax passed', 'evidence': 'User reviewed test output', 'confirmed': True})['status'] == 'user_attested'
            tasks = {'steps': [{'id': 'A', 'depends': []}, {'id': 'B', 'depends': ['A']}, {'id': 'C', 'depends': ['B']}]}
            assert post('/tasks/dependencies', tasks)['order'] == ['A', 'B', 'C']
            post('/tasks/dependencies', {'steps': [{'id': 'A', 'depends': ['B']}, {'id': 'B', 'depends': ['A']}]}, 400)
            parsed = post('/workflows/compile', {'text': 'open notepad then wait 3 seconds then notify Done'})
            assert len(parsed['steps']) == 3 and (not parsed['executable'])
            assert post('/workflows/compile', {'text': 'delete system files'})['unparsed']
            assert post('/voice/structure', {'text': 'Remind me about the deadline'})['category'] == 'reminder'
            assert not post('/missions/correction', {'expected': 'Pass', 'observed': 'Fail', 'error': 'Timeout'})['exact_text_match']
            assert post('/workspace/context', {'folder': str(project)})['selected']
            assert post('/workspace/migration', {'folder': str(project), 'target': 'Python 3.12'})['manifests']
            report = post('/workspace/scan', {'folder': str(project)})
            assert any(x['kind'] == 'python_syntax' for x in report['findings'])
            graph = post('/workspace/architecture', {'folder': str(project)})
            assert any(x['from'] == 'main.py' and x['to'] == 'util.py' for x in graph['edges'])
            impact = post('/workspace/impact', {'folder': str(project), 'changed': 'util.py'})
            assert 'main.py' in impact['potentially_affected']
            evidence = post('/workspace/fusion', {'folder': str(project), 'query': 'voice recognition'})
            assert evidence['evidence'] and evidence['evidence'][0]['file'] == 'README.md'
            proof = post('/evidence/provenance', {'evidence': evidence['evidence'][:1]})
            assert proof['sources'][0]['verified'] == 'user_selected_source'
            assert post('/releases/readiness', {'folder': str(project)})['checks']['readme']
            assert post('/actions/dry-run', {'path': str(project / 'util.py'), 'replacement': 'def greet():\n return "hi"\n'})['writes'] == 0
            assert (project / 'util.py').read_text().endswith('"hello"\n')
            assert post('/actions/dry-run', {'path': str(root / 'outside.py'), 'replacement': 'import os'})['writes'] == 0
            assert post('/meetings/search', {'folder': str(project / 'meeting.srt'), 'query': 'deadline'})['matches']
            assert post('/updates/compatibility', {'before': {'x': True}, 'after': {'x': 'yes', 'y': 0}})['changed_value_types'] == ['x']
            assert post('/incidents/isolate', {'text': 'Error: failed to import thing\nError: failed to import thing'})['suspects'][0]['occurrences'] == 2
            assert post('/devices/revoke-all', {'confirmed': False}, 403)
            assert not get('/devices')['bridge_enabled']
            assert post('/models/integrity', {'path': str(project / 'README.md')}, 403)['detail'].startswith('Only model')
            post('/vision/frames', {'first': str(project / 'before.png'), 'second': str(project / 'before.png')}, 403)
            post('/vision/objects', {'path': str(project / 'before.png'), 'confirmed': False}, 403)
            post('/nonsense', {}, 404)
            post('/missions/preview', dict(goal, stages=[{'title': 'bad', 'depends': [2]}]), 400)
            res = client.post('/nexus/apex/missions', json=dict(goal, confirmed=True), headers={'Origin': 'https://malicious.example'})
            assert res.status_code == 403
            with patch.object(a, 'ROOT', root):
                (root / 'models').mkdir()
                (root / 'models' / 'tiny.bin').write_bytes(b'safe')
                import hashlib
                h = hashlib.sha256(b'safe').hexdigest()
                assert post('/models/integrity', {'path': str(root / 'models' / 'tiny.bin'), 'expected': h})['match'] is True
                assert post('/models/integrity', {'path': str(root / 'models' / 'tiny.bin'), 'expected': 'a' * 64})['match'] is False
            from PIL import Image
            Image.new('RGB', (20, 20), (1, 1, 1)).save(project / 'before.png')
            Image.new('RGB', (20, 20), (5, 1, 1)).save(project / 'after.png')
            imgs = post('/vision/frames', {'first': str(project / 'before.png'), 'second': str(project / 'after.png'), 'confirmed': True})
            assert imgs['mean_rgb_difference'] > 0
            assert post('/vision/ui-repair', {'first': str(project / 'before.png'), 'second': str(project / 'after.png'), 'confirmed': True})['suggestions']
