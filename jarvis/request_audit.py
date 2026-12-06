"""Exercise malformed JSON rejection on declared JSON-body routes in a disposable sandbox.
Does not send valid action payloads, count as happy-path coverage or use live providers.
"""
from __future__ import annotations

import json
import re
from typing import Any

from jarvis.test_isolation import install


def sample_path(path: str, params: list[dict[str, Any]]) -> str:
    by_name = {p["name"]: p.get("schema", {}) for p in params if p.get("in") == "path"}
    def replace(match: re.Match[str]) -> str:
        schema = by_name.get(match.group(1), {})
        values = schema.get("enum")
        value = str(values[0]) if values else "1" if schema.get("type") in ("integer", "number") else "qa-invalid"
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", value):
            raise ValueError("No safe synthetic path parameter")
        return value
    return re.sub(r"\{([^{}]+)\}", replace, path)

def main() -> int:
    root = install()
    from fastapi.testclient import TestClient

    from backend.main import app
    marker = "SYNTHETIC_QA_SECRET_NOT_REAL"
    payload = ('{"value":"' + marker).encode("utf-8")
    rows: list[dict[str, Any]] = []
    doc = app.openapi()
    with TestClient(app, raise_server_exceptions=False) as client:
        for path, item in sorted(doc["paths"].items()):
            for method, operation in sorted(item.items()):
                if method not in {"post","put","patch","delete"}:
                    continue
                body = operation.get("requestBody", {})
                if "application/json" not in body.get("content", {}):
                    continue
                record: dict[str, Any] = {"method":method.upper(),"path":path}
                try:
                    url = sample_path(path, item.get("parameters", []) + operation.get("parameters", []))
                    response = client.request(method.upper(), url, content=payload,
                                              headers={"Content-Type":"application/json"})
                    record["status_code"] = response.status_code
                    detail = response.json()
                    errors = detail.get("detail", []) if isinstance(detail, dict) else []
                    valid = (response.status_code == 422 and isinstance(errors, list)
                             and any(isinstance(e, dict) and e.get("type") == "json_invalid" for e in errors)
                             and marker not in response.text)
                    record["status"] = "PASS" if valid else "FAIL"
                    if not valid:
                        record["error"] = "Expected redacted HTTP 422 JSON parse rejection"
                except (OSError, ValueError, KeyError, TypeError, RuntimeError) as exc:
                    record.update(status="FAIL", error=type(exc).__name__)
                rows.append(record)
    failed = sum(r["status"] == "FAIL" for r in rows)
    report = {"scope":"Malformed JSON rejection only; not functional coverage credit",
              "total":len(rows),"passed":len(rows)-failed,"failed":failed,
              "status":"PASS" if rows and not failed else "FAIL","operations":rows}
    (root/"request-audit.json").write_text(json.dumps(report,indent=2),encoding="utf-8")
    print(f"Malformed JSON: {report['passed']}/{report['total']} passed; {failed} failed.")
    return 0 if report["status"] == "PASS" else 1

if __name__ == "__main__":
    raise SystemExit(main())
