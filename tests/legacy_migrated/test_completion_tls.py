"""Migrated real loopback HTTPS checks using a disposable certificate and port."""

import ssl
import urllib.error
from urllib.parse import parse_qs, urlsplit

from backend import nexus_phone as phone
from tools.secure_note_sync import (
    decrypt_note,
    encrypt_note,
    fingerprint_context,
    request,
)


def test_migrated_tls(legacy_https):
    assigned_target, expected, _d = legacy_https
    try:
        details = phone.start()
        assert details['url'].startswith('https://')
        token = parse_qs(urlsplit(details['url']).query)['token'][0]
        target = assigned_target
        opener = fingerprint_context(target, expected)
        env = encrypt_note('hello from second computer', 'this-is-a-strong-shared-secret')
        result = request(target, token, '/sync/push', {'device': 'satellite', 'envelope': env}, opener)
        assert result['ok'] is True
        result = request(target, token, '/sync/pull?after=0&device=desktop', context=opener)
        assert decrypt_note(result['entries'][0]['envelope'], 'this-is-a-strong-shared-secret') == 'hello from second computer'
        try:
            wrong = fingerprint_context(target, '0' * 64)
            request(target, token, '/sync/pull?after=0&device=desktop', context=wrong)
        except (ssl.SSLError, urllib.error.URLError, PermissionError, ValueError) as rejected:
            print('Expected security rejection:', type(rejected).__name__)
        else:
            raise AssertionError('Wrong TLS certificate fingerprint must fail')
    finally:
        phone.stop()
