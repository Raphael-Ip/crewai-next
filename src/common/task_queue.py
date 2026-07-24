from __future__ import annotations

import json
import sqlite3
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

DB_PATH = Path(__file__).parent.parent.parent / "data" / "task_queue.db"


@dataclass
class Task:
    id: str
    crew: str  # "coding" | "research"
    prompt: str
    status: str = "pending"  # pending/running/done/failed
    priority: int = 0
    created_at: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    started_at: Optional[str] = None
    finished_at: Optional[str] = None
    result: Optional[str] = None
    error: Optional[str] = None
    attempts: int = 0
    max_attempts: int = 3


class TaskQueue:
    def __init__(self, db_path: Optional[Path] = None) -> None:
        self.db = sqlite3.connect(
            db_path or DB_PATH, check_same_thread=False, detect_types=sqlite3.PARSE_DECLTYPES
        )
        self.db.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self.db.execute(
            """
            CREATE TABLE IF NOT EXISTS tasks (
                id TEXT PRIMARY KEY,
                crew TEXT NOT NULL,
                prompt TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'pending',
                priority INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL,
                started_at TEXT,
                finished_at TEXT,
                result TEXT,
                error TEXT,
                attempts INTEGER NOT NULL DEFAULT 0,
                max_attempts INTEGER NOT NULL DEFAULT 3
            )
            """
        )
        self.db.execute(
            """CREATE INDEX IF NOT EXISTS idx_tasks_status ON tasks(status)"""
        )
        self.db.execute(
            """CREATE INDEX IF NOT EXISTS idx_tasks_priority ON tasks(priority DESC, created_at ASC)"""
        )
        self.db.commit()

    def enqueue(self, task: Task) -> Task:
        self.db.execute(
            "INSERT OR REPLACE INTO tasks (id, crew, prompt, status, priority, created_at, max_attempts) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (
                task.id,
                task.crew,
                task.prompt,
                task.status,
                task.priority,
                task.created_at,
                task.max_attempts,
            ),
        )
        self.db.commit()
        return task

    def dequeue(self, crew: Optional[str] = None) -> Optional[Task]:
        row = self.db.execute(
            "SELECT * FROM tasks WHERE status = 'pending' AND attempts < max_attempts "
            + (f"AND crew = ? " if crew else "")
            + "ORDER BY priority DESC, created_at ASC LIMIT 1",
            (crew,) if crew else (),
        ).fetchone()
        if not row:
            return None
        task = self._row_to_task(row)
        task.status = "running"
        task.started_at = datetime.now(timezone.utc).isoformat()
        task.attempts += 1
        self.db.execute(
            "UPDATE tasks SET status = ?, started_at = ?, attempts = ? WHERE id = ?",
            (task.status, task.started_at, task.attempts, task.id),
        )
        self.db.commit()
        return task

    def done(self, task_id: str, result: str) -> None:
        self.db.execute(
            "UPDATE tasks SET status = 'done', finished_at = ?, result = ? WHERE id = ?",
            (datetime.now(timezone.utc).isoformat(), result, task_id),
        )
        self.db.commit()

    def failed(self, task_id: str, error: str) -> None:
        self.db.execute(
            "UPDATE tasks SET status = 'failed', finished_at = ?, error = ? WHERE id = ?",
            (datetime.now(timezone.utc).isoformat(), error, task_id),
        )
        self.db.commit()

    def requeue_stale(self, max_minutes: int = 30) -> int:
        """requeue running tasks stuck longer than max_minutes."""
        cutoff = datetime.now(timezone.utc).timestamp() - (max_minutes * 60)
        cur = self.db.execute(
            "SELECT id FROM tasks WHERE status = 'running' AND started_at IS NOT NULL"
        )
        count = 0
        for (row,) in cur.fetchall():
            started = datetime.fromisoformat(row["started_at"]).timestamp()
            if started < cutoff:
                self.db.execute(
                    "UPDATE tasks SET status = 'pending', started_at = NULL WHERE id = ?",
                    (row["id"],),
                )
                count += 1
        self.db.commit()
        return count

    def stats(self) -> dict[str, int]:
        cur = self.db.execute(
            "SELECT status, COUNT(*) FROM tasks GROUP BY status"
        )
        return {row["status"]: row["COUNT(*)"] for row in cur.fetchall()}

    def close(self) -> None:
        self.db.close()

    def _row_to_task(self, row: sqlite3.Row) -> Task:
        return Task(
            id=row["id"],
            crew=row["crew"],
            prompt=row["prompt"],
            status=row["status"],
            priority=row["priority"],
            created_at=row["created_at"],
            started_at=row["started_at"],
            finished_at=row["finished_at"],
            result=row["result"],
            error=row["error"],
            attempts=row["attempts"],
            max_attempts=row["max_attempts"],
        )
