"""Migrated V19 integrations; actual local tool source is required."""

import base64
import hashlib
import json
import os
import tempfile
import time
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend import nexus_complete as c
from backend import nexus_finish as a
from backend import nexus_pro as pro
from backend import nexus_release_v19 as u
from backend.nexus_finish_routes import router
from tools import live_encrypted_sync as sync


class FakeDriver:

    def __init__(self):
        self.calls = []

    def open_app(self, app):
        self.calls.append(('app', app))
        return {'ok': True}

    def press_hotkey(self, name):
        self.calls.append(('hotkey', name))
        return {'ok': True}

    def type_text(self, text):
        self.calls.append(('text', 'REDACTED'))
        return {'ok': True}

    def click_screen(self, x, y):
        self.calls.append(('click', x, y))
        return {'ok': True}

    def save_screenshot(self):
        self.calls.append(('capture',))
        return {'ok': True}

class V19Tests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='jarvis-v19-')
        self.addCleanup(self.temp.cleanup)
        self.tmp = Path(self.temp.name)
        self.ws = self.tmp / 'workspace'
        self.ws.mkdir()
        self.target = self.tmp / 'installation'
        (self.target / 'backend').mkdir(parents=True)
        self.old = self.target / 'backend' / 'demo.py'
        self.old.write_text('old version\n')
        self.patchers = [patch.object(a, 'DB', self.tmp / 'data' / 'automation.db'), patch.object(u, 'ROOT', self.target), patch.object(u, 'STAGES', self.tmp / 'data' / 'stage'), patch.object(u, 'BACKUPS', self.tmp / 'data' / 'backup'), patch.object(c, 'ROOT', self.tmp), patch.object(c, 'DATA', self.tmp / 'data'), patch.object(c, 'DB', self.tmp / 'data' / 'auth.db'), patch.object(c.nexus_stable, 'guard_flags', return_value={'safe_mode': False, 'airgap': False}), patch.object(pro, 'permissions', return_value={'tools': {'automation': True, 'camera': True, 'microphone': True}}), patch.dict(os.environ, {'JARVIS_ALLOW_DESKTOP_ACTIONS': '1', 'JARVIS_WORKSPACE': str(self.ws)})]
        for p in self.patchers:
            p.start()
            self.addCleanup(p.stop)
        c.TOKENS.clear()

    def token(self):
        t = 'test-token-v19'
        c.TOKENS[t] = time.monotonic() + 120
        return {'X-Jarvis-Session': t}

    def signed(self, items, signature_ok=True):
        releases = self.ws / 'releases'
        releases.mkdir(exist_ok=True)
        z = releases / 'change.zip'
        with zipfile.ZipFile(z, 'w') as archive:
            for filename, content in items:
                archive.writestr(filename, content)
        key = Ed25519PrivateKey.generate()
        pub = releases / 'publisher.pub'
        pub.write_bytes(key.public_key().public_bytes(serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo))
        fields = {'version': '19.1.0', 'sha256': hashlib.sha256(z.read_bytes()).hexdigest(), 'filename': z.name}
        canonical = json.dumps(fields, sort_keys=True, separators=(',', ':')).encode()
        sig = key.sign(b'JARVIS-COMPLETE-UPDATE-V17\n' + canonical)
        manifest = releases / 'manifest.json'
        manifest.write_text(json.dumps({**fields, 'signature': base64.b64encode(sig).decode()}))
        if not signature_ok:
            manifest.write_text(manifest.read_text().replace('19.1.0', '19.1.1'))
        return ('releases/manifest.json', 'releases/change.zip', 'releases/publisher.pub')

    def test_review_and_one_time_execution_redacted(self):
        steps = [{'action': 'open_app', 'app': 'notepad'}, {'action': 'type_text', 'text': 'private notes'}]
        preview = a.preview(steps)
        fake = FakeDriver()
        out = a.run(preview['id'], preview['sha256'], True, driver=fake)
        self.assertTrue(out['ok'])
        self.assertEqual(len(fake.calls), 2)
        self.assertNotIn('private notes', json.dumps(out))
        with self.assertRaises(PermissionError):
            a.run(preview['id'], preview['sha256'], True, driver=fake)

    def test_invalid_steps_and_approval(self):
        for steps in ([{'action': 'command', 'text': 'del *'}], [{'action': 'open_app', 'app': 'powershell'}], [{'action': 'open_website', 'url': 'https://127.0.0.1/admin'}], [{'action': 'click', 'x': -5, 'y': 10}]):
            with self.assertRaises((ValueError, PermissionError)):
                a.preview(steps)
        preview = a.preview([{'action': 'hotkey', 'name': 'save'}])
        with self.assertRaises(PermissionError):
            a.run(preview['id'], preview['sha256'], False, driver=FakeDriver())
        with self.assertRaises(PermissionError):
            a.run(preview['id'], '0' * 64, True, driver=FakeDriver())

    def test_expired_and_action_toggle(self):
        preview = a.preview([{'action': 'open_app', 'app': 'notepad'}])
        with a.database() as con:
            con.execute('UPDATE workflow SET created=? WHERE id=?', (time.time() - 900, preview['id']))
        with self.assertRaises(PermissionError):
            a.run(preview['id'], preview['sha256'], True, driver=FakeDriver())
        with patch.dict(os.environ, {'JARVIS_ALLOW_DESKTOP_ACTIONS': '0'}), self.assertRaises(PermissionError):
            a.run(preview['id'], preview['sha256'], True, driver=FakeDriver())

    def test_signed_stage_apply_and_rollback(self):
        manifest, archive, key = self.signed([('backend/demo.py', 'new verified version\n'), ('desktop/new-feature.js', 'console.log("ok")')])
        staged = u.stage_signed(manifest, archive, key, True)
        self.assertEqual(staged['state'], 'verified_staged_not_installed')
        applied = u.apply_stopped(staged['id'], self.target, True)
        self.assertTrue(applied['rollback_available'])
        self.assertIn('new verified', self.old.read_text())
        self.assertTrue((self.target / 'desktop/new-feature.js').is_file())
        result = u.rollback_stopped(staged['id'], self.target, True)
        self.assertTrue(result['ok'])
        self.assertEqual(self.old.read_text(), 'old version\n')
        self.assertFalse((self.target / 'desktop/new-feature.js').exists())

    def test_update_never_overwrites_runtime_data_or_traverses(self):
        for filename in ('../outside.txt', 'data/credentials.txt', 'backend/../../secret.env', 'backend/private/token.txt'):
            manifest, archive, key = self.signed([(filename, 'data')])
            with self.assertRaises(PermissionError):
                u.stage_signed(manifest, archive, key, True)

    def test_changed_release_signature_denied(self):
        manifest, archive, key = self.signed([('backend/demo.py', 'safe')], signature_ok=False)
        with self.assertRaises(PermissionError):
            u.stage_signed(manifest, archive, key, True)

    def test_rollback_conflicting_changes_denied(self):
        manifest, archive, key = self.signed([('backend/demo.py', 'new')])
        staged = u.stage_signed(manifest, archive, key, True)
        u.apply_stopped(staged['id'], self.target, True)
        self.old.write_text('user edited after install')
        with self.assertRaises(PermissionError):
            u.rollback_stopped(staged['id'], self.target, True)

    def test_stage_tamper_detected(self):
        manifest, archive, key = self.signed([('backend/demo.py', 'new')])
        x = u.stage_signed(manifest, archive, key, True)
        (u.STAGES / x['id'] / 'payload/backend/demo.py').write_text('tampered')
        with self.assertRaises(PermissionError):
            u.apply_stopped(x['id'], self.target, True)

    def test_auth_guard_in_api(self):
        app = FastAPI()
        app.include_router(router)
        client = TestClient(app)
        resp = client.get('/nexus/v19/readiness')
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(len(resp.json()['features']), 7)
        self.assertEqual(client.post('/nexus/v19/automation/preview', json={'steps': [{'action': 'open_app', 'app': 'notepad'}]}).status_code, 403)
        resp = client.post('/nexus/v19/automation/preview', json={'steps': [{'action': 'open_app', 'app': 'notepad'}]}, headers=self.token())
        self.assertEqual(resp.status_code, 200, resp.text)
        self.assertEqual(client.post('/nexus/v19/automation/run', headers=self.token(), json={'id': resp.json()['id'], 'sha256': 'wrong', 'confirmed': True}).status_code, 403)

    def test_sync_fingerprint_deterministic_and_change_sensitive(self):
        data = {'legacy_memories': [{'content': 'note'}], 'compartment_memories': [], 'preferences': [], 'created': 'now', 'source_id': 'a'}
        from types import SimpleNamespace
        with patch.object(sync, '_snapshots', return_value=SimpleNamespace(_payload=lambda include_legacy: data)):
            digest = sync.content_digest()
        with patch.object(sync, '_snapshots', return_value=SimpleNamespace(_payload=lambda include_legacy: {**data, 'created': 'later', 'source_id': 'b'})):
            self.assertEqual(digest, sync.content_digest())
        with patch.object(sync, '_snapshots', return_value=SimpleNamespace(_payload=lambda include_legacy: {**data, 'legacy_memories': [{'content': 'different'}]})):
            self.assertNotEqual(digest, sync.content_digest())

    def test_sync_consent_and_pinning_inputs(self):
        with self.assertRaises(ValueError):
            sync.SyncSession('http://server', '0' * 64, 'laptop', 'token', 'this-is-long-enough')
        with self.assertRaises(ValueError):
            sync.SyncSession('https://server', '0' * 64, 'laptop', 'token', 'weak')
        with self.assertRaises(ValueError):
            sync.SyncSession('https://server', '0' * 64, 'laptop', 'token', 'very secure passphrase', False, True)

    def test_hardware_has_no_automatic_camera_or_audio(self):
        from tools import windows_hardware_validation as hw
        data = hw.check()
        self.assertEqual(data['microphone'], 'not_requested')
        self.assertEqual(data['camera'], 'not_requested')
        self.assertFalse(data['saved_audio'])
        self.assertFalse(data['saved_video'])
