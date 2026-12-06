import os

import pytest

# Fail closed before importing the application or any database module.
if not os.environ.get("JARVIS_TEST_ROOT"):
    raise RuntimeError("Run RUN_ALL_TESTS.bat or python -m jarvis.selftest; direct production pytest is blocked.")
from jarvis.test_isolation import install

ROOT=install()
import json

from fastapi.testclient import TestClient

from backend.main import app

_seen=set()
_protocol_reports = {}
_PROTOCOL_CASES = {
    "websocket_status": {
        "tests/test_qa_regressions.py::test_voice_rejects_untrusted_origin",
        "tests/test_qa_regressions.py::test_voice_privacy_rejection",
        "tests/test_qa_regressions.py::test_voice_mock_stream_reconnect",
        "tests/test_protocol_qa.py::test_voice_wake_interrupt_sleep_and_reconnect",
    },
    "phone_bridge_status": {
        "tests/test_protocol_qa.py::test_phone_invalid_bind[0.0.0.0]",
        "tests/test_protocol_qa.py::test_phone_invalid_bind[8.8.8.8]",
        "tests/test_protocol_qa.py::test_phone_invalid_bind[example.invalid]",
        "tests/test_protocol_qa.py::test_phone_invalid_bind[::]",
        "tests/test_protocol_qa.py::test_phone_invalid_bind[192.168.0.0]",
        "tests/test_protocol_qa.py::test_phone_default_and_explicit_private_bind",
        "tests/test_protocol_qa.py::test_phone_http_requires_opt_in",
        "tests/test_protocol_qa.py::test_phone_https_queue_and_revocation",
    },
}


def pytest_runtest_logreport(report):
    nodeid = report.nodeid.replace(chr(92), "/")
    if any(nodeid in cases for cases in _PROTOCOL_CASES.values()):
        _protocol_reports.setdefault(nodeid, {})[report.when] = (
            report.passed and not hasattr(report, "wasxfail")
        )


def protocol_results():
    results = {}
    for key, cases in _PROTOCOL_CASES.items():
        passed = sorted(case for case in cases if all(
            _protocol_reports.get(case, {}).get(phase, False)
            for phase in ("setup", "call", "teardown")
        ))
        missing = sorted(cases - set(passed))
        results[key] = {
            "status": "PASS" if not missing else "FAIL",
            "passed": passed,
            "not_passed": missing,
        }
    return results


class RouteTracker:
    """Observe the actual resolved route; supports lazy included routers."""
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        async def observed_send(message):
            if scope["type"] == "http" and message["type"] == "http.response.start":
                route = scope.get("route")
                path = getattr(route, "path", None)
                method = scope["method"].upper()
                if path and method in (getattr(route, "methods", None) or ()):
                    _seen.add((method, path))
            await send(message)
        await self.app(scope, receive, observed_send)

app.add_middleware(RouteTracker)

@pytest.fixture(scope="session")
def client():
    with TestClient(app,raise_server_exceptions=True) as c:
        yield c

@pytest.fixture(scope="session")
def sandbox():return ROOT

def pytest_sessionfinish(session,exitstatus):
    expected={(m.upper(),p) for p,methods in app.openapi()["paths"].items()
              for m in methods if m.lower() in {"get","post","put","patch","delete","head","options"}}
    protocol = protocol_results()
    result={"http_schema_total":len(expected),"http_routes_exercised":len(expected&_seen),
            "exercised":[{"method":m,"path":p} for m,p in sorted(expected&_seen)],
            "uncovered":[{"method":m,"path":p} for m,p in sorted(expected-_seen)],
            "websocket_status":protocol["websocket_status"]["status"],
            "phone_bridge_status":protocol["phone_bridge_status"]["status"],
            "protocol_results":protocol,
            "protocol_scope":"Mocked microphone/recognizer/agent via ASGI WebSocket; real certificate-verified HTTPS on disposable loopback. Physical hardware, LAN and native phone clients not verified.",
            "note":"Exercised does not mean all required scenarios passed."}
    (ROOT/"route-results.json").write_text(json.dumps(result,indent=2),encoding="utf-8")
    # Route coverage is a hard gate, not a claim that a schema inspection is a test.
    if expected-_seen and exitstatus == pytest.ExitCode.OK:
        session.exitstatus=pytest.ExitCode.TESTS_FAILED
