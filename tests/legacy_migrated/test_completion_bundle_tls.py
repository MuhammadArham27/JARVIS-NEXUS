"""Migrated real loopback HTTPS checks using a disposable certificate and port."""

import hashlib
import ssl
import urllib.error
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from backend import nexus_bundle_relay as relay
from backend import nexus_phone as phone
from tools.secure_bundle_sync import receive, send
from tools.secure_note_sync import fingerprint_context


def test_migrated_tls(legacy_https):
    assigned_target, expected, d = legacy_https
    blob = b'JV-SYNC-153\0' + b'\x87'*40
    f = d/'portable.jvpack'
    f.write_bytes(blob)
    try:
        details = phone.start()
        token = parse_qs(urlsplit(details['url']).query)['token'][0]
        target = assigned_target
        ctx = fingerprint_context(target, expected)
        s = send(str(f), 'computerA', target, token, ctx)
        assert s['ok'] and s['sha256'] == hashlib.sha256(blob).hexdigest()
        got = receive('computerB', target, token, ctx, d / 'received')
        assert len(got['saved_encrypted_files']) == 1
        assert Path(got['saved_encrypted_files'][0]).read_bytes() == blob
        assert not receive('computerA', target, token, ctx, d / 'own')['saved_encrypted_files']
        try:
            send(str(f), 'computerA', target, token, fingerprint_context(target, '0' * 64))
        except (ssl.SSLError, urllib.error.URLError, PermissionError, ValueError) as rejected:
            print('Expected security rejection:', type(rejected).__name__)
        else:
            raise AssertionError('Wrong TLS pin accepted')
        assert relay.status()['queued_ciphertext_packages'] == 1
    finally:
        phone.stop()
    assert relay.status()["queued_ciphertext_packages"] == 0
