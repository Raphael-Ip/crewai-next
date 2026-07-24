# CrewAI POC — Post-Install Plan

## Goal
Validate whether CrewAI can replace Agent-Teams for full autonomy.

---

## Phase 1: Smoke Test (install 之後 10 分鐘)

| Step | Command | 預期 |
|------|---------|------|
| 1.1 Verify import | `.venv\Scripts\python.exe -c "import crewai; print(crewai.__version__)"` | `CrewAI 1.x` |
| 1.2 Verify agents | `.venv\Scripts\python.exe -c "from src.agents.core import make_coordinator; print('OK')"` | `OK` |
| 1.3 Quick kickoff | `.venv\Scripts\python.exe src\main.py "Reply with exactly OK."` | console output 冇 crash |
| 1.4 Check provider | `.venv\Scripts\python.exe -c "import os; print(os.getenv('OPENROUTER_API_KEY','')[:8])"` | key prefix |

**Pass criteria**: 1.1 + 1.2 + 1.3 全部 pass.

---

## Phase 2: Feature Parity Audit (30 分鐘)

| Agent-Teams Feature | CrewAI Equivalent | Gap |
|---------------------|-------------------|-----|
| Pipeline routing | `Crew(process=sequential)` | ✅ 原生 |
| Per-agent workspace | custom `BaseTool` file path | ⚠️ 要寫 |
| Monitoring dashboard | Langfuse / Phoenix / custom | ❌ 要接 external |
| SQLite memory | `CrewMemory` / custom backend | ⚠️ 要接 |
| Discord alerts | Discord webhook tool | ⚠️ 要寫 |
| Obsidian log | `FileWriteTool` + path | ✅ 已有 |
| Feedback loop / retry | `@task` retry config | ⚠️ 要寫 |
| Supervisor QC agent | custom agent + tool | ✅ 已有 |

**Deliverable**: `EVALUATION.md` 按呢個表格打分。

---

## Phase 3: End-to-End Pipeline Test (1 小時)

| Test | 流程 | 驗收 |
|------|------|------|
| 3.1 Coding pipeline | coordinator → coder → reviewer | output 有 file write + pass/fail verdict |
| 3.2 Research pipeline | coordinator → researcher → writer | output 有 markdown file |
| 3.3 Multi-turn | run 2 次 kickoff with different inputs | 冇 crash, state 冇 carry-over |
| 3.4 Failure recovery | coder fails → reviewer rejects → loop | system handles gracefully |

**Deliverable**: `tests/test_pipelines.py` with assertions.

---

## Phase 4: Stability Test (1 小時)

| Test | 流程 | 驗收 |
|------|------|------|
| 4.1 Provider fallback | set bad API key → observe error | fallback model kicks in or clear error msg |
| 4.2 Long task | 1 task > 5 min | 冇 timeout, process 正常 end |
| 4.3 Concurrent crews | coding + research 同時跑 | 冇 port/file lock conflict |

---

## Phase 5: Decision Gate

| 指標 | Keep CrewAI | Back to Agent-Teams |
|------|-------------|---------------------|
| Phase 1 pass | ✅ | — |
| Phase 2 gap count | ≤ 4 | > 4 |
| Phase 3 pass rate | 100% | < 100% |
| Phase 4 stability | 0 crash / 3 tests | > 0 crash |
| Provider hassle | < 30 min setup | > 1 hour |

**Decision rule**: 如果 ≥ 4/5 指標向 Keep → migration；否則返去 Agent-Teams + provider fix。

---

## 而家執行順序

1. `install.bat` background install → 等 completion
2. Phase 1 smoke test
3. 寫 `EVALUATION.md`
4. Phase 3 + 4
5. 出 decision
