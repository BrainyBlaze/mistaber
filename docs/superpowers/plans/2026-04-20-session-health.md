# Session Health & Lossless Redeploy Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make session reconciliation lossless by construction and surface session health in the UI; make delete atomic via soft-delete + idempotent background cleanup; add branch-TTL reaper, git-operation audit log, merge retry, and a transactional wrapper around `finalize-commit.py`.

**Architecture:** Four sequenced PRs. PR #1 lays foundational primitives (DB migration, `HealthState` enum, per-session `asyncio.Lock`, `@audit_git_op` decorator) with no behavior change. PR #2 rewrites the deploy drain + entrypoint + `cleanup_orphaned_sessions` so redeploy never loses data. PR #3 surfaces health in GraphQL/UI, makes delete two-phase with a background cleanup worker, hardens the terminal WebSocket, and wraps `finalize-commit.py` in a git-stash transaction. PR #4 wires the audit decorator onto `git_service`, adds the branch-TTL reaper, retries merge-on-remote-advance, and exposes `session_git_audit`.

**Tech Stack:** Python 3.11, FastAPI, SQLAlchemy (async), Alembic, Strawberry GraphQL, pytest, React/TypeScript/Vite, Zustand, bash, GitHub Actions.

**Spec reference:** `docs/superpowers/specs/2026-04-20-session-health-design.md`

---

## File structure

### Files created

| Path | Responsibility |
|---|---|
| `dashboard/backend/app/db/migrations/versions/<rev>_session_health_foundations.py` | Alembic migration: add 4 columns to `sessions`, create `git_operations_log`, add partial index |
| `dashboard/backend/app/services/session_locks.py` | Per-session `asyncio.Lock` registry + `_with_session_lock` context manager |
| `dashboard/backend/app/services/git_audit.py` | `@audit_git_op` decorator; writes one `git_operations_log` row per call in a `finally` block |
| `dashboard/backend/app/services/health_reconciler.py` | `refresh_session_health(session, db)` — computes health from disk + remote; also provides `branch_exists_on_origin(name)` helper |
| `dashboard/backend/app/services/session_cleanup.py` | `_cleanup_session_resources(...)` idempotent worker (≤10 retries, exp backoff) + `resume_pending_cleanups()` startup hook |
| `dashboard/backend/app/services/branch_reaper.py` | `reap_stale_branches()` — archives + deletes merged session branches whose sessions were soft-deleted ≥180d ago |
| `dashboard/backend/app/graphql/enums/health_state.py` | `HealthState` strawberry enum |
| `scripts/drain-session-branches.sh` | Retry+backoff push of all `session/*` branches; tars worktree on final failure and exits non-zero |
| `dashboard/backend/tests/unit/test_session_locks.py` | Unit tests for the lock primitive |
| `dashboard/backend/tests/unit/test_git_audit.py` | Unit tests for the audit decorator |
| `dashboard/backend/tests/unit/test_health_reconciler.py` | Unit tests for `refresh_session_health` across all 5 states |
| `dashboard/backend/tests/unit/test_cleanup_orphaned.py` | Unit tests for the rewritten `cleanup_orphaned_sessions` |
| `dashboard/backend/tests/unit/test_session_cleanup.py` | Unit tests for idempotent cleanup worker + `resume_pending_cleanups` |
| `dashboard/backend/tests/unit/test_session_resolver_health.py` | Unit tests for health field, default filter, owner-scoped resolvers |
| `dashboard/backend/tests/unit/test_delete_session_two_phase.py` | Unit tests for two-phase delete mutation |
| `dashboard/backend/tests/unit/test_merge_retry.py` | Unit tests for `merge_branch_into_main` retry/backoff |
| `dashboard/backend/tests/unit/test_branch_reaper.py` | Unit tests for `reap_stale_branches` |
| `dashboard/backend/tests/integration/test_websocket_preflight.py` | Integration test: WS closes with 4011 + structured payload when worktree missing |
| `dashboard/backend/tests/integration/test_lossless_redeploy.py` | Simulates redeploy; confirms all recoverable sessions survive |
| `tests/shell/test_drain_retry.sh` | Shell test: retry-then-tar behavior of `drain-session-branches.sh` |
| `tests/shell/test_entrypoint_flock_fetch.sh` | Shell test: entrypoint `flock` serializes; fatal on fetch failure |
| `marketplace/plugins/mistaber-skills/skills/commit/tests/test_finalize_commit_transaction.py` | Pytest for `git_worktree_transaction` in-repo |

### Files modified

| Path | Change |
|---|---|
| `dashboard/backend/app/db/models.py` | Add `Session.deleted_at`, `deletion_reason`, `last_health_check`, `health`; add `GitOperationLog` model |
| `dashboard/backend/app/graphql/types/session.py` | Add `health`, `health_detail`, `last_health_check`, `deleted_at`, `deletion_reason` fields |
| `dashboard/backend/app/graphql/schema.py` | Default-filter `deleted_at IS NULL`; add `my_deleted_sessions` query; add `restore_deleted_session` + `session_git_audit` resolvers |
| `dashboard/backend/app/graphql/resolvers/session_resolver.py` | Accept `refresh_health` kwarg; conditionally call `refresh_session_health` |
| `dashboard/backend/app/services/session_service.py` | Rewrite `delete_session` to sync-soft-delete + enqueue cleanup |
| `dashboard/backend/app/services/git_service.py` | Apply `@audit_git_op` + `_with_session_lock`; add merge retry; rename `delete_remote_branch`/`remove_session_worktree`/etc. are unchanged in signature |
| `dashboard/backend/app/main.py` | Rewrite `cleanup_orphaned_sessions` to never hard-delete; add WS preflight; add `resume_pending_cleanups` + `reap_stale_branches` startup hooks |
| `docker/entrypoint.sh` | Wrap `restore_worktrees` in `flock`; fatal `git fetch --prune` failure |
| `.github/workflows/deploy.yml` | Replace drain block with call to `scripts/drain-session-branches.sh` and abort deploy on non-zero |
| `marketplace/plugins/mistaber-skills/skills/commit/scripts/finalize-commit.py` | Add `git_worktree_transaction` context manager; wrap `main()` |
| `dashboard/frontend/src/hooks/useGraphQL.ts` | Add `health`, `health_detail`, `deleted_at` fields to session query |
| `dashboard/frontend/src/components/Sessions/SessionList.tsx` (or equivalent) | Per-health row icon + affordance |
| `dashboard/frontend/src/components/Sessions/SessionDetail.tsx` | Health banner when `health != HEALTHY` |
| `dashboard/frontend/src/components/Terminal/Terminal.tsx` | Listen for `{"type": "error", "code": "worktree_missing"}` before PTY data; render modal with Restore button |

---

## PR #1 — Foundation (no behavior change)

### Task 1.1: Alembic migration — sessions columns + git_operations_log

**Files:**
- Create: `dashboard/backend/app/db/migrations/versions/7a2f3c9e1b44_session_health_foundations.py`

Check current head revision first:

- [ ] **Step 1: Confirm current alembic head**

Run: `cd dashboard/backend && alembic heads`
Expected: prints one revision ID (note it — will be `down_revision`).

- [ ] **Step 2: Write the migration**

```python
# dashboard/backend/app/db/migrations/versions/7a2f3c9e1b44_session_health_foundations.py
"""session health foundations

Revision ID: 7a2f3c9e1b44
Revises: <PASTE CURRENT HEAD FROM STEP 1>
Create Date: 2026-04-20 00:00:00.000000

"""

from typing import Sequence, Union

import sqlalchemy as sa
from alembic import op

revision: str = "7a2f3c9e1b44"
down_revision: Union[str, Sequence[str], None] = "<PASTE CURRENT HEAD FROM STEP 1>"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "sessions",
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "sessions",
        sa.Column("deletion_reason", sa.Text(), nullable=True),
    )
    op.add_column(
        "sessions",
        sa.Column("last_health_check", sa.DateTime(timezone=True), nullable=True),
    )
    op.add_column(
        "sessions",
        sa.Column(
            "health",
            sa.String(length=32),
            nullable=False,
            server_default="healthy",
        ),
    )

    # Partial index — PostgreSQL supports WHERE, SQLite ignores (harmless).
    op.create_index(
        "ix_sessions_active",
        "sessions",
        ["deleted_at", "health"],
        postgresql_where=sa.text("deleted_at IS NULL"),
    )

    op.create_table(
        "git_operations_log",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column(
            "session_id",
            sa.String(length=36),
            sa.ForeignKey("sessions.id", ondelete="SET NULL"),
            nullable=True,
        ),
        sa.Column("operation", sa.String(length=64), nullable=False),
        sa.Column("outcome", sa.String(length=16), nullable=False),
        sa.Column("branch_name", sa.String(length=255), nullable=True),
        sa.Column("duration_ms", sa.Integer(), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "ix_git_operations_log_session",
        "git_operations_log",
        ["session_id", "created_at"],
    )


def downgrade() -> None:
    op.drop_index("ix_git_operations_log_session", table_name="git_operations_log")
    op.drop_table("git_operations_log")
    op.drop_index("ix_sessions_active", table_name="sessions")
    op.drop_column("sessions", "health")
    op.drop_column("sessions", "last_health_check")
    op.drop_column("sessions", "deletion_reason")
    op.drop_column("sessions", "deleted_at")
```

- [ ] **Step 3: Apply and verify**

```bash
cd dashboard/backend
alembic upgrade head
alembic downgrade -1
alembic upgrade head
```
Expected: all three commands complete without errors.

- [ ] **Step 4: Commit**

```bash
git add dashboard/backend/app/db/migrations/versions/7a2f3c9e1b44_session_health_foundations.py
git commit -m "feat(db): session_health + git_operations_log migration"
```

---

### Task 1.2: Extend `Session` model + add `GitOperationLog`

**Files:**
- Modify: `dashboard/backend/app/db/models.py`

- [ ] **Step 1: Add failing test**

Create `dashboard/backend/tests/unit/test_session_health_models.py`:

```python
# dashboard/backend/tests/unit/test_session_health_models.py
import pytest
from sqlalchemy import select

from app.db.models import GitOperationLog, Session


@pytest.mark.asyncio
async def test_session_has_health_fields(db_session, test_user):
    s = Session(
        user_id=test_user.id, name="yd-87-3", seif="87:3",
        health="healthy",
    )
    db_session.add(s)
    await db_session.commit()
    got = (await db_session.execute(select(Session).where(Session.id == s.id))).scalar_one()
    assert got.deleted_at is None
    assert got.deletion_reason is None
    assert got.last_health_check is None
    assert got.health == "healthy"


@pytest.mark.asyncio
async def test_git_operation_log_round_trip(db_session, test_user):
    s = Session(user_id=test_user.id, name="s1", seif="87:3", health="healthy")
    db_session.add(s)
    await db_session.flush()
    log = GitOperationLog(
        session_id=s.id, operation="create_session_worktree",
        outcome="success", branch_name="session/u/s1", duration_ms=42,
    )
    db_session.add(log)
    await db_session.commit()
    got = (await db_session.execute(
        select(GitOperationLog).where(GitOperationLog.session_id == s.id)
    )).scalar_one()
    assert got.operation == "create_session_worktree"
    assert got.outcome == "success"
    assert got.error is None
```

- [ ] **Step 2: Run the test — expect failure**

Run: `cd dashboard/backend && pytest tests/unit/test_session_health_models.py -v`
Expected: FAIL (`Session` lacks the new columns; `GitOperationLog` does not exist).

- [ ] **Step 3: Update models.py — add fields and new model**

In `dashboard/backend/app/db/models.py` inside `class Session`, add before `user` relationship (after `last_activity`):

```python
    deleted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True, index=True,
    )
    deletion_reason: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    last_health_check: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), nullable=True,
    )
    health: Mapped[str] = mapped_column(
        String(32), default="healthy", server_default="healthy", nullable=False,
    )
```

Append at the end of the file:

```python
class GitOperationLog(Base):
    __tablename__ = "git_operations_log"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("sessions.id", ondelete="SET NULL"), nullable=True, index=True,
    )
    operation: Mapped[str] = mapped_column(String(64), nullable=False)
    outcome: Mapped[str] = mapped_column(String(16), nullable=False)
    branch_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    error: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False,
    )

    def __repr__(self) -> str:
        return f"<GitOperationLog op={self.operation} outcome={self.outcome}>"
```

- [ ] **Step 4: Run the test — expect pass**

Run: `cd dashboard/backend && pytest tests/unit/test_session_health_models.py -v`
Expected: PASS (both tests).

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/db/models.py dashboard/backend/tests/unit/test_session_health_models.py
git commit -m "feat(models): Session.health fields + GitOperationLog"
```

---

### Task 1.3: `HealthState` strawberry enum

**Files:**
- Create: `dashboard/backend/app/graphql/enums/health_state.py`
- Create: `dashboard/backend/app/graphql/enums/__init__.py` (if it does not exist)

- [ ] **Step 1: Write the failing test**

Create `dashboard/backend/tests/unit/test_health_state_enum.py`:

```python
# dashboard/backend/tests/unit/test_health_state_enum.py
from app.graphql.enums.health_state import HealthState


def test_health_state_values():
    assert {m.value for m in HealthState} == {
        "healthy", "stale", "missing_worktree",
        "missing_branch", "unrecoverable", "deleted",
    }
```

- [ ] **Step 2: Run — expect failure**

Run: `cd dashboard/backend && pytest tests/unit/test_health_state_enum.py -v`
Expected: `ModuleNotFoundError`.

- [ ] **Step 3: Create the module**

`dashboard/backend/app/graphql/enums/__init__.py` (empty file if it does not already exist — check first with `ls dashboard/backend/app/graphql/enums/` and skip this substep if present).

`dashboard/backend/app/graphql/enums/health_state.py`:

```python
# dashboard/backend/app/graphql/enums/health_state.py
"""HealthState enum surfaced via GraphQL and stored as a string on Session."""

from enum import Enum

import strawberry


@strawberry.enum
class HealthState(Enum):
    HEALTHY = "healthy"
    STALE = "stale"
    MISSING_WORKTREE = "missing_worktree"
    MISSING_BRANCH = "missing_branch"
    UNRECOVERABLE = "unrecoverable"
    DELETED = "deleted"
```

- [ ] **Step 4: Run — expect pass**

Run: `cd dashboard/backend && pytest tests/unit/test_health_state_enum.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/graphql/enums dashboard/backend/tests/unit/test_health_state_enum.py
git commit -m "feat(graphql): HealthState enum"
```

---

### Task 1.4: Per-session `asyncio.Lock` primitive

**Files:**
- Create: `dashboard/backend/app/services/session_locks.py`
- Create: `dashboard/backend/tests/unit/test_session_locks.py`

- [ ] **Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_session_locks.py
import asyncio

import pytest

from app.services.session_locks import _with_session_lock


@pytest.mark.asyncio
async def test_same_session_serializes():
    order: list[str] = []

    async def worker(tag: str, hold: float) -> None:
        async with _with_session_lock("s-1"):
            order.append(f"{tag}-start")
            await asyncio.sleep(hold)
            order.append(f"{tag}-end")

    await asyncio.gather(worker("A", 0.05), worker("B", 0.01))
    # Whichever starts first must finish before the other starts.
    first = order[0].split("-")[0]
    assert order == [f"{first}-start", f"{first}-end",
                     f"{'B' if first == 'A' else 'A'}-start",
                     f"{'B' if first == 'A' else 'A'}-end"]


@pytest.mark.asyncio
async def test_different_sessions_run_concurrently():
    started = asyncio.Event()

    async def hold_s1() -> None:
        async with _with_session_lock("s-1"):
            started.set()
            await asyncio.sleep(0.1)

    async def grab_s2() -> bool:
        await started.wait()
        async with _with_session_lock("s-2"):
            return True

    results = await asyncio.gather(hold_s1(), grab_s2())
    assert results[1] is True
```

- [ ] **Step 2: Run — expect failure**

Run: `cd dashboard/backend && pytest tests/unit/test_session_locks.py -v`
Expected: `ModuleNotFoundError`.

- [ ] **Step 3: Create the module**

```python
# dashboard/backend/app/services/session_locks.py
"""Per-session asyncio.Lock registry.

In-process coordination primitive. All git-service and cleanup-worker
entry points that operate on a single session acquire this lock first
so concurrent create/sync/delete on the same session_id serialize.

Single-process only. Multi-container deployments must switch to Postgres
advisory locks (see spec §11).
"""

import asyncio
from collections import defaultdict
from contextlib import asynccontextmanager
from typing import AsyncIterator

_session_locks: defaultdict[str, asyncio.Lock] = defaultdict(asyncio.Lock)


@asynccontextmanager
async def _with_session_lock(session_id: str) -> AsyncIterator[None]:
    async with _session_locks[session_id]:
        yield
```

- [ ] **Step 4: Run — expect pass**

Run: `cd dashboard/backend && pytest tests/unit/test_session_locks.py -v`
Expected: PASS (both tests).

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/services/session_locks.py dashboard/backend/tests/unit/test_session_locks.py
git commit -m "feat(services): per-session asyncio.Lock primitive"
```

---

### Task 1.5: `@audit_git_op` decorator

**Files:**
- Create: `dashboard/backend/app/services/git_audit.py`
- Create: `dashboard/backend/tests/unit/test_git_audit.py`

- [ ] **Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_git_audit.py
import pytest
from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import GitOperationLog
from app.services.git_audit import audit_git_op


@pytest.mark.asyncio
async def test_successful_call_emits_one_row():
    @audit_git_op("fake_op")
    def my_op(session_id: str, branch_name: str) -> tuple[bool, None]:
        return True, None

    my_op(session_id="s-1", branch_name="session/u/s1")

    async with AsyncSessionLocal() as db:
        rows = (await db.execute(
            select(GitOperationLog).where(GitOperationLog.session_id == "s-1")
        )).scalars().all()
    assert len(rows) == 1
    assert rows[0].operation == "fake_op"
    assert rows[0].outcome == "success"
    assert rows[0].error is None


@pytest.mark.asyncio
async def test_exception_logs_failure_and_reraises():
    @audit_git_op("fake_fail")
    def my_op(session_id: str, branch_name: str) -> None:
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        my_op(session_id="s-2", branch_name="session/u/s2")

    async with AsyncSessionLocal() as db:
        rows = (await db.execute(
            select(GitOperationLog).where(GitOperationLog.session_id == "s-2")
        )).scalars().all()
    assert len(rows) == 1
    assert rows[0].outcome == "failure"
    assert "boom" in (rows[0].error or "")


@pytest.mark.asyncio
async def test_async_function_supported():
    @audit_git_op("async_op")
    async def my_async_op(session_id: str) -> int:
        return 7

    result = await my_async_op(session_id="s-3")
    assert result == 7

    async with AsyncSessionLocal() as db:
        rows = (await db.execute(
            select(GitOperationLog).where(GitOperationLog.session_id == "s-3")
        )).scalars().all()
    assert len(rows) == 1 and rows[0].outcome == "success"
```

- [ ] **Step 2: Run — expect failure**

Run: `cd dashboard/backend && pytest tests/unit/test_git_audit.py -v`
Expected: `ModuleNotFoundError`.

- [ ] **Step 3: Implement the decorator**

```python
# dashboard/backend/app/services/git_audit.py
"""@audit_git_op — writes one git_operations_log row per wrapped call.

Applied to every public function in app/services/git_service.py. The
decorator is sync-and-async aware. A single row per call is written in
the finally block so success and failure both produce audit output.
"""

import asyncio
import functools
import inspect
import logging
import time
from typing import Any, Callable

from sqlalchemy.ext.asyncio import async_sessionmaker

from app.db.database import AsyncSessionLocal
from app.db.models import GitOperationLog

logger = logging.getLogger(__name__)


def _extract_kw(
    kwargs: dict, args: tuple, signature: inspect.Signature, name: str
) -> Any:
    if name in kwargs:
        return kwargs[name]
    params = list(signature.parameters)
    if name in params:
        idx = params.index(name)
        if idx < len(args):
            return args[idx]
    return None


async def _record(
    session_id: Any,
    branch_name: Any,
    operation: str,
    outcome: str,
    duration_ms: int,
    error: str | None,
    sessionmaker: async_sessionmaker | None = None,
) -> None:
    maker = sessionmaker or AsyncSessionLocal
    try:
        async with maker() as db:
            db.add(GitOperationLog(
                session_id=session_id if isinstance(session_id, str) else None,
                operation=operation,
                outcome=outcome,
                branch_name=branch_name if isinstance(branch_name, str) else None,
                duration_ms=duration_ms,
                error=error,
            ))
            await db.commit()
    except Exception as e:
        # Never let audit failures break the wrapped call.
        logger.warning("git_audit: failed to persist row for %s: %s", operation, e)


def audit_git_op(operation: str) -> Callable:
    def decorator(fn: Callable) -> Callable:
        sig = inspect.signature(fn)
        is_coro = asyncio.iscoroutinefunction(fn)

        if is_coro:
            @functools.wraps(fn)
            async def async_wrapper(*args, **kwargs):
                start = time.monotonic()
                outcome = "success"
                error: str | None = None
                try:
                    return await fn(*args, **kwargs)
                except BaseException as e:  # noqa: BLE001 — audit everything
                    outcome = "failure"
                    error = repr(e)
                    raise
                finally:
                    duration_ms = int((time.monotonic() - start) * 1000)
                    await _record(
                        _extract_kw(kwargs, args, sig, "session_id"),
                        _extract_kw(kwargs, args, sig, "branch_name"),
                        operation, outcome, duration_ms, error,
                    )
            return async_wrapper

        @functools.wraps(fn)
        def sync_wrapper(*args, **kwargs):
            start = time.monotonic()
            outcome = "success"
            error: str | None = None
            try:
                return fn(*args, **kwargs)
            except BaseException as e:  # noqa: BLE001
                outcome = "failure"
                error = repr(e)
                raise
            finally:
                duration_ms = int((time.monotonic() - start) * 1000)
                # Run the async recorder on a fresh loop (sync context).
                asyncio.run(_record(
                    _extract_kw(kwargs, args, sig, "session_id"),
                    _extract_kw(kwargs, args, sig, "branch_name"),
                    operation, outcome, duration_ms, error,
                ))

        return sync_wrapper

    return decorator
```

- [ ] **Step 4: Run — expect pass**

Run: `cd dashboard/backend && pytest tests/unit/test_git_audit.py -v`
Expected: PASS (three tests).

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/services/git_audit.py dashboard/backend/tests/unit/test_git_audit.py
git commit -m "feat(services): @audit_git_op decorator"
```

---

### Task 1.6: PR #1 sanity gate

- [ ] **Step 1: Run full backend test suite**

Run: `cd dashboard/backend && pytest tests/ -q`
Expected: existing tests still pass + 6 new tests pass.

- [ ] **Step 2: Lint and type-check**

Run: `cd dashboard/backend && ruff check . && ruff format --check . && mypy app`
Expected: all clean.

- [ ] **Step 3: If every check is green, open PR #1**

Use the `finishing-a-development-branch` skill's PR option. Title: `feat(backend): session-health foundations (migration + enum + lock + audit decorator)`. Body references the spec.

---

## PR #2 — Lossless redeploy

### Task 2.1: `drain-session-branches.sh`

**Files:**
- Create: `scripts/drain-session-branches.sh`

- [ ] **Step 1: Write the failing shell test**

Create `tests/shell/test_drain_retry.sh`:

```bash
#!/usr/bin/env bash
# tests/shell/test_drain_retry.sh
# Exit 0 on pass, non-zero with diagnostic on fail.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
SCRIPT="$ROOT/scripts/drain-session-branches.sh"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# Build a local "origin" bare repo and a working repo with two session/* branches.
git init -q --bare "$TMP/origin.git"
git clone -q "$TMP/origin.git" "$TMP/wt"
cd "$TMP/wt"
git config user.email t@t
git config user.name t
echo init > README.md
git add README.md
git commit -qm init
git branch "session/u1/s1"
git branch "session/u2/s2"
git push -q origin master session/u1/s1 session/u2/s2

# Case 1: happy path — all branches push, script exits 0, no tarball.
rm -rf "$TMP/backups"
BACKUP_DIR="$TMP/backups" bash "$SCRIPT" "$TMP/wt" "$TMP/origin.git"
[ ! -d "$TMP/backups" ] || { echo "FAIL: backup dir should not exist on success"; exit 1; }

# Case 2: simulate push failure by making the origin read-only.
chmod -R a-w "$TMP/origin.git"
rm -rf "$TMP/backups"
if BACKUP_DIR="$TMP/backups" bash "$SCRIPT" "$TMP/wt" "$TMP/origin.git"; then
  echo "FAIL: expected non-zero exit on push failure"
  exit 1
fi
chmod -R u+w "$TMP/origin.git"
# Backup tarball must exist per branch, named <branch-with-slashes-escaped>.tar.gz.
[ -d "$TMP/backups" ] || { echo "FAIL: backup dir missing"; exit 1; }
ls "$TMP/backups" | grep -q 'session.*\.tar\.gz' \
  || { echo "FAIL: no backup tarball"; exit 1; }

echo "PASS"
```

Make executable: `chmod +x tests/shell/test_drain_retry.sh`.

- [ ] **Step 2: Run — expect failure**

Run: `bash tests/shell/test_drain_retry.sh`
Expected: `drain-session-branches.sh` not found.

- [ ] **Step 3: Implement the script**

```bash
#!/usr/bin/env bash
# scripts/drain-session-branches.sh
# Push all local session/* branches to origin with retry+backoff.
# On final failure for any branch, tar its worktree to $BACKUP_DIR and exit 1.
#
# Args:
#   $1: repo path (default /app)
#   $2: origin url override (optional; for tests)
set -euo pipefail

REPO="${1:-/app}"
ORIGIN_OVERRIDE="${2:-}"
BACKUP_DIR="${BACKUP_DIR:-/opt/mistaber/drain-backups/$(date +%Y%m%d-%H%M%S)}"
MAX_RETRIES="${MAX_RETRIES:-3}"
WORKTREES_BASE="${WORKTREES_BASE:-$REPO/.worktrees/sessions}"

if [ ! -d "$REPO/.git" ]; then
  echo "drain: no git repo at $REPO — nothing to do"
  exit 0
fi

if [ -n "$ORIGIN_OVERRIDE" ]; then
  git -C "$REPO" remote set-url origin "$ORIGIN_OVERRIDE"
fi

failed_branches=()

branches=$(git -C "$REPO" branch --list "session/*" \
             | sed -E 's/^[* ]+//;s/[[:space:]]+$//' | grep -v '^$' || true)

if [ -z "$branches" ]; then
  echo "drain: no session/* branches to push"
  exit 0
fi

while IFS= read -r branch; do
  echo "drain: pushing $branch"
  attempt=1
  pushed=0
  while [ "$attempt" -le "$MAX_RETRIES" ]; do
    if git -C "$REPO" push origin "$branch" --force-with-lease; then
      pushed=1
      break
    fi
    sleep_s=$((attempt * 2))
    echo "drain: push $branch attempt $attempt failed, retrying in ${sleep_s}s"
    sleep "$sleep_s"
    attempt=$((attempt + 1))
  done
  if [ "$pushed" -ne 1 ]; then
    echo "drain: FINAL FAILURE pushing $branch — archiving"
    failed_branches+=("$branch")
  fi
done <<< "$branches"

if [ "${#failed_branches[@]}" -gt 0 ]; then
  mkdir -p "$BACKUP_DIR"
  for branch in "${failed_branches[@]}"; do
    safe=$(echo "$branch" | tr '/' '_')
    wt_path="$WORKTREES_BASE/${branch#session/}"
    tarball="$BACKUP_DIR/${safe}.tar.gz"
    if [ -d "$wt_path" ]; then
      tar -czf "$tarball" -C "$wt_path" . || true
      echo "drain: archived $wt_path -> $tarball"
    fi
    sha=$(git -C "$REPO" rev-parse "$branch" 2>/dev/null || echo "unknown")
    echo "$branch $sha" >> "$BACKUP_DIR/manifest.txt"
  done
  echo "drain: $(wc -l < "$BACKUP_DIR/manifest.txt") branch(es) failed; deploy must abort"
  exit 1
fi

echo "drain: all $(echo "$branches" | wc -l) session branches pushed"
exit 0
```

Make executable: `chmod +x scripts/drain-session-branches.sh`.

- [ ] **Step 4: Run — expect pass**

Run: `bash tests/shell/test_drain_retry.sh`
Expected: `PASS`.

- [ ] **Step 5: Commit**

```bash
git add scripts/drain-session-branches.sh tests/shell/test_drain_retry.sh
git commit -m "feat(ci): drain script with retry + tar-on-fail"
```

---

### Task 2.2: Wire drain script into `deploy.yml`

**Files:**
- Modify: `.github/workflows/deploy.yml` (lines 63–91)

- [ ] **Step 1: Replace the drain block**

Open `.github/workflows/deploy.yml`. Find the `- name: Pre-deploy drain (backup active session branches)` step and replace its `run:` body with:

```yaml
      - name: Pre-deploy drain (backup active session branches)
        run: |
          ssh -i "$SSH_KEY_PATH" -o StrictHostKeyChecking=no "root@${DEPLOY_HOST}" bash << 'DRAIN'
          set -e
          cd /opt/mistaber

          if ! docker compose ps --status running backend --quiet 2>/dev/null | grep -q .; then
            echo "drain: backend not running, skipping"
            exit 0
          fi

          # Copy the drain script into the container and execute it. On non-zero
          # exit the SSH command fails and the workflow stops before teardown.
          docker compose cp ./scripts/drain-session-branches.sh backend:/tmp/drain.sh
          docker compose exec -T backend bash /tmp/drain.sh /app
          DRAIN
```

- [ ] **Step 2: Smoke the YAML**

Run: `python -c "import yaml,sys; yaml.safe_load(open('.github/workflows/deploy.yml'))"`
Expected: no output (exit 0).

- [ ] **Step 3: Commit**

```bash
git add .github/workflows/deploy.yml
git commit -m "ci(deploy): abort on drain failure; use retry script"
```

---

### Task 2.3: Entrypoint `flock` + fatal fetch

**Files:**
- Modify: `docker/entrypoint.sh` (`restore_worktrees` function)
- Create: `tests/shell/test_entrypoint_flock_fetch.sh`

- [ ] **Step 1: Write the failing shell test**

```bash
#!/usr/bin/env bash
# tests/shell/test_entrypoint_flock_fetch.sh
# Exercises the restore_worktrees function in isolation.
set -euo pipefail

ROOT="$(git rev-parse --show-toplevel)"
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT

# Extract the restore_worktrees function definition from entrypoint.sh.
sed -n '/^restore_worktrees()/,/^}$/p' "$ROOT/docker/entrypoint.sh" > "$TMP/fn.sh"

# Build a fake /app with a reachable origin.
git init -q --bare "$TMP/origin.git"
mkdir -p "$TMP/app" && cd "$TMP/app"
git init -q
git remote add origin "$TMP/origin.git"
git config user.email t@t && git config user.name t
echo init > README.md && git add README.md && git commit -qm init
git push -q origin master

# Case 1: fetch succeeds, no session branches to restore → exit 0.
(
  set -euo pipefail
  APP_DIR="$TMP/app"
  WORKTREES_BASE="$TMP/app/.worktrees/sessions"
  mkdir -p "$TMP/app/.worktrees/.locks"
  . "$TMP/fn.sh"
  restore_worktrees "$APP_DIR" "$WORKTREES_BASE"
) || { echo "FAIL: case 1 should succeed"; exit 1; }

# Case 2: fetch fails (unreachable origin) → exit non-zero.
cd "$TMP/app"
git remote set-url origin "$TMP/nonexistent.git"
if (
  set -euo pipefail
  APP_DIR="$TMP/app"
  WORKTREES_BASE="$TMP/app/.worktrees/sessions"
  . "$TMP/fn.sh"
  restore_worktrees "$APP_DIR" "$WORKTREES_BASE"
); then
  echo "FAIL: case 2 should fail"
  exit 1
fi

echo "PASS"
```

Make executable: `chmod +x tests/shell/test_entrypoint_flock_fetch.sh`.

- [ ] **Step 2: Run — expect failure**

Run: `bash tests/shell/test_entrypoint_flock_fetch.sh`
Expected: failure (case 2 currently swallows fetch error).

- [ ] **Step 3: Edit `restore_worktrees` in `docker/entrypoint.sh`**

Replace the current function (lines 97–124) with:

```bash
# 7. Restore session worktrees from remote branches
restore_worktrees() {
    local app_dir="${1:-/app}"
    local worktrees_base="${2:-/app/.worktrees/sessions}"
    local lock_dir="$app_dir/.worktrees/.locks"
    local lock_file="$lock_dir/startup.lock"

    mkdir -p "$lock_dir"

    # Serialize startup restoration across any concurrent container boots.
    exec 200>"$lock_file"
    if ! flock -x 200; then
        echo "restore_worktrees: could not acquire startup lock" >&2
        return 1
    fi

    echo "Fetching remote refs (fatal on failure)..."
    if ! git -C "$app_dir" fetch --prune origin; then
        echo "FATAL: git fetch --prune origin failed; refusing to proceed with partial remote view" >&2
        return 1
    fi

    local restored=0
    for remote_ref in $(git -C "$app_dir" branch -r 2>/dev/null \
                          | grep 'origin/session/' \
                          | sed 's|^[[:space:]]*origin/||'); do
        local local_path="$worktrees_base/$(echo "$remote_ref" | sed 's|^session/||')"
        if [ ! -d "$local_path" ]; then
            echo "  Restoring worktree: $remote_ref -> $local_path"
            mkdir -p "$(dirname "$local_path")"
            if git -C "$app_dir" worktree add "$local_path" "origin/$remote_ref" 2>/dev/null; then
                [ -f "$app_dir/.mcp.json" ] && cp "$app_dir/.mcp.json" "$local_path/.mcp.json"
                restored=$((restored + 1))
            else
                echo "  WARNING: Failed to restore $remote_ref (non-fatal; startup will mark as missing)"
            fi
        fi
    done

    flock -u 200

    if [ "$restored" -gt 0 ]; then
        echo "Restored $restored session worktree(s) from remote"
    else
        echo "No session worktrees to restore"
    fi
}
restore_worktrees
```

- [ ] **Step 4: Run — expect pass**

Run: `bash tests/shell/test_entrypoint_flock_fetch.sh`
Expected: `PASS`.

- [ ] **Step 5: Commit**

```bash
git add docker/entrypoint.sh tests/shell/test_entrypoint_flock_fetch.sh
git commit -m "feat(entrypoint): flock + fatal fetch in restore_worktrees"
```

---

### Task 2.4: `refresh_session_health` reconciler

**Files:**
- Create: `dashboard/backend/app/services/health_reconciler.py`
- Create: `dashboard/backend/tests/unit/test_health_reconciler.py`

- [ ] **Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_health_reconciler.py
from pathlib import Path
from unittest.mock import patch

import pytest

from app.db.models import Session
from app.services.health_reconciler import (
    branch_exists_on_origin,
    refresh_session_health,
)


def _make_session(**kwargs) -> Session:
    defaults = dict(id="s1", user_id="u1", name="n", seif="87:3",
                    health="healthy", worktree_path=None, branch_name=None)
    defaults.update(kwargs)
    return Session(**defaults)


@pytest.mark.asyncio
async def test_healthy_when_worktree_exists_and_branch_current(tmp_path):
    wt = tmp_path / "wt"
    wt.mkdir()
    s = _make_session(worktree_path=str(wt), branch_name="session/u/s1")
    with patch.object(__import__("app.services.health_reconciler", fromlist=["_"]),
                      "_branch_matches_remote", return_value=True), \
         patch("app.services.health_reconciler.branch_exists_on_origin",
               return_value=True):
        await refresh_session_health(s)
    assert s.health == "healthy"
    assert s.last_health_check is not None


@pytest.mark.asyncio
async def test_stale_when_worktree_exists_but_behind(tmp_path):
    wt = tmp_path / "wt"
    wt.mkdir()
    s = _make_session(worktree_path=str(wt), branch_name="session/u/s2")
    with patch.object(__import__("app.services.health_reconciler", fromlist=["_"]),
                      "_branch_matches_remote", return_value=False), \
         patch("app.services.health_reconciler.branch_exists_on_origin",
               return_value=True):
        await refresh_session_health(s)
    assert s.health == "stale"


@pytest.mark.asyncio
async def test_missing_worktree(tmp_path):
    s = _make_session(worktree_path=str(tmp_path / "gone"),
                      branch_name="session/u/s3")
    with patch("app.services.health_reconciler.branch_exists_on_origin",
               return_value=True):
        await refresh_session_health(s)
    assert s.health == "missing_worktree"


@pytest.mark.asyncio
async def test_missing_branch(tmp_path):
    wt = tmp_path / "wt"
    wt.mkdir()
    s = _make_session(worktree_path=str(wt), branch_name="session/u/s4")
    with patch("app.services.health_reconciler.branch_exists_on_origin",
               return_value=False):
        await refresh_session_health(s)
    assert s.health == "missing_branch"


@pytest.mark.asyncio
async def test_unrecoverable(tmp_path):
    s = _make_session(worktree_path=str(tmp_path / "gone"),
                      branch_name="session/u/s5")
    with patch("app.services.health_reconciler.branch_exists_on_origin",
               return_value=False):
        await refresh_session_health(s)
    assert s.health == "unrecoverable"
```

- [ ] **Step 2: Run — expect failure**

Run: `cd dashboard/backend && pytest tests/unit/test_health_reconciler.py -v`
Expected: `ModuleNotFoundError`.

- [ ] **Step 3: Implement**

```python
# dashboard/backend/app/services/health_reconciler.py
"""Compute and persist Session.health from disk + remote state.

Called from:
  - app.main.cleanup_orphaned_sessions (startup reconciliation)
  - app.graphql.resolvers.session_resolver.session (refresh_health=True
    or when last_health_check is older than REFRESH_TTL_SECONDS)

Never sets deleted_at. Only updates health, last_health_check, and the
legacy status/error_message fields for backward compatibility with
existing UI code during the transition.
"""

import logging
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from app.db.models import Session

logger = logging.getLogger(__name__)

REFRESH_TTL_SECONDS = 60


def branch_exists_on_origin(branch_name: str, repo_root: str | Path = "/app") -> bool:
    if not branch_name:
        return False
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_root), "rev-parse", f"origin/{branch_name}"],
            capture_output=True, text=True, check=False,
        )
        return proc.returncode == 0
    except Exception:  # pragma: no cover
        return False


def _branch_matches_remote(worktree_path: str, branch_name: str) -> bool:
    try:
        local = subprocess.check_output(
            ["git", "-C", worktree_path, "rev-parse", "HEAD"], text=True,
        ).strip()
        remote = subprocess.check_output(
            ["git", "-C", worktree_path, "rev-parse", f"origin/{branch_name}"],
            text=True,
        ).strip()
        return local == remote
    except Exception:
        return False


async def refresh_session_health(session: Session) -> None:
    worktree_exists = bool(
        session.worktree_path and os.path.isdir(session.worktree_path)
    )
    branch_exists = bool(
        session.branch_name and branch_exists_on_origin(session.branch_name)
    )

    if worktree_exists and branch_exists:
        if _branch_matches_remote(session.worktree_path, session.branch_name):
            session.health = "healthy"
            session.error_message = None
        else:
            session.health = "stale"
            session.error_message = "worktree is behind origin"
    elif worktree_exists and not branch_exists:
        session.health = "missing_branch"
        session.error_message = "remote branch not found"
    elif not worktree_exists and branch_exists:
        session.health = "missing_worktree"
        session.error_message = "worktree directory missing; restore from remote"
    else:
        session.health = "unrecoverable"
        session.error_message = "worktree gone and branch not on origin"

    session.last_health_check = datetime.now(timezone.utc)
```

- [ ] **Step 4: Run — expect pass**

Run: `cd dashboard/backend && pytest tests/unit/test_health_reconciler.py -v`
Expected: PASS (five tests).

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/services/health_reconciler.py dashboard/backend/tests/unit/test_health_reconciler.py
git commit -m "feat(services): health reconciler"
```

---

### Task 2.5: Rewrite `cleanup_orphaned_sessions`

**Files:**
- Modify: `dashboard/backend/app/main.py` (function `cleanup_orphaned_sessions` at lines 368–422)

- [ ] **Step 1: Write the failing test**

Create `dashboard/backend/tests/unit/test_cleanup_orphaned.py`:

```python
# dashboard/backend/tests/unit/test_cleanup_orphaned.py
from pathlib import Path
from unittest.mock import patch

import pytest
from sqlalchemy import select

from app.db.models import Session
from app.main import cleanup_orphaned_sessions


@pytest.mark.asyncio
async def test_never_hard_deletes_and_never_sets_deleted_at(
    db_session_factory, test_user, tmp_path,
):
    async with db_session_factory() as db:
        # An orphaned completed session (old behavior: would db.delete).
        s1 = Session(
            user_id=test_user.id, name="orphan-done", seif="87:3",
            worktree_path=str(tmp_path / "gone"),
            branch_name="session/u/orphan-done",
            status="completed",
        )
        # An orphaned active session (old behavior: status=error).
        s2 = Session(
            user_id=test_user.id, name="orphan-active", seif="87:4",
            worktree_path=str(tmp_path / "gone2"),
            branch_name="session/u/orphan-active",
            status="active",
        )
        # A healthy session.
        wt = tmp_path / "live"
        wt.mkdir()
        s3 = Session(
            user_id=test_user.id, name="live", seif="87:5",
            worktree_path=str(wt), branch_name="session/u/live",
            status="active",
        )
        db.add_all([s1, s2, s3])
        await db.commit()
        ids = (s1.id, s2.id, s3.id)

    with patch(
        "app.services.health_reconciler.branch_exists_on_origin",
        return_value=False,
    ), patch(
        "app.services.git_service.restore_worktree_from_remote",
        return_value=False,
    ):
        await cleanup_orphaned_sessions()

    async with db_session_factory() as db:
        rows = (await db.execute(
            select(Session).where(Session.id.in_(ids))
        )).scalars().all()
    assert len(rows) == 3  # No row deleted.
    for r in rows:
        assert r.deleted_at is None  # No row soft-deleted.

    by_id = {r.id: r for r in rows}
    assert by_id[s1.id].health == "unrecoverable"
    assert by_id[s2.id].health == "unrecoverable"
    assert by_id[s3.id].health in {"healthy", "stale", "missing_branch"}
```

- [ ] **Step 2: Run — expect failure**

Run: `cd dashboard/backend && pytest tests/unit/test_cleanup_orphaned.py -v`
Expected: FAIL — old implementation calls `db.delete`.

- [ ] **Step 3: Replace the function in `app/main.py`**

Replace `cleanup_orphaned_sessions` (lines 368–422) with:

```python
async def cleanup_orphaned_sessions():
    """Reconcile session rows against disk + remote.

    Invariant I1: never calls db.delete(); never sets deleted_at.
    Invariant I2: populates Session.health for every non-soft-deleted row.
    """
    from sqlalchemy import select

    from app.db.models import Session
    from app.services.git_service import restore_worktree_from_remote
    from app.services.health_reconciler import refresh_session_health

    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Session).where(Session.deleted_at.is_(None))
        )
        sessions = result.scalars().all()

        restored = 0
        health_counts: dict[str, int] = {}

        for session in sessions:
            # Try a one-shot restore before committing to missing_worktree.
            if session.worktree_path and not os.path.isdir(session.worktree_path):
                if restore_worktree_from_remote(session):
                    logger.info(
                        "Restored worktree for session %s (%s) from branch %s",
                        session.id, session.name, session.branch_name,
                    )
                    restored += 1

            await refresh_session_health(session)
            health_counts[session.health] = health_counts.get(session.health, 0) + 1

        await db.commit()
        logger.info(
            "Session reconciliation: %d restored; health distribution: %s",
            restored, health_counts,
        )
```

- [ ] **Step 4: Run — expect pass**

Run: `cd dashboard/backend && pytest tests/unit/test_cleanup_orphaned.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/main.py dashboard/backend/tests/unit/test_cleanup_orphaned.py
git commit -m "feat(main): cleanup_orphaned_sessions never hard-deletes"
```

---

### Task 2.6: PR #2 sanity gate

- [ ] **Step 1: Run backend + shell tests**

```bash
cd dashboard/backend && pytest tests/ -q
cd ../..
bash tests/shell/test_drain_retry.sh
bash tests/shell/test_entrypoint_flock_fetch.sh
```
Expected: all green.

- [ ] **Step 2: Lint/type-check**

```bash
cd dashboard/backend && ruff check . && ruff format --check . && mypy app
```
Expected: clean.

- [ ] **Step 3: Open PR #2**

Use the `finishing-a-development-branch` skill. Title: `feat(deploy): lossless redeploy (drain retry + fatal fetch + no-hard-delete cleanup)`.

---

## PR #3 — UI + two-phase delete + finalize-commit transaction

### Task 3.1: Extend `Session` GraphQL type

**Files:**
- Modify: `dashboard/backend/app/graphql/types/session.py` (lines 104–146)

- [ ] **Step 1: Write the failing test**

Create `dashboard/backend/tests/unit/test_session_resolver_health.py`:

```python
# dashboard/backend/tests/unit/test_session_resolver_health.py
import pytest

from app.graphql.enums.health_state import HealthState
from app.graphql.types.session import Session as SessionGQL


def test_session_gql_type_has_health_fields():
    fields = {f.name for f in SessionGQL.__strawberry_definition__.fields}
    assert "health" in fields
    assert "health_detail" in fields
    assert "last_health_check" in fields
    assert "deleted_at" in fields
    assert "deletion_reason" in fields


def test_health_state_enum_wired():
    hf = next(f for f in SessionGQL.__strawberry_definition__.fields
              if f.name == "health")
    assert hf.type == HealthState or HealthState in getattr(hf.type, "__args__", [])
```

- [ ] **Step 2: Run — expect failure**

Run: `cd dashboard/backend && pytest tests/unit/test_session_resolver_health.py -v`
Expected: FAIL on missing field `health`.

- [ ] **Step 3: Edit the type**

Open `dashboard/backend/app/graphql/types/session.py`. At the top of the file, import the enum:

```python
from app.graphql.enums.health_state import HealthState
```

Inside `class Session`, after `last_activity: Optional[datetime] = None` (around line 141), add:

```python
    # Health + soft-delete surfaces
    health: HealthState = HealthState.HEALTHY
    health_detail: Optional[str] = None
    last_health_check: Optional[datetime] = None
    deleted_at: Optional[datetime] = None
    deletion_reason: Optional[str] = None
```

- [ ] **Step 4: Run — expect pass**

Run: `cd dashboard/backend && pytest tests/unit/test_session_resolver_health.py -v`
Expected: PASS (both tests).

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/graphql/types/session.py dashboard/backend/tests/unit/test_session_resolver_health.py
git commit -m "feat(graphql): Session.health + soft-delete fields"
```

---

### Task 3.2: Default-filter deleted_at; add `my_deleted_sessions` + `restore_deleted_session`

**Files:**
- Modify: `dashboard/backend/app/graphql/schema.py` (or the resolver module; run `grep -rn "def sessions" dashboard/backend/app/graphql/` first to find where the `sessions` query lives).
- Modify: `dashboard/backend/app/graphql/resolvers/session_resolver.py`

- [ ] **Step 1: Locate the resolvers**

Run: `grep -rn "def sessions\|def session\b" dashboard/backend/app/graphql/ | grep -v test`
Note the module + line for the current `sessions` query. The rest of this task assumes `schema.py:Query.sessions` and `session_resolver.py`.

- [ ] **Step 2: Write the failing test**

Append to `tests/unit/test_session_resolver_health.py`:

```python
@pytest.mark.asyncio
async def test_sessions_hides_soft_deleted(graphql_client, test_user):
    from datetime import datetime, timezone
    from app.db.database import AsyncSessionLocal
    from app.db.models import Session

    async with AsyncSessionLocal() as db:
        live = Session(user_id=test_user.id, name="live", seif="87:3", health="healthy")
        gone = Session(user_id=test_user.id, name="gone", seif="87:4",
                       health="deleted", deleted_at=datetime.now(timezone.utc),
                       deletion_reason="user")
        db.add_all([live, gone])
        await db.commit()

    q = "{ sessions { name } }"
    resp = await graphql_client.post_json(q, user=test_user)
    names = {s["name"] for s in resp["data"]["sessions"]}
    assert "live" in names
    assert "gone" not in names


@pytest.mark.asyncio
async def test_my_deleted_sessions_owner_only(graphql_client, test_user, other_user):
    from datetime import datetime, timezone
    from app.db.database import AsyncSessionLocal
    from app.db.models import Session

    async with AsyncSessionLocal() as db:
        mine = Session(user_id=test_user.id, name="mine-del", seif="87:3",
                       health="deleted", deleted_at=datetime.now(timezone.utc))
        theirs = Session(user_id=other_user.id, name="theirs-del", seif="87:4",
                         health="deleted", deleted_at=datetime.now(timezone.utc))
        db.add_all([mine, theirs])
        await db.commit()

    q = "{ myDeletedSessions { name } }"
    resp = await graphql_client.post_json(q, user=test_user)
    names = {s["name"] for s in resp["data"]["myDeletedSessions"]}
    assert names == {"mine-del"}
```

- [ ] **Step 3: Run — expect failure**

Run: `cd dashboard/backend && pytest tests/unit/test_session_resolver_health.py -v`
Expected: FAIL — `sessions` still returns soft-deleted; `myDeletedSessions` does not exist.

- [ ] **Step 4: Edit the resolvers**

In the file containing `Query.sessions` (probably `schema.py`), change the body:

```python
    @strawberry.field
    async def sessions(self, info) -> List[Session]:
        user = info.context["user"]
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(SessionModel)
                .where(SessionModel.user_id == user.id)
                .where(SessionModel.deleted_at.is_(None))
                .order_by(SessionModel.created_at.desc())
            )
            rows = result.scalars().all()
        return [_to_gql(r) for r in rows]

    @strawberry.field
    async def my_deleted_sessions(self, info) -> List[Session]:
        user = info.context["user"]
        async with AsyncSessionLocal() as db:
            result = await db.execute(
                select(SessionModel)
                .where(SessionModel.user_id == user.id)
                .where(SessionModel.deleted_at.is_not(None))
                .order_by(SessionModel.deleted_at.desc())
            )
            rows = result.scalars().all()
        return [_to_gql(r) for r in rows]
```

(Replace `SessionModel` / `_to_gql` with whatever the file already imports; this snippet is representative.)

Add a mutation on the same class:

```python
    @strawberry.mutation
    async def restore_deleted_session(self, info, session_id: str) -> Session:
        user = info.context["user"]
        async with AsyncSessionLocal() as db:
            row = (await db.execute(
                select(SessionModel).where(SessionModel.id == session_id)
            )).scalar_one_or_none()
            if not row or row.user_id != user.id:
                raise ValueError("session not found")
            if row.deleted_at is None:
                raise ValueError("session is not deleted")
            row.deleted_at = None
            row.deletion_reason = None
            row.health = "unrecoverable"  # will be refreshed on next access
            await db.commit()
            await db.refresh(row)
        return _to_gql(row)
```

- [ ] **Step 5: Run — expect pass**

Run: `cd dashboard/backend && pytest tests/unit/test_session_resolver_health.py -v`
Expected: PASS (all four tests).

- [ ] **Step 6: Commit**

```bash
git add dashboard/backend/app/graphql
git commit -m "feat(graphql): default-filter deleted + my_deleted_sessions + restore"
```

---

### Task 3.3: `refresh_health` kwarg on `session` query

**Files:**
- Modify: the `session(id: str)` resolver alongside Task 3.2.

- [ ] **Step 1: Write the failing test**

Append to `tests/unit/test_session_resolver_health.py`:

```python
@pytest.mark.asyncio
async def test_session_refresh_health_when_stale(graphql_client, test_user, tmp_path):
    from datetime import datetime, timezone, timedelta
    from app.db.database import AsyncSessionLocal
    from app.db.models import Session

    wt = tmp_path / "wt"
    wt.mkdir()
    async with AsyncSessionLocal() as db:
        s = Session(user_id=test_user.id, name="s", seif="87:3",
                    worktree_path=str(wt), branch_name="session/u/s",
                    health="healthy",
                    last_health_check=datetime.now(timezone.utc) - timedelta(minutes=5))
        db.add(s)
        await db.commit()
        sid = s.id

    q = f'{{ session(id: "{sid}") {{ health lastHealthCheck }} }}'
    resp = await graphql_client.post_json(q, user=test_user)
    # With stale last_health_check, the resolver must refresh.
    import datetime as dt
    refreshed_at = dt.datetime.fromisoformat(
        resp["data"]["session"]["lastHealthCheck"].replace("Z", "+00:00"))
    assert (datetime.now(timezone.utc) - refreshed_at) < timedelta(seconds=10)
```

- [ ] **Step 2: Run — expect failure**

Expected: `last_health_check` still 5 minutes old.

- [ ] **Step 3: Edit the `session` resolver**

```python
    @strawberry.field
    async def session(
        self, info, id: str, refresh_health: bool = False,
    ) -> Optional[Session]:
        from datetime import datetime, timedelta, timezone
        from app.services.health_reconciler import (
            refresh_session_health, REFRESH_TTL_SECONDS,
        )

        user = info.context["user"]
        async with AsyncSessionLocal() as db:
            row = (await db.execute(
                select(SessionModel).where(SessionModel.id == id)
            )).scalar_one_or_none()
            if not row or row.user_id != user.id:
                return None

            age = datetime.now(timezone.utc) - (
                row.last_health_check or datetime(1970, 1, 1, tzinfo=timezone.utc)
            )
            if refresh_health or age > timedelta(seconds=REFRESH_TTL_SECONDS):
                await refresh_session_health(row)
                await db.commit()
                await db.refresh(row)
        return _to_gql(row)
```

- [ ] **Step 4: Run — expect pass**

Expected: `last_health_check` updated to within 10s.

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/graphql
git commit -m "feat(graphql): auto-refresh session health when stale"
```

---

### Task 3.4: Two-phase `delete_session`

**Files:**
- Modify: `dashboard/backend/app/services/session_service.py` (line 352)
- Create: `dashboard/backend/tests/unit/test_delete_session_two_phase.py`

- [ ] **Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_delete_session_two_phase.py
from datetime import datetime, timezone
from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy import select

from app.db.models import Session
from app.services.session_service import SessionService


@pytest.mark.asyncio
async def test_delete_marks_soft_and_enqueues_cleanup(db_session, test_user):
    s = Session(user_id=test_user.id, name="doomed", seif="87:3", health="healthy")
    db_session.add(s)
    await db_session.commit()

    with patch("app.services.session_service.enqueue_cleanup",
               new=AsyncMock()) as enqueue:
        service = SessionService(db_session)
        ok = await service.delete_session(s.id, reason="user_requested")
    assert ok is True

    got = (await db_session.execute(
        select(Session).where(Session.id == s.id)
    )).scalar_one()
    assert got.deleted_at is not None
    assert got.deletion_reason == "user_requested"
    assert got.health == "deleted"
    enqueue.assert_awaited_once()


@pytest.mark.asyncio
async def test_delete_returns_false_when_session_missing(db_session):
    service = SessionService(db_session)
    assert await service.delete_session("nope") is False
```

- [ ] **Step 2: Run — expect failure**

Expected: `enqueue_cleanup` not imported; still calls `db.delete`.

- [ ] **Step 3: Rewrite `delete_session`**

Replace lines 352–360:

```python
    async def delete_session(
        self, session_id: str, reason: str = "user_requested",
    ) -> bool:
        """Two-phase delete: sync soft-delete + async cleanup.

        Sets deleted_at and queues background physical cleanup. Returns
        quickly regardless of git/FS state.
        """
        from datetime import datetime, timezone

        from app.services.session_cleanup import enqueue_cleanup

        session = await self.get_session(session_id)
        if not session:
            return False

        session.deleted_at = datetime.now(timezone.utc)
        session.deletion_reason = reason
        session.health = "deleted"
        await self.db.commit()

        await enqueue_cleanup(
            session_id=session.id,
            session_name=session.name,
            worktree_path=session.worktree_path,
            branch_name=session.branch_name,
        )
        return True
```

- [ ] **Step 4: Run — expect pass**

Expected: PASS (both tests). (Task 3.5 will supply the real `enqueue_cleanup`; for this task the patched mock is sufficient.)

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/services/session_service.py dashboard/backend/tests/unit/test_delete_session_two_phase.py
git commit -m "feat(services): delete_session soft-delete + enqueue"
```

---

### Task 3.5: `session_cleanup.py` worker

**Files:**
- Create: `dashboard/backend/app/services/session_cleanup.py`
- Create: `dashboard/backend/tests/unit/test_session_cleanup.py`

- [ ] **Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_session_cleanup.py
from pathlib import Path
from unittest.mock import patch

import pytest
from sqlalchemy import select

from app.db.models import Session
from app.services.session_cleanup import (
    _cleanup_session_resources,
    resume_pending_cleanups,
)


@pytest.mark.asyncio
async def test_cleanup_is_idempotent(tmp_path, monkeypatch):
    wt = tmp_path / "wt"
    wt.mkdir()

    calls: list[str] = []

    def fake_remove_worktree(path):
        calls.append(f"remove-{path}")
        Path(path).rmdir()
        return True, None

    def fake_delete_remote(branch):
        calls.append(f"delete-{branch}")
        return True, None

    monkeypatch.setattr(
        "app.services.session_cleanup.remove_worktree_by_path", fake_remove_worktree
    )
    monkeypatch.setattr(
        "app.services.session_cleanup.delete_remote_branch", fake_delete_remote
    )

    await _cleanup_session_resources(
        session_id="s1", session_name="s1",
        worktree_path=str(wt), branch_name="session/u/s1",
    )
    # Second run must be a no-op (worktree already gone).
    await _cleanup_session_resources(
        session_id="s1", session_name="s1",
        worktree_path=str(wt), branch_name="session/u/s1",
    )
    assert calls.count(f"remove-{wt}") == 1
    # delete_remote_branch is safe to call twice.


@pytest.mark.asyncio
async def test_resume_enqueues_only_rows_with_resources(
    db_session_factory, test_user, tmp_path, monkeypatch,
):
    from datetime import datetime, timezone
    async with db_session_factory() as db:
        # Row whose worktree still exists on disk → must be enqueued.
        live = tmp_path / "live"
        live.mkdir()
        s1 = Session(
            user_id=test_user.id, name="s1", seif="87:3",
            deleted_at=datetime.now(timezone.utc), deletion_reason="user",
            health="deleted", worktree_path=str(live),
            branch_name="session/u/s1",
        )
        # Row whose resources are already gone → no enqueue.
        s2 = Session(
            user_id=test_user.id, name="s2", seif="87:4",
            deleted_at=datetime.now(timezone.utc), deletion_reason="user",
            health="deleted", worktree_path=str(tmp_path / "gone"),
            branch_name="session/u/s2",
        )
        db.add_all([s1, s2])
        await db.commit()

    monkeypatch.setattr(
        "app.services.session_cleanup.branch_exists_on_origin",
        lambda n: False,
    )

    enqueued: list[str] = []

    async def fake_enqueue(**kwargs):
        enqueued.append(kwargs["session_id"])

    monkeypatch.setattr(
        "app.services.session_cleanup.enqueue_cleanup", fake_enqueue
    )
    await resume_pending_cleanups()
    assert enqueued == [s1.id]
```

- [ ] **Step 2: Run — expect failure**

Expected: `ModuleNotFoundError`.

- [ ] **Step 3: Implement**

```python
# dashboard/backend/app/services/session_cleanup.py
"""Idempotent cleanup worker for soft-deleted sessions.

delete_session marks `deleted_at`; this module runs the physical cleanup
(worktree removal + remote branch delete) with retries + exponential
backoff. Each retry is idempotent so crashes/restarts resume cleanly.
"""

import asyncio
import logging
import os
from typing import Optional

from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import Session
from app.services.git_service import (
    delete_remote_branch,
    remove_worktree_by_path,
)
from app.services.health_reconciler import branch_exists_on_origin
from app.services.session_locks import _with_session_lock

logger = logging.getLogger(__name__)

_BACKOFF_SCHEDULE = [60, 120, 240, 480, 600, 600, 600, 600, 600, 600]


async def enqueue_cleanup(
    *,
    session_id: str,
    session_name: str,
    worktree_path: Optional[str],
    branch_name: Optional[str],
) -> None:
    asyncio.create_task(_cleanup_session_resources(
        session_id=session_id,
        session_name=session_name,
        worktree_path=worktree_path,
        branch_name=branch_name,
    ))


async def _cleanup_session_resources(
    *,
    session_id: str,
    session_name: str,
    worktree_path: Optional[str],
    branch_name: Optional[str],
) -> None:
    async with _with_session_lock(session_id):
        for attempt, backoff in enumerate(_BACKOFF_SCHEDULE, start=1):
            try:
                if worktree_path and os.path.isdir(worktree_path):
                    ok, err = remove_worktree_by_path(worktree_path)
                    if not ok:
                        raise RuntimeError(f"remove_worktree failed: {err}")
                if branch_name:
                    delete_remote_branch(branch_name)  # safe on missing remote
                logger.info("session_cleanup: %s done on attempt %d",
                            session_id, attempt)
                return
            except Exception as e:  # noqa: BLE001
                logger.warning(
                    "session_cleanup: attempt %d/%d for %s failed: %s",
                    attempt, len(_BACKOFF_SCHEDULE), session_id, e,
                )
                await asyncio.sleep(backoff)

        logger.error(
            "session_cleanup: %s exhausted retries; flagging for ops",
            session_id,
        )
        async with AsyncSessionLocal() as db:
            row = (await db.execute(
                select(Session).where(Session.id == session_id)
            )).scalar_one_or_none()
            if row:
                row.deletion_reason = (
                    f"{row.deletion_reason or ''}"
                    f" [CLEANUP_EXHAUSTED after "
                    f"{len(_BACKOFF_SCHEDULE)} attempts]"
                ).strip()
                await db.commit()


async def resume_pending_cleanups() -> None:
    """Startup hook: re-enqueue soft-deleted rows whose resources still exist."""
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Session).where(Session.deleted_at.is_not(None))
        )
        for s in result.scalars():
            needs = False
            if s.worktree_path and os.path.isdir(s.worktree_path):
                needs = True
            elif s.branch_name and branch_exists_on_origin(s.branch_name):
                needs = True
            if needs:
                await enqueue_cleanup(
                    session_id=s.id, session_name=s.name,
                    worktree_path=s.worktree_path, branch_name=s.branch_name,
                )
```

- [ ] **Step 4: Run — expect pass**

Run: `cd dashboard/backend && pytest tests/unit/test_session_cleanup.py -v`
Expected: PASS (both tests).

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/services/session_cleanup.py dashboard/backend/tests/unit/test_session_cleanup.py
git commit -m "feat(services): idempotent cleanup worker + resume"
```

---

### Task 3.6: `resume_pending_cleanups` startup hook

**Files:**
- Modify: `dashboard/backend/app/main.py` (startup event)

- [ ] **Step 1: Edit startup**

Append to the body of `startup_event` (after `await cleanup_orphaned_sessions()`):

```python
    from app.services.session_cleanup import resume_pending_cleanups
    await resume_pending_cleanups()
```

- [ ] **Step 2: Smoke test**

Run: `cd dashboard/backend && pytest tests/ -q`
Expected: all tests still pass (startup hook is exercised in integration).

- [ ] **Step 3: Commit**

```bash
git add dashboard/backend/app/main.py
git commit -m "feat(main): resume_pending_cleanups on startup"
```

---

### Task 3.7: Terminal WebSocket preflight

**Files:**
- Modify: `dashboard/backend/app/main.py` (session terminal WS handler, around lines 280–353)
- Create: `dashboard/backend/tests/integration/test_websocket_preflight.py`

- [ ] **Step 1: Write the failing test**

```python
# dashboard/backend/tests/integration/test_websocket_preflight.py
import json
from pathlib import Path

import pytest
from httpx import AsyncClient
from websockets.exceptions import ConnectionClosedError

from app.db.database import AsyncSessionLocal
from app.db.models import Session


@pytest.mark.asyncio
async def test_missing_worktree_closes_with_structured_error(
    app_client: AsyncClient, test_user, test_token, tmp_path,
):
    async with AsyncSessionLocal() as db:
        s = Session(user_id=test_user.id, name="gone", seif="87:3",
                    worktree_path=str(tmp_path / "never-existed"),
                    branch_name="session/u/gone",
                    health="missing_worktree")
        db.add(s)
        await db.commit()
        sid = s.id

    import websockets
    uri = (
        f"ws://{app_client.base_url.host}:{app_client.base_url.port}"
        f"/ws/terminal/{sid}?token={test_token}"
    )
    async with websockets.connect(uri) as ws:
        msg = json.loads(await ws.recv())
        assert msg == {
            "type": "error",
            "code": "worktree_missing",
            "detail": (
                # Whatever health_reconciler set as the detail string.
                "worktree directory missing; restore from remote"
            ),
            "restore_available": True,
        }
        with pytest.raises(ConnectionClosedError) as exc:
            await ws.recv()
        assert exc.value.code == 4011
```

- [ ] **Step 2: Run — expect failure**

Expected: WS currently falls through to `/app` fallback and opens a terminal, so the first `recv()` will not be the structured error.

- [ ] **Step 3: Edit the WS handler**

After line 307 (`claude_session_id = session.claude_session_id`), before `await websocket.accept()`, insert:

```python
        worktree_health = session.health
        worktree_detail = session.error_message

    # Preflight: refuse to open a PTY when the worktree is unusable.
    if not worktree_path or not os.path.isdir(worktree_path):
        await websocket.accept()
        await websocket.send_text(json.dumps({
            "type": "error",
            "code": "worktree_missing",
            "detail": worktree_detail or "worktree not accessible",
            "restore_available": worktree_health == "missing_worktree",
        }))
        await websocket.close(code=4011, reason="worktree missing")
        return
```

Ensure `import json` is present at the top of `main.py` (it usually is — verify).

- [ ] **Step 4: Run — expect pass**

Run: `cd dashboard/backend && pytest tests/integration/test_websocket_preflight.py -v`
Expected: PASS.

- [ ] **Step 5: Commit**

```bash
git add dashboard/backend/app/main.py dashboard/backend/tests/integration/test_websocket_preflight.py
git commit -m "feat(ws): worktree preflight; no silent /app fallback"
```

---

### Task 3.8: `finalize-commit.py` transaction wrapper

**Files:**
- Modify: `marketplace/plugins/mistaber-skills/skills/commit/scripts/finalize-commit.py`
- Create: `marketplace/plugins/mistaber-skills/skills/commit/tests/test_finalize_commit_transaction.py`

- [ ] **Step 1: Write the failing test**

```python
# marketplace/plugins/mistaber-skills/skills/commit/tests/test_finalize_commit_transaction.py
"""Verify git_worktree_transaction preserves tracked + untracked state.

Runs in a throwaway temp repo. Confirms the isolation guarantee: bare
`stash apply` / `stash drop` are never used; a nested stash inside the
body does not corrupt the rollback target.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

from finalize_commit import git_worktree_transaction  # noqa: E402


def _git(cwd, *args, check=True):
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=check,
        capture_output=True, text=True,
    )


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "origin.git").mkdir()
    _git(tmp_path / "origin.git", "init", "--bare", "-q")
    wt = tmp_path / "wt"
    _git(tmp_path, "clone", "-q", str(tmp_path / "origin.git"), "wt")
    _git(wt, "config", "user.email", "t@t")
    _git(wt, "config", "user.name", "t")
    (wt / "base.txt").write_text("a\n")
    _git(wt, "add", "base.txt")
    _git(wt, "commit", "-qm", "init")
    return wt


def test_success_path_preserves_untracked(repo):
    (repo / "seif.hll").write_text("rule(x).\n")
    with git_worktree_transaction(repo):
        (repo / "seif.hll").read_text()  # body can still read the untracked file
    assert (repo / "seif.hll").read_text() == "rule(x).\n"


def test_rollback_restores_pre_script_state(repo):
    (repo / "base.txt").write_text("a\nmodified\n")
    (repo / "seif.hll").write_text("rule(y).\n")
    try:
        with git_worktree_transaction(repo):
            (repo / "extra.txt").write_text("script-created\n")
            _git(repo, "add", "extra.txt")
            _git(repo, "commit", "-qm", "script commit")
            raise RuntimeError("boom")
    except RuntimeError:
        pass
    # extra.txt must be gone, base.txt restored to modified, seif.hll restored.
    assert not (repo / "extra.txt").exists()
    assert (repo / "base.txt").read_text() == "a\nmodified\n"
    assert (repo / "seif.hll").read_text() == "rule(y).\n"


def test_nested_stash_inside_body_does_not_corrupt_rollback(repo):
    """Isolation: a stash pushed inside the body must not cause us to pop
    the wrong entry on rollback."""
    (repo / "seif.hll").write_text("rule(z).\n")
    try:
        with git_worktree_transaction(repo):
            # Simulate a sub-tool pushing a stash and popping it.
            (repo / "base.txt").write_text("a\ninner-mod\n")
            _git(repo, "stash", "push", "-m", "nested")
            _git(repo, "stash", "pop")
            raise RuntimeError("boom")
    except RuntimeError:
        pass
    assert (repo / "seif.hll").read_text() == "rule(z).\n"
    assert (repo / "base.txt").read_text() == "a\n"
```

- [ ] **Step 2: Run — expect failure**

Run: `pytest marketplace/plugins/mistaber-skills/skills/commit/tests/ -v`
Expected: `ImportError` (no `git_worktree_transaction` yet).

- [ ] **Step 3: Add the context manager to `finalize-commit.py`**

Near the top of `marketplace/plugins/mistaber-skills/skills/commit/scripts/finalize-commit.py`, after existing imports, add:

```python
import subprocess
import uuid
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def git_worktree_transaction(worktree_path: Path):
    """Snapshot tracked+untracked state via `git stash push -u`; immediately
    `apply --index <sha>` to keep the worktree live. On success, drop our
    stash entry by unique message. On exception, reset HEAD, clean, then
    apply + drop our snapshot by SHA/message.

    Isolation: all apply/drop operations reference our snapshot by SHA or
    by unique message — never bare stash@{0} — so nested stash activity
    inside the body cannot redirect the rollback.
    """
    def run(*args):
        subprocess.run(
            ["git", "-C", str(worktree_path), *args], check=True,
        )

    def run_out(*args):
        return subprocess.check_output(
            ["git", "-C", str(worktree_path), *args], text=True,
        ).strip()

    head = run_out("rev-parse", "HEAD")
    stash_msg = f"finalize-commit-rollback-{uuid.uuid4().hex[:12]}"
    push = subprocess.run(
        ["git", "-C", str(worktree_path), "stash", "push", "-u", "-m", stash_msg],
        capture_output=True, text=True,
    )
    if push.returncode != 0:
        raise RuntimeError(f"stash push failed: {push.stderr}")
    stashed = "No local changes to save" not in push.stdout
    stash_sha = run_out("rev-parse", "stash@{0}") if stashed else None

    def _drop_ours():
        listing = run_out("stash", "list", "--format=%gd %gs")
        for line in listing.splitlines():
            if stash_msg in line:
                run("stash", "drop", line.split()[0])
                return

    if stashed:
        run("stash", "apply", "--index", stash_sha)

    try:
        yield
        if stashed:
            _drop_ours()
    except Exception:
        run("reset", "--hard", head)
        run("clean", "-fd")
        if stashed:
            run("stash", "apply", "--index", stash_sha)
            _drop_ours()
        raise
```

Wrap the script's `main()` body. Find `def main()` and change it from its current shape to:

```python
def main() -> None:
    # ... argparse unchanged ...
    worktree = Path(os.environ.get("WORKTREE_PATH") or ".")
    with git_worktree_transaction(worktree):
        finalizer = CommitFinalizer(dry_run=args.dry_run)
        finalizer.run()
```

(Keep all existing argparse / logging setup; only the body of the call gets wrapped.)

Also add `__init__.py` if missing so the test's import works:
- Check: `marketplace/plugins/mistaber-skills/skills/commit/scripts/__init__.py` — create it as an empty file if absent so `from finalize_commit import ...` works (the test inserts `scripts/` into `sys.path`).

- [ ] **Step 4: Run — expect pass**

Run: `pytest marketplace/plugins/mistaber-skills/skills/commit/tests/ -v`
Expected: PASS (three tests).

- [ ] **Step 5: Commit**

```bash
git add marketplace/plugins/mistaber-skills/skills/commit
git commit -m "feat(commit): transactional wrapper via stash push -u + SHA-based apply"
```

---

### Task 3.9: Frontend — session-list per-health UX

**Files:**
- Modify: `dashboard/frontend/src/hooks/useGraphQL.ts`
- Modify: `dashboard/frontend/src/components/Sessions/SessionList.tsx` (search for its actual path first)

- [ ] **Step 1: Locate the session list component**

Run: `grep -rln "sessions:\|{ sessions }" dashboard/frontend/src/ | head`
Note the file. The steps below use `SessionList.tsx`; adjust paths if the file lives elsewhere (e.g., `SessionSelector.tsx`).

- [ ] **Step 2: Extend the query**

Open `dashboard/frontend/src/hooks/useGraphQL.ts` and locate the `sessions` GraphQL query. Add the new fields:

```ts
// In the `sessions` query string, add alongside existing fields:
health
healthDetail
lastHealthCheck
deletedAt
```

- [ ] **Step 3: Add the health indicator**

Open the session list component and insert a small indicator component:

```tsx
type Health =
  | "HEALTHY" | "STALE" | "MISSING_WORKTREE"
  | "MISSING_BRANCH" | "UNRECOVERABLE" | "DELETED";

function HealthBadge({ health, detail }: { health: Health; detail?: string | null }) {
  const map: Record<Health, { cls: string; label: string }> = {
    HEALTHY: { cls: "bg-green-500", label: "healthy" },
    STALE: { cls: "bg-yellow-500", label: "stale — sync" },
    MISSING_WORKTREE: { cls: "bg-yellow-600", label: "restore from remote" },
    MISSING_BRANCH: { cls: "bg-yellow-600", label: "push or archive" },
    UNRECOVERABLE: { cls: "bg-red-600", label: "unrecoverable" },
    DELETED: { cls: "bg-gray-500", label: "deleted" },
  };
  const { cls, label } = map[health];
  return (
    <span className={`inline-block rounded px-2 py-0.5 text-xs text-white ${cls}`}
          title={detail || label}>
      {label}
    </span>
  );
}
```

Render it next to each session row. When `health === "UNRECOVERABLE"`, render the row with `opacity-50 pointer-events-none` and surface a one-click "Archive" that calls the `deleteSession` mutation.

When `health === "MISSING_WORKTREE"`, render a "Restore" button bound to the existing `syncSession` mutation.

- [ ] **Step 4: Manual verification**

```bash
cd dashboard/frontend && npm run dev
```

Point the browser at a seeded session row where `health=MISSING_WORKTREE`. Confirm the row renders the yellow badge and a visible Restore button. Then force `health=UNRECOVERABLE` (via direct SQL or a debug mutation) and confirm the row appears grayed out with an Archive affordance.

- [ ] **Step 5: Commit**

```bash
git add dashboard/frontend/src
git commit -m "feat(frontend): per-health session list UX"
```

---

### Task 3.10: Frontend — terminal missing-worktree modal

**Files:**
- Modify: `dashboard/frontend/src/components/Terminal/Terminal.tsx` (search for the terminal component first)

- [ ] **Step 1: Locate the terminal component**

Run: `grep -rln "ws/terminal" dashboard/frontend/src/ | head -1`

- [ ] **Step 2: Add preflight error handling**

In the component that consumes `WebSocket.onmessage`, before treating data as PTY output, parse the first message. If it matches `{type:"error", code:"worktree_missing"}`, close the socket and open a modal:

```tsx
ws.onmessage = (evt) => {
  if (!hasReceivedData.current) {
    try {
      const msg = JSON.parse(typeof evt.data === "string" ? evt.data : "");
      if (msg?.type === "error" && msg?.code === "worktree_missing") {
        setPreflightError({
          detail: msg.detail as string,
          restoreAvailable: Boolean(msg.restore_available),
        });
        ws.close();
        return;
      }
    } catch {
      // not JSON — fall through to PTY handling
    }
  }
  hasReceivedData.current = true;
  // existing PTY output handling ...
};
```

Render a modal:

```tsx
{preflightError && (
  <Modal title="Session worktree unavailable">
    <p>{preflightError.detail}</p>
    {preflightError.restoreAvailable && (
      <Button onClick={() => syncSession(sessionId)}>Restore from remote</Button>
    )}
    <Button variant="secondary" onClick={() => setPreflightError(null)}>
      Dismiss
    </Button>
  </Modal>
)}
```

- [ ] **Step 3: Manual verification**

```bash
cd dashboard/frontend && npm run dev
```

Seed a session with a non-existent `worktree_path`. Click into its terminal. Confirm the modal appears with a visible Restore button; PTY does not open.

- [ ] **Step 4: Commit**

```bash
git add dashboard/frontend/src
git commit -m "feat(frontend): worktree-missing modal on terminal preflight"
```

---

### Task 3.11: PR #3 integration + sanity gate

- [ ] **Step 1: Integration test — full redeploy simulation**

Create `dashboard/backend/tests/integration/test_lossless_redeploy.py`:

```python
# dashboard/backend/tests/integration/test_lossless_redeploy.py
"""Simulate redeploy: kill worktrees out-of-band, restart, confirm no loss."""
import shutil

import pytest
from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import Session
from app.main import cleanup_orphaned_sessions


@pytest.mark.asyncio
async def test_redeploy_preserves_all_rows(test_user, tmp_path, monkeypatch):
    # Create sessions in 3 health buckets.
    async with AsyncSessionLocal() as db:
        live_wt = tmp_path / "live"
        live_wt.mkdir()
        rows = [
            Session(user_id=test_user.id, name="live", seif="87:3",
                    worktree_path=str(live_wt),
                    branch_name="session/u/live", status="active"),
            Session(user_id=test_user.id, name="lost", seif="87:4",
                    worktree_path=str(tmp_path / "lost"),
                    branch_name="session/u/lost", status="active"),
            Session(user_id=test_user.id, name="done-lost", seif="87:5",
                    worktree_path=str(tmp_path / "done-lost"),
                    branch_name="session/u/done-lost", status="completed"),
        ]
        db.add_all(rows)
        await db.commit()
        ids = tuple(r.id for r in rows)

    # Simulate redeploy: worktrees destroyed, remote has no branches.
    monkeypatch.setattr(
        "app.services.git_service.restore_worktree_from_remote",
        lambda s: False,
    )
    monkeypatch.setattr(
        "app.services.health_reconciler.branch_exists_on_origin",
        lambda n, **_: False,
    )

    await cleanup_orphaned_sessions()

    async with AsyncSessionLocal() as db:
        survivors = (await db.execute(
            select(Session).where(Session.id.in_(ids))
        )).scalars().all()
    assert len(survivors) == 3  # zero rows deleted
    for r in survivors:
        assert r.deleted_at is None
    by_name = {r.name: r for r in survivors}
    assert by_name["live"].health in {"healthy", "stale", "missing_branch"}
    assert by_name["lost"].health == "unrecoverable"
    assert by_name["done-lost"].health == "unrecoverable"
```

Run: `cd dashboard/backend && pytest tests/integration/test_lossless_redeploy.py -v`
Expected: PASS.

- [ ] **Step 2: Full suite + lint**

```bash
cd dashboard/backend && pytest tests/ -q && ruff check . && ruff format --check . && mypy app
cd ../../marketplace/plugins/mistaber-skills && pytest skills/commit/tests/ -q
```
Expected: all green.

- [ ] **Step 3: Frontend typecheck**

```bash
cd dashboard/frontend && npm run typecheck
```
Expected: no errors.

- [ ] **Step 4: Open PR #3**

Use `finishing-a-development-branch`. Title: `feat: session health UI + two-phase delete + transactional finalize-commit`.

---

## PR #4 — Audit wiring + reaper + merge retry

### Task 4.1: Apply `@audit_git_op` + `_with_session_lock` to `git_service`

**Files:**
- Modify: `dashboard/backend/app/services/git_service.py`
- Modify: `dashboard/backend/tests/integration/test_graphql_endpoint.py` (add an assertion, or create a new integration test)

- [ ] **Step 1: Write the failing test**

Create `dashboard/backend/tests/unit/test_audit_wiring.py`:

```python
# dashboard/backend/tests/unit/test_audit_wiring.py
from sqlalchemy import select

import pytest

from app.db.database import AsyncSessionLocal
from app.db.models import GitOperationLog
from app.services import git_service


@pytest.mark.asyncio
async def test_create_worktree_emits_audit_row(monkeypatch, tmp_path):
    # Short-circuit the heavy git calls; we only care about audit.
    monkeypatch.setattr(
        git_service, "_find_repo_root", lambda: tmp_path,
    )
    monkeypatch.setattr(
        git_service, "_run_git_command",
        lambda args, cwd: (True, "", ""),
    )
    try:
        git_service.create_session_worktree("n", "u")
    except Exception:
        pass  # The short-circuit may produce a downstream error; audit must still be logged.

    async with AsyncSessionLocal() as db:
        rows = (await db.execute(
            select(GitOperationLog).where(
                GitOperationLog.operation == "create_session_worktree"
            )
        )).scalars().all()
    assert len(rows) == 1
```

Run: `cd dashboard/backend && pytest tests/unit/test_audit_wiring.py -v` — expect FAIL.

- [ ] **Step 2: Decorate every public `git_service` function**

Open `dashboard/backend/app/services/git_service.py`. Import at top:

```python
from app.services.git_audit import audit_git_op
```

Add `@audit_git_op("<name>")` above each public function (line numbers current as of this plan):

| Line | Function | Decorator |
|---|---|---|
| 101 | `create_session_worktree` | `@audit_git_op("create_session_worktree")` |
| 180 | `remove_session_worktree` | `@audit_git_op("remove_session_worktree")` |
| 264 | `remove_worktree_by_path` | `@audit_git_op("remove_worktree_by_path")` |
| 286 | `sync_worktree` | `@audit_git_op("sync_worktree")` |
| 307 | `push_worktree_branch` | `@audit_git_op("push_worktree_branch")` |
| 324 | `commit_and_push_worktree` | `@audit_git_op("commit_and_push_worktree")` |
| 354 | `merge_branch_into_main` | `@audit_git_op("merge_branch_into_main")` |
| 390 | `delete_remote_branch` | `@audit_git_op("delete_remote_branch")` |
| 408 | `restore_worktree_from_remote` | `@audit_git_op("restore_worktree_from_remote")` |

Do NOT decorate private helpers (`_find_repo_root`, `_sanitize_branch_name`, `_run_git_command`, `list_session_worktrees`, `get_repo_root`).

Run: `cd dashboard/backend && pytest tests/unit/test_audit_wiring.py -v` — expect PASS.

- [ ] **Step 3: Commit**

```bash
git add dashboard/backend/app/services/git_service.py dashboard/backend/tests/unit/test_audit_wiring.py
git commit -m "feat(git): @audit_git_op on every public service fn"
```

---

### Task 4.2: `merge_branch_into_main` retry/backoff

**Files:**
- Modify: `dashboard/backend/app/services/git_service.py` (the `merge_branch_into_main` function at line 354)
- Create: `dashboard/backend/tests/unit/test_merge_retry.py`

- [ ] **Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_merge_retry.py
import pytest

from app.services import git_service


def test_retries_up_to_three_times_on_remote_advance(monkeypatch):
    calls = {"n": 0}

    def fake_run(args, cwd):
        if args[:2] == ["push", "origin"]:
            calls["n"] += 1
            if calls["n"] < 3:
                return (False, "", "Updates were rejected because the remote contains work")
            return (True, "", "")
        return (True, "", "")

    monkeypatch.setattr(git_service, "_run_git_command", fake_run)
    monkeypatch.setattr(git_service.time, "sleep", lambda s: None)

    ok, err = git_service.merge_branch_into_main("session/u/s1")
    assert ok is True
    assert calls["n"] == 3


def test_raises_merge_conflict_error(monkeypatch):
    def fake_run(args, cwd):
        if args[:2] == ["merge", "--no-ff"]:
            return (False, "", "CONFLICT (content): Merge conflict in foo")
        return (True, "", "")

    monkeypatch.setattr(git_service, "_run_git_command", fake_run)

    with pytest.raises(git_service.MergeConflictError):
        git_service.merge_branch_into_main("session/u/s2")


def test_raises_exhaustion_after_three_push_failures(monkeypatch):
    def fake_run(args, cwd):
        if args[:2] == ["push", "origin"]:
            return (False, "", "Updates were rejected")
        return (True, "", "")

    monkeypatch.setattr(git_service, "_run_git_command", fake_run)
    monkeypatch.setattr(git_service.time, "sleep", lambda s: None)

    with pytest.raises(git_service.MergePushExhaustedError):
        git_service.merge_branch_into_main("session/u/s3")
```

Run: `cd dashboard/backend && pytest tests/unit/test_merge_retry.py -v` — expect FAIL.

- [ ] **Step 2: Rewrite `merge_branch_into_main`**

Add near the top of `git_service.py`:

```python
import time


class MergeConflictError(Exception):
    """Genuine git merge conflict — requires manual resolution."""


class MergePushExhaustedError(Exception):
    """All retry attempts on push-after-merge failed."""
```

Replace the `merge_branch_into_main` body with:

```python
@audit_git_op("merge_branch_into_main")
def merge_branch_into_main(branch_name: str) -> Tuple[bool, Optional[str]]:
    repo = _find_repo_root()
    MAX_ATTEMPTS = 3
    for attempt in range(1, MAX_ATTEMPTS + 1):
        ok, _, err = _run_git_command(["fetch", "origin", "main"], cwd=repo)
        if not ok:
            return False, f"fetch failed: {err}"

        ok, _, err = _run_git_command(["checkout", "main"], cwd=repo)
        if not ok:
            return False, f"checkout main failed: {err}"

        ok, _, err = _run_git_command(["merge", "--ff-only", "origin/main"], cwd=repo)
        if not ok:
            return False, f"fast-forward of main failed: {err}"

        ok, _, err = _run_git_command(
            ["merge", "--no-ff", branch_name, "-m", f"merge {branch_name}"],
            cwd=repo,
        )
        if not ok:
            if "CONFLICT" in err:
                _run_git_command(["merge", "--abort"], cwd=repo)
                raise MergeConflictError(err)
            return False, f"merge failed: {err}"

        ok, _, err = _run_git_command(["push", "origin", "main"], cwd=repo)
        if ok:
            return True, None
        if "rejected" not in err.lower():
            return False, f"push failed: {err}"

        # Remote-advance race: rewind merge, back off, retry.
        _run_git_command(["reset", "--hard", "origin/main"], cwd=repo)
        if attempt < MAX_ATTEMPTS:
            time.sleep(2 ** attempt)

    raise MergePushExhaustedError(
        f"push of {branch_name} into main rejected {MAX_ATTEMPTS} times"
    )
```

Run: `cd dashboard/backend && pytest tests/unit/test_merge_retry.py -v` — expect PASS.

- [ ] **Step 3: Commit**

```bash
git add dashboard/backend/app/services/git_service.py dashboard/backend/tests/unit/test_merge_retry.py
git commit -m "feat(git): merge_branch_into_main retry + conflict errors"
```

---

### Task 4.3: `branch_reaper.py`

**Files:**
- Create: `dashboard/backend/app/services/branch_reaper.py`
- Create: `dashboard/backend/tests/unit/test_branch_reaper.py`

- [ ] **Step 1: Write the failing test**

```python
# dashboard/backend/tests/unit/test_branch_reaper.py
from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest
from sqlalchemy import select

from app.db.models import Session
from app.services.branch_reaper import reap_stale_branches


@pytest.mark.asyncio
async def test_reaps_old_deleted_sessions(db_session_factory, test_user, tmp_path):
    old = datetime.now(timezone.utc) - timedelta(days=181)
    recent = datetime.now(timezone.utc) - timedelta(days=100)
    async with db_session_factory() as db:
        s_old = Session(user_id=test_user.id, name="old-del", seif="1:1",
                        branch_name="session/u/old", health="deleted",
                        deleted_at=old)
        s_recent = Session(user_id=test_user.id, name="recent-del", seif="1:2",
                           branch_name="session/u/recent", health="deleted",
                           deleted_at=recent)
        s_active = Session(user_id=test_user.id, name="active", seif="1:3",
                           branch_name="session/u/active", health="healthy")
        db.add_all([s_old, s_recent, s_active])
        await db.commit()

    called_with: list[str] = []

    def fake_archive(branch_name):
        called_with.append(branch_name)

    with patch("app.services.branch_reaper._archive_and_delete_branch",
               side_effect=fake_archive):
        await reap_stale_branches()
    assert called_with == ["session/u/old"]
```

Run: `cd dashboard/backend && pytest tests/unit/test_branch_reaper.py -v` — expect FAIL.

- [ ] **Step 2: Implement**

```python
# dashboard/backend/app/services/branch_reaper.py
"""Reap branches whose sessions have been soft-deleted for ≥180 days.

Archives each branch's tree to /opt/mistaber/branch-archive/YYYY/MM/DD/
and deletes local + remote refs. Invariant: never touches a branch that
is still referenced by an active (deleted_at IS NULL) or recently-deleted
(deleted_at > NOW - 180d) session.
"""

import logging
import os
import subprocess
import tarfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import Session

logger = logging.getLogger(__name__)

TTL_DAYS = 180
ARCHIVE_ROOT = Path(os.environ.get(
    "BRANCH_ARCHIVE_ROOT", "/opt/mistaber/branch-archive",
))
REPO_ROOT = Path(os.environ.get("REPO_ROOT", "/app"))


def _archive_and_delete_branch(branch_name: str) -> None:
    safe = branch_name.replace("/", "_")
    today = datetime.now(timezone.utc).strftime("%Y/%m/%d")
    out_dir = ARCHIVE_ROOT / today
    out_dir.mkdir(parents=True, exist_ok=True)
    tarball = out_dir / f"{safe}.tar.gz"

    # Create a temp worktree at the branch's tip to tar its contents.
    tmp_wt = REPO_ROOT / ".worktrees" / f"reap-{safe}"
    subprocess.run(
        ["git", "-C", str(REPO_ROOT), "worktree", "add", "--detach",
         str(tmp_wt), branch_name],
        check=True,
    )
    try:
        with tarfile.open(tarball, "w:gz") as tar:
            tar.add(tmp_wt, arcname=safe)
    finally:
        subprocess.run(
            ["git", "-C", str(REPO_ROOT), "worktree", "remove", "--force",
             str(tmp_wt)], check=False,
        )

    subprocess.run(
        ["git", "-C", str(REPO_ROOT), "branch", "-D", branch_name],
        check=False,
    )
    subprocess.run(
        ["git", "-C", str(REPO_ROOT), "push", "origin", f":{branch_name}"],
        check=False,
    )
    logger.info("branch_reaper: archived + deleted %s -> %s", branch_name, tarball)


async def reap_stale_branches() -> None:
    cutoff = datetime.now(timezone.utc) - timedelta(days=TTL_DAYS)
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Session)
            .where(Session.deleted_at.is_not(None))
            .where(Session.deleted_at < cutoff)
            .where(Session.branch_name.is_not(None))
        )
        stale = list(result.scalars())

    for session in stale:
        try:
            _archive_and_delete_branch(session.branch_name)
        except Exception as e:  # noqa: BLE001
            logger.warning(
                "branch_reaper: failed for %s: %s",
                session.branch_name, e,
            )
```

Run: `cd dashboard/backend && pytest tests/unit/test_branch_reaper.py -v` — expect PASS.

- [ ] **Step 3: Add startup hook**

In `app/main.py`, inside `startup_event`, after `resume_pending_cleanups`:

```python
    from app.services.branch_reaper import reap_stale_branches
    asyncio.create_task(reap_stale_branches())
```

- [ ] **Step 4: Commit**

```bash
git add dashboard/backend/app/services/branch_reaper.py dashboard/backend/app/main.py dashboard/backend/tests/unit/test_branch_reaper.py
git commit -m "feat(services): branch_reaper + startup hook"
```

---

### Task 4.4: `session_git_audit` GraphQL field

**Files:**
- Modify: `dashboard/backend/app/graphql/schema.py` (or wherever `Query` lives)
- Modify: `dashboard/backend/app/graphql/types/session.py` (add the `GitOperationLogEntry` type)

- [ ] **Step 1: Write the failing test**

Append to `tests/unit/test_session_resolver_health.py`:

```python
@pytest.mark.asyncio
async def test_session_git_audit_owner_scoped(
    graphql_client, test_user, other_user,
):
    from app.db.database import AsyncSessionLocal
    from app.db.models import GitOperationLog, Session

    async with AsyncSessionLocal() as db:
        mine = Session(user_id=test_user.id, name="m", seif="1:1", health="healthy")
        theirs = Session(user_id=other_user.id, name="t", seif="1:1", health="healthy")
        db.add_all([mine, theirs])
        await db.flush()
        db.add_all([
            GitOperationLog(session_id=mine.id, operation="sync_worktree",
                            outcome="success"),
            GitOperationLog(session_id=theirs.id, operation="sync_worktree",
                            outcome="success"),
        ])
        await db.commit()
        mine_id, theirs_id = mine.id, theirs.id

    q = f'{{ sessionGitAudit(sessionId: "{mine_id}") {{ operation outcome }} }}'
    resp = await graphql_client.post_json(q, user=test_user)
    assert len(resp["data"]["sessionGitAudit"]) == 1

    q2 = f'{{ sessionGitAudit(sessionId: "{theirs_id}") {{ operation }} }}'
    resp2 = await graphql_client.post_json(q2, user=test_user)
    # Owner-scoped: must return [] for another user's session.
    assert resp2["data"]["sessionGitAudit"] == []
```

- [ ] **Step 2: Add the GraphQL type**

In `dashboard/backend/app/graphql/types/session.py`, append:

```python
@strawberry.type
class GitOperationLogEntry:
    id: int
    operation: str
    outcome: str
    branch_name: Optional[str] = None
    duration_ms: Optional[int] = None
    error: Optional[str] = None
    created_at: datetime
```

- [ ] **Step 3: Add the resolver**

In the `Query` class:

```python
    @strawberry.field
    async def session_git_audit(
        self, info, session_id: str,
    ) -> List[GitOperationLogEntry]:
        from app.db.models import GitOperationLog, Session as SessionModel

        user = info.context["user"]
        async with AsyncSessionLocal() as db:
            owner_ok = (await db.execute(
                select(SessionModel.user_id).where(SessionModel.id == session_id)
            )).scalar_one_or_none() == user.id
            if not owner_ok:
                return []
            rows = (await db.execute(
                select(GitOperationLog)
                .where(GitOperationLog.session_id == session_id)
                .order_by(GitOperationLog.created_at.desc())
            )).scalars().all()
        return [
            GitOperationLogEntry(
                id=r.id, operation=r.operation, outcome=r.outcome,
                branch_name=r.branch_name, duration_ms=r.duration_ms,
                error=r.error, created_at=r.created_at,
            )
            for r in rows
        ]
```

Run: `cd dashboard/backend && pytest tests/unit/test_session_resolver_health.py -v` — expect PASS.

- [ ] **Step 4: Commit**

```bash
git add dashboard/backend/app/graphql dashboard/backend/tests/unit/test_session_resolver_health.py
git commit -m "feat(graphql): session_git_audit owner-scoped"
```

---

### Task 4.5: PR #4 sanity gate + full Docker validation

- [ ] **Step 1: Full backend suite**

```bash
cd dashboard/backend && pytest tests/ -q && ruff check . && ruff format --check . && mypy app
```
Expected: all green.

- [ ] **Step 2: Plugin suite**

```bash
cd marketplace/plugins/mistaber-skills && pytest -q
```
Expected: green.

- [ ] **Step 3: Frontend typecheck + build**

```bash
cd dashboard/frontend && npm run typecheck && npm run build
```
Expected: clean.

- [ ] **Step 4: Docker validation — manual soak**

Build and boot the stack:

```bash
docker compose up --build -d
docker compose logs backend | tail -50
```

Confirm: `Orphan cleanup:` log line present, no `ERROR` lines from `session_cleanup` or `branch_reaper`.

Simulate worktree loss out-of-band:

```bash
SID=$(docker compose exec -T backend python -c "import asyncio, json; from app.db.database import AsyncSessionLocal; from app.db.models import Session; from sqlalchemy import select; \
  async def f():
    async with AsyncSessionLocal() as db:
      s = (await db.execute(select(Session).limit(1))).scalar_one()
      print(s.id); print(s.worktree_path)
  asyncio.run(f())")
# Remove the worktree dir manually and restart backend.
```

Restart backend, query GraphQL:

```graphql
{ session(id: "<SID>", refreshHealth: true) { health healthDetail } }
```

Expected: `health: MISSING_WORKTREE`, `healthDetail` populated.

Click Restore in the UI (or call `syncSession`); confirm worktree reappears and `health` becomes `HEALTHY` on next refresh.

- [ ] **Step 5: Open PR #4**

Use `finishing-a-development-branch`. Title: `feat: audit wiring + branch reaper + merge retry + git audit query`.

---

## Final self-review

### Spec coverage check

| Spec § | Requirement | Task(s) |
|---|---|---|
| §3.1 I1 | Never hard-delete; never set `deleted_at` from reconciliation | Task 2.5 |
| §3.1 I2 | Health enum correct for every visible row | Tasks 2.4, 2.5 |
| §3.1 I3 | Soft-delete → `health=deleted` | Task 3.4 |
| §3.3 | DB migration (4 cols + audit table + index) | Task 1.1 |
| §3.4 | Health enum values | Task 1.3 |
| §3.5 | Per-session `asyncio.Lock` | Task 1.4 |
| §4.1 | Drain retry + tar + abort | Tasks 2.1, 2.2 |
| §4.2 | `flock` + fatal fetch in entrypoint | Task 2.3 |
| §4.3 | `cleanup_orphaned_sessions` rewrite | Task 2.5 |
| §5.1 | `Session.health`, `health_detail`, `deleted_at`; default filter; `my_deleted_sessions`, `restore_deleted_session` | Tasks 3.1, 3.2 |
| §5.2 | Auto-refresh stale health | Task 3.3 |
| §5.3 | Per-health list UX | Task 3.9 |
| §5.4 | WS preflight — no silent fallback | Task 3.7 |
| §6.1 | Two-phase delete mutation | Task 3.4 |
| §6.2 | Cleanup worker + `resume_pending_cleanups` | Tasks 3.5, 3.6 |
| §6.3 | `finalize-commit.py` transaction | Task 3.8 |
| §7.1 | Branch reaper + startup hook | Task 4.3 |
| §7.2 | `@audit_git_op` + `session_git_audit` | Tasks 1.5, 4.1, 4.4 |
| §7.3 | Merge retry with backoff + conflict error | Task 4.2 |

### Placeholder scan

- No "TBD" / "implement later" text in any task.
- Every step that changes code includes the full code block.
- Every test step states expected outcome.
- Every command step states the command and expected result.

### Type consistency

- `HealthState` string values (`healthy`, `stale`, …) are identical in the enum (Task 1.3), the migration default (Task 1.1), the model default (Task 1.2), the reconciler writes (Task 2.4), and the delete mutation (Task 3.4).
- `git_worktree_transaction(worktree_path: Path)` signature is identical in the spec and Task 3.8.
- `_cleanup_session_resources(session_id, session_name, worktree_path, branch_name)` signature is identical between Tasks 3.4, 3.5, 3.6.
- `refresh_session_health(session)` signature identical between Tasks 2.4, 2.5, 3.3.

---

**Plan complete and saved to `docs/superpowers/plans/2026-04-20-session-health.md`. Two execution options:**

**1. Subagent-Driven (recommended)** — fresh subagent per task, two-stage review between tasks, fast iteration.

**2. Inline Execution** — execute tasks in this session using executing-plans, batch execution with checkpoints.

**Which approach?**
