"""Bounded direct IPv4 loopback probes; never follow redirects or environment proxies."""
from http.client import HTTPConnection, HTTPException


def get_local(port: int, path: str, timeout: float, limit: int = 300_000) -> bytes:
    if not 1 <= port <= 65535 or path not in {"/api/version", "/api/tags", "/health"}:
        raise ValueError("Unsupported loopback probe")
    if not 1 <= limit <= 300_000:
        raise ValueError("Unsupported response limit")
    connection = HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        connection.request("GET", path, headers={"Accept": "application/json"})
        with connection.getresponse() as response:
            if response.status != 200:
                raise ValueError("Loopback probe returned non-200 status")
            payload = response.read(limit + 1)
            if len(payload) > limit:
                raise ValueError("Loopback response exceeds size limit")
            return payload
    except HTTPException as exc:
        raise ValueError("Invalid loopback HTTP response") from exc
    finally:
        connection.close()
