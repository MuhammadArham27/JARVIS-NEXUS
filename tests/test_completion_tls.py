"""Local HTTPS certificate pinning and real HTTP handler integration; no external network."""
import os
import ssl
import subprocess
import sys
import tempfile
import urllib.error
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'tools'))
from cryptography import x509
from cryptography.hazmat.primitives import hashes
from secure_note_sync import decrypt_note, encrypt_note, fingerprint_context, request

from backend import nexus_phone as phone

with tempfile.TemporaryDirectory() as td:
    r=subprocess.run([sys.executable,str(ROOT/'tools/create_phone_tls_cert.py'),'--ip','127.0.0.1','--outdir',td],check=False,capture_output=True,text=True)
    assert r.returncode==0,r.stderr
    cert=Path(td)/'cert.pem';key=Path(td)/'key.pem'
    expected=x509.load_pem_x509_certificate(cert.read_bytes()).fingerprint(hashes.SHA256()).hex()
    os.environ['JARVIS_PHONE_TLS_CERT']=str(cert)
    os.environ['JARVIS_PHONE_TLS_KEY']=str(key)
    try:
        details=phone.start();assert details['url'].startswith('https://')
        token=parse_qs(urlsplit(details['url']).query)['token'][0]
        target='https://127.0.0.1:8765'
        opener=fingerprint_context(target,expected)
        env=encrypt_note('hello from second computer','this-is-a-strong-shared-secret')
        result=request(target,token,'/sync/push',{'device':'satellite','envelope':env},opener)
        assert result['ok'] is True
        result=request(target,token,'/sync/pull?after=0&device=desktop',context=opener)
        assert decrypt_note(result['entries'][0]['envelope'],'this-is-a-strong-shared-secret')=='hello from second computer'
        try:
            wrong=fingerprint_context(target,'0'*64)
            request(target,token,'/sync/pull?after=0&device=desktop',context=wrong)
        except (ssl.SSLError, urllib.error.URLError, PermissionError, ValueError) as rejected:
            print("Expected security rejection:", type(rejected).__name__)
        else:raise AssertionError('Wrong TLS certificate fingerprint must fail')
    finally: phone.stop()
print('COMPLETION_TLS_PASS: real local HTTPS relay, AES-GCM note, TLS pin success and failure')
