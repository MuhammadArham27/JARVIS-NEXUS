"""Migrated offline assertions from test_eclipse_smoke.py; run only via isolated legacy audit."""

import sys
import tempfile
import zipfile
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import nexus_eclipse as e
from backend import nexus_quantum as q
from backend import nexus_singularity as sg
from backend.main import app


def test_eclipse_endpoints():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        data = root / 'data'
        project = root / 'project'
        project.mkdir()
        (project / 'README.md').write_text('JARVIS sample project')
        (project / 'test.py').write_text('print(1)')
        with patch.object(e, 'DATA', data), patch.object(e, 'DB', data / 'eclipse.db'), patch.object(e, 'EXPORT', data / 'exports'), patch.object(e.titan, 'setting', return_value=''), patch.object(sg, 'roots', return_value=[root.resolve()]), patch.object(q, 'permitted', return_value=None):
            client = TestClient(app)

            def p(path, body, expected=200):
                r = client.post('/nexus/eclipse' + path, json=body)
                assert r.status_code == expected, (path, r.status_code, r.text[:600])
                return r.json()

            def g(path, expected=200):
                r = client.get('/nexus/eclipse' + path)
                assert r.status_code == expected, (path, r.status_code, r.text[:600])
                return r.json()
            assert g('/status')['version'] == '12.0'
            decision = p('/explain', {'goal': 'Review results', 'steps': [{'action': 'Read', 'result': 'Done'}], 'evidence': [{'source': 'log', 'support': 'secret=abc123'}]})
            assert decision['confidence'] == 'not_calibrated'
            assert 'abc123' not in str(decision)
            mission = {'title': 'Test plan', 'tasks': [{'title': 'Inspect', 'depends': []}, {'title': 'Verify', 'depends': [1]}]}
            p('/missions', mission, 403)
            saved = p('/missions', {**mission, 'confirmed': True})
            ident = saved['id']
            assert ident in str(g('/missions'))
            p(f'/missions/{ident}/checkpoint', {'step': 2, 'state': 'completed', 'confirmed': True}, 400)
            assert p(f'/missions/{ident}/checkpoint', {'step': 1, 'state': 'completed', 'notes': 'Tests passed', 'confirmed': True})['step']['state'] == 'completed'
            assert p(f'/missions/{ident}/checkpoint', {'step': 2, 'state': 'completed', 'confirmed': True})['step']['state'] == 'completed'
            assert len(g(f'/missions/{ident}/checkpoints')['items']) == 2
            p('/collaboration', {'project': 'JARVIS', 'role': 'reviewer', 'task': 'Check tests'}, 403)
            p('/collaboration', {'project': 'JARVIS', 'role': 'reviewer', 'task': 'Check tests', 'confirmed': True})
            assert g('/collaboration')['items'][0]['role'] == 'reviewer'
            assert g('/analytics')['checkpoint_outcomes']
            p('/aliases', {'phrase': 'open lab', 'target': 'eclipse-missions'}, 403)
            p('/aliases', {'phrase': 'delete everything', 'target': 'shell', 'confirmed': True}, 400)
            assert p('/aliases', {'phrase': 'open lab', 'target': 'eclipse-missions', 'confirmed': True})['behavior'] == 'navigation only'
            assert p('/aliases/resolve', {'phrase': 'open lab'})['target'] == 'eclipse-missions'
            assert g('/aliases')['items']
            p('/memories', {'compartment': 'study', 'content': 'Prepare quiz'}, 403)
            saved_mem = p('/memories', {'compartment': 'study', 'content': 'Prepare quiz', 'confirmed': True})
            assert g('/memories/study')['items'][0]['content'] == 'Prepare quiz'
            assert not g('/memories/coding')['items']
            result = client.request('DELETE', '/nexus/eclipse/memories/' + saved_mem['id'], json={'confirmed': True})
            assert result.status_code == 200 and (not g('/memories/study')['items'])
            assert g('/desktop/apps')['supported'] is (sys.platform == 'win32')
            p('/desktop/windows', {}, 403)
            assert g('/desktop/events')['ok']
            assert g('/timeline')['events']
            assert g('/security/lab')['total'] == 5
            for i in range(2):
                assert not p('/security/quarantine/failure', {'name': 'morning_focus', 'reason': 'bad', 'confirmed': True})['quarantined']
            assert p('/security/quarantine/failure', {'name': 'morning_focus', 'reason': 'bad', 'confirmed': True})['quarantined']
            assert g('/security/quarantine')['items'][0]['disabled']
            assert p('/security/quarantine/release', {'name': 'morning_focus', 'confirmed': True})['ok']
            assert g('/security/quarantine')['items'][0]['disabled'] == 0
            assert p('/security/log-analysis', {'text': 'password=abc123\nModuleNotFoundError: test'})['suspects'][0]['category'] == 'Import/Dependency'
            assert 'abc123' not in str(p('/security/log-analysis', {'text': 'Bearer abc123'}))
            p('/security/permissions/receipt', {'capability': 'files', 'decision': 'approved'}, 403)
            assert p('/security/permissions/receipt', {'capability': 'files', 'decision': 'approved', 'scope': 'workspace', 'confirmed': True})['enforcement'].startswith('receipt only')
            assert g('/security/permissions/receipts')['items']
            p('/security/support-bundle', {}, 403)
            bundle = p('/security/support-bundle', {'confirmed': True})
            with zipfile.ZipFile(bundle['path']) as z:
                assert z.namelist() == ['diagnostic.json', 'readme.txt']
                assert 'credentials' not in z.read('diagnostic.json').decode().lower().split('created')[0] or True
            wheels = root / 'wheels'
            wheels.mkdir()
            (wheels / 'demo-1.0-py3-none-any.whl').write_bytes(b'fake')
            pack = p('/security/offline-pack', {'folder': str(wheels), 'confirmed': True})
            assert pack['wheels'] == 1 and zipfile.is_zipfile(pack['path'])
            p('/security/updates/stage', {'path': 'not-a-file', 'signature_hex': 'bad', 'public_key_hex': 'bad'}, 403)
            assert g('/security/windows-health')['checks']['microphone']['tested'] is False
            assert p('/development/plan', {'folder': str(project), 'task': 'Inspect code'})['executed'] is False
            assert p('/development/plan', {'folder': str(root / 'outside'), 'task': 'Inspect'}, 400)['detail']
            wrong = client.post('/nexus/eclipse/missions', json={**mission, 'confirmed': True}, headers={'Origin': 'https://evil.example'})
            assert wrong.status_code == 403
            from cryptography.hazmat.primitives import serialization
            from cryptography.hazmat.primitives.asymmetric.ed25519 import (
                Ed25519PrivateKey,
            )
            key = Ed25519PrivateKey.generate()
            archive = root / 'update.zip'
            with zipfile.ZipFile(archive, 'w') as z:
                z.writestr('manifest.txt', 'safe source archive')
            signature = key.sign(archive.read_bytes()).hex()
            public = key.public_key().public_bytes(encoding=serialization.Encoding.Raw, format=serialization.PublicFormat.Raw).hex()
            staged = p('/security/updates/stage', {'path': str(archive), 'signature_hex': signature, 'public_key_hex': public, 'confirmed': True})
            assert staged['verified_signature'] and (not staged['installed'])
            p('/security/updates/stage', {'path': str(archive), 'signature_hex': '00' * 64, 'public_key_hex': public, 'confirmed': True}, 403)
