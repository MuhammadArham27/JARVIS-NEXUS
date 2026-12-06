"""Versioned SQLite store. No production path or implicit startup side effects."""
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path

SCHEMA = (
    "CREATE TABLE IF NOT EXISTS flags (name TEXT PRIMARY KEY, enabled INTEGER NOT NULL CHECK(enabled IN (0,1)))",
    "CREATE TABLE IF NOT EXISTS permissions (name TEXT PRIMARY KEY, enabled INTEGER NOT NULL CHECK(enabled IN (0,1)))",
    "CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value INTEGER NOT NULL CHECK(value IN (0,1)))",
    "CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY, stamp INTEGER NOT NULL, feature TEXT NOT NULL, action TEXT NOT NULL, outcome TEXT NOT NULL, prev_hash TEXT NOT NULL, digest TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS jobs (id TEXT PRIMARY KEY, kind TEXT NOT NULL, state TEXT NOT NULL, progress INTEGER NOT NULL CHECK(progress BETWEEN 0 AND 100), attempts INTEGER NOT NULL DEFAULT 0)",
    "CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, stamp INTEGER NOT NULL, kind TEXT NOT NULL, feature TEXT NOT NULL, outcome TEXT NOT NULL)",
    "CREATE TABLE IF NOT EXISTS dead_letters (event_id INTEGER NOT NULL, handler TEXT NOT NULL, PRIMARY KEY(event_id,handler))",
)

class Store:
    def __init__(self, path: Path):
        self.path = Path(path).resolve()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.migrate()

    @contextmanager
    def transaction(self):
        conn = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("BEGIN IMMEDIATE")
            yield conn
            conn.commit()
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    def migrate(self):
        with self.transaction() as conn:
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if version > 1:
                raise RuntimeError("Unsupported core schema version")
            if version == 0:
                if conn.execute("SELECT 1 FROM sqlite_master WHERE type='table'").fetchone():
                    # Backup is a consistent SQLite snapshot, using a separate read connection.
                    backup_path = self.path.with_name(self.path.name + f".pre-v1-{time.time_ns()}.bak")
                    source = sqlite3.connect(self.path)
                    dest = sqlite3.connect(backup_path)
                    try:
                        source.backup(dest)
                    finally:
                        source.close()
                        dest.close()
                for sql in SCHEMA:
                    conn.execute(sql)
                conn.execute("PRAGMA user_version=1")
