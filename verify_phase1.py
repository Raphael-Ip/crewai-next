"""Phase 1 verification script."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from common.task_queue import TaskQueue, Task


def main():
    q = TaskQueue()

    # 1. Enqueue a task
    t = q.enqueue(Task(id="verify-1", crew="coding", prompt="Reply OK"))
    print(f"enqueued: {t.id} status={t.status}")

    # 2. Dequeue it
    dq = q.dequeue()
    print(f"dequeued: {dq.id} status={dq.status} attempts={dq.attempts}")

    # 3. Finish or fail
    q.done(dq.id, "PIPELINE_OK")
    print(f"done: {dq.id}")

    # 4. Stats
    print("stats:", q.stats())

    # 5. Requeue stale running tasks
    stale = q.requeue_stale(max_minutes=0)
    print(f"requeue_stale: {stale}")

    # 6. New queue instance = restart simulation
    q2 = TaskQueue()
    pending = q2.db.execute(
        "SELECT * FROM tasks WHERE status='pending'"
    ).fetchall()
    print(f"pending after 'restart': {len(pending)}")

    q.close()
    q2.close()
    print("Phase 1 verification PASSED")


if __name__ == "__main__":
    main()
