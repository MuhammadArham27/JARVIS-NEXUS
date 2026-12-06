"""Regression tests for isolated event loops and restricted sockets."""
import asyncio
import socket

import pytest


def test_asyncio_event_loop_can_start():
    async def task():
        await asyncio.sleep(0)
        return "ready"

    assert asyncio.run(task()) == "ready"


def test_nonapproved_loopback_connect_is_blocked():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as listener:
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client, pytest.raises(PermissionError, match="Network outside test loopback"):
            client.connect(listener.getsockname())


@pytest.mark.parametrize("address", [("127.0.0.1", 8000), ("127.0.0.1", 8010), ("127.0.0.1", 8765), ("192.0.2.1", 443)])
def test_production_and_external_ports_remain_blocked(address):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client, pytest.raises(PermissionError, match="Network outside test loopback"):
        client.connect(address)


def test_sqlite_local_uri_read_only(sandbox):
    import sqlite3
    path = sandbox / "coverage uri test.db"
    with sqlite3.connect(path) as connection:
        connection.execute("CREATE TABLE example (value INTEGER)")
    connection.close()
    with sqlite3.connect(path.as_uri() + "?mode=ro", uri=True) as connection:
        assert connection.execute("SELECT count(*) FROM example").fetchone()[0] == 0
    connection.close()


@pytest.mark.parametrize("suffix", ["?vfs=unix", "?mode=ro&mode=rw", "?mode=memory", "?cache=shared"])
def test_sqlite_unsupported_uri_options_blocked(sandbox, suffix):
    import sqlite3
    with pytest.raises(PermissionError, match="database outside sandbox"):
        sqlite3.connect((sandbox / "test.db").as_uri() + suffix, uri=True)


def test_sqlite_external_uris_blocked(sandbox):
    import sqlite3
    for uri in [(sandbox.parent / "outside-test.db").as_uri() + "?mode=ro",
                "file://remote.example/share/test.db?mode=ro",
                (sandbox / ".." / "outside-test.db").as_uri() + "?mode=ro"]:
        with pytest.raises(PermissionError, match="database outside sandbox"):
            sqlite3.connect(uri, uri=True)
