from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional
import sqlite3

DB_PATH = Path(__file__).parent.parent.parent / "data" / "sessions.db"


@dataclass
class Session:
    id: str
    crew: str
    inputs: str
    status: str = "running"
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    finished_at: Optional[str] = None
    outputs: Optional[str] = None
    error: Optional[str] = None


class SessionStore:
    def __init__(self, db_path: Optional[Path] = None) -> None:
        self.db = sqlite3.connect(
            db_path or DB_PATH, check_same_thread=False, detect_types=sqlite3.PARSE_DECLTYPES
        )
        self.db.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                crew TEXT NOT NULL,
                inputs TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'running',
                created_at TEXT NOT NULL,
                finished_at TEXT,
                outputs TEXT,
                error TEXT
            )
            """
        )
        self.db.commit()

    def create(self, session: Session) -> Session:
        self.db.execute(
            "INSERT OR REPLACE INTO sessions (id, crew, inputs, status, created_at) VALUES (?, ?, ?, ?, ?)",
            (session.id, session.crew, session.inputs, session.status, session.created_at),
        )
        self.db.commit()
        return session

    def finish(self, session_id: str, outputs: str, status: str = "done") -> None:
        self.db.execute(
            "UPDATE sessions SET finished_at = ?, outputs = ?, status = ? WHERE id = ?",
            (datetime.now(timezone.utc).isoformat(), outputs, status, session_id),
        )
        self.db.commit()

    def pending(self) -> list[Session]:
        cur = self.db.execute("SELECT * FROM sessions WHERE status = 'running'")
        return [self._row_to_session(row) for row in cur.fetchall()]

    def close(self) -> None:
        self.db.close()

    def _row_to_session(self, row: sqlite3.Row) -> Session:
        return Session(
            id=row["id"],
            crew=row["crew"],
            inputs=row["inputs"],
            status=row["status"],
            created_at=row["created_at"],
            finished_at=row["finished_at"],
            outputs=row["outputs"],
            error=row["error"],
        )
