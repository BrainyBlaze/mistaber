# dashboard/backend/tests/unit/test_audit_wiring.py
"""Verify every decorated git_service function emits an audit row."""

import asyncio

import pytest
from sqlalchemy import select

from app.db.models import GitOperationLog
from app.services import git_service


@pytest.mark.asyncio
async def test_create_worktree_emits_audit_row(
    test_engine,
    mock_async_session_local,
    monkeypatch,
    tmp_path,
):
    # Import AsyncSessionLocal LAZILY so the mock_async_session_local patch
    # (which replaces app.db.database.AsyncSessionLocal) is picked up.
    from app.db.database import AsyncSessionLocal

    monkeypatch.setattr(git_service, "_find_repo_root", lambda: tmp_path)
    monkeypatch.setattr(
        git_service,
        "_run_git_command",
        lambda args, cwd: (True, "", ""),
    )
    try:
        git_service.create_session_worktree("n", "u")
    except Exception:
        # Downstream may throw due to file operations; audit must still be recorded.
        pass
    # Sync wrapper schedules audit write on the current loop; yield to flush.
    await asyncio.sleep(0)
    await asyncio.sleep(0)

    async with AsyncSessionLocal() as db:
        rows = (
            (
                await db.execute(
                    select(GitOperationLog).where(
                        GitOperationLog.operation == "create_session_worktree"
                    )
                )
            )
            .scalars()
            .all()
        )
    assert len(rows) == 1


@pytest.mark.asyncio
async def test_delete_remote_branch_emits_audit_row(
    test_engine,
    mock_async_session_local,
    monkeypatch,
    tmp_path,
):
    from app.db.database import AsyncSessionLocal

    monkeypatch.setattr(git_service, "_find_repo_root", lambda: tmp_path)
    monkeypatch.setattr(
        git_service,
        "_run_git_command",
        lambda args, cwd: (True, "", ""),
    )
    git_service.delete_remote_branch("session/u/s")
    await asyncio.sleep(0)
    await asyncio.sleep(0)

    async with AsyncSessionLocal() as db:
        rows = (
            (
                await db.execute(
                    select(GitOperationLog).where(
                        GitOperationLog.operation == "delete_remote_branch",
                        GitOperationLog.branch_name == "session/u/s",
                    )
                )
            )
            .scalars()
            .all()
        )
    assert len(rows) == 1
    assert rows[0].outcome == "success"
