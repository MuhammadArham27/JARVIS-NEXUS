"""Migrated offline assertions from test_nebula_smoke.py; run only via isolated legacy audit."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import nexus_nebula as n
from backend import nexus_singularity as sg
from backend.main import app


def test_nebula():
    with tempfile.TemporaryDirectory() as temp:
        root = Path(temp)
        base = root / 'workspace'
        base.mkdir()
        data = root / 'data'
        inside = base / 'source.py'
        inside.write_text('print("Hello")\n# TODO: add tests\n', encoding='utf8')
        outside = root / 'outside.py'
        outside.write_text('outside', encoding='utf8')
        link = base / 'symlink.py'
        link.symlink_to(outside)
        srt = base / 'lecture.srt'
        srt.write_text('1\n00:00:01,000 --> 00:00:04,000\nHello Jarvis. This is a meeting.\n\n2\n00:00:05,000 --> 00:00:07,000\nAction item: review code.\n', encoding='utf8')
        from docx import Document
        doc = Document()
        doc.add_paragraph('Hello world')
        doc.save(base / 'sample.docx')
        from openpyxl import Workbook
        w = Workbook()
        w.active['A1'] = 'Hello world'
        w.save(base / 'sample.xlsx')
        with patch.object(n, 'DATA', data), patch.object(n, 'DB', data / 'nebula.db'), patch.object(n, 'EXPORT', data / 'exports'), patch.object(sg, 'roots', return_value=[base.resolve()]), patch.object(sg, 'workspace_dir', return_value=base), patch.object(n.titan, 'setting', return_value=''), patch.object(n.horizon, 'install_check', return_value={'ok': True, 'dependencies': {}}), patch.object(n.horizon, 'network_snapshot', return_value={'ok': True, 'connections': []}), patch.object(n.horizon, 'notification_list', return_value={'ok': True, 'items': []}), patch.object(n.horizon, 'learning_summary', return_value={'ok': True, 'sessions': []}):
            c = TestClient(app)

            def get(path, status=200):
                r = c.get('/nexus/nebula' + path)
                assert r.status_code == status, (path, r.text[:400])
                return r.json()

            def post(path, data, status=200):
                r = c.post('/nexus/nebula' + path, json=data)
                assert r.status_code == status, (path, r.text[:400])
                return r.json()
            assert get('/status')['version'] == '14.0'
            assert get('/readiness')['production_ready'] is False
            assert get('/integration-lab')['automatic_hardware_tests'] is False
            assert get('/voice-auth')['enabled'] is False
            assert get('/phone-control')['remote_desktop_control'] is False
            assert get('/communication')['channels']['auto_send'] == 'not enabled'
            assert get('/plugins')['external_marketplace'] == 'not enabled'
            assert get('/installer')['executable_generated'] is False
            assert post('/plugins/scan', {'manifest': {'name': 'Safe', 'permissions': ['local_files']}})['safe_declarative']
            assert not post('/plugins/scan', {'manifest': {'name': 'Bad', 'permissions': ['shell'], 'command': 'rm'}})['safe_declarative']
            assert post('/app/create', {'name': 'NebulaTest', 'kind': 'web'}, 403)['detail']
            built = post('/app/create', {'name': 'NebulaTest', 'kind': 'web', 'confirmed': True})
            assert built['ok'] and (base / 'NebulaTest/app.js').is_file()
            post('/app/create', {'name': 'NebulaTest', 'kind': 'web', 'confirmed': True}, 400)
            from backend import nexus_quantum as quantum

            async def fake_local(prompt, max_tokens=650):
                return "document.querySelector('#task').addEventListener('submit', (e) => {e.preventDefault(); document.querySelector('#tasks').append(document.createElement('li'));});"
            def syntax_check(args, **kwargs):
                assert args[1] == '--check'
                assert Path(args[2]).read_text(encoding='utf-8').startswith("document.querySelector")
                assert kwargs['timeout'] == 5
                return SimpleNamespace(returncode=0, stdout='', stderr='')

            with patch.object(quantum, 'OLLAMA_URL', 'http://127.0.0.1:11434'), patch.object(quantum, 'local_generate', fake_local), patch.object(n, 'resolve_executable', return_value='node', create=True), patch.object(n.subprocess, 'run', side_effect=syntax_check):
                ai = post('/app/ai-preview', {'name': 'NebulaAI', 'requirements': 'Add another task item to the displayed list'})
                assert ai['generated_by'] == 'configured localhost Ollama model' and ai['executed'] is False
                post('/app/ai-create', {'review_token': ai['review_token']}, 403)
                output = post('/app/ai-create', {'review_token': ai['review_token'], 'confirmed': True})
                assert (Path(output['folder']) / 'app.js').is_file()
            with patch.object(quantum, 'OLLAMA_URL', 'https://remote-model.test'):
                post('/app/ai-preview', {'name': 'RemoteAI', 'requirements': 'Add an edit button'}, 403)
            assert post('/code/review', {'path': str(inside)})['issues']
            post('/code/review', {'path': str(outside)}, 403)
            post('/code/review', {'path': str(link)}, 403)
            post('/missions/preview', {'title': 'Not Allowed', 'steps': [{'kind': 'shell', 'options': {}}]}, 400)
            draft = post('/missions/preview', {'title': 'Check the system', 'steps': [{'kind': 'system_check'}, {'kind': 'network_summary'}, {'kind': 'notification_list'}]})
            assert draft['dry_run']
            post('/missions/create', {'review_token': draft['review_token']}, 403)
            mission = post('/missions/create', {'review_token': draft['review_token'], 'confirmed': True})
            mid = mission['id']
            assert get('/missions')['missions'][0]['id'] == mid
            post('/missions/step', {'id': mid, 'index': 0}, 403)
            post('/missions/step', {'id': mid, 'index': 1, 'confirmed': True}, 400)
            assert post('/missions/step', {'id': mid, 'index': 0, 'confirmed': True})['verified']
            post('/missions/step', {'id': mid, 'index': 0, 'confirmed': True}, 400)
            assert post('/missions/step', {'id': mid, 'index': 1, 'confirmed': True})['ok']
            assert post('/missions/step', {'id': mid, 'index': 2, 'confirmed': True})['remaining'] == 0
            assert get('/missions/' + mid + '/trace')['verified'] is True
            post('/media/index', {'path': str(srt)}, 403)
            assert post('/media/index', {'path': str(srt), 'confirmed': True})['segments'] == 2
            result = post('/media/search', {'query': 'review code'})
            assert result['matches'] == 1 and result['results'][0]['time'] == '00:00:05,000'
            prev = post('/documents/preview', {'path': str(base / 'sample.docx'), 'find': 'Hello', 'replacement': 'Hi'})
            assert prev['matches'] == 1
            post('/documents/export', {'path': str(base / 'sample.docx'), 'find': 'Hello', 'replacement': 'Hi', 'sha256': '0' * 64, 'confirmed': True}, 400)
            post('/documents/export', {'path': str(base / 'sample.docx'), 'find': 'Hello', 'replacement': 'Hi', 'sha256': prev['source_sha256']}, 403)
            edited = post('/documents/export', {'path': str(base / 'sample.docx'), 'find': 'Hello', 'replacement': 'Hi', 'sha256': prev['source_sha256'], 'confirmed': True})
            assert Document(edited['output']).paragraphs[0].text == 'Hi world'
            assert Document(base / 'sample.docx').paragraphs[0].text == 'Hello world'
            prev = post('/documents/preview', {'path': str(base / 'sample.xlsx'), 'find': 'Hello', 'replacement': 'Hi'})
            edited = post('/documents/export', {'path': str(base / 'sample.xlsx'), 'find': 'Hello', 'replacement': 'Hi', 'sha256': prev['source_sha256'], 'confirmed': True})
            from openpyxl import load_workbook
            assert load_workbook(edited['output']).active['A1'].value == 'Hi world'
            assert load_workbook(base / 'sample.xlsx').active['A1'].value == 'Hello world'
            assert post('/scenes/preview', {'name': 'light', 'topic': 'room/light/set', 'payload': 'ON'})['run'] is False
            post('/scenes/preview', {'name': 'bad', 'topic': 'room/#', 'payload': 'ON'}, 400)
            post('/scenes/publish', {'name': 'light', 'topic': 'room/light/set', 'payload': 'ON'}, 403)
            post('/browser/execute', {'url': 'https://example.org', 'actions': [{'type': 'click', 'selector': 'button'}]}, 403)
            post('/browser/inspect', {'url': 'http://127.0.0.1'}, 400)
            post('/browser/form-preview', {'url': 'https://localhost/admin', 'selector': 'input', 'text': 'foo'}, 400)
            with patch.object(n, 'safe_web_url', return_value=('https://example.org', 'example.org')):
                assert post('/browser/form-preview', {'url': 'https://example.org', 'selector': 'input', 'text': 'hello'})['executed'] is False
            assert get('/windows')['available'] is False or sys.platform == 'win32'
            assert get('/activity')['events']
            r = c.post('/nexus/nebula/app/create', json={'name': 'OriginTest', 'confirmed': True}, headers={'Origin': 'https://untrusted.example'})
            assert r.status_code == 403
    print('NEBULA API, privacy, approval, file export, mission, and origin tests passed.')
