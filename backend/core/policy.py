"""Policy primitives for explicitly trusted application callers; no HTTP exposure."""
import hashlib
import hmac
import json
import re
import time
from dataclasses import dataclass
from enum import Enum

from .store import Store


class Risk(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"

@dataclass(frozen=True)
class Rule:
    feature: str
    risk: Risk
    outbound: bool = False
    consequential: bool = True

def identifier(value: str) -> str:
    if not re.fullmatch(r"[a-z][a-z0-9_.-]{0,63}", value):
        raise ValueError("Invalid internal identifier")
    return value

def digest_row(stamp, feature, action, outcome, previous):
    payload = json.dumps([stamp, feature, action, outcome, previous], separators=(",", ":"))
    return hashlib.sha256(payload.encode()).hexdigest()

def append_audit(conn, feature, action, outcome):
    # Only registered identifier labels, never arbitrary prompts, URLs or exception bodies.
    for v in (feature, action, outcome):
        identifier(v)
    row = conn.execute("SELECT digest FROM audit ORDER BY id DESC LIMIT 1").fetchone()
    previous = row[0] if row else "0" * 64
    stamp = time.time_ns()
    digest = digest_row(stamp, feature, action, outcome, previous)
    conn.execute("INSERT INTO audit(stamp,feature,action,outcome,prev_hash,digest) VALUES(?,?,?,?,?,?)",
                 (stamp, feature, action, outcome, previous, digest))

class Policy:
    def __init__(self, store: Store, rules: dict[str, Rule]):
        self.store = store
        self.rules = dict(rules)
        for action, rule in self.rules.items():
            identifier(action)
            identifier(rule.feature)

    @staticmethod
    def _get(conn, table, name):
        # Table names are fixed internal literals, never caller data.
        queries = {
            "flags": "SELECT enabled FROM flags WHERE name=?",
            "permissions": "SELECT enabled FROM permissions WHERE name=?",
            "settings": "SELECT value FROM settings WHERE name=?",
        }
        if table not in queries:
            raise ValueError("Unknown table")
        row = conn.execute(queries[table], (name,)).fetchone()
        return bool(row and row[0])

    def configure_feature(self, feature: str, *, enabled: bool, permitted: bool):
        """Call only from a separately authenticated, explicit local approval flow."""
        if feature not in {r.feature for r in self.rules.values()}:
            raise ValueError("Unregistered feature")
        with self.store.transaction() as c:
            c.execute("INSERT INTO flags(name,enabled) VALUES(?,?) ON CONFLICT(name) DO UPDATE SET enabled=excluded.enabled", (feature, int(enabled)))
            c.execute("INSERT INTO permissions(name,enabled) VALUES(?,?) ON CONFLICT(name) DO UPDATE SET enabled=excluded.enabled", (feature, int(permitted)))
            append_audit(c, feature, "configure", "updated")

    def lockdown(self):
        with self.store.transaction() as c:
            c.execute("UPDATE permissions SET enabled=0")
            c.execute("INSERT INTO settings VALUES('lockdown',1) ON CONFLICT(name) DO UPDATE SET value=1")
            append_audit(c, "guardian", "lockdown", "enabled")

    def unlock(self):
        # Existing grants remain revoked. User must explicitly re-enable each feature.
        with self.store.transaction() as c:
            c.execute("INSERT INTO settings VALUES('lockdown',0) ON CONFLICT(name) DO UPDATE SET value=0")
            append_audit(c, "guardian", "lockdown", "disabled")

    def set_privacy(self, enabled: bool):
        with self.store.transaction() as c:
            c.execute("INSERT INTO settings VALUES('privacy',?) ON CONFLICT(name) DO UPDATE SET value=excluded.value", (int(enabled),))
            append_audit(c, "guardian", "privacy", "enabled" if enabled else "disabled")

    def check(self, action: str, *, confirmed: bool = False, strong_verified: bool = False, trusted_user: bool = False):
        """trusted_user and strong_verified must be supplied by trusted server-side code,
        not deserialized from model output or a client request. This is not authentication.
        Check immediately at the execution boundary; does not stop in-flight operations."""
        rule = self.rules.get(action)
        if rule is None:
            raise PermissionError("Unregistered action")
        with self.store.transaction() as c:
            denied = (
                not trusted_user
                or not self._get(c, "flags", rule.feature)
                or not self._get(c, "permissions", rule.feature)
                or (rule.consequential and self._get(c, "settings", "lockdown"))
                or (rule.outbound and self._get(c, "settings", "privacy"))
                or (rule.consequential and confirmed is not True)
                or (rule.risk is Risk.HIGH and strong_verified is not True)
            )
            append_audit(c, rule.feature, action, "denied" if denied else "allowed")
        if denied:
            raise PermissionError("Policy denied action")

    def verify_audit(self):
        with self.store.transaction() as c:
            previous = "0" * 64
            for r in c.execute("SELECT * FROM audit ORDER BY id"):
                expected = digest_row(r["stamp"],r["feature"],r["action"],r["outcome"],previous)
                if not hmac.compare_digest(r["prev_hash"],previous) or not hmac.compare_digest(r["digest"],expected):
                    return False
                previous = r["digest"]
            return True
