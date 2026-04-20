---
description: What should I do next? Derive next DoD action from session state.
allowed-tools:
  - mcp__mistaber__session_get_state
---

Call `mcp__mistaber__session_get_state`. Apply this decision tree to recommend exactly ONE next action:

1. If the current phase's checkpoint is `not_started` → recommend `session_update_checkpoint(phase=..., status="in_progress")`.
2. If the checkpoint is `in_progress`:
   - If note count for this phase is below the DoD minimum (corpus-prep 5, hll-encode 5, validate 4, review 5, commit 4) → recommend adding more notes via `session_add_note`.
   - If metadata fields required by the phase are missing (corpus-prep needs `decisionsCount ≥ 4`, hll-encode needs `rulesCount` + `worlds`, validate needs `test_results` + `compile_results`, review needs `checklistProgress`, commit needs `commit_hash` + `files_committed`) → recommend adding them via `session_update_checkpoint(metadata=...)`.
   - Otherwise → recommend `session_update_checkpoint(phase=..., status="pending_review")`.
3. If the checkpoint is `pending_review` → print its summary and say "Waiting on human approval".
4. If the checkpoint is `approved` → recommend `session_update_phase` to the next phase in the pipeline.
5. If the checkpoint is `tests_failed` or `compile_failed` → recommend re-running tests / compile, then `session_update_checkpoint(phase=..., status="in_progress")` to retry.

Output exactly one short actionable recommendation. No commentary, no "here's what I see" preamble.
