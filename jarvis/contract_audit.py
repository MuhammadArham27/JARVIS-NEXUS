"""Check all published OpenAPI operation contracts without executing handlers.
This is deliberately separate from functional route coverage.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

METHODS = {"get", "post", "put", "patch", "delete", "head", "options", "trace"}

def resolve(doc: dict[str, Any], ref: str) -> Any:
    if not ref.startswith("#/"):
        raise ValueError("External reference is not permitted in this audit")
    value: Any = doc
    for token in ref[2:].split("/"):
        value = value[token.replace("~1", "/").replace("~0", "~")]
    return value

def validate_refs(doc: dict[str, Any], value: Any) -> None:
    if isinstance(value, dict):
        if "$ref" in value:
            resolve(doc, value["$ref"])
        for item in value.values():
            validate_refs(doc, item)
    elif isinstance(value, list):
        for item in value:
            validate_refs(doc, item)

def require(condition: Any, message: str) -> None:
    if not condition:
        raise ValueError(message)


def audit(doc: dict[str, Any]) -> dict[str, Any]:
    results: list[dict[str, Any]] = []
    identifiers: set[str] = set()
    for path, item in sorted(doc["paths"].items()):
        for method, operation in sorted(item.items()):
            if method not in METHODS:
                continue
            errors: list[str] = []
            try:
                require(path.startswith("/"), "Missing leading slash")
                operation_id = operation["operationId"]
                require(isinstance(operation_id, str) and operation_id, "Missing operation ID")
                require(operation_id not in identifiers, "Duplicate operation ID")
                identifiers.add(operation_id)
                parameters = item.get("parameters", []) + operation.get("parameters", [])
                parameters = [resolve(doc, p["$ref"]) if "$ref" in p else p for p in parameters]
                placeholders = set(re.findall(r"\{([^{}]+)\}", path))
                actual = {p["name"] for p in parameters if p["in"] == "path"}
                require(placeholders == actual, "Path parameter mismatch")
                require(all(p.get("required") is True for p in parameters if p["in"] == "path"), "Optional path parameter")
                responses = operation["responses"]
                require(responses, "Missing response declarations")
                require(all(re.fullmatch(r"(?:[1-5][0-9]{2}|[1-5]XX|default)", status) for status in responses), "Invalid response status")
                require(all("description" in (resolve(doc, v["$ref"]) if "$ref" in v else v) for v in responses.values()), "Missing response description")
                validate_refs(doc, operation)
                validate_refs(doc, parameters)
            except (AssertionError, KeyError, ValueError, TypeError, IndexError) as exc:
                errors.append(str(exc) or type(exc).__name__)
            results.append({"method":method.upper(), "path":path, "status":"FAIL" if errors else "PASS", "errors":errors})
    failed = sum(row["status"] == "FAIL" for row in results)
    return {"scope":"Published schema only, no handler execution or functional coverage credit",
            "total":len(results), "passed":len(results)-failed, "failed":failed,
            "status":"PASS" if results and not failed else "FAIL", "operations":results}

def main() -> int:
    parser=argparse.ArgumentParser()
    parser.add_argument("snapshot",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    result=audit(json.loads(args.snapshot.read_text(encoding="utf-8")))
    args.output.write_text(json.dumps(result,indent=2),encoding="utf-8")
    print(f"OpenAPI contracts: {result['passed']}/{result['total']} passed; {result['failed']} failed. Schema only.")
    return 0 if result["status"]=="PASS" else 1

if __name__=="__main__":
    raise SystemExit(main())
