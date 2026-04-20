# Session Health & Lossless Redeploy: Design

**Status:** Design approved (2026-04-20). Awaiting implementation plan via `superpowers:writing-plans`.

**Scope:** Make session reconciliation lossless by construction. Add principled health surfacing so broken sessions are explicit in the UI. Make session delete atomic via soft-delete + idempotent background cleanup. Serialize concurrent git operations on the same session. Plus: branch TTL reaper, git-operation audit log, and merge retry/backoff — the Explorer-4 gaps folded into one coherent design.

This is a single spec covering the 3.1 loss bug and the highest-impact 3.2 pipeline hardening.

---

## 1. Problem

### 1.1 The specific loss bug (user-reported)

After system redeploy, sessions end up either:
- **Erased from the DB** — `cleanup_orphaned_sessions()` at `dashboard/backend/app/main.py:399-405` hard-deletes completed sessions whose worktree is missing and whose branch is not on origin.
- **Visible in UI but broken** — same function at lines 407-413 marks active sessions as `status=error` but leaves `worktree_path` pointing at a nonexistent directory. The UI renders them normally; the terminal WebSocket fails with code 4010; users can't resume them.

Root-cause chain:

1. `.github/workflows/deploy.yml:79-83` pre-deploy drain runs `git push ... --force-with-lease 2>/dev/null || echo "WARNING"`. **Any push failure is silently swallowed.**
2. `docker compose up --build` destroys old containers before the branch reaches remote.
3. `docker/entrypoint.sh:98-124` `restore_worktrees()` finds no `origin/session/*` ref, logs a WARNING, continues.
4. FastAPI `cleanup_orphaned_sessions` at startup calls `restore_worktree_from_remote` at `git_service.py:408-455`; `git rev-parse origin/<branch>` fails because the branch was never pushed.
5. Completed sessions deleted; active sessions marked error. Either way, user loses continuity.

### 1.2 Adjacent pipeline issues (Explorer-4 findings)

- **`delete_session` is not atomic** — partial failures between PTY detach, worktree removal, remote branch delete, and DB row delete leave inconsistent state.
- **No health signal in GraphQL** — UI sees `worktree_path` directly and must guess whether the session is accessible. No principled "this session is broken" state.
- **No concurrency control** on git operations — simultaneous create/sync/delete for the same session race against each other.
- **Terminal WebSocket silently falls back to `/app`** (`main.py:344-346`) when worktree is missing, with a `WORKTREE_MISSING=1` env var and no user notification.
- **`finalize-commit.py` is not transactional** — mid-script failures leave the worktree dirty/half-staged.
- **`merge_branch_into_main` fails hard** on `git push origin main` rejection from remote-advance races.
- **No audit trail** for session-scoped git operations; debugging post-incident is hard.
- **Merged session branches grow unbounded** — by design (kept for audit), but no archival or bounded retention.

---

## 2. Goals and non-goals

### Goals

1. **Lossless redeploy by construction.** After this spec ships, no code path can hard-delete a session whose branch could in principle be recovered.
2. Pre-deploy drain **fails loud** — if any session branch can't be pushed, the CI job aborts with a clear error and a tarball backup of the local branch state.
3. Startup `restore_worktrees` **fails loud** if `git fetch origin` fails — no silent partial-remote-view ever again.
4. **Reconciliation never calls `db.delete()`.** Soft-delete via `deleted_at` + `deletion_reason` is the only path rows leave active visibility.
5. **GraphQL `Session` gains `health` enum + `health_detail`** so the UI can render principled per-state UX.
6. **`delete_session` becomes two-phase** — soft-delete sync (returns success in ≤200ms); idempotent background worker retries physical cleanup with backoff.
7. **Per-session `asyncio.Lock`** serializes concurrent git operations on the same session_id.
8. **Terminal WebSocket pre-flight** — no silent fallback to `/app`; user sees a modal with a Restore affordance when the worktree is missing.
9. **`finalize-commit.py` rolls back on exception** via a git-stash transaction wrapper.
10. **`merge_branch_into_main` retries** up to 3 times with exponential backoff + rebase-on-main fallback when remote advances during the merge window.
11. **Branch TTL reaper** archives and deletes fully-merged `session/*` branches whose sessions have been deleted for ≥180 days.
12. **`git_operations_log`** records every public `git_service` call for audit/debugging.

### Non-goals

- Multi-container distributed locking. Backend is single-instance today; per-session in-process `asyncio.Lock` is sufficient. A file lock via `flock` is added at the `entrypoint.sh` level as defense-in-depth, but Postgres advisory locks / distributed coordination is explicitly deferred.
- Auto-resolution of genuine merge conflicts. Conflicts raise and are left for human resolution; only remote-advance races get auto-retry.
- Observability stack integration (Prometheus/Grafana). `git_operations_log` lives in the application DB; future work can export.
- A full frontend redesign. UI changes are confined to the session list, session detail banner, and terminal modal.

---

## 3. Architecture

### 3.1 Core invariant

> *For every row in the `sessions` table, either: (a) `deleted_at IS NOT NULL`, OR (b) the session is recoverable — either its worktree exists on disk, or its branch exists on origin, or both. Reconciliation moves sessions toward this invariant; it never violates it by hard-deleting.*

### 3.2 Diagram

```
                    ┌─────────────────────────────────────────┐
                    │  GraphQL API (backend)                  │
                    │  • sessions(include_deleted=false)       │
                    │  • createSession / deleteSession         │
                    │  • syncSession (restore on demand)       │
                    │  • Session.health, health_detail         │
                    └──────────────┬──────────────────────────┘
                                   │ all paths acquire
                                   ▼
                    ┌─────────────────────────────────────────┐
                    │  git_service (per-session asyncio.Lock) │
                    │  + @audit_git_op decorator per public fn │
                    │  + merge retry with backoff              │
                    └──────────────┬──────────────────────────┘
                                   │
                  ┌────────────────┼────────────────┐
                  ▼                ▼                ▼
          ┌──────────────┐ ┌──────────────┐ ┌────────────────┐
          │ local .git   │ │ .worktrees/  │ │ origin remote  │
          │ + branches   │ │ /sessions/   │ │ session/*      │
          └──────────────┘ └──────────────┘ └────────────────┘
                                ▲                    ▲
                                │                    │
┌──────────────────────────────┼────────────────────┼────────────────┐
│ CI deploy.yml                │                    │                │
│  1. drain: push all session/*│───fail──┐           │                │
│     branches w/ retries      │         │           │                │
│  2. on ANY failure: tar      │         ▼           │                │
│     worktree + refs to       │    abort deploy    │                │
│     /opt/mistaber/drain-     │    (no teardown)   │                │
│     backups/YYYYMMDD/        │                    │                │
└──────────────────────────────┘                    │                │
                                                    │                │
┌──────────────────────────────────────────────────┼────────────────┤
│ entrypoint.sh on boot                            │                │
│  1. flock on /app/.worktrees/.locks/startup.lock │                │
│  2. git fetch --prune origin (FATAL on failure)  │───────────────┤
│  3. restore_worktrees: add only missing dirs     │                │
│  4. release lock                                 │                │
└──────────────────────────────────────────────────┘                │
                                                                     │
┌────────────────────────────────────────────────────────────────────┤
│ FastAPI startup: cleanup_orphaned_sessions                         │
│   never calls db.delete. computes health, sets flags.              │
│   missing_both → sets deleted_at (soft-delete) + deletion_reason   │
│                                                                    │
│ FastAPI startup: resume_pending_cleanups                           │
│   enqueue cleanup worker for any soft-deleted row whose physical   │
│   resources might still exist (crash resumption).                  │
│                                                                    │
│ FastAPI startup: reap_stale_branches (fire-and-forget)             │
│   archive + delete branches whose sessions have been deleted ≥180d │
└────────────────────────────────────────────────────────────────────┘
```

### 3.3 DB migration

```sql
ALTER TABLE sessions
  ADD COLUMN deleted_at          TIMESTAMPTZ NULL,
  ADD COLUMN deletion_reason     TEXT NULL,
  ADD COLUMN last_health_check   TIMESTAMPTZ NULL,
  ADD COLUMN health              VARCHAR(32) NOT NULL DEFAULT 'healthy';

CREATE INDEX ix_sessions_active ON sessions (deleted_at, health)
  WHERE deleted_at IS NULL;

CREATE TABLE git_operations_log (
  id           SERIAL PRIMARY KEY,
  session_id   VARCHAR(36) REFERENCES sessions(id) ON DELETE SET NULL,
  operation    VARCHAR(64) NOT NULL,
  outcome      VARCHAR(16) NOT NULL,
  branch_name  VARCHAR(255),
  duration_ms  INTEGER,
  error        TEXT,
  created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX ix_git_operations_log_session
  ON git_operations_log (session_id, created_at DESC);
```

### 3.4 Health enum

| Value | Meaning | UI treatment |
|---|---|---|
| `healthy` | worktree exists, branch matches remote | default |
| `stale` | worktree exists but behind remote | yellow / "Sync" button highlighted |
| `missing_worktree` | worktree gone; branch on remote | yellow / "Restore from remote" one-click |
| `missing_branch` | worktree intact; remote branch gone | yellow / "Push local" or "Archive" |
| `unrecoverable` | neither worktree nor branch; `deleted_at` set | red / grayed out |
| `deleted` | `deleted_at IS NOT NULL` | filtered out by default |

### 3.5 Concurrency primitives

```python
# app/services/git_service.py — module-level
from collections import defaultdict
from contextlib import asynccontextmanager
import asyncio

_session_locks: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)

@asynccontextmanager
async def _with_session_lock(session_id: str):
    async with _session_locks[session_id]:
        yield
```

Every public `git_service` function accepting a `session_id` enters this lock first.

Entrypoint-level file lock via `flock` on `/app/.worktrees/.locks/startup.lock` prevents multi-container restore races (defense-in-depth; current deploy is single-instance).

---

## 4. Lossless redeploy mechanics

### 4.1 Drain step in `.github/workflows/deploy.yml`

Replace the current Pre-deploy drain block (lines 63–91) with retry+backoff+tar+abort semantics. 3 retries per branch (2s, 4s, 6s backoff). On any final failure: `tar -czf /opt/mistaber/drain-backups/<ts>/<branch>.tar.gz` of the worktree + record the branch SHA in a manifest, then `exit 1`. Deploy stops; containers NOT torn down.

### 4.2 `docker/entrypoint.sh` startup

Wrap `restore_worktrees()` in `flock`. Change `git fetch origin` to `git fetch --prune origin` and make **failure fatal** (previously silent skip). Per-branch `worktree add` failures remain non-fatal (caught later by startup cleanup).

### 4.3 `cleanup_orphaned_sessions`

Rewritten to compute `health` + set `deleted_at` on unrecoverable cases. Never calls `db.delete()`. Full pseudocode in Section 2.3 of the brainstorming record.

| Previous behavior | New |
|---|---|
| `status=completed` + no worktree + no remote → **`db.delete`** | `health=unrecoverable` + soft-delete |
| else missing worktree → `status=error` | `health=missing_worktree` + detail message; stays active |
| No explicit `missing_branch` state | new enum value |
| `error_message` populated only on generic error | `health_detail` populated on every non-healthy state |

---

## 5. Session health in GraphQL + UI

### 5.1 GraphQL schema

`Session` type gains: `health: HealthState`, `health_detail: Optional[str]`, `last_health_check: Optional[datetime]`, `deleted_at: Optional[datetime]`, `deletion_reason: Optional[str]`.

Sessions-list resolver filters `deleted_at IS NULL` by default. Admin-only resolver `deleted_sessions` + mutation `restore_deleted_session` for audit/recovery.

### 5.2 Live health refresh

Computing health on every query is too expensive (git + filesystem). Strategy: **trust the stored `health` value; refresh only if stale (>60s old) OR if the caller passes `refresh_health: true`**.

```python
@strawberry.field
async def session(self, info, id: str, refresh_health: bool = False) -> Session:
    sess = await load_session(id)
    age = datetime.now(timezone.utc) - (sess.last_health_check or EPOCH)
    if refresh_health or age > timedelta(seconds=60):
        await refresh_session_health(sess)
    return sess
```

### 5.3 Frontend per-state UX

Session list rows render per-health icon + affordance (see §3.4 table). Session detail view shows a banner when `health != HEALTHY` with a one-click recovery action.

### 5.4 Terminal WebSocket pre-flight

Replace silent fallback (`main.py:344-346`) with:

```python
if not session.worktree_path or not os.path.isdir(session.worktree_path):
    await websocket.accept()
    await websocket.send_text(json.dumps({
        "type": "error",
        "code": "worktree_missing",
        "detail": session.health_detail or "worktree not accessible",
        "restore_available": session.health == "missing_worktree",
    }))
    await websocket.close(code=4011, reason="worktree missing")
    return
```

Frontend terminal component listens for `{"type": "error"}` before PTY data and renders a modal with a Restore button.

---

## 6. Two-phase delete + cleanup worker + `finalize-commit.py` transaction

### 6.1 `delete_session` mutation

Sync side: set `deleted_at`, `deletion_reason`, `health=deleted`; commit; enqueue background cleanup; return success. Returns in ≤200ms regardless of physical-cleanup outcome.

### 6.2 Idempotent cleanup worker

New module `app/services/session_cleanup.py`. `_cleanup_session_resources(session_id, ...)`: up to 10 retries with exponential backoff (60s → 120s → 240s → ... capped at 600s). Each retry is idempotent (skips if resource already gone). Wrapped in `_with_session_lock`. On exhaustion: appends reason to `deletion_reason` and logs an ERROR for admin intervention. Startup `resume_pending_cleanups` re-enqueues any deleted-but-not-fully-cleaned rows.

### 6.3 `finalize-commit.py` transaction

New `git_worktree_transaction(worktree_path)` context manager in `marketplace/plugins/mistaber-skills/skills/commit/scripts/finalize-commit.py`. Uses `git stash push -u` on entry to checkpoint index + untracked state; on exception, `git reset --hard <pre_head> && git stash pop` restores. On success, drops the stash.

---

## 7. Branch TTL reaper + audit log + merge retry

### 7.1 Branch reaper

`app/services/branch_reaper.py`. TTL 180 days. Reapable when: no active or <180-day-deleted session references the branch AND (branch is merged into main OR has no commits unique to it). On reap: tar the ref's tree to `/opt/mistaber/branch-archive/YYYY/MM/DD/<safe_branch>.tar.gz`, delete local and remote. Invoked from FastAPI startup as a fire-and-forget task (one pass per container boot).

### 7.2 `@audit_git_op` decorator

Applied to every public `git_service` function. Emits a `git_operations_log` row on entry+exit with `operation`, `outcome`, `session_id`, `branch_name`, `duration_ms`, `error`. Admin GraphQL resolver `session_git_audit(session_id)` exposes the log.

### 7.3 `merge_branch_into_main` retry

Up to 3 merge+push attempts. Each attempt refetches main, re-merges, re-pushes. On remote-advance rejection: exponential backoff (2s → 4s → 8s), retry. On genuine merge conflict: raise `MergeConflictError` (no silent auto-resolution). On exhaustion: raise `MergePushExhaustedError`.

---

## 8. Testing strategy

See §Section 6 of brainstorming record for the full test matrix. Summary:

- 8 unit test files covering migrations, cleanup, locks, audit decorator, merge retry, reaper, transactions, health resolver
- 3 integration test files: lossless redeploy simulation, health field on GraphQL, two-phase delete observability
- 2 shell tests: drain retry fixture, entrypoint flock+fetch failure
- Baseline: existing 150 backend + 63 plugin tests continue to pass; mypy + ruff clean

---

## 9. Rollout — 4 PRs

### PR #1 — Foundation (low risk)

Alembic migration (4 new columns + `git_operations_log`). `_with_session_lock` primitive + `@audit_git_op` decorator (not yet applied). `HealthState` enum defined. **No behavior change.** Ships independently.

### PR #2 — Lossless redeploy

deploy.yml drain rewrite. entrypoint.sh flock + fatal fetch. cleanup_orphaned_sessions rewritten for soft-delete. Shell test fixtures. **First user-visible change:** deploys may now fail loudly. Soak in production before PR #3.

### PR #3 — UI + two-phase delete + finalize-commit transaction

GraphQL Session type additions + sessions filter + admin routes. Frontend per-state UX + Restore affordances + terminal modal. delete_session two-phase. session_cleanup.py worker. finalize-commit.py transaction wrapper. **Largest PR.**

### PR #4 — Reaper + audit log wiring + merge retry

Apply `@audit_git_op` to existing `git_service` functions. `branch_reaper.py` + startup hook. `merge_branch_into_main` retry/backoff. Admin `session_git_audit` GraphQL field. Lowest-risk polish PR.

---

## 10. Success criteria

- [ ] Pre-deploy drain push failure aborts CI with a clear error + tarball backup; containers are never torn down while local-only session branches exist.
- [ ] `docker compose restart` with a healthy deploy does not re-run `claude setup-token` (regression from prior scope).
- [ ] `restore_worktrees` fatally exits if `git fetch origin` fails — no silent skip.
- [ ] `cleanup_orphaned_sessions` never calls `db.delete()`. Every row with `deleted_at IS NULL` maps to a recoverable session.
- [ ] GraphQL `Session.health` returns the correct enum for every observable state (6 fixtures cover all states).
- [ ] Session list in the frontend hides `deleted_at IS NOT NULL` rows by default; admin route exists.
- [ ] Terminal WebSocket does NOT silently fall back to `/app` when worktree is missing; returns structured error and closes with 4011.
- [ ] `delete_session` mutation returns success in ≤200ms regardless of physical-cleanup state; background worker retries up to 10 times with backoff.
- [ ] Concurrent `create + sync + delete` on the same `session_id` serialize cleanly (no corruption).
- [ ] `git_operations_log` has one row per public `git_service` call; admin can query per session.
- [ ] `finalize-commit.py` leaves the worktree pristine on any mid-script exception.
- [ ] `merge_branch_into_main` survives 3 remote-advances during a single merge window.
- [ ] `reap_stale_branches` never touches a branch referenced by an active or <180-day-deleted session.
- [ ] Full test suite: 150 backend + 63 plugin + N new tests all pass; ruff + mypy clean.
- [ ] Docker validation: build + boot + simulate worktree loss out-of-band + confirm `Session.health` returns `MISSING_WORKTREE` + Restore button works end-to-end.

---

## 11. Open questions / future work

- **Multi-container locking.** Current design uses in-process `asyncio.Lock` + `flock` at entrypoint. If we ever run >1 backend replica, per-session coordination needs Postgres advisory locks (or similar). Deferred with a known-limitation note.
- **Observability.** `git_operations_log` + `session.health` are useful signals; adding a Prometheus exporter or Grafana dashboard for reconciliation outcomes is future work.
- **Automated failure drill.** Periodic chaos-test that simulates a drain failure + verifies end-to-end recovery. Deferred; success criteria test coverage is the substitute for now.
- **Branch reaper TTL per-user.** Current 180-day TTL is global. A per-user configurable TTL (e.g. for users who archive more aggressively) would require a new config mechanism. Deferred.
- **Session resumer UX improvements.** The Restore affordance kicks off `syncSession`; long-running restores (large repos, slow network) could benefit from a progress indicator. Current UX shows a spinner. Deferred.
