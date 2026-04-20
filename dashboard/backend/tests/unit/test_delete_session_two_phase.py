# dashboard/backend/tests/unit/test_delete_session_two_phase.py
from unittest.mock import AsyncMock, patch

import pytest
from sqlalchemy import select


@pytest.mark.asyncio
async def test_delete_marks_soft_and_enqueues_cleanup(
    test_engine,
    mock_async_session_local,
    test_user,
):
    from app.db.database import AsyncSessionLocal
    from app.db.models import Session
    from app.services.session_service import SessionService

    async with AsyncSessionLocal() as db:
        s = Session(
            user_id=test_user.id,
            name="doomed",
            seif="87:3",
            health="healthy",
            worktree_path="/tmp/doomed",
            branch_name="session/u/doomed",
        )
        db.add(s)
        await db.commit()
        sid = s.id

    with patch("app.services.session_service.enqueue_cleanup", new=AsyncMock()) as enqueue:
        async with AsyncSessionLocal() as db:
            service = SessionService(db)
            ok = await service.delete_session(sid, reason="user_requested")
    assert ok is True

    async with AsyncSessionLocal() as db:
        got = (await db.execute(select(Session).where(Session.id == sid))).scalar_one()
    assert got.deleted_at is not None
    assert got.deletion_reason == "user_requested"
    assert got.health == "deleted"
    enqueue.assert_awaited_once()


@pytest.mark.asyncio
async def test_delete_returns_false_when_session_missing(
    test_engine,
    mock_async_session_local,
):
    from app.db.database import AsyncSessionLocal
    from app.services.session_service import SessionService

    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        assert await service.delete_session("nonexistent-id") is False
