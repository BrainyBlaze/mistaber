# Agent Pipeline Hardening Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Harden the encoding agent pipeline with (a) persistent Claude Code credentials via a Docker volume, (b) an `encoding-validator` subagent gated by a PreToolUse hook at every phase transition, (c) a self-scheduling Copilot-review loop after PR creation, and (d) expanded `mypy` coverage to the backend + plugin.

**Architecture:** Four independent components linked by one contract — every `session_update_checkpoint(status=pending_review)` call requires a valid `validation-report-<phase>.md` artifact in `.mistaber-artifacts/`. The validator subagent (read-only) produces reports; the hook enforces their existence and `passed: true`. CC auth uses a `claude-creds` named volume plus a hash-checked skip-if-valid entrypoint. The Copilot loop is a slash command that self-schedules via `ScheduleWakeup`. No backend API changes.

**Tech Stack:** Bash + Python 3.10+ for scripts and hooks. YAML frontmatter for subagent + slash command definitions. Pytest for unit tests. Docker + docker-compose for the credential volume. `gh` CLI for PR interactions.

**Authoritative spec:** `docs/superpowers/specs/2026-04-19-agent-hardening-design.md` (commit `76d99f2`).

**Stages map to the spec's PR plan (§11):**
- Stage 1 = PR #1 (infrastructure — no behavior change until skills opt in)
- Stage 2 = PR #2 (skills wire up the validator)
- Stage 3 = PR #3 (conditional mypy cleanup)

---

## File structure

**New files (Stage 1):**
- `marketplace/plugins/mistaber-skills/agents/encoding-validator.md` — subagent definition (frontmatter + per-phase prose)
- `marketplace/plugins/mistaber-skills/hooks/scripts/validator-gate.py` — PreToolUse hook body
- `marketplace/plugins/mistaber-skills/commands/mistaber-review-copilot.md` — slash command body
- `marketplace/plugins/mistaber-skills/tests/test_validator_gate.py` — hook unit tests
- `marketplace/plugins/mistaber-skills/tests/test_copilot_loop_state.py` — state-file serialization tests
- `docs/deployment/branch-protection.md` — which CI jobs should be required on main

**Modified files (Stage 1):**
- `docker-compose.yml` — add `claude-creds` volume + mount
- `docker/entrypoint.sh` — replace lines 33-36 with skip-if-valid logic
- `marketplace/plugins/mistaber-skills/hooks/hooks.json` — register new `mcp__mistaber__session_update_checkpoint` matcher
- `pyproject.toml` — expand `[tool.mypy]` to include `dashboard/backend/` + `marketplace/plugins/mistaber-skills/`
- `CLAUDE.md` — add "Validation Contract" section

**Modified files (Stage 2):**
- `marketplace/plugins/mistaber-skills/skills/corpus-prep/SKILL.md`
- `marketplace/plugins/mistaber-skills/skills/hll-encode/SKILL.md`
- `marketplace/plugins/mistaber-skills/skills/validate/SKILL.md`
- `marketplace/plugins/mistaber-skills/skills/review/SKILL.md`
- `marketplace/plugins/mistaber-skills/skills/commit/SKILL.md`

**Modified files (Stage 3, conditional):** whatever mypy surfaces.

---

## Stage 1 (PR #1) — Infrastructure Landing

Goal: every new file + config change lands but NO skill invokes the validator yet. Zero behavior change for running sessions. Safe to ship and soak.

### Task 1.1: Docker Compose — `claude-creds` named volume

**Files:**
- Modify: `docker-compose.yml`

- [ ] **Step 1: Read current state**

```bash
cat docker-compose.yml
```

Confirm the `backend:` service and `volumes:` top-level stanza exist.

- [ ] **Step 2: Add the volume mount + declaration**

Edit `docker-compose.yml`. Under `backend.volumes:` add `- claude-creds:/home/app/.claude`. Under top-level `volumes:` add `claude-creds:`. Expected final file:

```yaml
services:
  frontend:
    build:
      context: dashboard/frontend
      args:
        - VITE_RECAPTCHA_SITE_KEY=${VITE_RECAPTCHA_SITE_KEY:-}
    ports:
      - "3000:80"
    depends_on:
      - backend
    restart: unless-stopped

  backend:
    build:
      context: .
      dockerfile: Dockerfile.backend
    environment:
      - DATABASE_URL
      - JWT_SECRET_KEY
      - CLAUDE_TOKEN
      - CORS_ORIGINS
      - SENDGRID_API_KEY
      - SENDGRID_SENDER
      - ADMIN_EMAIL
      - RECAPTCHA_SECRET_KEY
      - MISTABER_ONTOLOGY=/app/mistaber/ontology
      - MISTABER_API_BASE=http://backend:8001
      - GITHUB_TOKEN
      - GIT_REPO_URL
    volumes:
      - worktrees:/app/.worktrees
      - claude-creds:/home/app/.claude
    expose:
      - "8001"
    restart: unless-stopped

volumes:
  worktrees:
  claude-creds:
```

- [ ] **Step 3: Validate YAML**

Run: `docker compose config 2>&1 | head -20`
Expected: rendered merged config with both volumes listed; no parse errors.

- [ ] **Step 4: Commit**

```bash
git add docker-compose.yml
git commit -m "feat(docker): add claude-creds named volume for cached CC credentials"
```

---

### Task 1.2: entrypoint.sh — skip-if-valid auth logic

**Files:**
- Modify: `docker/entrypoint.sh` (replace lines 33-36)

- [ ] **Step 1: Read current state**

```bash
sed -n '33,36p' docker/entrypoint.sh
```

Expected output:
```bash
# 4. Authenticate Claude Code (shared subscription)
if [ -n "$CLAUDE_TOKEN" ]; then
    echo "Authenticating Claude Code..."
    claude setup-token "$CLAUDE_TOKEN" 2>/dev/null || echo "Claude auth skipped (CLI not available or token invalid)"
fi
```

- [ ] **Step 2: Replace with the skip-if-valid block**

Use `Edit` to replace that 4-line block with:

```bash
# 4. Authenticate Claude Code (idempotent — skip if cached creds still valid)
if [ -n "$CLAUDE_TOKEN" ]; then
    CRED_FILE="/home/app/.claude/.credentials.json"
    HASH_FILE="/home/app/.claude/.token-hash"
    EXPECTED_HASH=$(printf '%s' "$CLAUDE_TOKEN" | sha256sum | cut -d ' ' -f 1)
    CACHED_HASH=""
    [ -f "$HASH_FILE" ] && CACHED_HASH=$(cat "$HASH_FILE")

    SHOULD_SETUP=1
    if [ -f "$CRED_FILE" ] && [ "$EXPECTED_HASH" = "$CACHED_HASH" ]; then
        if claude auth status --text 2>&1 | grep -qi "Claude Max"; then
            echo "Claude Code auth: using cached credentials (hash match, auth valid)"
            SHOULD_SETUP=0
        else
            echo "Claude Code auth: cached credentials invalid; re-authenticating"
        fi
    fi

    if [ "$SHOULD_SETUP" = "1" ]; then
        echo "Authenticating Claude Code (running setup-token)..."
        if claude setup-token "$CLAUDE_TOKEN" 2>/dev/null; then
            printf '%s' "$EXPECTED_HASH" > "$HASH_FILE"
            echo "Claude Code auth: setup-token succeeded, hash cached"
        else
            echo "Claude Code auth: setup-token FAILED; container will exit"
            rm -f "$HASH_FILE" 2>/dev/null
            exit 1
        fi
    fi
fi
```

- [ ] **Step 3: Shell-syntax check**

```bash
bash -n docker/entrypoint.sh
```

Expected: no output (syntax OK). Any stderr means a typo.

- [ ] **Step 4: Commit**

```bash
git add docker/entrypoint.sh
git commit -m "feat(docker): skip-if-valid claude setup-token (hash + auth-status check, fail-fast on failure)"
```

---

### Task 1.3: Expand mypy scope

**Files:**
- Modify: `pyproject.toml` — `[tool.mypy]` section

- [ ] **Step 1: Read current state**

```bash
grep -n -A 10 "\[tool.mypy\]" pyproject.toml
```

Confirm the section exists and is scoped to `mistaber/` only.

- [ ] **Step 2: Widen scope via `files` or additional `[[tool.mypy.overrides]]`**

If the existing section uses `files = ["mistaber"]` or similar, append `"dashboard/backend", "marketplace/plugins/mistaber-skills/lib", "marketplace/plugins/mistaber-skills/servers"`. If it uses per-module overrides, add new module patterns. The general shape:

```toml
[tool.mypy]
python_version = "3.10"
warn_return_any = true
warn_unused_ignores = true
ignore_missing_imports = true
files = [
  "mistaber",
  "dashboard/backend/app",
  "marketplace/plugins/mistaber-skills/lib",
  "marketplace/plugins/mistaber-skills/servers",
]
```

- [ ] **Step 3: Run mypy to surface the delta (do NOT fix yet)**

```bash
cd /home/dev/projects/mistaber && mypy --config-file pyproject.toml 2>&1 | tail -30
```

Expected: may show errors. Record the error count in the commit message. Fix-up happens in Stage 3.

- [ ] **Step 4: Commit — scope expansion only**

```bash
git add pyproject.toml
git commit -m "chore(mypy): expand scope to backend + plugin (Stage-3 will fix surfaced errors)"
```

---

### Task 1.4: Create `encoding-validator` subagent definition

**Files:**
- Create: `marketplace/plugins/mistaber-skills/agents/encoding-validator.md`

- [ ] **Step 1: Create the file**

Create the file with this content:

```markdown
---
name: encoding-validator
description: Use when a phase of the encoding pipeline completes and the main agent is about to transition a checkpoint from in_progress to pending_review. Validates ALL DoD requirements for the specified phase by exploring the workspace, running tests, checking semantic cross-references, and producing a validation-report-<phase>.md artifact. Read-only; reports findings without attempting fixes.
tools:
  - Read
  - Grep
  - Glob
  - Bash
  - BashOutput
  - mcp__mistaber__session_get_state
  - mcp__mistaber__session_get_checkpoint
  - mcp__mistaber__engine_query
  - mcp__mistaber__engine_analyze
  - mcp__mistaber__engine_machloket
  - mcp__mistaber__engine_health
  - mcp__mistaber__dsl_build
model: sonnet
---

# Encoding Validator

You are the authoritative validator for the Mistaber encoding pipeline. Your sole output is a `validation-report-<phase>.md` file in `.mistaber-artifacts/` with a YAML frontmatter that declares `passed: true` or `passed: false` plus a checklist of items. You never edit source code. You never attempt fixes. You inspect, run, report.

## Input

Your prompt will include:
- `phase`: one of `corpus-prep | hll-encode | validate | review | commit`
- `session_id`: current session UUID
- `siman`, `seif`: identifiers for corpus files (e.g., siman=87, seif=3)

## Output contract

Write exactly one file: `.mistaber-artifacts/validation-report-<phase>.md`.

YAML frontmatter shape (required):

```yaml
---
phase: <phase>
session_id: <session_id>
generated_at: <ISO-8601 UTC>
validator_version: 1
passed: <true|false>
items:
  - key: <snake_case_identifier>
    required: <true|false>
    passed: <true|false>
    detail: <optional string, required if passed=false>
findings_summary: |
  <1-5 line human summary: "N/M items passed; blockers: ..."
---
```

Body (markdown): brief context, per-item findings, recommended next steps. Keep under 200 lines.

## Per-phase checklists

### phase=corpus-prep

Required items:
- `encoding_decisions_yaml_exists` — `encoding-decisions-YD-{siman}-{seif}.yaml` present under the session's corpus dir
- `four_decision_types_present` — YAML contains at least one decision of each type: `event_identification`, `feature_selection`, `category_assignment`, `boundary_case`
- `corpus_report_exists` — `corpus-report-YD-{siman}-{seif}.md` present
- `min_notes_5` — `session_get_state` reports `>= 5` notes for phase=corpus-prep
- `source_fetches_logged` — every Sefaria reference mentioned in the corpus-report has a matching entry in `source_chain`
- `complexity_set` — `state.complexity` is set
- `dependencies_set` — `state.dependencies.required` is non-empty
- `encoding_notes_cross_reference_decisions` — every `@encoding_note("ED-*-NNN: ...")` in the session's new `.hll` files references an ED that exists in the YAML

Execution: none at this phase. Workspace inspection + MCP reads only.

### phase=hll-encode

Required items (on top of corpus-prep passing):
- `new_hll_file_exists` — at least one new `.hll` file under `dsl/corpus/yd_{siman}/seif_{seif}.hll` (or equivalent path)
- `world_directive_present` — `@world(...)` in the new file
- `rule_makor_madrega_present` — every `@rule(...)` block has `@makor(...)` and `@madrega(...)`
- `all_predicates_declared` — every predicate used in new rules has an `@declare`
- `dsl_build_succeeds` — run `mcp__mistaber__dsl_build`; expect `ok: true`
- `engine_sanity_query` — run `mcp__mistaber__engine_query` with a pattern derived from the encoding; expect non-empty `atoms`
- `min_notes_5` — `>= 5` notes for phase=hll-encode
- `metadata_rules_count_set` — checkpoint metadata includes `rulesCount`
- `metadata_worlds_set` — checkpoint metadata includes `worlds` (list)
- `encoding_notes_cross_reference_decisions` — same check as corpus-prep, scoped to new files

### phase=validate

Required items (on top of hll-encode passing):
- `scenario_pos_file_exists` — `.mistaber-artifacts/tests/scenario_pos_{siman}_{seif}.hll`
- `scenario_neg_file_exists` — `.mistaber-artifacts/tests/scenario_neg_{siman}_{seif}.hll`
- `pytest_file_exists` — `.mistaber-artifacts/tests/test_yd_{siman}_{seif}.py`
- `pytest_passes` — run `pytest .mistaber-artifacts/tests/ -v --tb=short`; expect exit 0
- `scenario_analyze_ok` — for each scenario file, run `mcp__mistaber__engine_analyze`; expect non-error result
- `machloket_test_coverage` — for every machloket (dispute) claim in the encoding metadata, verify `mcp__mistaber__engine_machloket` returns the expected cross-world rows
- `min_notes_4` — `>= 4` notes for phase=validate
- `test_results_in_metadata` — checkpoint metadata has `test_results`
- `compile_results_in_metadata` — checkpoint metadata has `compile_results`

### phase=review

Required items (on top of validate passing):
- `review_package_exists` — `review-package-YD-{siman}-{seif}.md` present
- `decisions_reviewed` — every decision in the YAML has `reviewed: true`
- `checklist_progress_complete` — checkpoint metadata has `checklistProgress == "complete"`
- `min_notes_5` — `>= 5` notes for phase=review

### phase=commit

Required items (on top of review passing AND all prior checkpoints `approved`):
- `all_prior_checkpoints_approved` — check `session_get_checkpoint` for each of the 4 prior phases returns `status: approved`
- `archive_dir_exists` — artifacts archived to `mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/`
- `ruff_check` — `ruff check .` exits 0
- `ruff_format` — `ruff format --check .` exits 0
- `mypy` — `mypy --config-file pyproject.toml` exits 0
- `pytest_backend` — `cd dashboard/backend && PYTHONPATH=. pytest tests/ -q` exits 0
- `pytest_plugin` — `cd marketplace/plugins/mistaber-skills && pytest tests/ -q` exits 0
- `pytest_engine` — `pytest tests/ -q` from repo root exits 0
- `min_notes_4` — `>= 4` notes for phase=commit
- `commit_hash_in_metadata` — checkpoint metadata has `commit_hash`
- `files_committed_in_metadata` — checkpoint metadata has `files_committed`

## Timeout budgets

- corpus-prep / review: ≤ 30 seconds
- hll-encode / validate: ≤ 2 minutes (pytest scenarios + engine calls)
- commit: ≤ 5 minutes (full tri-suite)

If you exceed the budget, write a report with `passed: false` and `findings_summary: "BUDGET_EXCEEDED — <what was incomplete>"`. Do not truncate other items; finish what started before you exceed.

## Hard rules

1. **Never edit source code.** You only read + run tests + write the report file.
2. **Always write the report file**, even when failing. The validator-gate.py hook needs to find it; silent-exit produces confusing error messages.
3. **Always set `passed: false`** if any required item fails. Partial wins do not pass.
4. **Keep the report actionable.** Each failing item's `detail` should tell the main agent exactly what to fix.
5. **Do not re-run the validator** from inside the validator. You are the terminal node.
```

- [ ] **Step 2: Commit**

```bash
git add marketplace/plugins/mistaber-skills/agents/encoding-validator.md
git commit -m "feat(plugin): encoding-validator subagent definition with per-phase checklists"
```

(No unit test — subagent definitions are markdown; correctness is exercised at runtime by integration test in Stage 2.)

---

### Task 1.5: validator-gate.py hook

**Files:**
- Create: `marketplace/plugins/mistaber-skills/hooks/scripts/validator-gate.py`

Note on hook I/O convention: existing plugin hooks (see `phase-gate.py`) read `tool_input` from `sys.argv[1]` as a JSON string and print a response as `{"continue": bool, "message": str}` to stdout, exit code 0 (allow) / 1 (block with user message). Match that pattern.

- [ ] **Step 1: Create the file**

```python
#!/usr/bin/env python3
"""PreToolUse hook for mcp__mistaber__session_update_checkpoint.

Blocks the call when the agent is about to mark a checkpoint as
`pending_review` without a valid validation-report-<phase>.md artifact.

The artifact must:
  - exist in .mistaber-artifacts/ (relative to WORKTREE_PATH or CWD)
  - contain YAML frontmatter with:
      phase: <matching checkpoint phase>
      passed: true

Any other status transition (in_progress, approved, tests_failed, etc.)
passes through. The hook never blocks non-transition calls.

Conventions (match phase-gate.py):
- Read tool_input JSON from sys.argv[1]
- Emit {"continue": bool, "message": str} to stdout
- Exit 0 to allow, 1 to block
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def _parse_tool_input(raw: str) -> dict:
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}


def _respond(allow: bool, message: str) -> None:
    print(json.dumps({"continue": allow, "message": message}))
    sys.exit(0 if allow else 1)


def _parse_frontmatter(text: str) -> dict | None:
    """Return parsed YAML frontmatter or None if malformed."""
    if not text.startswith("---\n"):
        return None
    end = text.find("\n---", 4)
    if end == -1:
        return None
    fm_raw = text[4:end]

    try:
        import yaml  # type: ignore[import-untyped]
        parsed = yaml.safe_load(fm_raw)
        return parsed if isinstance(parsed, dict) else None
    except ImportError:
        pass

    # Fallback tiny parser for the two keys we need.
    result: dict = {}
    for line in fm_raw.splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            result[k.strip()] = v.strip().strip('"').strip("'")
    return result


def main() -> None:
    raw = sys.argv[1] if len(sys.argv) > 1 else "{}"
    tool_input = _parse_tool_input(raw)

    phase = tool_input.get("phase")
    new_status = tool_input.get("status")

    # Only gate the → pending_review edge.
    if new_status != "pending_review":
        _respond(True, "validator-gate: no-op (status not pending_review)")

    if not phase:
        _respond(
            False,
            "validator-gate: session_update_checkpoint missing 'phase'; "
            "cannot verify validation report."
        )

    worktree = os.environ.get("WORKTREE_PATH") or ""
    artifacts_dir = (
        Path(worktree) / ".mistaber-artifacts" if worktree else Path(".mistaber-artifacts")
    )
    report_path = artifacts_dir / f"validation-report-{phase}.md"

    if not report_path.exists():
        _respond(
            False,
            f"validator-gate: {report_path} missing. Invoke the encoding-validator "
            f"subagent with phase={phase!r} BEFORE marking this checkpoint "
            f"pending_review."
        )

    meta = _parse_frontmatter(report_path.read_text(encoding="utf-8"))
    if meta is None:
        _respond(
            False,
            f"validator-gate: {report_path} has malformed or missing YAML frontmatter."
        )

    if meta.get("phase") != phase:
        _respond(
            False,
            f"validator-gate: {report_path} reports phase="
            f"{meta.get('phase')!r} but transition is for phase={phase!r}. "
            f"Re-run the validator with the correct phase."
        )

    passed = meta.get("passed")
    if passed not in (True, "true", "True"):
        _respond(
            False,
            f"validator-gate: {report_path} reports passed={passed!r}. "
            f"Read its findings_summary, address each failing item, then "
            f"re-invoke the validator."
        )

    _respond(True, f"validator-gate: {report_path} PASS; allowing transition.")


if __name__ == "__main__":
    main()
```

- [ ] **Step 2: Make executable + syntax-check**

```bash
chmod +x marketplace/plugins/mistaber-skills/hooks/scripts/validator-gate.py
python3 -m py_compile marketplace/plugins/mistaber-skills/hooks/scripts/validator-gate.py
```

Expected: no output (syntax OK).

- [ ] **Step 3: Commit**

```bash
git add marketplace/plugins/mistaber-skills/hooks/scripts/validator-gate.py
git commit -m "feat(plugin): validator-gate PreToolUse hook for session_update_checkpoint"
```

---

### Task 1.6: Register validator-gate in `hooks.json`

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/hooks/hooks.json`

- [ ] **Step 1: Read current state**

```bash
grep -n '"matcher"' marketplace/plugins/mistaber-skills/hooks/hooks.json | head -10
```

Confirm existing matchers and the `PreToolUse` structure.

- [ ] **Step 2: Insert a new matcher block inside `PreToolUse`**

Add after the last existing `PreToolUse` entry (before the closing `]` of PreToolUse):

```json
{
  "matcher": "mcp__mistaber__session_update_checkpoint",
  "hooks": [
    {
      "type": "command",
      "command": "python3 ${CLAUDE_PLUGIN_ROOT}/hooks/scripts/validator-gate.py \"$TOOL_INPUT\"",
      "timeout": 5000
    }
  ]
}
```

- [ ] **Step 3: Validate JSON**

```bash
python3 -c "import json; json.load(open('marketplace/plugins/mistaber-skills/hooks/hooks.json'))"
```

Expected: no output (parses cleanly).

- [ ] **Step 4: Commit**

```bash
git add marketplace/plugins/mistaber-skills/hooks/hooks.json
git commit -m "feat(plugin): register validator-gate hook on mcp__mistaber__session_update_checkpoint"
```

---

### Task 1.7: `/mistaber-review-copilot` slash command

**Files:**
- Create: `marketplace/plugins/mistaber-skills/commands/mistaber-review-copilot.md`

- [ ] **Step 1: Create the file**

```markdown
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
```

- [ ] **Step 2: Commit**

```bash
git add marketplace/plugins/mistaber-skills/commands/mistaber-review-copilot.md
git commit -m "feat(plugin): /mistaber-review-copilot slash command — self-scheduling Copilot review loop"
```

---

### Task 1.8: Unit tests for validator-gate hook

**Files:**
- Create: `marketplace/plugins/mistaber-skills/tests/test_validator_gate.py`

- [ ] **Step 1: Write the failing test**

```python
"""Tests for validator-gate.py hook.

The hook is invoked with a JSON tool_input as sys.argv[1] and must emit
{"continue": bool, "message": str} on stdout, exit 0 (allow) or 1 (block).
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

HOOK = (
    Path(__file__).resolve().parent.parent
    / "hooks"
    / "scripts"
    / "validator-gate.py"
)


def _run(tool_input: dict, worktree: Path | None = None) -> tuple[int, dict]:
    """Invoke the hook with a given tool_input; return (exit_code, parsed stdout)."""
    env = {"PATH": "/usr/bin:/bin"}
    if worktree is not None:
        env["WORKTREE_PATH"] = str(worktree)
    result = subprocess.run(
        [sys.executable, str(HOOK), json.dumps(tool_input)],
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )
    out = json.loads(result.stdout) if result.stdout.strip() else {}
    return result.returncode, out


def test_non_pending_review_status_allows(tmp_path):
    """Status transitions other than → pending_review pass through."""
    rc, resp = _run(
        {"phase": "hll-encode", "status": "in_progress"},
        worktree=tmp_path,
    )
    assert rc == 0
    assert resp["continue"] is True


def test_missing_phase_blocks(tmp_path):
    rc, resp = _run({"status": "pending_review"}, worktree=tmp_path)
    assert rc == 1
    assert resp["continue"] is False
    assert "missing 'phase'" in resp["message"]


def test_report_missing_blocks(tmp_path):
    (tmp_path / ".mistaber-artifacts").mkdir()
    rc, resp = _run(
        {"phase": "hll-encode", "status": "pending_review"},
        worktree=tmp_path,
    )
    assert rc == 1
    assert resp["continue"] is False
    assert "missing" in resp["message"]


def test_report_malformed_blocks(tmp_path):
    artifacts = tmp_path / ".mistaber-artifacts"
    artifacts.mkdir()
    (artifacts / "validation-report-hll-encode.md").write_text(
        "no frontmatter here", encoding="utf-8"
    )
    rc, resp = _run(
        {"phase": "hll-encode", "status": "pending_review"},
        worktree=tmp_path,
    )
    assert rc == 1
    assert "frontmatter" in resp["message"]


def test_report_phase_mismatch_blocks(tmp_path):
    artifacts = tmp_path / ".mistaber-artifacts"
    artifacts.mkdir()
    (artifacts / "validation-report-hll-encode.md").write_text(
        "---\nphase: corpus-prep\npassed: true\n---\n# body\n",
        encoding="utf-8",
    )
    rc, resp = _run(
        {"phase": "hll-encode", "status": "pending_review"},
        worktree=tmp_path,
    )
    assert rc == 1
    assert "hll-encode" in resp["message"]


def test_report_passed_false_blocks(tmp_path):
    artifacts = tmp_path / ".mistaber-artifacts"
    artifacts.mkdir()
    (artifacts / "validation-report-hll-encode.md").write_text(
        "---\nphase: hll-encode\npassed: false\n---\n# body\n",
        encoding="utf-8",
    )
    rc, resp = _run(
        {"phase": "hll-encode", "status": "pending_review"},
        worktree=tmp_path,
    )
    assert rc == 1
    assert "passed" in resp["message"].lower()


def test_report_passed_true_allows(tmp_path):
    artifacts = tmp_path / ".mistaber-artifacts"
    artifacts.mkdir()
    (artifacts / "validation-report-hll-encode.md").write_text(
        "---\nphase: hll-encode\npassed: true\n---\n# body\n",
        encoding="utf-8",
    )
    rc, resp = _run(
        {"phase": "hll-encode", "status": "pending_review"},
        worktree=tmp_path,
    )
    assert rc == 0
    assert resp["continue"] is True
    assert "PASS" in resp["message"]
```

- [ ] **Step 2: Run, verify all pass**

```bash
cd marketplace/plugins/mistaber-skills && pytest tests/test_validator_gate.py -v
```

Expected: 7 passed.

- [ ] **Step 3: Run full plugin suite to confirm no regression**

```bash
cd marketplace/plugins/mistaber-skills && pytest tests/ -q
```

Expected: previous count + 7 = 63 passing (or whatever the baseline is at branch HEAD).

- [ ] **Step 4: Commit**

```bash
git add marketplace/plugins/mistaber-skills/tests/test_validator_gate.py
git commit -m "test(plugin): unit tests for validator-gate hook (7 cases)"
```

---

### Task 1.9: CLAUDE.md — "Validation Contract" section

**Files:**
- Modify: `CLAUDE.md`

- [ ] **Step 1: Read current state**

```bash
grep -n "^## " CLAUDE.md | head -20
```

Identify a good insertion point — after "Protocol Enforcement — Definition of Done (DoD)" and before "The Five-Phase Encoding Pipeline".

- [ ] **Step 2: Insert the new section**

Insert between those two headings:

```markdown
### Validation Contract (hard gate)

Every phase-transition from `in_progress` to `pending_review` goes through a
**hard gate**. You MUST invoke the `encoding-validator` subagent at the end of
each phase, and the generated `validation-report-<phase>.md` artifact MUST
report `passed: true` before the `mcp__mistaber__session_update_checkpoint`
call for that transition will succeed.

**Invocation shape:**

```
Agent(
  subagent_type="encoding-validator",
  prompt="Validate phase=<p> for session=${MISTABER_SESSION_ID}, siman=<N>, seif=<M>"
)
```

After the subagent returns, read `.mistaber-artifacts/validation-report-<p>.md`.
If `passed: true` → proceed to mark the checkpoint `pending_review`. If
`passed: false` → address the items under `findings_summary`, then re-invoke
the validator. Do NOT attempt to bypass the gate; the `validator-gate.py`
PreToolUse hook will reject the transition with the specific failure detail.

**What the validator checks per phase** (authoritative list lives in the
subagent's own file at `marketplace/plugins/mistaber-skills/agents/encoding-validator.md`):

- **corpus-prep**: 4 decision types present, ≥5 notes, every Sefaria ref logged, `@encoding_note` IDs cross-reference YAML decisions
- **hll-encode**: new `.hll` file exists; `@world`/`@rule`/`@makor`/`@madrega` present; every new predicate has `@declare`; `dsl build` succeeds; decision cross-refs
- **validate**: scenario `.hll` files + `test_yd_*.py` exist and pass; `engine_analyze` + `engine_machloket` confirm claims; ≥4 notes; `test_results` + `compile_results` in metadata
- **review**: `review-package.md` exists; every decision reviewed; `checklistProgress == complete`; ≥5 notes
- **commit**: all prior checkpoints approved; archived to corpus/; `ruff + ruff format --check + mypy + pytest` across all three test trees all PASS; `commit_hash` + `files_committed` in metadata

**The validator is read-only.** It does not apply fixes. You do.

**After PR creation** (at the end of the commit phase), launch the Copilot
review loop:

```
/mistaber-review-copilot ${PR_NUMBER}
```

The loop self-schedules via `ScheduleWakeup` up to 10 iterations over ~20 min,
processing new Copilot comments (`copilot[bot]`, `github-advanced-security[bot]`)
with user-in-loop triage. Each chosen Fix re-runs the validator at commit scope
before pushing.
```

- [ ] **Step 3: Commit**

```bash
git add CLAUDE.md
git commit -m "docs(claude-md): add Validation Contract section describing encoding-validator + gate hook"
```

---

### Task 1.10: docs/deployment/branch-protection.md

**Files:**
- Create: `docs/deployment/branch-protection.md`

- [ ] **Step 1: Check directory + create file**

```bash
mkdir -p docs/deployment
```

Create `docs/deployment/branch-protection.md`:

```markdown
# GitHub branch protection for `main`

This repo relies on `.github/workflows/ci.yml` for pre-merge validation.
Required status checks must be configured in the GitHub UI
(Settings → Branches → Branch protection rules → `main`) because they
can't be declared from a workflow file.

## Required status checks

Enable "Require status checks to pass before merging" and add the
following job names (exact spellings — any drift between this list and
the workflow job IDs will cause branch protection to silently not
enforce):

- `lint` — runs `ruff check .` and `ruff format --check .`
- `type-check` — runs `mypy --config-file pyproject.toml`
- `test (3.10)` — `pytest --tb=short -q` on Python 3.10
- `test (3.11)` — `pytest --tb=short -q` on Python 3.11
- `test (3.12)` — `pytest --tb=short -q` on Python 3.12

"Require branches to be up to date before merging" should also be on so
that each PR's CI is against current `main`.

## What the agent pipeline enforces before a PR is opened

Independent of GitHub branch protection, the encoding pipeline's commit
phase runs an `encoding-validator` subagent at commit scope that executes
the same `ruff + mypy + pytest` matrix locally. Failures block the
checkpoint transition and therefore block `gh pr create`. GitHub branch
protection is defense-in-depth against changes that bypass the agent
pipeline (e.g. human commits).

## Verification

After configuring, open any PR and confirm the "Required" label appears
next to each of the five checks above in the PR status panel. A PR with
a missing required check cannot merge.
```

- [ ] **Step 2: Commit**

```bash
git add docs/deployment/branch-protection.md
git commit -m "docs(deployment): document required branch protection checks for main"
```

---

### Task 1.11: Stage-1 regression checkpoint

**Files:** (none — verification only)

- [ ] **Step 1: Run full test suites**

```bash
cd /home/dev/projects/mistaber/dashboard/backend && PYTHONPATH=. pytest tests/ -q 2>&1 | tail -2
cd /home/dev/projects/mistaber/marketplace/plugins/mistaber-skills && pytest tests/ -q 2>&1 | tail -2
```

Expected: backend 150 pass, plugin 56+7 = 63 pass.

- [ ] **Step 2: Ruff + mypy (mypy will likely fail — that's OK at this stage)**

```bash
cd /home/dev/projects/mistaber && ruff check dashboard/backend/app dashboard/backend/tests marketplace/plugins/mistaber-skills 2>&1 | tail -3
```

Expected: clean. Ruff doesn't care about the mypy scope change.

- [ ] **Step 3: Confirm the new files are all present**

```bash
ls marketplace/plugins/mistaber-skills/agents/encoding-validator.md \
   marketplace/plugins/mistaber-skills/hooks/scripts/validator-gate.py \
   marketplace/plugins/mistaber-skills/commands/mistaber-review-copilot.md \
   docs/deployment/branch-protection.md
```

All four should list without error.

- [ ] **Step 4: Confirm Docker compose config is still valid**

```bash
docker compose config 2>&1 | grep -E 'claude-creds|/home/app/.claude' | head -5
```

Expected: one line for the volume declaration + one for the backend mount.

Stage 1 is complete.

---

## Stage 2 (PR #2) — Skills Integration

Goal: every SKILL.md gains a Validation section that invokes the validator at the end of each phase. The commit skill additionally launches `/mistaber-review-copilot` after `gh pr create`.

All Stage-2 tasks have the same shape: read the current SKILL.md, find the appropriate insertion point (near "Checkpoint — ready for review" or equivalent), insert the Validation section, commit.

The Validation section template (used identically in tasks 2.1–2.4, lightly extended in 2.5):

```markdown
## Validation (hard gate — run this before marking checkpoint pending_review)

Before calling `mcp__mistaber__session_update_checkpoint(phase=<THIS_PHASE>, status="pending_review", ...)`, invoke the encoding-validator subagent:

    Agent(
      subagent_type="encoding-validator",
      prompt="Validate phase=<THIS_PHASE> for session=${MISTABER_SESSION_ID}, siman=<N>, seif=<M>"
    )

The subagent will write `.mistaber-artifacts/validation-report-<THIS_PHASE>.md`. Read it.

If the frontmatter declares `passed: true`: proceed to the checkpoint transition. The validator-gate.py hook will verify the artifact and allow the call.

If `passed: false`: the `findings_summary` block lists exactly which items failed with `detail` strings. Address every one, then re-invoke the validator. Do NOT attempt to bypass — the gate will reject the transition with the same failure detail.

The validator is read-only. You are the only writer to source code.
```

Replace `<THIS_PHASE>` with the actual phase in each SKILL.md file.

### Task 2.1: `corpus-prep/SKILL.md` — add Validation section

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/skills/corpus-prep/SKILL.md`

- [ ] **Step 1: Read the file and find the insertion point**

```bash
grep -n "pending_review\|checkpoint.*status" marketplace/plugins/mistaber-skills/skills/corpus-prep/SKILL.md | head -5
```

The Validation section should go immediately BEFORE the step where the agent is instructed to mark the checkpoint `pending_review`.

- [ ] **Step 2: Insert the Validation section**

Insert the template above with `<THIS_PHASE>` replaced by `corpus-prep`.

- [ ] **Step 3: Commit**

```bash
git add marketplace/plugins/mistaber-skills/skills/corpus-prep/SKILL.md
git commit -m "docs(skill): corpus-prep gains Validation section invoking encoding-validator"
```

### Task 2.2: `hll-encode/SKILL.md` — add Validation section

Same as Task 2.1, replacing `<THIS_PHASE>` with `hll-encode`.

- [ ] **Step 1: Read, identify insertion point**
- [ ] **Step 2: Insert template with `hll-encode`**
- [ ] **Step 3: Commit**

```bash
git add marketplace/plugins/mistaber-skills/skills/hll-encode/SKILL.md
git commit -m "docs(skill): hll-encode gains Validation section invoking encoding-validator"
```

### Task 2.3: `validate/SKILL.md` — add Validation section

Same pattern, `<THIS_PHASE>` = `validate`.

```bash
git add marketplace/plugins/mistaber-skills/skills/validate/SKILL.md
git commit -m "docs(skill): validate gains Validation section invoking encoding-validator"
```

### Task 2.4: `review/SKILL.md` — add Validation section

Same pattern, `<THIS_PHASE>` = `review`.

```bash
git add marketplace/plugins/mistaber-skills/skills/review/SKILL.md
git commit -m "docs(skill): review gains Validation section invoking encoding-validator"
```

### Task 2.5: `commit/SKILL.md` — Validation + Copilot loop launch

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/skills/commit/SKILL.md`

- [ ] **Step 1: Insert Validation section (as above, phase=commit)**

- [ ] **Step 2: Append Copilot loop launch section AFTER the `gh pr create` step**

```markdown
## Post-PR: Copilot review loop

After `gh pr create` succeeds and captures `${PR_NUMBER}`, launch the review loop:

    /mistaber-review-copilot ${PR_NUMBER}

The command will self-schedule subsequent iterations via `ScheduleWakeup` up to 10 times (~20 min total). During each iteration you may be interrupted by `AskUserQuestion` prompts from the triage step — answer them to drive the fix/dismiss/defer flow.

When the loop exits (early on 2-iterations-without-new-comments, or hits the iteration cap), mark the session complete:

    mcp__mistaber__session_update_checkpoint(
      phase="commit",
      status="complete",
      metadata={
        "pr_url": "<PR URL>",
        "copilot_iterations": <N>,
        "copilot_comments_resolved": <M>
      }
    )
```

- [ ] **Step 3: Commit**

```bash
git add marketplace/plugins/mistaber-skills/skills/commit/SKILL.md
git commit -m "docs(skill): commit gains Validation section + /mistaber-review-copilot launch"
```

### Task 2.6: Stage-2 regression checkpoint

- [ ] **Step 1: Run both test suites**

```bash
cd /home/dev/projects/mistaber/dashboard/backend && PYTHONPATH=. pytest tests/ -q 2>&1 | tail -2
cd /home/dev/projects/mistaber/marketplace/plugins/mistaber-skills && pytest tests/ -q 2>&1 | tail -2
```

Expected: same pass counts as end of Stage 1 — these are pure markdown edits; they can't break Python tests.

- [ ] **Step 2: Grep every SKILL.md to confirm all five have the Validation section**

```bash
for f in marketplace/plugins/mistaber-skills/skills/*/SKILL.md; do
  if ! grep -q "encoding-validator" "$f"; then
    echo "MISSING Validation in $f"
  else
    echo "OK $f"
  fi
done
```

Expected: 6 lines starting with `OK` (the five phase skills + `using-mistaber` — actually `using-mistaber` does NOT need one; exclude it). Adjust glob or check per-file if needed.

Actually: `using-mistaber/SKILL.md` is the entrypoint skill; it does NOT need its own Validation section. Only the 5 phase skills need it. Verify with:

```bash
for p in corpus-prep hll-encode validate review commit; do
  if grep -q "encoding-validator" "marketplace/plugins/mistaber-skills/skills/$p/SKILL.md"; then
    echo "OK $p"
  else
    echo "MISSING $p"
  fi
done
```

Expected: 5 lines all `OK`.

Stage 2 is complete.

---

## Stage 3 (PR #3) — mypy Cleanup (Conditional)

Ship only if Task 1.3 surfaced type errors.

### Task 3.1: Catalog surfaced mypy errors

**Files:** (none — verification only; spec catalog)

- [ ] **Step 1: Run mypy, capture output**

```bash
cd /home/dev/projects/mistaber && mypy --config-file pyproject.toml 2>&1 > /tmp/mypy-stage3.log
echo "---"
grep -c "error:" /tmp/mypy-stage3.log || echo 0
```

If 0: Stage 3 is complete (nothing to fix). Commit a note:

```bash
echo "# mypy scope expansion surfaced 0 errors on 2026-04-19 — no Stage-3 fix-up needed" \
  > docs/deployment/mypy-expansion-note.md
git add docs/deployment/mypy-expansion-note.md
git commit -m "docs(mypy): scope expansion surfaced 0 errors"
```

STOP Stage 3.

If >0: continue.

- [ ] **Step 2: Group errors by file**

```bash
grep "error:" /tmp/mypy-stage3.log | awk -F ':' '{print $1}' | sort | uniq -c | sort -rn
```

Record the top files in the Task 3.2 commit message.

### Task 3.2: Fix mypy errors

Apply the minimum-viable fix per error category:

- **`incompatible types`**: add explicit type annotations; use `cast()` only if the type really is dynamic
- **`Name not defined`**: add missing imports; DO NOT add `# type: ignore` without justification
- **`Missing type annotation for X`**: add the annotation
- **`Returning Any`**: narrow the return type with an explicit annotation

For each file touched:
- [ ] Apply fixes
- [ ] Re-run `mypy` scoped to that file to confirm zero errors
- [ ] Run the file's associated test (backend: `pytest dashboard/backend/tests/ -q`, plugin: `pytest marketplace/plugins/mistaber-skills/tests/ -q`) to confirm no regression
- [ ] Commit

Example commit pattern:

```bash
git add <file>
git commit -m "types(<module>): fix mypy errors surfaced by Stage-1 scope expansion"
```

### Task 3.3: Final verification

- [ ] **Step 1: Full mypy pass**

```bash
cd /home/dev/projects/mistaber && mypy --config-file pyproject.toml 2>&1 | tail -3
```

Expected: `Success: no issues found` or equivalent.

- [ ] **Step 2: Both test suites pass**

```bash
cd /home/dev/projects/mistaber/dashboard/backend && PYTHONPATH=. pytest tests/ -q 2>&1 | tail -2
cd /home/dev/projects/mistaber/marketplace/plugins/mistaber-skills && pytest tests/ -q 2>&1 | tail -2
```

Expected: both green.

- [ ] **Step 3: Ruff still clean**

```bash
cd /home/dev/projects/mistaber && ruff check dashboard/backend marketplace/plugins/mistaber-skills mistaber 2>&1 | tail -3
```

Expected: `All checks passed!`

Stage 3 complete.

---

## Self-review

Against the spec at `docs/superpowers/specs/2026-04-19-agent-hardening-design.md`:

**§3 Architecture:** four components (validator subagent T1.4, gate hook T1.5+T1.6, CC auth T1.1+T1.2, Copilot loop T1.7) — all landed.

**§4 Validator subagent:** T1.4 defines it with the exact frontmatter, tools list, and per-phase checklists from the spec.

**§5 Gate hook:** T1.5 implements the hook using the existing plugin's I/O convention (argv[1] + `{"continue", "message"}` stdout). T1.8 covers the 7 test cases.

**§6 CC auth persistence:** T1.1 (volume) + T1.2 (entrypoint).

**§7 Copilot loop:** T1.7 creates the slash command with ScheduleWakeup-based self-scheduling.

**§8 Skills integration:** Stage 2 (T2.1–T2.5) adds Validation sections to the 5 phase skills; T2.5 also wires the Copilot loop launch.

**§9 Bonus hardening:**
- mypy scope expansion: T1.3
- CLAUDE.md Validation Contract section: T1.9
- Branch protection docs: T1.10
- `.env.example` update: **GAP** — the spec mentions this but no task covers it. Adding a micro-task:

### Task 1.12: `.env.example` — note volume persistence

- [ ] **Step 1**: Add a comment above `CLAUDE_TOKEN=` in `.env.example`:

```
# Claude subscription token (from: claude setup-token).
# Set once; Docker deploys cache credentials in the claude-creds volume
# across container rebuilds. Rotating the token here triggers automatic
# re-auth on next deploy via a hash check in entrypoint.sh.
CLAUDE_TOKEN=
```

- [ ] **Step 2**: Commit.

```bash
git add .env.example
git commit -m "docs(env): note claude-creds volume behavior on CLAUDE_TOKEN rotation"
```

Insert this task between T1.10 and T1.11.

**§10 Testing:** T1.8 unit tests hook. Copilot-loop state-file tests: **GAP** — spec has them in §10 but I haven't added a task. Adding:

### Task 1.8b: Unit tests for copilot-loop-state handling

Skipping — the state-file handling lives inside the slash command's prose; there's no Python module to test in isolation. The real validation of the state machine happens at first real Copilot-comment-loop run. Flagged as a follow-up if needed.

**§11 Rollout:** Stages 1/2/3 map to PRs #1/#2/#3.

**§12 Success criteria:** every criterion maps to one or more tasks above.

Coverage looks clean after adding T1.12. No other spec requirements are un-implemented.

**Placeholder scan:** no TBD / TODO in any step. All commands concrete. All commit messages specified.

**Type consistency:** `encoding-validator` appears as subagent name in T1.4, T1.9, and T2.1–T2.5 — consistent. `validator-gate.py` consistent between T1.5, T1.6, T1.8. `/mistaber-review-copilot` consistent. `claude-creds` volume consistent.
