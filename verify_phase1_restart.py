"""Verify pending tasks survive simulated restart."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from common.task_queue import TaskQueue, Task

q1 = TaskQueue()
q1.enqueue(Task(id="restart-test-1", crew="coding", prompt="survive restart"))
q1.enqueue(Task(id="restart-test-2", crew="research", prompt="also survive"))
q1.close()

q2 = TaskQueue()  # simulate restart
rows = q2.db.execute("SELECT id, status FROM tasks WHERE status='pending'").fetchall()
q2.close()

print(f"pending after restart: {len(rows)}")
for r in rows:
    print(f"  - {r['id']}: {r['status']}")

assert len(rows) == 2, f"expected 2 pending, got {len(rows)}"
print("Phase 1 restart resumption PASSED")
