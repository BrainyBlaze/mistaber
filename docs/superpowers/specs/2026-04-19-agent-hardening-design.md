# Agent Pipeline Hardening: Validator Subagent, Hook Gate, CC Auth Persistence, Copilot Review Loop

**Status:** Design approved (2026-04-19). Awaiting implementation plan via `superpowers:writing-plans`.

**Scope:** Four independent components that together harden the encoding pipeline. (1) A `claude-creds` Docker volume + skip-if-valid entrypoint so `claude setup-token` runs only on first boot, token rotation, or auth failure. (2) An `encoding-validator` subagent that produces a `validation-report-<phase>.md` artifact at every phase end. (3) A `validator-gate.py` PreToolUse hook that blocks `session_update_checkpoint(status=pending_review)` unless a valid report exists. (4) A `/mistaber-review-copilot` slash command that self-schedules via `ScheduleWakeup` to process GitHub Copilot review comments after PR creation.

This is a single spec covering all four. They share the same files (SKILL.md, hooks, entrypoint, docker-compose) and the same narrative ("make the agent pipeline hard-gated and self-validating").

---

## 1. Problem

### 1.1 Re-auth ceremony on every deploy

Each `docker compose up --build` runs `claude setup-token "$CLAUDE_TOKEN"` in entrypoint.sh:35, overwriting `/home/app/.claude/.credentials.json` with the same subscription OAuth bearer. The token rarely changes between deploys; the re-auth is pure noise. Failure is silent (`2>/dev/null || echo "Claude auth skipped"`), which can leave a running container where agent sessions mysteriously fail to spawn.

### 1.2 Soft gates between phase transitions

Today's Definition of Done is a mix of hard hook-enforcement (`encoding-guard`, `checkpoint-enforcement`, `phase-gate`) and soft prose checklists in SKILL.md. No mechanism runs the full test suite before an agent marks a phase `pending_review`. No mechanism verifies that a claimed machloket case actually produces cross-world disagreement in the engine. No mechanism verifies that `@encoding_note` decision IDs match entries in the YAML decisions file. The review phase catches some of these by asking humans, but the human reviewer inherits the discovery cost.

### 1.3 No post-PR feedback loop

The commit phase ends at `gh pr create`. GitHub Copilot typically posts review comments 5–15 minutes later, after CI completes. The agent has terminated by then. Humans must manually triage Copilot's feedback, and there's no automation to fix lint-class suggestions or thread-reply with resolution status.

### 1.4 CI/CD exists but scope is narrow

`.github/workflows/ci.yml` runs `ruff`, `ruff format --check`, `mypy`, and `pytest` on PRs. But `[tool.mypy]` in `pyproject.toml` only targets `mistaber/` — the backend and plugin are untyped. And there's no pre-PR "full validation" pass on the branch; CI runs *after* the PR exists, so a broken PR is still a PR.

---

## 2. Goals and non-goals

### Goals

1. Subsequent `docker compose restart` cycles do NOT re-run `claude setup-token` unless `CLAUDE_TOKEN` changed or the cached credentials became invalid.
2. `claude setup-token` failure fails the container startup (exit 1), surfacing as a deploy failure rather than a silently-broken agent.
3. Every phase transition from `in_progress` to `pending_review` requires a valid `validation-report-<phase>.md` artifact produced by the `encoding-validator` subagent.
4. At commit phase, the validator runs the full lint + type + test suite across `mistaber/`, `dashboard/backend/`, and `marketplace/plugins/mistaber-skills/`. Failures block the transition.
5. After PR creation, the agent self-schedules a Copilot-review loop that runs up to 10 iterations across ~20 minutes, processing Copilot comments with user-in-loop triage and validator-re-run on every fix.
6. `mypy` scope expands to cover all three Python trees (may surface existing type errors — addressed in a separate fix-up PR if volume is large).

### Non-goals

- Auto-fixing Copilot suggestions without human triage. Every fix goes through `AskUserQuestion`.
- Cross-session scheduling (e.g., session ends, new agent picks up the review loop). Self-schedule via `ScheduleWakeup` only; loop dies if session terminates.
- Backend API changes. The validator and gate operate on local artifacts; the backend doesn't need to know about validation reports.
- Replacing `ruff check` / `mypy` / `pytest` with alternate tools. Scope stays with the existing tool set.
- Pre-commit hook framework (`.pre-commit-config.yaml`). Same checks already run in CI; local-speed optimization is a separate spec.
- `dashboard-update-tracker` nudge→block upgrade. The validator's DoD checks subsume it.
- Vault-backed credential helper. Over-engineering at current scale.

---

## 3. Architecture

```
┌─────────────────────────────────────────────────────────────┐
│ Claude encoding agent (session container)                   │
│                                                              │
│   Skill (e.g. hll-encode/SKILL.md) reaches end-of-phase ──┐  │
│                                                           ▼  │
│   Agent invokes `encoding-validator` subagent                │
│   with phase=<p> + session_id + siman + seif                 │
│                                                              │
│                                           ┌──────────────────┤
│                                           │ validator subagent│
│                                           │ (read-only)      │
│                                           │                  │
│                                           │ • pulls session  │
│                                           │   state via MCP  │
│                                           │ • greps workspace│
│                                           │ • runs ruff/mypy │
│                                           │   /pytest scoped │
│                                           │   per phase      │
│                                           │ • semantic checks│
│                                           │   (directives,   │
│                                           │    cross-refs,   │
│                                           │    machloket     │
│                                           │    inference)    │
│                                           │ • writes report  │
│                                           │                  │
│                                           │ returns PASS/FAIL│
│                                           └──────────┬───────┘
│                                                      │        │
│   Agent calls mcp__mistaber__session_update_checkpoint       │
│   (phase=<p>, status=pending_review,                         │
│    artifacts={validation-report: "..."})                      │
│                         │                                     │
└─────────────────────────┼─────────────────────────────────────┘
                          ▼
┌─────────────────────────────────────────────────────────────┐
│ validator-gate.py (PreToolUse hook)                         │
│                                                              │
│ intercepts session_update_checkpoint calls:                 │
│   if new_status == pending_review:                          │
│     require artifacts[validation-report-<phase>.md] exists  │
│       in .mistaber-artifacts/                               │
│     validate its frontmatter: passed=true, phase matches    │
│   else: allow (agent self-transitions in_progress, etc.)    │
│                                                              │
│ on failure: block the tool call with explanatory message    │
└─────────────────────────────────────────────────────────────┘

(At commit phase only, after PR creation)
┌─────────────────────────────────────────────────────────────┐
│ /mistaber-review-copilot <pr-num>                           │
│                                                              │
│ Iteration N (up to 10, self-scheduled via ScheduleWakeup):  │
│  1. Load copilot-loop-state.json                            │
│  2. Check bounds (iter count, wall-clock elapsed)           │
│  3. gh pr view --json reviews,comments,reviewThreads        │
│  4. Filter author in {copilot[bot],                         │
│                       github-advanced-security[bot]}        │
│     minus seen_comment_ids                                  │
│  5. For each new comment:                                   │
│      - triage via AskUserQuestion: Fix/Dismiss/Defer/Skip   │
│      - Fix: edit, re-run validator, commit+push, thread-reply│
│  6. Persist state; if continuing → ScheduleWakeup(120s)     │
│                    else → delete state, exit                │
└─────────────────────────────────────────────────────────────┘

(Container boot)
┌─────────────────────────────────────────────────────────────┐
│ docker/entrypoint.sh — skip-if-valid claude auth            │
│                                                              │
│ Volume mount: claude-creds → /home/app/.claude              │
│                                                              │
│ if /home/app/.claude/.credentials.json exists               │
│   AND sha256($CLAUDE_TOKEN) == cat /home/app/.claude/.token-hash│
│   AND `claude auth status` reports "Max account":           │
│   skip setup-token (log: "using cached credentials")        │
│ else:                                                        │
│   run `claude setup-token "$CLAUDE_TOKEN"`                  │
│   on success: write new hash to .token-hash                 │
│   on failure: exit 1 (fail-fast)                            │
└─────────────────────────────────────────────────────────────┘
```

**Responsibilities**

| Component | File | Job |
|---|---|---|
| Validator subagent | `marketplace/plugins/mistaber-skills/agents/encoding-validator.md` | Produce `validation-report-<phase>.md` with `{passed, items[], findings}` |
| Gate hook | `marketplace/plugins/mistaber-skills/hooks/scripts/validator-gate.py` | Block `session_update_checkpoint(status=pending_review)` if report missing/invalid |
| Copilot loop | `marketplace/plugins/mistaber-skills/commands/mistaber-review-copilot.md` | Iteration body: fetch → triage → fix → reply; self-schedule via `ScheduleWakeup` |
| CC auth volume | `docker-compose.yml`, `docker/entrypoint.sh` | `claude-creds` named volume + skip-if-valid startup check |
| Skills integration | 5 SKILL.md files | Add "Validation" section at end of each phase that invokes the subagent |

**Invariants**

1. Only the validator subagent produces `validation-report-<phase>.md`. Main agent never writes this file directly.
2. `validator-gate.py` is the sole enforcement point. No backend check; no other hook duplicates it.
3. The subagent is read-only. It cannot apply fixes; it reports. Main agent is the only writer to source code.
4. The validator runs locally. It uses MCP tools for session state and subprocess for tests. No backend involvement beyond the existing MCP surface.
5. The CC auth volume is the only stateful thing we add to the backend container.

---

## 4. Validator subagent

**File:** `marketplace/plugins/mistaber-skills/agents/encoding-validator.md`

**Frontmatter:**

```yaml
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
```

**Invocation contract.** Main agent invokes via `Agent(subagent_type="encoding-validator", prompt=...)` with the phase, session_id, siman, and seif. Subagent writes exactly one file: `.mistaber-artifacts/validation-report-<phase>.md` with YAML frontmatter:

```yaml
---
phase: hll-encode
session_id: abc-123
generated_at: 2026-04-19T12:34:56Z
validator_version: 1
passed: false
items:
  - key: rules_compile
    required: true
    passed: true
  - key: all_predicates_declared
    required: true
    passed: false
    detail: "3 predicates missing @declare: mixture_has_chalav, is_beheima_chalav_mixture, is_of_chalav_mixture"
  - key: decisions_cross_referenced
    required: true
    passed: false
    detail: "2 rules lack @encoding_note with ED-{siman}-{seif}-NNN id"
findings_summary: |
  5/7 DoD items passed. 2 blockers before pending_review:
  - missing @declare for 3 helpers
  - 2 rules need @encoding_note decision cross-reference
---

# Validation Report — hll-encode

## Context
...

## Findings
...

## Recommended next steps
...
```

**Per-phase checklists** (what the subagent actually runs):

| Phase | Workspace checks | Execution checks | Semantic / inference checks |
|---|---|---|---|
| **corpus-prep** | `encoding-decisions-*.yaml` exists; 4 decision types present; `corpus-report-*.md` exists; ≥5 notes via `get_state` | `log_source_fetch` called ≥once per Sefaria reference used | Each `@encoding_note` in corpus `.hll` has matching decision ID in YAML; complexity + dependencies populated |
| **hll-encode** | ≥1 new `.hll` file under `dsl/corpus/yd_{siman}/`; `@world`, `@rule`, `@makor`, `@madrega` directives present | `python -m mistaber.dsl.build` returns 0; `engine_query` on sample pattern returns non-empty | All new predicates have `@declare`; rule metadata cross-references decision IDs; `metadata.rulesCount` + `metadata.worlds` set |
| **validate** | `scenario_pos_*.hll` + `scenario_neg_*.hll` in `.mistaber-artifacts/tests/`; `test_yd_*.py` exists; ≥4 notes | `pytest .mistaber-artifacts/tests/ -v` PASS; `engine_analyze` on each scenario returns expected atoms; `engine_machloket` confirms disputes where claimed | Every machloket claim has cross-world test coverage; `test_results` + `compile_results` in checkpoint metadata |
| **review** | `review-package-*.md` exists; ≥5 notes; `checklistProgress == complete` in metadata | Each of 4 decision types has `reviewed: true` in YAML | Review checklist all marked resolved |
| **commit** | All 4 prior checkpoints `approved`; archived artifact dir structure matches `mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/` | `ruff check .` PASS; `ruff format --check .` PASS; `mypy mistaber/ dashboard/backend/ marketplace/plugins/mistaber-skills/` PASS; `pytest tests/ dashboard/backend/tests/ marketplace/plugins/mistaber-skills/tests/` all PASS | `commit_hash` + `files_committed` in metadata |

**Failure mode.** If any required item fails, subagent writes `passed: false` with `detail` messages. It does NOT attempt fix. Main agent reads the report, addresses findings, re-invokes the validator.

**Timeout budgets.** corpus-prep / review ≤30s. hll-encode / validate ≤2min (includes DSL build + scenario pytest). commit ≤5min (full tri-suite). Subagent may report `BLOCKED` if budget exceeded; main agent retries with narrower scope or treats as failure.

**Why read-only.** If the validator could auto-fix, there's a chicken-and-egg: who validates the validator's fixes? Clean model: validator = judge, main agent = fixer. Report-rewrite-revalidate cycles converge; self-modifying validators do not.

---

## 5. Gate hook

**File:** `marketplace/plugins/mistaber-skills/hooks/scripts/validator-gate.py`

**Wiring:** PreToolUse hook with matcher `mcp__mistaber__session_update_checkpoint`. The plugin's hook config JSON declares it; the implementation plan (Task 1) will verify the exact syntax used by this plugin.

**Logic.**

```python
#!/usr/bin/env python3
"""PreToolUse hook for mcp__mistaber__session_update_checkpoint.

Blocks the call when the agent is about to mark a checkpoint as
`pending_review` without a valid validation-report-<phase>.md artifact.

The artifact must exist in .mistaber-artifacts/ AND its YAML frontmatter
must declare passed: true AND phase: matching the checkpoint phase.

Other status transitions (in_progress, approved, tests_failed, etc.)
pass through.
"""

import json
import os
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    yaml = None  # fallback parser below


def _load_payload() -> dict:
    return json.load(sys.stdin)


def _deny(reason: str) -> None:
    json.dump({"decision": "block", "reason": reason}, sys.stdout)
    sys.exit(0)


def _allow() -> None:
    json.dump({"decision": "allow"}, sys.stdout)
    sys.exit(0)


def main() -> None:
    payload = _load_payload()
    tool_input = payload.get("tool_input", {}) or {}

    phase = tool_input.get("phase")
    new_status = tool_input.get("status")

    if new_status != "pending_review":
        _allow()  # only gate the one edge

    if not phase:
        _deny("validator-gate: session_update_checkpoint missing 'phase'")

    worktree = os.environ.get("WORKTREE_PATH") or ""
    artifacts_dir = Path(worktree) / ".mistaber-artifacts" if worktree else Path(".mistaber-artifacts")
    report_path = artifacts_dir / f"validation-report-{phase}.md"

    if not report_path.exists():
        _deny(
            f"validator-gate: {report_path} missing. Invoke the encoding-validator "
            f"subagent with phase={phase!r} before marking this checkpoint pending_review."
        )

    text = report_path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        _deny(f"validator-gate: {report_path} missing YAML frontmatter")

    end = text.find("\n---", 4)
    if end == -1:
        _deny(f"validator-gate: {report_path} frontmatter not terminated with ---")

    frontmatter_raw = text[4:end]
    if yaml is not None:
        try:
            meta = yaml.safe_load(frontmatter_raw) or {}
        except yaml.YAMLError as e:
            _deny(f"validator-gate: cannot parse frontmatter in {report_path}: {e}")
    else:
        meta = {}
        for line in frontmatter_raw.splitlines():
            if ":" in line:
                k, _, v = line.partition(":")
                meta[k.strip()] = v.strip().strip('"').strip("'")

    if meta.get("phase") != phase:
        _deny(
            f"validator-gate: {report_path} reports phase={meta.get('phase')!r} "
            f"but transition is for phase={phase!r}."
        )

    passed = meta.get("passed")
    if passed not in (True, "true", "True"):
        _deny(
            f"validator-gate: {report_path} reports passed={passed!r}. "
            f"Address findings_summary and re-run validator."
        )

    _allow()


if __name__ == "__main__":
    main()
```

**Design choices**

1. **Only blocks the `→ pending_review` edge.** `in_progress`, `approved` (human via dashboard), `tests_failed` pass through.
2. **Reads from workspace, not session API.** The artifact file is the source of truth; backend knows nothing.
3. **Graceful `yaml` fallback.** Tiny hand-parser for the two keys we need if PyYAML is unavailable.
4. **Actionable block messages.** Every denial explains the next step.
5. **Exit code 0 always.** Decision lives in JSON response; non-zero exit reserved for framework errors.

---

## 6. CC auth persistence

**docker-compose.yml change.** Named volume:

```yaml
services:
  backend:
    # ...existing...
    volumes:
      - worktrees:/app/.worktrees
      - claude-creds:/home/app/.claude       # NEW

volumes:
  worktrees:
  claude-creds:                              # NEW
```

**docker/entrypoint.sh change.** Replace the `CLAUDE_TOKEN` block (currently lines 33–36):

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

**Behavior matrix**

| Scenario | `.credentials.json` | Hash match? | `claude auth status` | Action |
|---|---|---|---|---|
| Fresh container, empty volume | no | — | — | Run `setup-token`, write hash |
| Normal redeploy (same token) | yes | yes | ok | Skip, log "using cached" |
| Token rotated (`gh secret set`) | yes | no | — | Run `setup-token`, overwrite hash |
| Token expired in-place | yes | yes | fail | Run `setup-token`, new hash |
| `CLAUDE_TOKEN` empty | — | — | — | Whole block skipped (current behavior) |
| `setup-token` fails | — | — | — | Exit 1 — deploy marked failed |

**Key changes from current behavior**

1. Fail-fast on auth failure (current code silently continues).
2. No re-auth on every boot on the happy path.
3. Token hash file auto-detects rotation.

**Volume lifecycle.** First start: volume empty; populated by `setup-token`. Subsequent starts: volume persists; skip-if-valid runs. `docker compose down -v` or volume delete: reverts to first-start behavior.

---

## 7. Copilot review loop

**File:** `marketplace/plugins/mistaber-skills/commands/mistaber-review-copilot.md`

**Frontmatter:**

```yaml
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
```

**Body (one iteration's prose):**

```
Argument $1 is the PR number. If not provided, read it from
.mistaber-artifacts/copilot-loop-state.json.

## Step 1 — Bounds check

Load .mistaber-artifacts/copilot-loop-state.json if present. Shape:
  { pr: <n>, started_at: <iso>, iteration: <int>,
    seen_comment_ids: [<int>...], last_had_new: <iso> | null }

If missing: initialize (iteration=0, seen=[], started_at=now).

If iteration >= 10 OR (now - started_at) >= 1200s:
  Print "Copilot review window closed (N iter, M min). Exiting."
  Delete state file. RETURN without ScheduleWakeup.

## Step 2 — Fetch new comments

Run: gh pr view $PR --json reviews,comments,reviewThreads

Collect comments authored by copilot[bot] or github-advanced-security[bot]
whose id is NOT in seen_comment_ids.

If no new:
  iteration += 1
  Print "Iter N: no new comments."
  If 2 consecutive iterations had none: exit early (delete state, no
    ScheduleWakeup).
  Else: jump to Step 5.

## Step 3 — Triage each new comment

For each new comment:
  - Read body + code context (path + position).
  - Categorize: LINT | TYPE | LOGIC | STYLE | SECURITY | QUESTION.
  - AskUserQuestion with 4 options: Fix / Dismiss / Defer / Skip.

## Step 4 — Apply action

Fix:
  - Edit file(s) per suggestion.
  - Agent(subagent_type="encoding-validator", prompt="phase=commit, scope=pre-pr, session_id=...")
  - If validator PASS: git add, commit, git push to PR branch.
  - If FAIL: report to user, leave comment unseen.
  - gh api repos/{owner}/{repo}/pulls/$PR/comments/{id}/replies -f body="Resolved in <sha>."

Dismiss:
  - gh api ... -f body="Not fixing — <reason>."
  - Mark seen.

Defer:
  - mcp__mistaber__session_add_note(phase=commit, note="Deferred Copilot #{id}")
  - Mark seen.

Skip:
  - Do NOT mark seen. Re-triage next iteration.

## Step 5 — Persist state + decide continue

Update copilot-loop-state.json:
  iteration += 1
  seen_comment_ids += <ids just processed>
  last_had_new = now (if any new comments this iter)

If bounds exceeded OR 2 consecutive iterations with no new comments:
  Delete state file. RETURN without ScheduleWakeup.

Otherwise:
  ScheduleWakeup(
    delaySeconds=120,
    prompt="/mistaber-review-copilot <pr>",
    reason="copilot-review iter <N+1>/10"
  )
  RETURN. Platform wakes session in 2 min.
```

**Entry at the end of the commit skill:**

```
After gh pr create succeeds and captures ${PR_NUMBER}:

Invoke the first iteration:
  /mistaber-review-copilot ${PR_NUMBER}

The command self-schedules iterations via ScheduleWakeup. While each
iteration runs, you may be interrupted by AskUserQuestion prompts —
answer them to drive resolution.

When the loop exits, call:
  mcp__mistaber__session_update_checkpoint(
    phase=commit, status=complete,
    metadata={pr_url, copilot_iterations, copilot_comments_resolved})
```

**Why `ScheduleWakeup` specifically**

| Primitive | Fit |
|---|---|
| `ScheduleWakeup` | Agent-initiated, same session, bounded — perfect |
| `/loop <interval>` | User-typed; agent can't self-invoke slash commands |
| `CronCreate` | Remote agent triggers, cross-session — overkill |
| `Monitor` | Streams stdout from long process — wrong primitive |

---

## 8. Skills integration

Each of the 5 SKILL.md files gains a **Validation** section at the end, before the checkpoint transition instruction:

```markdown
## Validation (hard gate)

Before calling `mcp__mistaber__session_update_checkpoint(phase=<p>,
status="pending_review", ...)`, invoke the encoding-validator subagent:

    Agent(
      subagent_type="encoding-validator",
      prompt="Validate phase=<p> for session=${SESSION_ID}, siman=<N>, seif=<M>"
    )

The subagent writes .mistaber-artifacts/validation-report-<p>.md.

If passed=true in the report's frontmatter: proceed with the checkpoint
transition. The validator-gate.py hook will verify the artifact exists
and has passed=true before allowing session_update_checkpoint to go
through.

If passed=false: read the findings_summary, address every failing item,
re-invoke the validator. Do NOT attempt to bypass this gate — the hook
will reject the transition with the specific failure detail.
```

**Commit skill additional step** (after PR creation): invoke `/mistaber-review-copilot ${PR_NUMBER}` to start the review loop.

---

## 9. Bonus hardening

### In scope

| Item | Where |
|---|---|
| Expand `mypy` scope to `dashboard/backend/` + `marketplace/plugins/mistaber-skills/` | `pyproject.toml` `[tool.mypy]` — add explicit paths. May surface existing type errors; fix-up in PR #3. |
| Add CLAUDE.md "Validation Contract" section | ~40 lines describing validator subagent, when to invoke, failure handling. |
| Branch protection documentation | New `docs/deployment/branch-protection.md` listing required CI job names for main branch. |
| `.env.example` update | Note that `/home/app/.claude` is volume-persisted in Docker; `CLAUDE_TOKEN` rotation triggers automatic re-auth. |

### Deferred

- `.pre-commit-config.yaml` — same checks run in CI; no new net coverage.
- `@pytest.mark.slow` segregation — current suite ~60s; not a hot path.
- `dashboard-update-tracker` nudge→block upgrade — overlaps validator DoD checks.
- Session-spawn pre-flight `engine_health` — orthogonal.

---

## 10. Testing strategy

| Layer | What | Location |
|---|---|---|
| Unit | `validator-gate.py` — mocked stdin payloads: transition→pending_review with/without artifact, passed=true/false, phase mismatch, malformed frontmatter | `marketplace/plugins/mistaber-skills/tests/test_validator_gate.py` |
| Unit | Entrypoint skip-if-valid — disposable container test, stub `claude auth status`, verify hash-match branches + fail-fast | `docker/tests/test_entrypoint_auth.sh` (simple shell runner) |
| Integration | Validator subagent round-trip — prepare known-good session artifacts, invoke, verify report shape and `passed: true` | `marketplace/plugins/mistaber-skills/tests/test_validator_subagent_integration.py` (marked slow) |
| Integration | Copilot loop state file — simulate 3 iterations with seeded "Copilot comments," verify state transitions + early-exit-on-stability | `marketplace/plugins/mistaber-skills/tests/test_copilot_loop.py` |
| Regression | Existing 206 tests still pass | already in place |
| E2E | Docker validation — build, boot, restart, verify cached-creds log line, verify no `setup-token` noise on consecutive starts | Manual per §rollout |

---

## 11. Rollout — 3 PRs

### PR #1 — Infrastructure landing

Validator subagent + validator-gate hook + CC auth volume in docker-compose + entrypoint skip-if-valid + expanded mypy scope + CLAUDE.md Validation section + `/mistaber-review-copilot` slash command + tests.

**Skills are NOT yet updated to invoke the validator.** Nothing breaks because nothing calls the new validator yet. Safe to ship and soak.

### PR #2 — Skills integration

Each of the 5 SKILL.md files gains a Validation section. The commit skill also launches the Copilot review loop. Once PR #2 lands, the next encoding session exercises the full pipeline end-to-end.

### PR #3 — mypy cleanup (conditional)

Separate PR to fix type errors surfaced by expanding mypy scope. Skipped if expansion is clean.

---

## 12. Success criteria

- [ ] `claude setup-token` does NOT run on consecutive `docker compose restart` cycles unless `CLAUDE_TOKEN` changed or creds expired.
- [ ] `/home/app/.claude` persists across container rebuilds via `claude-creds` volume.
- [ ] Agent cannot mark any checkpoint `→ pending_review` without a valid `validation-report-<phase>.md` artifact in `.mistaber-artifacts/`.
- [ ] Validator-gate hook returns `{"decision":"block", "reason":"..."}` with actionable text when the artifact is missing or fails checks.
- [ ] Validator subagent runs the full `ruff + mypy + pytest` matrix at commit phase; failures block the commit checkpoint transition.
- [ ] Copilot review loop launches automatically after PR creation via `/mistaber-review-copilot <pr>`; self-schedules up to 10 iterations via `ScheduleWakeup`; exits early on 2-iterations-without-new-comments.
- [ ] Each Copilot-fix triggers a fresh validator subagent run; failed validation blocks the push.
- [ ] mypy passes on `mistaber/` + `dashboard/backend/` + `marketplace/plugins/mistaber-skills/` (after PR #3 fix-up if needed).
- [ ] Full docker-based validation: container boots, entrypoint logs "using cached credentials" on second start, no `setup-token` noise.

---

## 13. Open questions / future work

- **Validator budget adjustments.** If commit-phase full suite exceeds 5 min on real hardware, segregate slow tests behind `@pytest.mark.slow` and run only at commit phase.
- **Dashboard widget.** The `validation-report-<phase>.md` files are artifacts; dashboard already renders artifacts. A dedicated widget that parses frontmatter into a live checklist is a future enhancement.
- **Copilot auto-fix allowlist.** Current design requires human triage on every comment. A future iteration could allowlist lint-only / docstring-only categories for auto-fix.
- **Multi-session Copilot loop.** Current loop dies if the session terminates. A future design could migrate to `CronCreate` for cross-session durability, at the cost of a much bigger surface.
