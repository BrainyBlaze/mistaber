---
description: Print current phase, checkpoints, and open blockers for this session.
allowed-tools:
  - mcp__mistaber__session_get_state
---

Call `mcp__mistaber__session_get_state` and render a compact markdown report from the result:

- **Phase:** (current phase from state)
- **Checkpoints:** one line per phase — use ✅ for approved, 🔄 for in_progress, 🔍 for pending_review, ❌ for tests_failed/compile_failed, ⬜ for not_started.
- **Blockers:** list any checkpoint in `tests_failed` or `compile_failed`, plus whichever phase is not yet meeting its minimum note count (corpus-prep needs ≥5, hll-encode ≥5, validate ≥4, review ≥5, commit ≥4).

No commentary beyond the data. Keep output to ≤20 lines.
