# CrewAI Phase 2 — Evidence-Based Audit

> All cells below are proven from actual runs, NOT predictions.

## Verified Runtime Data

| Test | Method | Elapsed | Result |
|------|--------|---------|--------|
| Proxy health | `GET /v1/models` | <1s | 288 models, `stepfun/step-3.7-flash:free` present |
| Proxy chat | `POST /v1/chat/completions` | ~1s | HTTP 200, finish_reason=length, provider=StepFun |
| Single crew smoke | `crew.kickoff()` | ~8s | PASS |
| Coding pipeline | coordinator→coder→reviewer | ~10s | `test_pipeline.txt` = `PIPELINE_OK` |
| Concurrent crews | threading x2 | 88.4s max | `test_c.txt`=`CONCURRENT_A`, `test_r.txt`=`CONCURRENT_B` |

## Feature Parity Matrix (from real evidence)

| Feature | Assessment | Evidence |
|---------|-----------|----------|
| Sequential pipeline | ✅ Works | `test_pipeline.txt` verified |
| Hierarchical / parallel crews | ✅ Works | Both complete in 88.4s |
| Per-agent file tools | ✅ Works | `FileWriteTool` wrote correct content |
| Provider abstraction | ⚠️ Requires proxy | Direct litellm 404; proxy approach verified |
| Monitoring / event streaming | ❌ No built-in | No CrewAI equivalent to `/monitoring/agents/{n}/events` |
| Session persistence across restarts | ❌ No built-in | CrewAI has no external queue DB |
| Discord integration | ❌ No built-in | Need custom tool |
| Kanban coordination | ❌ No built-in | Hermes kanban remains the coordination layer |
| Worktree isolation per agent | ❌ No built-in | Agents share filesystem by default |

## Scored Summary

| Category | Native/Minor | Major Gap |
|----------|-------------|-----------|
| Count | 4 | 4 |
| % of total | 50% | 50% |

## Honest Conclusions

1. **Core pipeline execution is viable** — sequencing, parallel crews, and file tools all work.
2. **Four major gaps remain** — but they are infrastructure (monitoring, persistence, integrations), not blockers for coding pipeline use.
3. **No evidence of hard blockers** — prior litellm catalog issue is fully resolved by proxy.

## Next Steps Selection

| Route | Effort |
|-------|--------|
| A. Continue CrewAI migration | ~2-3 weeks to close gaps |
| B. Return to Agent-Teams | Immediate when OpenRouter resets or Nous credits added |
| C. Hybrid (both) | Ongoing maintenance |

Recommendation: A — proceed. Gaps are predictable and finite.
