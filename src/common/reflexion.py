"""Reflexion feedback loop: agent reviews own performance after task completion."""
from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

TRACE_DB = Path(__file__).resolve().parents[2] / "data" / "traces.db"


def log_reflection(
    agent: str,
    task: str,
    outcome: str,
    feedback: str,
    follow_up: str | None = None,
) -> None:
    """Record agent self-reflection for learning."""
    con = sqlite3.connect(str(TRACE_DB), check_same_thread=False)
    con.execute(
        """
        CREATE TABLE IF NOT EXISTS reflections (
            id TEXT PRIMARY KEY,
            agent TEXT NOT NULL,
            task TEXT NOT NULL,
            outcome TEXT NOT NULL,
            feedback TEXT NOT NULL,
            follow_up TEXT,
            created_at TEXT NOT NULL
        )
        """,
    )
    con.execute(
        "INSERT INTO reflections (id, agent, task, outcome, feedback, follow_up, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)",
        (
            f"reflect-{datetime.now(timezone.utc).isoformat()}",
            agent,
            task[:500],
            outcome,
            feedback[:500],
            follow_up,
            datetime.now(timezone.utc).isoformat(),
        ),
    )
    con.commit()
    con.close()


def get_recent_reflections(agent: str | None = None, limit: int = 10) -> list[dict]:
    """Retrieve recent reflections for an agent or all agents."""
    con = sqlite3.connect(str(TRACE_DB), check_same_thread=False)
    con.row_factory = sqlite3.Row
    if agent:
        rows = con.execute(
            "SELECT * FROM reflections WHERE agent=? ORDER BY created_at DESC LIMIT ?",
            (agent, limit),
        ).fetchall()
    else:
        rows = con.execute(
            "SELECT * FROM reflections ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
    con.close()
    return [dict(row) for row in rows]

# self-patch marker
