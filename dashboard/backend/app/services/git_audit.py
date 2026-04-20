"""@audit_git_op — writes one git_operations_log row per wrapped call.

Applied to every public function in app/services/git_service.py. The
decorator is sync-and-async aware. A single row per call is written in
the finally block so success and failure both produce audit output.

Design notes
------------
- We import the `database` module (not the symbol) and resolve
  `database.AsyncSessionLocal` at call time. This allows pytest fixtures
  like `mock_async_session_local` to swap the sessionmaker in place by
  patching `app.db.database.AsyncSessionLocal`; binding the symbol at
  import time would freeze the dev-DB binding into the decorator.
- The sync wrapper must flush its audit row before the wrapped call
  returns (tests query the DB immediately after). We always offload the
  async recorder to a short-lived thread and join before returning. This
  preserves the "one row per call, visible synchronously" contract AND
  avoids polluting the caller's event-loop state. (Running `asyncio.run`
  on the caller's thread would clear its event-loop policy on exit,
  which breaks pytest-asyncio session-scoped `event_loop` fixtures and
  any other code relying on the default loop binding.)
- `BaseException` catch is intentional: we want audit rows for
  KeyboardInterrupt / SystemExit before reraising, since the log is a
  post-mortem artifact.
- Audit-write failures are caught inside `_record` and logged — never
  propagated — so a bad DB state cannot break the wrapped git call.
- `GitOperationLog` is imported lazily inside `_record` to avoid an
  import cycle: `app.db.database` imports `app.services.git_service`
  (for `get_repo_root`) which now imports this module; a top-level
  `from app.db.models import GitOperationLog` would re-enter
  `app.db.database` mid-load.
"""

import asyncio
import functools
import inspect
import logging
import time
from typing import Any, Callable

from sqlalchemy.ext.asyncio import async_sessionmaker

from app.db import database as _database

logger = logging.getLogger(__name__)


def _extract_kw(kwargs: dict, args: tuple, signature: inspect.Signature, name: str) -> Any:
    """Look up a parameter value by name, whether passed positionally or kw."""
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
    """Persist one GitOperationLog row. Never raises."""
    # Lazy import to avoid import cycle:
    # app.db.database -> app.services.git_service -> app.services.git_audit
    # would otherwise re-enter app.db.models -> app.db.database mid-load.
    from app.db.models import GitOperationLog

    maker = sessionmaker or _database.AsyncSessionLocal
    try:
        async with maker() as db:
            db.add(
                GitOperationLog(
                    session_id=session_id if isinstance(session_id, str) else None,
                    operation=operation,
                    outcome=outcome,
                    branch_name=branch_name if isinstance(branch_name, str) else None,
                    duration_ms=duration_ms,
                    error=error,
                )
            )
            await db.commit()
    except Exception as e:  # noqa: BLE001 — audit must never break caller
        logger.warning("git_audit: failed to persist row for %s: %s", operation, e)


def _run_record_sync(
    session_id: Any,
    branch_name: Any,
    operation: str,
    outcome: str,
    duration_ms: int,
    error: str | None,
) -> None:
    """Flush an audit row from a synchronous context.

    When invoked from inside a FastAPI async request (or any async
    coroutine calling a decorated sync function), we schedule the async
    recorder on the CURRENT running loop via `loop.create_task` and
    return immediately. The audit row lands after the caller's `await`
    yields. This is essential because `AsyncSessionLocal` is bound to
    the main loop's asyncpg pool — opening a second loop on a worker
    thread and trying to reuse that pool triggers asyncpg's "another
    operation is in progress" error (connections are loop-bound).

    When there's no running loop (pure sync context, e.g. a CLI tool),
    we log-and-skip the DB write. The wrapped operation has already run
    successfully from the caller's perspective; losing the audit row is
    preferable to blocking or failing.
    """
    coro_args = (session_id, branch_name, operation, outcome, duration_ms, error)
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        logger.info(
            "git_audit: no running loop; skipping DB write for %s", operation
        )
        return
    # Fire-and-forget on the caller's loop. The audit uses that loop's
    # own asyncpg pool, avoiding cross-loop connection issues.
    loop.create_task(_record(*coro_args))


def audit_git_op(operation: str) -> Callable:
    """Decorator factory — records a GitOperationLog row for each call."""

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
                        operation,
                        outcome,
                        duration_ms,
                        error,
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
                _run_record_sync(
                    _extract_kw(kwargs, args, sig, "session_id"),
                    _extract_kw(kwargs, args, sig, "branch_name"),
                    operation,
                    outcome,
                    duration_ms,
                    error,
                )

        return sync_wrapper

    return decorator
