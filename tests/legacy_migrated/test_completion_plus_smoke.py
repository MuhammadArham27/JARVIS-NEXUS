"""Migrated legacy assertions; requires the original local integration tools."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend import memory
from backend import nexus_completion_plus as plus
from backend import nexus_eclipse as eclipse
from backend import nexus_titan as titan
from backend.nexus_completion_plus_routes import router
from tools.continuous_voice_satellite import check_settings, extract_wake


def fail(fn, typ):
    try:
        fn()
    except typ:
        return
    raise AssertionError(f'Expected {typ.__name__}')


def test_migrated_workflow():
    with tempfile.TemporaryDirectory(prefix='jarvis_v153_') as tmp:
        base = Path(tmp)
        out = base / 'project'
        out.mkdir()
        with patch.object(memory, 'DB_PATH', base / 'legacy.db'), patch.object(memory, 'DATA_DIR', base), patch.object(eclipse, 'DATA', base), patch.object(eclipse, 'DB', base / 'eclipse.db'), patch.object(titan, 'DATA', base), patch.object(titan, 'DB', base / 'titan.db'), patch.object(plus, 'EXPORTS', base / 'exports'), patch.dict(os.environ, {'JARVIS_WORKSPACE': str(base)}, clear=False):
            assert memory.save_memory('Learning Python')['ok']
            assert eclipse.memory_add('coding', 'JARVIS automation review', confirmed=True)['ok']
            assert plus.preference_set('theme', 'cyan', confirmed=True)['ok']
            fail(lambda: plus.preference_set('airgap', '0', True), ValueError)
            fail(lambda: plus.preference_set('theme', 'cyan', False), PermissionError)
            fail(lambda: plus.export_bundle('only10chars', True), ValueError)
            fail(lambda: plus.export_bundle('very-long-test-passphrase', False), PermissionError)
            bundle = plus.export_bundle('very-long-test-passphrase', True)
            assert Path(bundle['path']).exists() and bundle['legacy_memories'] == 1 and (bundle['compartment_memories'] == 1)
            assert b'Learning Python' not in Path(bundle['path']).read_bytes()
            fail(lambda: plus.import_preview(bundle['path'], 'wrong-long-test-passphrase'), ValueError)
            preview = plus.import_preview(bundle['path'], 'very-long-test-passphrase')
            assert preview['add_legacy'] == 0 and preview['add_compartment'] == 0
            fail(lambda: plus.import_apply(bundle['path'], 'very-long-test-passphrase', '0' * 64, True), PermissionError)
            fail(lambda: plus.import_apply(bundle['path'], 'very-long-test-passphrase', preview['sha256'], False), PermissionError)
            memory.DB_PATH = base / 'other_core.db'
            eclipse.DB = base / 'other_eclipse.db'
            plus.EXPORTS = base / 'exports'
            fresh = plus.import_preview(bundle['path'], 'very-long-test-passphrase')
            assert fresh['add_legacy'] == 1 and fresh['add_compartment'] == 1
            merged = plus.import_apply(bundle['path'], 'very-long-test-passphrase', fresh['sha256'], True, True)
            assert merged['legacy_added'] == 1 and merged['compartment_added'] == 1 and (merged['preferences_updated'] == 1)
            assert plus.import_apply(bundle['path'], 'very-long-test-passphrase', fresh['sha256'], True)['legacy_added'] == 0
            with eclipse.db() as c:
                mid = c.execute('SELECT id FROM memories LIMIT 1').fetchone()['id']
                c.execute('UPDATE memories SET content=? WHERE id=?', ('Local edited memory', mid))
            collision = plus.import_preview(bundle['path'], 'very-long-test-passphrase')
            assert collision['conflicts'] == 1
            result = plus.import_apply(bundle['path'], 'very-long-test-passphrase', collision['sha256'], True)
            assert result['conflicts_skipped'] == 1
            with eclipse.db() as c:
                assert c.execute('SELECT content FROM memories WHERE id=?', (mid,)).fetchone()[0] == 'Local edited memory'
            app = FastAPI()
            app.include_router(router)
            client = TestClient(app)
            assert client.get('/nexus/completion-plus/status').status_code == 200
            assert client.get('/nexus/completion-plus/preferences').status_code == 200
            assert client.post('/nexus/completion-plus/sync/export', json={'passphrase': 'sufficiently-long-pw', 'confirmed': False}).status_code == 403
            assert client.post('/nexus/completion-plus/sync/preview', json={'path': str(base / 'missing.jvpack'), 'passphrase': 'sufficiently-long-pw'}).status_code == 400
            assert client.post('/nexus/completion-plus/apps/verify-release', json={'folder': str(out), 'confirmed': False}).status_code == 403
            (out / 'index.html').write_text('<!doctype html><html><title>demo</title><script src="app.js"></script></html>')
            (out / 'app.js').write_text('const x=1;')
            (out / 'README.md').write_text('demo')
            def syntax_check(args, **kwargs):
                assert args[1] == '--check'
                code = Path(args[2]).read_text(encoding='utf-8')
                assert code in {'const x=1;', 'const = broken'}
                return SimpleNamespace(returncode=int(code == 'const = broken'), stdout='', stderr='Synthetic syntax error' if code == 'const = broken' else '')
            with patch.object(plus, 'resolve_executable', return_value='node', create=True), patch.object(plus.subprocess, 'run', side_effect=syntax_check):
                built = plus.app_release_verify(str(out), True)
                assert built['ok'] and Path(built['zip']).exists() and built['files_checked'] == 3
                (out / 'app.js').write_text('const = broken')
                assert not plus.app_release_verify(str(out), True)['ok']
            outside = base.parent / 'unapproved.jarvis.app'
            outside.mkdir(exist_ok=True)
            try:
                fail(lambda: plus.app_release_verify(str(outside), True), PermissionError)
            finally:
                outside.rmdir()
            assert extract_wake('hey jarvis open notepad') == 'open notepad'
            assert extract_wake('hello jarvis show weather') == 'show weather'
            assert extract_wake('please open notepad') is None
            assert extract_wake('hey jarvis') is None
            from argparse import Namespace
            args = Namespace(enable_mic=False, ack_consent=False, url='https://10.0.0.1:8765', cert_sha256='a' * 64, model=str(base), max_minutes=15)
            fail(lambda: check_settings(args), PermissionError)
            args.enable_mic = args.ack_consent = True
            check_settings(args)
            args.url = 'http://10.0.0.1:8765'
            fail(lambda: check_settings(args), ValueError)
            print('COMPLETION_PLUS_SMOKE_PASS: encryption, records, conflicts, preview checksum, API, static app, satellite safety')
