"""
Privacy-first local memory for JARVIS.

- Uses only Python's standard library (sqlite3).
- Stores data in <project-root>/data/jarvis_memory.db.
- Long-term facts are saved only when the user explicitly asks.
- Conversation turns can be stored locally to support recent-context recall.
"""

from __future__ import annotations

import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
DB_PATH = DATA_DIR / "jarvis_memory.db"


def _connect() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=10)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA journal_mode=WAL")
    connection.execute("PRAGMA foreign_keys=ON")
    return connection


def _now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def initialize_memory() -> None:
    """Create the local database and tables if they do not already exist."""
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                content TEXT NOT NULL UNIQUE,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversation_turns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                role TEXT NOT NULL CHECK(role IN ('user', 'assistant')),
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_memories_updated ON memories(updated_at)"
        )
        conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_turns_created ON conversation_turns(created_at)"
        )



def save_memory(content: str) -> dict[str, Any]:
    """Save a fact, avoiding case-insensitive duplicate entries."""
    clean = re.sub(r"\s+", " ", (content or "")).strip()

    if not clean:
        return {"ok": False, "message": "Memory cannot be empty."}

    if len(clean) > 1000:
        return {
            "ok": False,
            "message": "Memory is too long (maximum 1000 characters).",
        }

    initialize_memory()
    now = _now()

    with _connect() as conn:
        existing = conn.execute(
            """
            SELECT id, content
            FROM memories
            WHERE content = ? COLLATE NOCASE
            LIMIT 1
            """,
            (clean,),
        ).fetchone()

        if existing:
            conn.execute(
                "UPDATE memories SET updated_at = ? WHERE id = ?",
                (now, existing["id"]),
            )
            return {
                "ok": True,
                "duplicate": True,
                "id": existing["id"],
                "content": existing["content"],
                "message": "I already have that memory saved, sir.",
            }

        conn.execute(
            """
            INSERT INTO memories(content, created_at, updated_at)
            VALUES (?, ?, ?)
            """,
            (clean, now, now),
        )

        saved = conn.execute(
            "SELECT id FROM memories WHERE content = ?",
            (clean,),
        ).fetchone()

    return {
        "ok": True,
        "duplicate": False,
        "id": saved["id"],
        "content": clean,
        "message": "I'll remember that.",
    }

def update_memory(memory_id: int, content: str) -> dict[str, Any]:
    """Update one explicitly selected memory without touching other records."""
    clean = re.sub(r"\s+", " ", (content or "")).strip()

    if not clean:
        return {"ok": False, "message": "Memory cannot be empty."}

    if len(clean) > 1000:
        return {
            "ok": False,
            "message": "Memory is too long (maximum 1000 characters).",
        }

    initialize_memory()

    with _connect() as conn:
        existing = conn.execute(
            "SELECT id FROM memories WHERE id = ?",
            (int(memory_id),),
        ).fetchone()

        if existing is None:
            return {
                "ok": False,
                "message": "That memory ID does not exist.",
            }

        duplicate = conn.execute(
            """
            SELECT id FROM memories
            WHERE content = ? COLLATE NOCASE AND id != ?
            LIMIT 1
            """,
            (clean, int(memory_id)),
        ).fetchone()

        if duplicate:
            return {
                "ok": False,
                "message": (
                    "Another memory already contains that fact. "
                    "No changes were made."
                ),
            }

        conn.execute(
            """
            UPDATE memories
            SET content = ?, updated_at = ?
            WHERE id = ?
            """,
            (clean, _now(), int(memory_id)),
        )

    return {
        "ok": True,
        "id": int(memory_id),
        "content": clean,
        "message": "I've updated that saved memory, sir.",
    }



def list_memories(limit: int = 100) -> list[dict[str, str]]:
    initialize_memory()
    limit = max(1, min(int(limit), 500))
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT id, content, created_at, updated_at
            FROM memories
            ORDER BY updated_at DESC, id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]



def search_memories(query: str, limit: int = 5) -> list[dict[str, str]]:
    """Retrieve relevant local memories using keywords and simple concept aliases."""
    initialize_memory()

    text = (query or "").lower()
    words = re.findall(r"[a-zA-Z0-9']+", text)

    stop_words = {
        "what", "which", "when", "where", "who", "how",
        "do", "does", "did", "should", "could", "would",
        "i", "me", "my", "you", "your", "the", "a", "an",
        "is", "are", "was", "were", "about", "remember",
        "tell", "please", "jarvis", "that", "for", "to",
        "of", "in", "on", "and", "or", "it", "use", "using",
        "prefer", "like", "recommend", "suggest", "can",
    }

    terms = {
        word for word in words
        if word not in stop_words and len(word) > 1
    }

    # Lightweight concept expansion. This is keyword retrieval,
    # not a semantic AI model.
    concept_aliases = {
        "dsa": {
            "dsa", "data structures", "algorithms",
            "coding practice", "programming practice",
            "leetcode", "geeksforgeeks",
        },
        "machine learning": {
            "machine learning", "ml", "model training",
        },
        "artificial intelligence": {
            "artificial intelligence", "ai",
        },
    }

    for concept, aliases in concept_aliases.items():
        if any(alias in text for alias in aliases):
            terms.update(concept.split())

    memories = list_memories(limit=500)

    if not terms:
        return memories[:max(1, min(int(limit), 20))]

    def score(item: dict[str, str]) -> int:
        content = item["content"].lower()
        content_words = set(re.findall(r"[a-zA-Z0-9']+", content))

        # Exact word matches avoid accidental matches such as
        # "java" inside a longer unrelated word.
        return sum(1 for term in terms if term in content_words)

    ranked = [
        (score(item), item)
        for item in memories
    ]
    ranked = [
        (value, item)
        for value, item in ranked
        if value > 0
    ]

    ranked.sort(
        key=lambda pair: (
            pair[0],
            pair[1]["updated_at"],
        ),
        reverse=True,
    )

    return [
        item
        for _, item in ranked[:max(1, min(int(limit), 20))]
    ]

    terms = list(dict.fromkeys(word for word in words if word not in stop_words and len(word) > 1))
    memories = list_memories(limit=500)
    if not terms:
        return memories[:max(1, min(int(limit), 20))]

    def score(item: dict[str, str]) -> int:
        content = item["content"].lower()
        return sum(1 for term in terms if term in content)

    ranked = [(score(item), item) for item in memories]
    ranked = [(value, item) for value, item in ranked if value > 0]
    ranked.sort(key=lambda pair: (pair[0], pair[1]["updated_at"]), reverse=True)
    return [item for _, item in ranked[:max(1, min(int(limit), 20))]]


def forget_memory(memory_id: int | None = None, contains: str | None = None) -> dict[str, Any]:
    """Delete a memory by ID or by matching text. Call only after user intent is clear."""
    if memory_id is None and not (contains or "").strip():
        return {"ok": False, "message": "Provide a memory ID or text to match."}

    initialize_memory()
    with _connect() as conn:
        if memory_id is not None:
            cursor = conn.execute("DELETE FROM memories WHERE id = ?", (int(memory_id),))
        else:
            needle = f"%{(contains or '').strip()}%"
            cursor = conn.execute("DELETE FROM memories WHERE content LIKE ?", (needle,))
        deleted = cursor.rowcount

    if deleted:
        return {"ok": True, "deleted": deleted, "message": f"Deleted {deleted} saved memory item(s)."}
    return {"ok": True, "deleted": 0, "message": "No matching saved memory was found."}


def add_conversation_turn(role: str, content: str) -> None:
    """Store a recent conversation turn locally. Do not use for sensitive secrets."""
    if role not in {"user", "assistant"}:
        raise ValueError("role must be 'user' or 'assistant'")
    clean = re.sub(r"\s+", " ", (content or "")).strip()
    if not clean:
        return
    clean = clean[:8000]
    initialize_memory()
    with _connect() as conn:
        conn.execute(
            "INSERT INTO conversation_turns(role, content, created_at) VALUES (?, ?, ?)",
            (role, clean, _now()),
        )
        # Keep the database bounded: retain the newest 2,000 turns.
        conn.execute(
            """
            DELETE FROM conversation_turns
            WHERE id NOT IN (
                SELECT id FROM conversation_turns ORDER BY id DESC LIMIT 2000
            )
            """
        )


def recent_conversation(limit: int = 12) -> list[dict[str, str]]:
    initialize_memory()
    limit = max(1, min(int(limit), 50))
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT role, content, created_at FROM conversation_turns
            ORDER BY id DESC LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in reversed(rows)]


def clear_conversation_history() -> dict[str, Any]:
    """Clear stored conversation turns without deleting saved long-term memories."""
    initialize_memory()
    with _connect() as conn:
        cursor = conn.execute("DELETE FROM conversation_turns")
    return {"ok": True, "deleted_turns": cursor.rowcount}


initialize_memory()
