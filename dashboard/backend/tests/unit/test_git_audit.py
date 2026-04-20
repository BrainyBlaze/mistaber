"""Tests for the @audit_git_op decorator.

The tests assert the three core contracts:

1. A successful call emits exactly one `git_operations_log` row with
   `outcome="success"` and `error IS NULL`.
2. A raising call emits exactly one row with `outcome="failure"`,
   preserves the original exception, and records the error text.
3. An async function is supported — the decorator awaits the coroutine
   and records the row after it returns.

All three tests run under pytest-asyncio (so there IS a running loop),
which exercises the sync-wrapper's "running loop" fallback path.
"""

import asyncio

import pytest
from sqlalchemy import select

from app.db.models import GitOperationLog
from app.services.git_audit import audit_git_op


@pytest.mark.asyncio
async def test_successful_call_emits_one_row(test_engine, mock_async_session_local):
    # Import AsyncSessionLocal LAZILY so the mock_async_session_local patch
    # (which replaces app.db.database.AsyncSessionLocal) is picked up.
    from app.db.database import AsyncSessionLocal

    @audit_git_op("fake_op")
    def my_op(session_id: str, branch_name: str) -> tuple[bool, None]:
        return True, None

    my_op(session_id="s-1", branch_name="session/u/s1")
    # Sync wrapper schedules the audit write on the current loop and returns.
    # Yield so the scheduled task gets a chance to run and commit.
    await asyncio.sleep(0)
    await asyncio.sleep(0)

    async with AsyncSessionLocal() as db:
        rows = (
            (await db.execute(select(GitOperationLog).where(GitOperationLog.session_id == "s-1")))
            .scalars()
            .all()
        )
    assert len(rows) == 1
    assert rows[0].operation == "fake_op"
    assert rows[0].outcome == "success"
    assert rows[0].error is None
    assert rows[0].branch_name == "session/u/s1"


@pytest.mark.asyncio
async def test_exception_logs_failure_and_reraises(test_engine, mock_async_session_local):
    from app.db.database import AsyncSessionLocal

    @audit_git_op("fake_fail")
    def my_op(session_id: str, branch_name: str) -> None:
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError):
        my_op(session_id="s-2", branch_name="session/u/s2")
    await asyncio.sleep(0)
    await asyncio.sleep(0)

    async with AsyncSessionLocal() as db:
        rows = (
            (await db.execute(select(GitOperationLog).where(GitOperationLog.session_id == "s-2")))
            .scalars()
            .all()
        )
    assert len(rows) == 1
    assert rows[0].outcome == "failure"
    assert "boom" in (rows[0].error or "")


@pytest.mark.asyncio
async def test_async_function_supported(test_engine, mock_async_session_local):
    from app.db.database import AsyncSessionLocal

    @audit_git_op("async_op")
    async def my_async_op(session_id: str) -> int:
        return 7

    result = await my_async_op(session_id="s-3")
    assert result == 7

    async with AsyncSessionLocal() as db:
        rows = (
            (await db.execute(select(GitOperationLog).where(GitOperationLog.session_id == "s-3")))
            .scalars()
            .all()
        )
    assert len(rows) == 1 and rows[0].outcome == "success"
