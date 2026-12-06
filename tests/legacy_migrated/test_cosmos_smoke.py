"""Migrated offline assertions from test_cosmos_smoke.py; run only via isolated legacy audit."""

import os
import pathlib
import tempfile
from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from backend import nexus_cosmos as c
from backend import nexus_quantum as q
from backend import nexus_singularity as sg
from backend.main import app


def test_migrated_workflow():
    cli = TestClient(app)
    with tempfile.TemporaryDirectory() as t:
        r = pathlib.Path(t)
        ws = r / 'workspace'
        ws.mkdir()
        data = r / 'state'
        data.mkdir()
        source = ws / 'logic.py'
        source.write_text('def hello():\n    return "hello"\n', encoding='utf-8')
        (ws / 'config.json').write_text('{"ok":true}')
        outside = r / 'outside.py'
        outside.write_text('something')
        with patch.dict(os.environ, {'JARVIS_WORKSPACE': str(ws)}), patch.object(c, 'DATA', data), patch.object(c, 'DB', data / 'cosmos.db'), patch.object(q, 'DB', data / 'quantum.db'), patch.object(q, 'DATA', data), patch.object(sg, 'DB', data / 'singularity.db'):
            h = cli.get('/nexus/cosmos/health')
            assert h.status_code == 200, h.text
            assert h.json()['version'] == '8.0.0'
            assert cli.post('/nexus/cosmos/decision', json={'goal': 'Choose tech', 'options': [{'name': 'A', 'scores': {'privacy': 9}}, {'name': 'B', 'scores': {'privacy': 4}}]}).json()['ranking'][0]['name'] == 'A'
            bad = cli.post('/nexus/cosmos/context', json={'files': [str(outside)]})
            assert bad.status_code in (400, 403), bad.text
            assert cli.post('/nexus/cosmos/context', json={'files': [str(source)], 'clipboard': 'email test@example.com'}).json()['clipboard'].find('test@example.com') < 0
            assert cli.post('/nexus/cosmos/context', json={'files': []}, headers={'Origin': 'https://untrusted.example'}).status_code == 403
            assert cli.post('/nexus/cosmos/context', json={'files': []}, headers={'Origin': 'http://127.0.0.1:5173'}).status_code == 200
            draft = cli.post('/nexus/cosmos/pair/preview', json={'path': str(source), 'replacement': 'def hello():\n    return "world"\n'})
            assert draft.status_code == 200, draft.text
            token = draft.json()['token']
            assert 'return "world"' in draft.json()['diff']
            assert cli.post('/nexus/cosmos/pair/apply', json={'token': token, 'confirmed': False}).status_code == 403
            changed = cli.post('/nexus/cosmos/pair/apply', json={'token': token, 'confirmed': True})
            assert changed.status_code == 200, changed.text
            receipt = changed.json()['receipt']
            assert 'world' in source.read_text()
            assert cli.post('/nexus/cosmos/pair/apply', json={'token': token, 'confirmed': True}).status_code == 400
            assert cli.post('/nexus/cosmos/pair/rollback', json={'receipt': receipt, 'confirmed': False}).status_code == 403
            restored = cli.post('/nexus/cosmos/pair/rollback', json={'receipt': receipt, 'confirmed': True})
            assert restored.status_code == 200, restored.text
            assert 'hello' in source.read_text()
            st = cli.post('/nexus/cosmos/pair/preview', json={'path': str(source), 'replacement': 'print("changed")'}).json()
            source.write_text('print("external edit")')
            assert cli.post('/nexus/cosmos/pair/apply', json={'token': st['token'], 'confirmed': True}).status_code == 400
            b = cli.post('/nexus/cosmos/branches', json={'title': 'Idea A'}).json()['id']
            assert cli.post(f'/nexus/cosmos/branches/{b}/messages', json={'role': 'note', 'body': 'Try local storage'}).status_code == 200
            fork = cli.post('/nexus/cosmos/branches', json={'title': 'Idea B', 'parent': b})
            assert fork.status_code == 200, fork.text
            assert 'Try local storage' in str(cli.get('/nexus/cosmos/branches/' + fork.json()['id']).json())
            assert cli.post(f'/nexus/cosmos/branches/{b}/messages', json={'role': 'system', 'body': 'bad'}).status_code == 400
            saved = cli.post('/nexus/cosmos/workspaces', json={'title': 'Test', 'folder': str(ws), 'snapshot': {'view': 'cosmos', 'notes': 'hello'}})
            assert saved.status_code == 200, saved.text
            id = saved.json()['id']
            assert cli.post('/nexus/cosmos/workspaces/' + id + '/restore', json={'confirmed': False}).status_code == 403
            assert cli.post('/nexus/cosmos/workspaces/' + id + '/restore', json={'confirmed': True}).json()['snapshot']['view'] == 'cosmos'
            assert cli.post('/nexus/cosmos/workspaces', json={'title': 'Malicious', 'folder': str(ws), 'snapshot': {'shell': 'rm -rf'}}).status_code == 400
            for kind in ['docx', 'xlsx', 'pptx', 'md', 'csv', 'html']:
                body = '<html><body><h1>Safe</h1></body></html>' if kind == 'html' else 'Header,Value\nAlice,10\n---\nResults,20'
                p = cli.post('/nexus/cosmos/artifacts/preview', json={'title': 'Artifact Demo', 'body': body, 'kind': kind})
                assert p.status_code == 200, (kind, p.text)
                tok = p.json()['token']
                assert cli.post('/nexus/cosmos/artifacts/export', json={'token': tok, 'confirmed': False}).status_code == 403
                ex = cli.post('/nexus/cosmos/artifacts/export', json={'token': tok, 'confirmed': True})
                assert ex.status_code == 200, (kind, ex.text)
                assert pathlib.Path(ex.json()['path']).exists()
            p = cli.post('/nexus/cosmos/artifacts/preview', json={'title': 'Unsafe', 'body': '<html><script>alert(1)</script></html>', 'kind': 'html'}).json()
            assert cli.post('/nexus/cosmos/artifacts/export', json={'token': p['token'], 'confirmed': True}).status_code == 400
            w = cli.post('/nexus/cosmos/watches', json={'folder': str(ws)})
            assert w.status_code == 200, w.text
            watch_id = w.json()['id']
            assert not w.json()['active']
            assert cli.post('/nexus/cosmos/watches/' + watch_id + '/switch', json={'enabled': True, 'confirmed': False}).status_code == 403
            active = cli.post('/nexus/cosmos/watches/' + watch_id + '/switch', json={'enabled': True, 'confirmed': True})
            assert active.status_code == 200, active.text
            stable = cli.post('/nexus/cosmos/watches/poll', json={'confirmed': True}).json()
            assert stable['changes'] == [], stable
            (ws / 'new.txt').write_text('file change')
            events = cli.post('/nexus/cosmos/watches/poll', json={'confirmed': True}).json()
            assert events['actions_executed'] == 0 and events['changes']
            cli.post('/nexus/cosmos/watches/' + watch_id + '/switch', json={'enabled': False, 'confirmed': True})
            c.WATCH_STOP.set()
            assert cli.post('/nexus/cosmos/hub/preview', json={'tool': 'shell', 'payload': {'command': 'whoami'}}).status_code == 400
            tool = cli.post('/nexus/cosmos/hub/preview', json={'tool': 'privacy', 'payload': {}})
            assert tool.status_code == 200, tool.text
            assert cli.post('/nexus/cosmos/hub/run', json={'token': tool.json()['token'], 'confirmed': False}).status_code == 403
            assert cli.post('/nexus/cosmos/hub/run', json={'token': tool.json()['token'], 'confirmed': True}).status_code == 200
            assert cli.post('/nexus/cosmos/agents/debug', json={'steps': [{'tool': 'shell'}, {'tool': 'privacy'}]}).json()['trace'][0]['status'] == 'rejected'
            with patch.object(q, 'local_generate', new_callable=AsyncMock, return_value='def hello():\n    return "AI"\n'):
                suggested = cli.post('/nexus/cosmos/pair/suggest', json={'path': str(source), 'instructions': 'Improve return'})
                assert suggested.status_code == 200, suggested.text
                arch = cli.post('/nexus/cosmos/project/plan', json={'task': 'Build a simple notes app'})
                assert arch.status_code == 200, arch.text
                delegated = cli.post('/nexus/cosmos/agents/delegate', json={'task': 'Review app', 'roles': ['Architect', 'Reviewer']})
                assert delegated.status_code == 200 and delegated.json()['calls'] == 2, delegated.text
            with patch.object(q, 'ollama_models', new_callable=AsyncMock, return_value=[]):
                import base64
                fake = 'data:image/png;base64,' + base64.b64encode(b'\x89PNG' + b'0' * 600).decode()
                assert cli.post('/nexus/cosmos/design-to-code', json={'image': fake, 'request': 'blue dashboard'}).status_code == 400
            privacy = cli.get('/nexus/cosmos/privacy')
            assert privacy.status_code == 200, privacy.text
            assert cli.get('/nexus/cosmos/approvals').status_code == 200
            assert cli.get('/nexus/cosmos/timeline').json()['items']
            assert cli.post('/nexus/cosmos/project/static-tests', json={'folder': str(ws)}).status_code == 200
