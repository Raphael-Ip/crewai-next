"""Long-term campaign memory: store/retrieve episodic facts across sessions."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "data" / "memory.db"


def get_con() -> sqlite3.Connection:
    con = sqlite3.connect(str(DB_PATH), check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con


def init() -> None:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    con = get_con()
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS episodic_memory (
            id TEXT PRIMARY KEY,
            agent TEXT NOT NULL,
            episode TEXT NOT NULL,      -- what happened
            outcome TEXT,                -- result/learnings
            tags TEXT,                   -- JSON list
            created_at TEXT NOT NULL,
            accessed_at TEXT
        )
        """
    )
    con.execute(
        "CREATE INDEX IF NOT EXISTS idx_mem_agent ON episodic_memory(agent)"
    )
    con.commit()


def remember(agent: str, episode: str, outcome: str, tags: list[str] | None = None) -> str:
    mem_id = f"mem-{datetime.now(timezone.utc).strftime('%Y%m%d%H%M%S%f')}"
    con = get_con()
    con.execute(
        "INSERT INTO episodic_memory (id, agent, episode, outcome, tags, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (
            mem_id,
            agent,
            episode[:500],
            outcome[:500],
            json.dumps(tags or []),
            datetime.now(timezone.utc).isoformat(),
        ),
    )
    con.commit()
    return mem_id


def recall(agent: str | None = None, tag: str | None = None, limit: int = 20) -> list[dict]:
    con = get_con()
    query = "SELECT * FROM episodic_memory WHERE 1=1"
    params: list = []
    if agent:
        query += " AND agent=?"
        params.append(agent)
    if tag:
        query += " AND tags LIKE ?"
        params.append(f"%{tag}%")

    query += " ORDER BY created_at DESC LIMIT ?"
    params.extend([limit])

    rows = con.execute(query, params).fetchall()
    result = []
    for row in rows:
        r = dict(row)
        try:
            r["tags"] = json.loads(r.get("tags") or "[]")
        except Exception:
            r["tags"] = []
        result.append(r)
    return result


def close() -> None:
    pass  # SQLite connections are short-lived per call

# phase5 marker
