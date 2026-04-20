---
description: List session notes, optionally filtered by phase.
allowed-tools:
  - mcp__mistaber__session_get_notes
argument-hint: "[phase]"
---

If an argument is supplied, call `mcp__mistaber__session_get_notes` with `phase=<arg>`. Otherwise call it with no filter.

Render the returned notes as a markdown list grouped by phase, sorted by timestamp descending within each group. Each note shows: `- <timestamp> — <note text>`.

If the result is empty, say "No notes found" and stop.
