"""Hard-delete is the ONLY code path that may call db.delete() on a session.

The safety gate: only unrecoverable or already-soft-deleted rows owned by
the caller qualify. Everything else must go through two-phase delete first
(which lets the cleanup worker try to push pending commits to origin before
the row vanishes for good).
"""

from datetime import datetime, timezone

import pytest
from app.db.models import Session
from sqlalchemy import select


@pytest.mark.asyncio
async def test_hard_delete_unrecoverable_removes_row(
    test_engine,
    mock_async_session_local,
    test_user,
):
    from app.db.database import AsyncSessionLocal
    from app.services.session_service import SessionService

    async with AsyncSessionLocal() as db:
        s = Session(
            user_id=test_user.id,
            name="unrec",
            seif="87:3",
            health="unrecoverable",
            worktree_path=None,
            branch_name="session/u/unrec",
        )
        db.add(s)
        await db.commit()
        sid = s.id

    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        assert await service.hard_delete_session(sid, test_user.id) is True

    async with AsyncSessionLocal() as db:
        remaining = (await db.execute(select(Session).where(Session.id == sid))).scalars().first()
    assert remaining is None


@pytest.mark.asyncio
async def test_hard_delete_soft_deleted_removes_row(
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
            name="soft",
            seif="87:3",
            health="deleted",
            deleted_at=datetime.now(timezone.utc),
            deletion_reason="user",
        )
        db.add(s)
        await db.commit()
        sid = s.id

    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        assert await service.hard_delete_session(sid, test_user.id) is True

    async with AsyncSessionLocal() as db:
        assert (
            (await db.execute(select(Session).where(Session.id == sid))).scalars().first()
        ) is None


@pytest.mark.asyncio
async def test_hard_delete_refuses_healthy_row(
    test_engine,
    mock_async_session_local,
    test_user,
):
    from app.db.database import AsyncSessionLocal
    from app.services.session_service import SessionService

    async with AsyncSessionLocal() as db:
        s = Session(
            user_id=test_user.id,
            name="alive",
            seif="87:3",
            health="healthy",
        )
        db.add(s)
        await db.commit()
        sid = s.id

    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        assert await service.hard_delete_session(sid, test_user.id) is False

    async with AsyncSessionLocal() as db:
        still = (await db.execute(select(Session).where(Session.id == sid))).scalars().first()
    assert still is not None, "healthy session must survive attempted hard-delete"


@pytest.mark.asyncio
async def test_hard_delete_refuses_non_owner(
    test_engine,
    mock_async_session_local,
    test_user,
):
    from app.db.database import AsyncSessionLocal
    from app.db.models import User
    from app.services.session_service import SessionService

    async with AsyncSessionLocal() as db:
        other = User(
            username="other_hd",
            email="other_hd@ex.com",
            password_hash="x",
            status="active",
        )
        db.add(other)
        await db.flush()
        theirs = Session(
            user_id=other.id,
            name="theirs-unrec",
            seif="1:1",
            health="unrecoverable",
        )
        db.add(theirs)
        await db.commit()
        sid = theirs.id

    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        # test_user is NOT the owner — should refuse.
        assert await service.hard_delete_session(sid, test_user.id) is False

    async with AsyncSessionLocal() as db:
        still = (await db.execute(select(Session).where(Session.id == sid))).scalars().first()
    assert still is not None, "non-owner hard-delete must not remove the row"


@pytest.mark.asyncio
async def test_hard_delete_returns_false_for_missing(
    test_engine,
    mock_async_session_local,
    test_user,
):
    from app.db.database import AsyncSessionLocal
    from app.services.session_service import SessionService

    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        assert await service.hard_delete_session("nonexistent", test_user.id) is False
