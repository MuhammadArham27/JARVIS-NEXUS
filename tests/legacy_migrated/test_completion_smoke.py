"""Migrated legacy assertions; requires the original local integration tools."""

import os
import tempfile
import wave
from pathlib import Path

from cryptography.exceptions import InvalidTag
from fastapi.testclient import TestClient

from backend import device_crypto
from backend.main import app


def check(expected, label):
    assert expected, label


def test_migrated_workflow():
    device_crypto.reset()
    client = TestClient(app)
    r = client.get('/nexus/completion/status')
    check(r.status_code == 200 and r.json()['biometric_authorization'] == 'disabled_by_design', 'voice auth disabled')
    r = client.get('/nexus/completion/sync/status')
    check(r.json()['stored_ciphertext_only'] is True, 'relay no plaintext')
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        wav = folder / 'speaker.wav'
        with wave.open(str(wav), 'wb') as f:
            f.setnchannels(1)
            f.setframerate(16000)
            f.setsampwidth(2)
            f.writeframes(b'\x00\x00' * 16000)
        os.environ['JARVIS_WORKSPACE'] = d
        assert client.put('/nexus/quantum/permissions/meeting', json={'enabled': True}).status_code == 200
        r = client.post('/nexus/completion/audio/inspect', json={'path': str(wav), 'confirmed': False})
        check(r.status_code == 403, 'consent needed')
        r = client.post('/nexus/completion/audio/inspect', json={'path': str(wav), 'confirmed': True})
        check(r.status_code == 200 and r.json()['duration_seconds'] == 1, 'WAV inspector')
        outsider = Path(tempfile.gettempdir()) / 'outsider_jarvis.wav'
        try:
            with wave.open(str(outsider), 'wb') as f:
                f.setnchannels(1)
                f.setframerate(16000)
                f.setsampwidth(2)
                f.writeframes(b'\x00\x00' * 16000)
            r = client.post('/nexus/completion/audio/inspect', json={'path': str(outsider), 'confirmed': True})
            check(r.status_code == 403, 'workspace boundary')
        finally:
            outsider.unlink(missing_ok=True)
        r = client.post('/nexus/completion/audio/diarize', json={'path': str(wav), 'confirmed': True})
        check(r.status_code == 503, 'diarization reports missing model')
        r = client.post('/nexus/completion/audio/similarity', json={'reference': str(wav), 'sample': str(wav), 'confirmed': False})
        check(r.status_code == 403, 'similarity consent required')
        from tools.secure_note_sync import (
            decrypt_note,
            encrypt_note,
            fingerprint_context,
        )
        e = encrypt_note('Private note: Project build passed', 'very-strong-test-passphrase')
        check('Private note' not in str(e), 'not plaintext envelope')
        r = device_crypto.publish('laptop2', e)
        check(r['ok'], 'publish succeeded')
        p = device_crypto.pull(0, 'laptop1')
        check(len(p['entries']) == 1, 'encrypted entry returned')
        check(decrypt_note(p['entries'][0]['envelope'], 'very-strong-test-passphrase').startswith('Private note'), 'decrypt')
        check(not device_crypto.pull(0, 'laptop2')['entries'], 'sender excluded')
        try:
            decrypt_note(e, 'another-strong-passphrase')
        except (InvalidTag, ValueError) as rejected:
            print('Expected security rejection:', type(rejected).__name__)
        else:
            raise AssertionError('tampered or wrong passphrase must fail')
        try:
            fingerprint_context('http://192.168.1.12:8765', '0' * 64)
        except ValueError:
            pass
        else:
            raise AssertionError('HTTP must be rejected by sync client')
        try:
            device_crypto.publish('device', {'salt': 'zz', 'nonce': 'abc', 'ciphertext': 'bad'})
        except ValueError:
            pass
        else:
            raise AssertionError('invalid envelope rejected')
        from backend.nexus_phone import Handler
        check('/sync/push' in Handler.do_POST.__code__.co_consts, 'phone sync endpoint')
    device_crypto.reset()
    print('COMPLETION_SMOKE_PASS: routes, opt-in audio, boundaries, cryptography, relay, pinning requirements')
