# dashboard/backend/tests/unit/test_cleanup_orphaned.py
from unittest.mock import patch

import pytest
from app.db.models import Session
from app.main import cleanup_orphaned_sessions
from sqlalchemy import select


@pytest.mark.asyncio
async def test_never_hard_deletes_and_never_sets_deleted_at(
    test_engine,
    mock_async_session_local,
    test_user,
    tmp_path,
):
    from app.db.database import AsyncSessionLocal

    async with AsyncSessionLocal() as db:
        # An orphaned completed session (old behavior: would db.delete).
        s1 = Session(
            user_id=test_user.id,
            name="orphan-done",
            seif="87:3",
            worktree_path=str(tmp_path / "gone"),
            branch_name="session/u/orphan-done",
            status="completed",
        )
        # An orphaned active session (old behavior: status=error).
        s2 = Session(
            user_id=test_user.id,
            name="orphan-active",
            seif="87:4",
            worktree_path=str(tmp_path / "gone2"),
            branch_name="session/u/orphan-active",
            status="active",
        )
        # A healthy session.
        wt = tmp_path / "live"
        wt.mkdir()
        s3 = Session(
            user_id=test_user.id,
            name="live",
            seif="87:5",
            worktree_path=str(wt),
            branch_name="session/u/live",
            status="active",
        )
        db.add_all([s1, s2, s3])
        await db.commit()
        ids = (s1.id, s2.id, s3.id)

    with (
        patch(
            "app.services.health_reconciler.branch_exists_on_origin",
            return_value=False,
        ),
        patch(
            "app.services.git_service.restore_worktree_from_remote",
            return_value=False,
        ),
    ):
        await cleanup_orphaned_sessions()

    async with AsyncSessionLocal() as db:
        rows = (await db.execute(select(Session).where(Session.id.in_(ids)))).scalars().all()
    assert len(rows) == 3  # No row deleted.
    for r in rows:
        assert r.deleted_at is None  # No row soft-deleted.

    by_id = {r.id: r for r in rows}
    assert by_id[s1.id].health == "unrecoverable"
    assert by_id[s2.id].health == "unrecoverable"
    assert by_id[s3.id].health in {"healthy", "stale", "missing_branch"}
