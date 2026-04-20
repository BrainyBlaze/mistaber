---
description: One iteration of post-PR Copilot review processing. Invoked initially by the commit skill, then self-schedules via ScheduleWakeup every 2 minutes up to 10 iterations.
allowed-tools:
  - Bash
  - Read
  - Write
  - Edit
  - Glob
  - Grep
  - AskUserQuestion
  - Agent
  - ScheduleWakeup
argument-hint: <pr-number>
---

# Copilot Review Loop — one iteration

**Argument:** `$1` is the PR number. If missing, read it from `.mistaber-artifacts/copilot-loop-state.json`.

**Path resolution:** All file paths in this command — including `.mistaber-artifacts/copilot-loop-state.json` — are **relative to `$WORKTREE_PATH`** (the env var the session-spawn flow injects). If `WORKTREE_PATH` is unset, fall back to the current working directory. Never use absolute paths; the state file must live inside the session's worktree so a stale one from another session can't shadow it.

## Step 1 — Bounds check

Load `.mistaber-artifacts/copilot-loop-state.json`. Shape:

```json
{
  "pr": 123,
  "started_at": "2026-04-19T12:00:00Z",
  "iteration": 3,
  "seen_comment_ids": [12345, 67890],
  "last_had_new": "2026-04-19T12:04:00Z"
}
```

If missing: initialize (`iteration=0`, `seen_comment_ids=[]`, `started_at=now`, `last_had_new=null`).

Exit conditions (any → delete state file, RETURN WITHOUT `ScheduleWakeup`):
- `iteration >= 10`
- `(now - started_at) >= 1200` seconds (20 minutes)
- The last **two** iterations had no new comments

## Step 2 — Fetch new comments

Run:

```bash
gh pr view $PR --json reviews,comments,reviewThreads
```

Collect every comment where `author.login` ∈ `{copilot[bot], github-advanced-security[bot]}` and `id` is NOT in `seen_comment_ids`.

If none:
- `iteration += 1`
- Update state; if this iteration + the previous both had zero new → exit per Step 1 rules
- Otherwise → fall through to Step 5 (schedule next iteration)

## Step 3 — Triage each new comment

For every new comment:
- Read the comment body + the file/position it refers to
- Categorize as one of `LINT`, `TYPE`, `LOGIC`, `STYLE`, `SECURITY`, `QUESTION`
- Ask the user via `AskUserQuestion` with four options:
  1. **Fix** — implement suggestion, re-run validator, commit + push, reply to comment
  2. **Dismiss** — reply explaining why not fixing
  3. **Defer** — add session note, skip for human follow-up
  4. **Skip this iteration** — re-triage next iteration

## Step 4 — Apply action

### Fix

1. Edit the referenced file(s) per the suggestion (`Edit` tool)
2. Invoke validator:
   ```
   Agent(subagent_type="encoding-validator",
         prompt="phase=commit, scope=pre-pr, session_id=${SESSION_ID}, siman=<N>, seif=<M>")
   ```
3. If validator PASSES: `git add`, `git commit -m "fix: copilot #<comment_id>"`, `git push`
4. If validator FAILS: tell user via `AskUserQuestion` with a summary; do NOT push; leave comment unseen
5. Thread-reply via `gh api`:
   ```bash
   gh api repos/{owner}/{repo}/pulls/$PR/comments/{comment_id}/replies \
     -f body="Resolved in <sha>. Validator: PASS."
   ```

### Dismiss

```bash
gh api repos/{owner}/{repo}/pulls/$PR/comments/{comment_id}/replies \
  -f body="Not fixing — <user-supplied rationale>."
```
Mark seen.

### Defer

Invoke `mcp__mistaber__session_add_note` with phase=`commit` and note=`"Deferred Copilot #<id>: <summary>"`. Mark seen.

### Skip this iteration

Do NOT mark seen. Leave for the next iteration to re-triage.

## Step 5 — Persist state + decide continue

Update `.mistaber-artifacts/copilot-loop-state.json`:
- `iteration += 1`
- `seen_comment_ids` extended with all ids processed this iteration (Fix/Dismiss/Defer — not Skip)
- `last_had_new = now` if any new comments were fetched this iteration

If bounds exceeded (per Step 1) OR two consecutive iterations with no new: delete the state file, RETURN without ScheduleWakeup.

Otherwise:

```
ScheduleWakeup(
  delaySeconds=120,
  prompt="/mistaber-review-copilot <pr>",
  reason="copilot-review iter <N+1>/10"
)
```

Return. The platform wakes the session in 2 minutes.

## Output summary (print every iteration)

Print a single status line:

```
copilot-review iter N/10: +<new> comments processed, <fixed>/<dismissed>/<deferred>/<skipped> ; next wake: <120s|-->
```
