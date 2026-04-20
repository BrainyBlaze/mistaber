---
applyTo: "dashboard/backend/**/*.py,dashboard/backend/**/*.yml,dashboard/backend/**/*.ini"
---

# Mistaber — backend (FastAPI / SQLAlchemy / Strawberry) PR review

Applies to `dashboard/backend/`. Layers on top of `00-base.instructions.md`.

Reference specs every reviewer should consult when a PR touches the corresponding area:
- Session lifecycle / health / soft-delete: `docs/superpowers/specs/2026-04-20-session-health-design.md` (invariants I1, I2, I3).
- Agent API key auth: `docs/superpowers/specs/2026-04-19-agent-layer-and-api-key-auth-design.md`.

## 1. Session lifecycle invariants `[CRITICAL]` unless noted

The session-health spec defines three invariants (I1/I2/I3) that the dashboard must uphold. Any backend change touching `app/services/session_service.py`, `app/services/session_cleanup.py`, `app/services/health_reconciler.py`, `app/services/branch_reaper.py`, `app/main.py` startup hooks, or `app/graphql/resolvers/session.py` is subject to:

- **I1: no silent data loss.** Only `hard_delete_session` may call `db.delete()` on a session row. Any other code path that introduces `db.delete(session)` or `await db.execute(delete(Session)…)` is `[CRITICAL]` — even if the author's intent is benign, it bypasses the soft-delete safety net.
- **I1 extension: only `delete_session` sets `deleted_at`.** Reconciliation paths (`cleanup_orphaned_sessions`, `refresh_session_health`, `branch_reaper`) must not mutate `Session.deleted_at`. A new assignment to `deleted_at` outside the mutation resolver is `[CRITICAL]`.
- **I2: `health` mirrors physical reality.** Any code that writes `Session.health` must write one of `{healthy, stale, missing_worktree, missing_branch, unrecoverable, deleted}`. A raw string not in that set is `[CRITICAL]`. New string constants should reference `app.graphql.enums.health_state.HealthState` rather than hand-typed strings — `[IMPORTANT]` if a raw string is used.
- **I3: soft-delete is final for visibility.** The default sessions resolver (`get_sessions` / equivalent) must filter `deleted_at IS NULL`. A diff that removes or weakens this filter is `[CRITICAL]`.

## 2. `hard_delete_session` safety gate `[CRITICAL]`

Any change to `SessionService.hard_delete_session` must preserve:
1. Owner scoping: `if session.user_id != user_id: return False` **before** the delete.
2. State gating: `if session.deleted_at is None and session.health != "unrecoverable": return False` **before** the delete.
3. The single `db.delete(session)` call.

A diff that loosens either gate without an accompanying test expanding the allowed states is `[CRITICAL]`.

## 3. GraphQL mutation hygiene `[IMPORTANT]` unless noted

- Every new `@strawberry.mutation` in `dashboard/backend/app/graphql/schema.py` or a resolver module must resolve `user = info.context["user"]` (or equivalent `get_current_user(...)`) **before** any DB write. A mutation without auth lookup is `[CRITICAL]`.
- Owner-scoped mutations (anything that modifies a specific session) must check `session.user_id == user.id` (or return `None`/`False`). `[CRITICAL]` if missing — verified against `docs/superpowers/specs/2026-04-20-session-health-design.md` §5.1 "no admin role introduced".
- Every new field/mutation should have a docstring. Missing: `[IMPORTANT]`.
- Every new mutation should have a corresponding pytest in `dashboard/backend/tests/unit/test_*.py` or `tests/integration/test_*.py` that covers at minimum: authenticated owner success, unauthenticated failure, non-owner failure. `[IMPORTANT]` if missing.

## 4. Alembic migration symmetry `[CRITICAL]`

Any new file in `dashboard/backend/app/db/migrations/versions/*.py` must:
- Declare `revision: str`, `down_revision: …` (not `None` unless this is the initial migration), `branch_labels`, `depends_on`.
- Define both `upgrade()` and `downgrade()`.
- Every `op.add_column` / `op.create_table` / `op.create_index` in `upgrade()` must have a matching `op.drop_column` / `op.drop_table` / `op.drop_index` in `downgrade()`, in **reverse order**.
- Every `op.create_foreign_key` should have a matching `op.drop_constraint`.

Asymmetric migrations are `[CRITICAL]` — they break the ability to roll back.

New NOT NULL columns on existing tables must have a `server_default` or a two-step migration (add nullable → backfill → set NOT NULL). A NOT NULL column without `server_default` on a populated table is `[CRITICAL]`.

## 5. `@audit_git_op` wiring `[IMPORTANT]`

Every public function in `dashboard/backend/app/services/git_service.py` that operates on a single session (accepts `session_id` or `branch_name`) must have `@audit_git_op("operation_name")` applied. A new public function without it: `[IMPORTANT]` unless the function is genuinely session-independent (e.g. `list_session_worktrees`, `get_repo_root` — these are introspection-only and correctly undecorated).

## 6. SQLAlchemy async hygiene `[CRITICAL]`

- No `db.query(...)` — use `await db.execute(select(...))`. Legacy sync patterns slipping through break under asyncpg: `[CRITICAL]`.
- Every `AsyncSessionLocal()` open must be inside an `async with` block; manual `__aenter__/__aexit__` only in test-seam code with a justifying comment.
- `subprocess.run([...], capture_output=True)` in paths that execute under a running loop: acceptable for short git commands but flag `[IMPORTANT]` if the command could take >1 second (e.g. `git fetch`, `git push`) — should be offloaded via `await asyncio.to_thread(...)` or dispatched on a background task.
- No `asyncio.run(...)` inside an async function — that creates a nested loop and will explode: `[CRITICAL]`.

## 7. Soft-assertions & error silencing `[IMPORTANT]`

- Broad `except Exception:` or `except:` blocks without re-raise and without a logging call: `[IMPORTANT]`. Exception: the `_record` / audit / background-reconcile paths where silencing is intentional (they MUST log at `warning` and MUST have a justifying comment).
- `os.path.isdir(...)`, `.exists()`, etc. in async paths is fine (they're non-blocking stat calls) but hot-path code doing filesystem polling in a tight loop should use `asyncio.to_thread` — `[NIT]`.

## 8. Frontend-visible schema changes `[IMPORTANT]`

Adding or removing a `strawberry.type` field on the `Session` GraphQL type in `dashboard/backend/app/graphql/types/session.py`:
- Must be accompanied by the corresponding addition in `dashboard/frontend/src/lib/graphql-operations.ts` — both the query selection (`SESSIONS_QUERY`) and the `GqlSession` TypeScript interface.
- If the backend adds a field that the frontend doesn't request, that's OK — frontend can adopt later. Do not flag.
- If the backend **removes** a field the frontend still requests, `[CRITICAL]` — the next frontend query will error at runtime.

## 9. Tests colocated with changes `[IMPORTANT]`

New service methods, new GraphQL resolvers, new migrations: each should have a pytest in the diff exercising success, failure, and the safety-gate path.

- `tests/unit/test_<area>.py` for pure service logic.
- `tests/integration/test_<area>.py` for WebSocket / full-stack / background-task verification.

Do not block on assertion style — only on presence.

## 10. Startup-event hygiene `[IMPORTANT]`

`app.main.startup_event` must:
- Not `await` any reconciliation code in a way that can block container readiness beyond ~2 seconds. Long-running work must go through `asyncio.create_task(...)` so uvicorn binds to the port promptly.
- Not raise on non-fatal reconciliation errors — startup must be resilient (see the in-codebase `_reconcile_bg` wrapper pattern).
- Any new `@app.on_event("startup")` handler: `[IMPORTANT]` — FastAPI's lifespan events supersede `on_event`; ideally migrate to lifespan context.

## 11. Test-env patching `[IMPORTANT]`

When a new service module writes to `AsyncSessionLocal` at module scope via `from app.db.database import AsyncSessionLocal` (bound name), the corresponding `mock_async_session_local` fixture in `dashboard/backend/tests/conftest.py` must list it in the `targets` tuple. New module with a DB write path missing from the conftest targets: `[IMPORTANT]` — tests will silently hit prod DB.

Prefer: `from app.db import database as _database` + `_database.AsyncSessionLocal()` — the attribute-lookup pattern that survives fixture patching without needing new conftest entries. Flag `[NIT]` to suggest migration when the bound-name pattern is introduced.

## 12. What NOT to flag (in addition to 00-base)

- The `@app.on_event("shutdown")` deprecation warning — already pre-existing tech debt.
- Pre-existing `declarative_base()` mypy errors surfaced by running mypy from repo root.
- Internal Strawberry enum auto-camelCase transformations (`my_field` → `myField` in SDL).
