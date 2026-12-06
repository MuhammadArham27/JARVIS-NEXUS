"""Shared certificate fixture for migrated TLS cases."""
import ipaddress
import os
from datetime import UTC, datetime, timedelta

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

from backend import nexus_phone as phone
from backend.core import emergency


@pytest.fixture
def legacy_https(tmp_path, monkeypatch):
    key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "127.0.0.1")])
    now = datetime.now(UTC)
    cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name)
            .public_key(key.public_key()).serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(minutes=2)).not_valid_after(now + timedelta(minutes=15))
            .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.IPv4Address("127.0.0.1"))]), critical=False)
            .sign(key, hashes.SHA256()))
    cert_path, key_path = tmp_path / "cert.pem", tmp_path / "key.pem"
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))
    key_path.write_bytes(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                           serialization.NoEncryption()))
    monkeypatch.setenv("JARVIS_PHONE_TLS_CERT", str(cert_path))
    monkeypatch.setenv("JARVIS_PHONE_TLS_KEY", str(key_path))
    monkeypatch.setenv("JARVIS_PHONE_BIND_HOST", "127.0.0.1")
    monkeypatch.setattr(phone, "PHONE_PORT", int(os.environ["JARVIS_TEST_PORT"]))
    monkeypatch.setattr(emergency, "suspended", lambda: False)
    phone.stop()
    try:
        yield (f"https://127.0.0.1:{phone.PHONE_PORT}", cert.fingerprint(hashes.SHA256()).hex(), tmp_path)
    finally:
        phone.stop()
