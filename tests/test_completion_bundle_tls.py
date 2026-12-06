"""Real pinned HTTPS bundle transfer, ciphertext-only relay; no external traffic."""
import hashlib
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
from secure_bundle_sync import receive, send
from secure_note_sync import fingerprint_context

from backend import nexus_bundle_relay as relay
from backend import nexus_phone as phone

with tempfile.TemporaryDirectory() as td:
    d=Path(td)
    p=subprocess.run([sys.executable,str(ROOT/'tools/create_phone_tls_cert.py'),'--ip','127.0.0.1','--outdir',td],check=False,capture_output=True,text=True)
    assert p.returncode==0,p.stderr
    cert=d/'cert.pem';key=d/'key.pem'
    expected=x509.load_pem_x509_certificate(cert.read_bytes()).fingerprint(hashes.SHA256()).hex()
    os.environ['JARVIS_PHONE_TLS_CERT']=str(cert);os.environ['JARVIS_PHONE_TLS_KEY']=str(key)
    blob=b'JV-SYNC-153\0'+b'\x87'*40
    f=d/'portable.jvpack';f.write_bytes(blob)
    try:
      details=phone.start()
      token=parse_qs(urlsplit(details['url']).query)['token'][0]
      target='https://127.0.0.1:8765';ctx=fingerprint_context(target,expected)
      s=send(str(f),'computerA',target,token,ctx)
      assert s['ok'] and s['sha256']==hashlib.sha256(blob).hexdigest()
      got=receive('computerB',target,token,ctx,d/'received')
      assert len(got['saved_encrypted_files'])==1
      assert Path(got['saved_encrypted_files'][0]).read_bytes()==blob
      assert not receive('computerA',target,token,ctx,d/'own')['saved_encrypted_files']
      try:send(str(f),'computerA',target,token,fingerprint_context(target,'0'*64))
      except (ssl.SSLError, urllib.error.URLError, PermissionError, ValueError) as rejected:
          print("Expected security rejection:", type(rejected).__name__)
      else:raise AssertionError('Wrong TLS pin accepted')
      assert relay.status()['queued_ciphertext_packages']==1
    finally:phone.stop()
    assert relay.status()['queued_ciphertext_packages']==0
print('COMPLETION_BUNDLE_TLS_PASS: actual HTTPS, certificate pinning, relay and ciphertext-only transfer')
