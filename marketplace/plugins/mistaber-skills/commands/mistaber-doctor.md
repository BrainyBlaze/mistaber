---
description: Run connectivity + CLI + ontology + permissions self-checks.
allowed-tools:
  - mcp__mistaber__session_is_connected
  - mcp__mistaber__session_whoami
  - mcp__mistaber__engine_health
---

Call the three tools in order and render a markdown table:

| Check | Status |
| --- | --- |
| Backend reachable | ✅ / ❌ |
| Session ID set | ✅ / ❌ |
| API base | (from whoami) |
| CLI on PATH | ✅ / ❌ (from engine_health.cli_on_path) |
| Ontology dir | ✅ / ❌ (from engine_health.ontology_exists) |
| Worktree path | (from engine_health.worktree_path) |

If anything fails, append a "Next step" block suggesting remedies:
- Backend unreachable → check `MISTABER_API_KEY` is injected and `MISTABER_API_BASE` points at a running dashboard.
- CLI missing → install `mistaber` CLI or ensure it's in the session container PATH.
- Ontology missing → run `python -m mistaber.dsl.build` at the worktree root (or invoke `mcp__mistaber__dsl_build`).
- Worktree path empty → the session spawn flow didn't inject `WORKTREE_PATH`; respawn the session.
