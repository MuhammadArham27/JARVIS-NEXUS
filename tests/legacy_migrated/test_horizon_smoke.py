"""Migrated offline assertions from test_horizon_smoke.py; run only via isolated legacy audit."""

import io
import tempfile
import wave
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend import nexus_eclipse as e
from backend import nexus_horizon as h
from backend import nexus_singularity as sg
from backend.main import app


def test_horizon():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        data = root / 'data'
        base = root / 'project'
        base.mkdir()
        base2 = base / 'docs'
        base2.mkdir()
        (base / 'first.md').write_text('alpha\nbravo\n', encoding='utf8')
        (base / 'second.md').write_text('alpha\ncharlie\n', encoding='utf8')
        (base / 'one.txt').write_text('same content', encoding='utf8')
        (base / 'two.txt').write_text('same content', encoding='utf8')
        (base / 'sample.html').write_text('<h1>One</h1><h3>Three</h3><img src="x.png"><input id="search">', encoding='utf8')
        (base / 'demo.json').write_text('{"name":"Safe Skill","permissions":["read_selected_files"]}', encoding='utf8')
        (base / 'bad.json').write_text('{"name":"Unsafe","permissions":["shell"],"command":"rm"}', encoding='utf8')
        (base / 'big.txt').write_bytes(b'A' * 1800000)
        from docx import Document
        d = Document()
        d.add_paragraph('Hello Word')
        d.save(base / 'demo.docx')
        from openpyxl import Workbook
        w = Workbook()
        w.active['A1'] = 'Sample data'
        w.save(base / 'demo.xlsx')
        from pypdf import PdfWriter
        pdf = PdfWriter()
        pdf.add_blank_page(width=300, height=300)
        with (base / 'demo.pdf').open('wb') as f:
            pdf.write(f)
        with wave.open(str(base / 'tone.wav'), 'wb') as a:
            a.setnchannels(1)
            a.setsampwidth(2)
            a.setframerate(8000)
            a.writeframes(b'\x00\x00' * 8000)
        with patch.object(h, 'DATA', data), patch.object(h, 'DB', data / 'horizon.db'), patch.object(h, 'EXPORT', base / 'exports'), patch.object(e, 'DATA', data), patch.object(e, 'DB', data / 'eclipse.db'), patch.object(sg, 'roots', return_value=[root.resolve()]), patch.object(h.titan, 'setting', return_value=''):
            client = TestClient(app)

            def post(path, obj, status=200):
                r = client.post('/nexus/horizon' + path, json=obj)
                assert r.status_code == status, (path, r.status_code, r.text[:400])
                return r.json()

            def get(path, status=200):
                r = client.get('/nexus/horizon' + path)
                assert r.status_code == status, (path, r.status_code, r.text[:400])
                return r.json()
            assert get('/status')['version'] == '13.0'
            assert get('/briefing')['unread_notifications'] == 0
            post('/notifications', {'title': 'Check deadlines'}, 403)
            n = post('/notifications', {'title': 'Check deadlines', 'urgency': 3, 'confirmed': True})['notification']
            assert get('/notifications')['items'][0]['urgency'] == 3
            assert get('/briefing')['unread_notifications'] == 1
            assert post('/notifications/' + n['id'] + '/ack', {'confirmed': True})['ok']
            assert get('/briefing')['unread_notifications'] == 0
            assert post('/documents/compare', {'left': str(base / 'first.md'), 'right': str(base / 'second.md')})['added_lines'] == 1
            assert post('/documents/compare', {'left': str(base / 'demo.docx'), 'right': str(base / 'demo.pdf')})['ok']
            assert post('/documents/compare', {'left': str(base / 'demo.xlsx'), 'right': str(base / 'demo.docx')})['ok']
            assert post('/content', {'topic': 'Portfolio AI', 'format': 'social'})['type'] == 'social'
            assert post('/email/draft', {'recipient': 'example@example.com', 'subject': 'demo', 'context': 'Hello'})['sent'] is False
            post('/calendar/export', {'title': 'Review', 'start': '2026-11-16T10:00:00+05:30', 'minutes': 30}, 403)
            cal = post('/calendar/export', {'title': 'Review', 'start': '2026-11-16T10:00:00+05:30', 'minutes': 30, 'confirmed': True})
            assert 'BEGIN:VCALENDAR' in Path(cal['file']).read_text()
            post('/calendar/export', {'title': 'Bad', 'start': '2026-11-16T10:00:00', 'minutes': 30, 'confirmed': True}, 400)
            post('/learning', {'topic': 'Java', 'minutes': 20, 'score': 80}, 403)
            assert post('/learning', {'topic': 'Java', 'minutes': 20, 'score': 80, 'confirmed': True})['minutes_total'] == 20
            assert get('/learning')['sessions'][0]['topic'] == 'Java'
            assert 'three tests' in post('/learning/exercise', {'topic': 'arrays', 'language': 'Java'})['exercise'] or post('/learning/exercise', {'topic': 'arrays', 'language': 'Java'})['ok']
            assert post('/websites/check', {'url': 'https://localhost/test', 'confirmed': True}, 403)['detail']
            assert post('/websites/check', {'url': 'http://example.com/', 'confirmed': True}, 400)['detail']
            assert get('/websites')['items'] == []
            assert post('/storage/scan', {'folder': str(base), 'min_mb': 1})['large_files']
            assert post('/storage/scan', {'folder': str(base), 'min_mb': 1})['duplicate_groups']
            assert post('/accessibility/audit', {'path': str(base / 'sample.html')})['missing_image_alt'] == 1
            assert 'search' in post('/accessibility/audit', {'path': str(base / 'sample.html')})['unlabeled_inputs']
            assert post('/skills/certify', {'path': str(base / 'demo.json')})['certified_declarative_format'] is True
            assert post('/skills/certify', {'path': str(base / 'bad.json')})['certified_declarative_format'] is False
            assert post('/performance/sample', {}, 403)['detail']
            assert post('/performance/sample', {'confirmed': True})['saved']
            assert len(get('/performance')['items']) == 1
            assert post('/recovery/drill', {}, 403)['detail']
            assert post('/recovery/drill', {'confirmed': True})['restored_sha256_matches']
            assert post('/workspace/snapshot', {'view': 'horizon', 'layout': {'panels': ['one']}, 'confirmed': True})['ok']
            assert get('/timeline')['ok']
            assert get('/evaluation/models')['ok']
            assert get('/evaluation/history')['items'] == []
            assert get('/network')['ok']
            assert 'dependencies' in get('/installation/check')
            post('/transfer/encrypt', {'paths': [str(base / 'first.md')], 'passphrase': 'my-long-secret'}, 403)
            enc = post('/transfer/encrypt', {'paths': [str(base / 'first.md')], 'passphrase': 'my-long-secret', 'confirmed': True})
            assert Path(enc['path']).read_bytes().startswith(b'JHE1')
            dec = post('/transfer/decrypt', {'path': enc['path'], 'passphrase': 'my-long-secret', 'confirmed': True})
            assert (Path(dec['folder']) / 'first.md').read_text() == 'alpha\nbravo\n'
            def media_process(args, **kwargs):
                command = Path(args[0]).stem.lower()
                assert command in {'ffmpeg', 'ffprobe'}
                assert str(base / 'tone.wav') in args
                if command == 'ffprobe':
                    return SimpleNamespace(returncode=0, stdout='{"format":{"duration":"1.0"},"streams":[]}', stderr='')
                target = Path(args[-1])
                assert target.resolve().is_relative_to(base.resolve())
                target.write_bytes((base / 'tone.wav').read_bytes())
                return SimpleNamespace(returncode=0, stdout='', stderr='')

            def caption_process(args, **kwargs):
                assert Path(args[0]).stem.lower() == 'ffmpeg'
                assert str(base / 'tone.wav') in args
                assert args[-1] == 'pipe:1'
                return SimpleNamespace(stdout=io.BytesIO(bytes(32000)), wait=lambda **kw: 0, poll=lambda: 0)

            with patch.object(h.shutil, 'which', side_effect=lambda name: name), patch.object(h, 'resolve_executable', side_effect=lambda name: name, create=True), patch.object(h.subprocess, 'run', side_effect=media_process), patch.object(h.subprocess, 'Popen', side_effect=caption_process):
                assert post('/media/probe', {'path': str(base / 'tone.wav')})['ok']
                post('/media/clip', {'path': str(base / 'tone.wav'), 'start': 0, 'duration': 0.5}, 403)
                assert Path(post('/media/clip', {'path': str(base / 'tone.wav'), 'start': 0, 'duration': 0.5, 'confirmed': True})['output']).is_file()
                class FakeRecognizer:

                    def __init__(self, *args):
                        pass

                    def SetWords(self, flag):
                        pass

                    def AcceptWaveform(self, chunk):
                        return False

                    def FinalResult(self):
                        return '{"result":[{"start":0.1,"end":0.6,"word":"hello"},{"start":0.65,"end":0.85,"word":"jarvis"}]}'
                import vosk
                with patch.object(vosk, 'KaldiRecognizer', FakeRecognizer):
                    captions = post('/media/captions', {'path': str(base / 'tone.wav'), 'confirmed': True})
                    assert captions['segments'] == 1
                    assert 'hello jarvis' in Path(captions['path']).read_text()
            wrong = client.post('/nexus/horizon/notifications', json={'title': 'bad', 'confirmed': True}, headers={'Origin': 'https://evil.example'})
            assert wrong.status_code == 403
            with patch.object(h.titan, 'setting', return_value='1'):
                assert post('/notifications', {'title': 'blocked', 'confirmed': True}, 403)['detail']
            outside = root.parent
            post('/storage/scan', {'folder': str(outside), 'min_mb': 1}, 403)
