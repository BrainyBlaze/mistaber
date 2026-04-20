---
description: Jump to a workflow phase (admin / recovery use).
allowed-tools:
  - mcp__mistaber__session_update_phase
  - mcp__mistaber__session_get_state
argument-hint: <phase>
---

Take the first argument as the target phase name. Valid phases: `corpus-prep`, `hll-encode`, `validate`, `review`, `commit`.

1. Call `mcp__mistaber__session_update_phase` with `phase=<arg>`.
2. Call `mcp__mistaber__session_get_state` and print the now-active phase + its checkpoint status.

If the phase argument is invalid, print the valid set and stop.
