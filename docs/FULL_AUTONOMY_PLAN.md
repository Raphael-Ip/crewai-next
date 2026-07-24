# CrewAI 全自動化發展計劃
> 只基於事實數據。不引用 Agent-Teams / Obsidian。  
> 根據而家 crewai-next repo + 公開可用工具編寫。

---

## 而家嘅 Infrastructure Reality

| 組件 | 狀態 | 證據 |
|-----------|--------|----------|
| Proxy server (localhost:9000) | ✅ 運行中 | process `proc_debba3d35b24`，`/v1/chat/completions` 回 200 OK |
| CrewAI agents (5) | ✅ 已建立 | coordinator/casper/code-reviewer/researcher/writer 喺 `src/agents/core.py` |
| Coding crew | ✅ 已測試 | `kickoff()` 返回 `PIPELINE_OK`（~10s） |
| Research crew | ✅ 已測試 | 返回結構化 findings（~88s） |
| Concurrent crews | ⚠️ 可用 | 兩個都完成但係 sequential（未測試 Process.parallel） |
| Session persistence | ❌ 冇 | Restart 後狀態流失 |
| Observability | ❌ 冇 | 冇 tracing，冇 dashboard |
| Error recovery | ❌ 冇 | 冇 retry queue，冇 auto-fallback |
| Code execution | ⚠️ 部分 | FileWriteTool 可用；bash/TerminalTool 未接駁 |

---

## Phase 1: 持久化 Task Queue（Week 1-2）
**目標**：Crews  survives restart；tasks 自動 resume 或 requeue。

### 可用 Tools
- **SQLite3** (stdlib) — queue + session storage
- **APScheduler** — 簡單 retry scheduling（`pip install`）
- **watchdog** — 偵測 queue 檔案變化，觸發 requeue

### 實作
```
src/common/
├── task_queue.py      # SQLite-backed TaskQueue（pending/running/done/failed）
├── session_store.py   # Crew session persistence（inputs/outputs/status）
└── retry_policy.py    # Exponential backoff wrapper for LLM calls
```

### Verification Gate
```bash
# Start queue, run crew, kill Python mid-task, restart
python -m src.common.task_queue  # requeue pending
python src/main.py "test"         # resumes from SQLite
```

---

## Phase 2: Observable（Week 3-4）
**目標**：睇到 agents 做咗乜；track cost/latency/crash patterns。

### 可用 Tools

| Tool | 用途 | 費用 |
|------|-----|------|
| **Langfuse** (langfuse.com) | 最佳 CrewAI/LiteLLM integration，自動 traces | Free tier: 100k traces/mo |
| **Langfuse Python SDK** | `from langfuse import observe` decorator | `pip install langfuse` |
| **Streamlit** |  lightweight dashboard over SQLite + Langfuse export | Free, ~50 LOC |
| **Sentry** (可選) |  crash/exception tracking for agent processes | Free tier |

### 實作
```python
# src/common/observability.py
from langfuse import observe

@observe()
def llm_call(model, messages):
    return completion(model=model, messages=messages)
```

### Dashboard
```
streamlit run src/dashboard/app.py  # /app shows queue depth, agent status, cost
```

---

## Phase 3: Robust Execution（Week 5-6）
**目標**：Concurrent crews、provider failover、tool safety。

### 可用 Tools

| Tool | 用途 |
|------|---------|
| **CrewAI Process.parallel** | 原生 parallel crew execution（未測試） |
| **tenacity** | Retry decorator for transient failures（`pip install`） |
| **pydantic-ai** | Structured output validation for agent results |
| **Docker** (可選) | Isolated execution per agent |

### 實作
1. **Process.parallel test**：Run coding + research crews 同時，measure timeout
2. **Provider failover**：如果 proxy 401/429，rotate to secondary base URL
3. **Structured output**：`AgentOutput(status, result, evidence)` schema via pydantic

---

## Phase 4: Self-Healing（Week 7-10）
**目標**：Agents patch 自己嘅 code、recover from crashes、learn from failures。

### 可用 Tools / Patterns

| Tool / Pattern | 用途 |
|----------------|---------|
| **GitPython** | Programmatic git operations from agents |
| **Git worktree** | Per-agent isolated workspace（Agent-Teams 已示範） |
| **pytest + py_compile** | Mandatory test gate before any self-patch |
| **Reflexion paper impl** | Agent self-reflection after task completion |
| **Graphiti** (open-source) | Temporal knowledge graph for campaign memory |

### Self-Patch Protocol
```
1. Agent identifies bug + writes fix in worktree/<agent>/
2. Runs: python -m py_compile <file>
3. Runs: pytest tests/
4a. PASS → git add + commit + hot-reload
4b. FAIL → git checkout <file> + log failure + escalate
```

---

## Phase 5: Full Autonomy（Week 11-12）
**目標**：24/7 operation with human supervising diffs，唔使睇 code。

### 可用 Tools

| Tool | 用途 |
|------|---------|
| **APScheduler + SQLite** | Priority queue，human tasks preempt agent tasks |
| **Discord webhook** | Status notifications（PIPELINE_OK, errors, patches） |
| **Graphiti / mem0** | Long-term campaign memory across sessions |
| **GitHub webhooks** | Auto-PR creation for agent patches |

### Architecture

```
┌─────────────┐
│   Human     │ reviews diffs on Discord/GitHub
│  (你)       │ approves/rejects/changes direction
└──────┬──────┘
       │
┌──────▼──────────────────────────────────────────┐
│ Coordinator (CrewAI agent)                        │
│ - Receives task from Discord / GitHub webhook     │
│ - Routes to coding_crew or research_crew          │
└──────┬──────────────────────────────────────────┘
       │
┌──────▼──────────────────────────────────────────┐
│ Crew execution with:                              │
│ - SQLite queue (survives restart)                 │
│ - Langfuse tracing (observability)                │
│ - Provider failover (nous → openrouter → retry)   │
│ - Git worktree per agent (isolation)              │
│ - Auto-test gate (py_compile + pytest)            │
│ - Self-patch protocol (agents patch themselves)    │
└──────────────────────────────────────────────────┘
```

---

## 必须自建嘅 Skills

| Skill | 用途 | 預估時間 |
|-------|---------|-------------|
| `task-queue` | SQLite queue with retry/backoff | 2 日 |
| `observability` | Langfuse + Streamlit dashboard | 1 日 |
| `self-patch` | Git worktree + test gate + hot-reload | 3 日 |
| `feedback-loop` | Crew output parser + retry/exit markers | 1 日 |
| `provider-failover` | Rotate proxy/base_url on 401/429 | 4 小時 |

---

## Decision Gates

| Phase | Go/No-Go Criteria |
|-------|-------------------|
| **1** | Crew restarts and resumes SQLite task within 10s |
| **2** | Langfuse dashboard shows live agent traces + token cost |
| **3** | Process.parallel completes 2 crews in <60s |
| **4** | Agent patches a real bug, pytest passes, git shows clean commit |
| **5** | System runs 8h unattended, human only reviews 3-5 diffs |

---

## Risk-Reduced Path

```
Week 1-2: Proven patterns（SQLite queue + retry wrapper）
Week 3-4: Standard tools（Langfuse + Streamlit — documented integrations）
Week 5-6: Experimental only if Phase 1-2 gates pass
Week 7-10: Human-in-the-loop for every self-patch until confidence >95%
Week 11-12: Autonomy only after all gates pass
```

**No phase starts before previous gate is verified.**

---

*呢個係 plan，唔會自動執行，等你可先 approve。*
