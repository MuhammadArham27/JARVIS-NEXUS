#!/usr/bin/env python3
"""Generate local TLS cert for paired LAN note bridge; requires manual trust/pinning."""
import argparse
import datetime
import ipaddress
import os
from pathlib import Path
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

parser=argparse.ArgumentParser();parser.add_argument('--ip',required=True,help='LAN IPv4 of the JARVIS computer');parser.add_argument('--outdir',default='private_phone_tls')
a=parser.parse_args();ip=ipaddress.ip_address(a.ip)
if not (ip.is_private or ip.is_loopback):parser.error('Specify only a local/private IP address')
out=Path(a.outdir).resolve();out.mkdir(parents=True,exist_ok=True)
key=rsa.generate_private_key(public_exponent=65537,key_size=3072)
now=datetime.datetime.now(datetime.timezone.utc)
cert=(x509.CertificateBuilder().subject_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'JARVIS LAN bridge')]))
 .issuer_name(x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,'JARVIS LAN bridge')]))
 .public_key(key.public_key()).serial_number(x509.random_serial_number())
 .not_valid_before(now-datetime.timedelta(minutes=2)).not_valid_after(now+datetime.timedelta(days=90))
 .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ip)]),critical=False)
 .sign(key,hashes.SHA256()))
(out/'cert.pem').write_bytes(cert.public_bytes(serialization.Encoding.PEM))
(out/'key.pem').write_bytes(key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.TraditionalOpenSSL,serialization.NoEncryption()))
try:os.chmod(out/'key.pem',0o600)
except OSError:pass
print('Certificate:',out/'cert.pem','\nPrivate key:',out/'key.pem')
print('Certificate SHA256 (verify locally, then PIN on the client):',cert.fingerprint(hashes.SHA256()).hex())
print('Set JARVIS_PHONE_TLS_CERT and JARVIS_PHONE_TLS_KEY to the absolute paths above and restart phone pairing.')
