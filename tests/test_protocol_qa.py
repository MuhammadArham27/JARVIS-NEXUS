"""Protocol regressions: real loopback HTTPS, simulated microphone and model."""
import http.client
import ipaddress
import json
import os
import ssl
from datetime import UTC, datetime, timedelta
from unittest.mock import AsyncMock

import pytest
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

from backend import nexus_phone as phone
from backend.core import emergency


@pytest.mark.parametrize("host", ["0.0.0.0", "8.8.8.8", "example.invalid", "::", "192.168.0.0"])
def test_phone_invalid_bind(host, monkeypatch):
    monkeypatch.setenv("JARVIS_PHONE_BIND_HOST", host)
    with pytest.raises(ValueError):
        phone.bind_host()


def test_phone_default_and_explicit_private_bind(monkeypatch):
    monkeypatch.delenv("JARVIS_PHONE_BIND_HOST", raising=False)
    assert phone.bind_host() == "127.0.0.1"
    monkeypatch.setenv("JARVIS_PHONE_BIND_HOST", "192.168.1.42")
    assert phone.bind_host() == "192.168.1.42"


def test_phone_http_requires_opt_in(monkeypatch):
    for name in ("JARVIS_PHONE_TLS_CERT", "JARVIS_PHONE_TLS_KEY", "JARVIS_ALLOW_LEGACY_PHONE_HTTP"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(emergency, "suspended", lambda: False)
    with pytest.raises(ValueError, match="HTTPS"):
        phone.start()


def test_phone_https_queue_and_revocation(tmp_path, monkeypatch):
    # A disposable self-signed certificate is trusted only by this test client.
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
    blocked = False
    monkeypatch.setattr(emergency, "suspended", lambda: blocked)
    model = AsyncMock(return_value="Synthetic answer")
    monkeypatch.setattr(phone, "generate", model)
    context = ssl.create_default_context(cafile=str(cert_path))
    assert context.check_hostname and context.verify_mode == ssl.CERT_REQUIRED
    def request(method, path, token=None, body=None, content_type="application/json"):
        headers = {"Content-Type": content_type}
        if token is not None:
            headers["X-Jarvis-Token"] = token
        connection = http.client.HTTPSConnection("127.0.0.1", phone.PHONE_PORT, context=context, timeout=5)
        try:
            connection.request(method, path, body=None if body is None else json.dumps(body), headers=headers)
            response = connection.getresponse()
            raw = response.read()
            assert response.getheader("Cache-Control") == "no-store"
            assert response.getheader("Referrer-Policy") == "no-referrer"
            return response.status, raw
        finally:
            connection.close()
    phone.stop()
    try:
        details = phone.start()
        token = phone._token
        assert details["url"].startswith(f"https://127.0.0.1:{phone.PHONE_PORT}/")
        assert token and len(token) >= 32
        assert request("GET", "/pending")[0] == 403
        assert request("POST", "/request", "invalid", {"command": "test"})[0] == 403
        assert request("GET", "/", token)[0] == 200
        assert request("POST", "/request", token, {"command": "test"}, "text/plain")[0] == 415
        assert request("POST", "/request", token, [1])[0] == 400
        assert request("POST", "/request", token, {"command": []})[0] == 400
        assert request("POST", "/request", token, {"command": "x" * 1801})[0] == 400
        assert request("POST", "/request", token, {"command": "Open Notepad"})[0] == 200
        status, raw = request("GET", "/pending", token)
        assert status == 200
        item = json.loads(raw)["requests"][0]
        assert item["command"] == "Open Notepad"
        assert request("POST", "/vote", token, {"id": item["id"], "vote": "approved"})[0] == 200
        assert phone.requests()["requests"][0]["remote_vote"] == "approved"
        model.assert_not_called()
        assert request("POST", "/vote", token, {"id": "missing", "vote": "approved"})[0] == 404
        assert request("POST", "/vote", token, {"id": item["id"], "vote": "invalid"})[0] == 400
        assert request("POST", "/ask", token, {"message": "Synthetic question"})[0] == 200
        assert model.await_count == 1
        blocked = True
        assert request("GET", "/pending", token)[0] == 403
        assert request("POST", "/request", token, {"command": "blocked"})[0] == 403
        assert len(phone.requests()["requests"]) == 1
        blocked = False
        phone.stop()
        assert phone._token is None
        assert not phone.requests()["requests"]
        # Restart must rotate credentials, not accept a stale token.
        phone.start()
        assert phone._token != token
        assert request("GET", "/pending", token)[0] == 403
    finally:
        phone.stop()


def test_voice_wake_interrupt_sleep_and_reconnect(client, monkeypatch):
    from backend import main, nexus_pro
    transcripts = ["ignore me", "hey jarvis synthetic request", "stop speaking",
                   "go to sleep", "ignore me again", "hey jarvis second request"]
    class Recognizer:
        def __init__(self, *args):
            self.words = iter(transcripts)
        def AcceptWaveform(self, audio):
            return True
        def Result(self):
            return json.dumps({"text": next(self.words)})
    closed = []
    class Stream:
        def __init__(self, **kwargs):
            self.callback = kwargs["callback"]
        def __enter__(self):
            for _ in transcripts:
                self.callback(bytes(64), 32, None, None)
            return self
        def __exit__(self, *args):
            closed.append(True)
    agent = AsyncMock(return_value={"reply": "Synthetic response"})
    monkeypatch.setattr(main, "run_agent", agent)
    monkeypatch.setattr(main, "KaldiRecognizer", Recognizer)
    monkeypatch.setattr(main.sd, "RawInputStream", Stream)
    monkeypatch.setattr(emergency, "suspended", lambda: False)
    monkeypatch.setattr(nexus_pro, "permissions", lambda: {"tools": {"microphone": True}})
    expected = ["listening", "wake_detected", "command_received", "command_result",
                "speech_interrupt", "sleeping", "wake_detected", "command_received", "command_result"]
    for _ in range(2):
        with client.websocket_connect("/voice") as ws:
            events = []
            while len(events) < len(expected):
                event = ws.receive_json()
                if event["status"] != "audio_level":
                    events.append(event["status"])
            assert events == expected
    assert len(closed) == 2
    assert [call.args[0] for call in agent.await_args_list] == ["synthetic request", "second request"] * 2


def test_contract_validation_does_not_depend_on_assertions():
    from jarvis.contract_audit import audit
    valid = {"operationId": "one", "responses": {"200": {"description": "ok"}}}
    assert audit({"paths": {"/test": {"get": valid}}})["status"] == "PASS"
    invalid = {"operationId": "one", "responses": {"200": {}}}
    result = audit({"paths": {"/test": {"get": invalid}}})
    assert result["status"] == "FAIL"
    assert result["operations"][0]["errors"] == ["Missing response description"]
