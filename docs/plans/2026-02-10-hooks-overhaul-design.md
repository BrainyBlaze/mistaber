# Hooks Overhaul Design: Defense-in-Depth Agent Control

**Date:** 2026-02-10
**Status:** Approved

## Context

The Mistaber IDE runs Claude Code agents inside Docker containers with session-specific git worktrees. Agents follow a 5-phase encoding pipeline (corpus-prep, hll-encode, validate, review, commit). Existing hooks (9 scripts) cover basic workflow enforcement but have significant gaps in path validation, destructive command blocking, and behavioral enforcement.

Live testing revealed: agents write to the main repo instead of the worktree, skip dashboard API calls, use raw HTTP instead of `mistaber_client`, and execute destructive commands unchecked.

## Architecture

```
Agent Lifecycle                  Hooks
===============                  =====

SessionStart ─────────────────→  session-init (UPGRADE → worktree-env-init)

UserPromptSubmit ─────────────→  context-injector (Phase 2)

PreToolUse ───┬── Read/Glob ──→  path-validator (NEW)
              ├── Write/Edit ─→  path-validator (NEW)
              │                  phase-gate (existing)
              │                  encoding-guard (existing)
              ├── Bash ───────→  path-validator (NEW — cp/mv commands)
              │                  command-sandbox (NEW)
              │                  clingo-guard (existing)
              │                  git-commit-guard (existing)
              ├── WebFetch ───→  sefaria-guard (existing)
              ├── MCP ────────→  sefaria-logger (existing)
              └── Task ───────→  subagent-scope-guard (Phase 2)

PostToolUse ──┬── Bash ───────→  validation-handler (existing)
              │                  dashboard-update-tracker (NEW)
              └── Write/Edit ─→  artifact-tracker (Phase 2)

Stop ─────────────────────────→  checkpoint-enforcement (UPGRADE — now blocks)
                                 session-state-snapshot (Phase 2)
```

## Phase 1: Critical Behavior Fixes (5 hooks)

### 1. path-validator (PreToolUse: Read|Write|Edit|Glob|Grep|Bash)

Enforces worktree sandboxing. The agent must never read or write outside its session boundary.

**Rules:**

| Rule | Trigger | Action |
|------|---------|--------|
| Worktree escape | Write/Edit path outside `$WORKTREE_PATH/` | BLOCK |
| Artifact misplacement | cp/mv from `.mistaber-artifacts/` to path NOT under `$WORKTREE_PATH/mistaber/corpus/` | BLOCK |
| System file access | Read/Write to `/etc`, `/var`, `/root`, `~/.ssh`, `~/.claude` | BLOCK |
| Cross-worktree write | Write to another session's worktree | BLOCK |
| Main repo ontology write | Write `.lp` to `/app/mistaber/ontology/` (not worktree) | BLOCK |

**Fail-safe:** If `WORKTREE_PATH` is not set, allow operations (don't break non-session usage).

### 2. command-sandbox (PreToolUse: Bash)

Blocks destructive and risky shell commands.

**Blocked patterns:**
- `rm -rf /` or `rm -rf ~` or `rm -rf .` (catastrophic delete)
- `chmod 777` (overly permissive)
- `curl|wget` piped to `sh|bash` (remote code execution)
- `git push --force` (destructive push)
- `git reset --hard` (loses work)
- `pip install` outside requirements.txt context
- `kill -9` / `pkill` (process destruction)
- Network tools: `nc`, `ncat`, `socat` (unauthorized network)
- `docker` commands (container escape)
- `sudo` (privilege escalation)

**Allowed overrides:**
- `curl` / `wget` to `localhost:8001` (dashboard API)
- `git push` without `--force` to session branch

### 3. dashboard-update-tracker (PostToolUse: Bash)

Detects whether the agent uses `mistaber_client` properly vs writing raw HTTP.

**Logic:**
- After Bash, check if command contained raw `urllib.request` or `requests.put("http://localhost:8001/api/session/")` — inject system message redirecting to `mistaber_client`
- Track `python3 -c "...mistaber_client..."` calls per phase
- On phase transition, warn if below minimum thresholds

### 4. checkpoint-enforcement UPGRADE (Stop)

Changes from warn-only to hard block.

**Blocking conditions:**
- Phase `validate` with no `.lp` or `test_*.py` in `.mistaber-artifacts/tests/`
- Phase has `in_progress` status but 0 notes logged
- Phase is `corpus-prep` and 0 source chain entries
- Commit phase with artifacts in `.mistaber-artifacts/` but not in `$WORKTREE_PATH/mistaber/corpus/`

**Still warn-only:**
- Pending review checkpoints (human approves externally)
- API unreachable (fail-safe)

### 5. worktree-env-init (SessionStart — upgrade of session-init)

Sets environment variables and validates worktree state.

**Actions:**
- Query session state, extract `worktree_path`, export as `WORKTREE_PATH`
- Validate `$WORKTREE_PATH/mistaber/ontology/` exists
- Create `.mistaber-artifacts/tests/` if missing
- Inject phase context as `additionalContext`

## Phase 2: Security Hardening (4 hooks)

### 6. context-injector (UserPromptSubmit)
On resume, inject current phase + checkpoint status.

### 7. subagent-scope-guard (PreToolUse: Task)
Limit subagent capabilities (no Write to ontology, no Bash git).

### 8. artifact-tracker (PostToolUse: Write|Edit)
Track every file written, build manifest for commit phase.

### 9. session-state-snapshot (Stop)
Save full session metrics, timing, artifact checksums to DB.

## hooks.json Changes

New matchers added to existing hooks.json structure. Phase 1 hooks registered immediately. Phase 2 hooks registered but with `"enabled": false` until ready.
