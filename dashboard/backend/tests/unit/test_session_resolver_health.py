"""Tests for Session GraphQL type health and soft-delete fields."""

from datetime import datetime, timezone

import pytest
from app.graphql.enums.health_state import HealthState
from app.graphql.types.session import Session as SessionGQL


def test_session_gql_type_has_health_fields():
    """Session GraphQL type should have health and soft-delete fields."""
    fields = {f.name for f in SessionGQL.__strawberry_definition__.fields}
    assert "health" in fields
    assert "health_detail" in fields
    assert "last_health_check" in fields
    assert "deleted_at" in fields
    assert "deletion_reason" in fields


def test_health_state_enum_wired():
    """health field should be typed as HealthState."""
    hf = next(f for f in SessionGQL.__strawberry_definition__.fields if f.name == "health")
    # Strawberry wraps enums in StrawberryEnumDefinition, check wrapped_cls
    assert hf.type.wrapped_cls == HealthState or hf.type == HealthState


@pytest.mark.asyncio
async def test_sessions_hides_soft_deleted(
    test_engine,
    mock_async_session_local,
    test_user,
):
    """The default sessions query filters out deleted_at IS NOT NULL rows."""
    from app.db.database import AsyncSessionLocal
    from app.db.models import Session
    from app.services.session_service import SessionService

    async with AsyncSessionLocal() as db:
        live = Session(user_id=test_user.id, name="live", seif="87:3", health="healthy")
        gone = Session(
            user_id=test_user.id,
            name="gone",
            seif="87:4",
            health="deleted",
            deleted_at=datetime.now(timezone.utc),
            deletion_reason="user",
        )
        db.add_all([live, gone])
        await db.commit()

    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        active = await service.get_user_sessions(test_user.id)
        deleted = await service.get_user_deleted_sessions(test_user.id)

    active_names = {s.name for s in active}
    deleted_names = {s.name for s in deleted}
    assert "live" in active_names
    assert "gone" not in active_names
    assert "gone" in deleted_names
    assert "live" not in deleted_names


@pytest.mark.asyncio
async def test_restore_deleted_session_owner_only(
    test_engine,
    mock_async_session_local,
    test_user,
):
    """restore_deleted_session returns the row for the owner; None for others."""
    from app.db.database import AsyncSessionLocal
    from app.db.models import Session, User
    from app.services.session_service import SessionService

    async with AsyncSessionLocal() as db:
        other = User(username="other", email="o@ex.com", password_hash="x", status="active")
        db.add(other)
        await db.flush()
        mine = Session(
            user_id=test_user.id,
            name="mine",
            seif="87:3",
            health="deleted",
            deleted_at=datetime.now(timezone.utc),
            deletion_reason="user",
        )
        theirs = Session(
            user_id=other.id,
            name="theirs",
            seif="87:4",
            health="deleted",
            deleted_at=datetime.now(timezone.utc),
            deletion_reason="user",
        )
        db.add_all([mine, theirs])
        await db.commit()
        mine_id = mine.id
        theirs_id = theirs.id

    async with AsyncSessionLocal() as db:
        service = SessionService(db)
        restored = await service.restore_deleted_session(mine_id, test_user.id)
        assert restored is not None
        assert restored.deleted_at is None
        assert restored.deletion_reason is None

        not_restored = await service.restore_deleted_session(theirs_id, test_user.id)
        assert not_restored is None


@pytest.mark.asyncio
async def test_get_session_refreshes_stale_health(
    test_engine,
    mock_async_session_local,
    test_user,
    tmp_path,
):
    """When last_health_check is older than REFRESH_TTL_SECONDS, the
    session resolver refreshes health before returning."""
    from datetime import timedelta
    from unittest.mock import patch

    from app.db.database import AsyncSessionLocal
    from app.db.models import Session
    from app.graphql.resolvers.session import get_session as resolver_get_session

    wt = tmp_path / "wt"
    wt.mkdir()

    async with AsyncSessionLocal() as db:
        s = Session(
            user_id=test_user.id,
            name="stale-health",
            seif="87:3",
            worktree_path=str(wt),
            branch_name="session/u/s",
            health="healthy",
            last_health_check=datetime.now(timezone.utc) - timedelta(minutes=5),
        )
        db.add(s)
        await db.commit()
        sid = s.id

    calls: list[str] = []

    async def fake_refresh(session):
        calls.append(session.id)
        session.health = "missing_branch"
        session.last_health_check = datetime.now(timezone.utc)

    class FakeInfo:
        context = {"token": "stub"}

    with (
        patch("app.graphql.resolvers.session.get_current_user", return_value=test_user),
        patch("app.graphql.resolvers.session.refresh_session_health", side_effect=fake_refresh),
    ):
        result = await resolver_get_session(FakeInfo(), sid)

    assert result is not None
    assert result.health.value == "missing_branch"
    assert sid in calls


@pytest.mark.asyncio
async def test_get_session_skips_refresh_when_fresh(
    test_engine,
    mock_async_session_local,
    test_user,
    tmp_path,
):
    """When last_health_check is within TTL, no refresh is triggered."""
    from unittest.mock import patch

    from app.db.database import AsyncSessionLocal
    from app.db.models import Session
    from app.graphql.resolvers.session import get_session as resolver_get_session

    wt = tmp_path / "wt"
    wt.mkdir()

    async with AsyncSessionLocal() as db:
        s = Session(
            user_id=test_user.id,
            name="fresh-health",
            seif="87:3",
            worktree_path=str(wt),
            branch_name="session/u/s",
            health="healthy",
            last_health_check=datetime.now(timezone.utc),
        )
        db.add(s)
        await db.commit()
        sid = s.id

    calls: list[str] = []

    async def fake_refresh(session):
        calls.append(session.id)

    class FakeInfo:
        context = {"token": "stub"}

    with (
        patch("app.graphql.resolvers.session.get_current_user", return_value=test_user),
        patch("app.graphql.resolvers.session.refresh_session_health", side_effect=fake_refresh),
    ):
        await resolver_get_session(FakeInfo(), sid)

    assert calls == []  # not called


@pytest.mark.asyncio
async def test_session_git_audit_owner_scoped(
    test_engine,
    mock_async_session_local,
    test_user,
):
    from app.db.database import AsyncSessionLocal
    from app.db.models import GitOperationLog, Session, User
    from app.graphql.resolvers.session import session_git_audit

    async with AsyncSessionLocal() as db:
        other = User(username="other4_4", email="o44@ex.com", password_hash="x", status="active")
        db.add(other)
        await db.flush()
        mine = Session(user_id=test_user.id, name="audit-mine", seif="1:1", health="healthy")
        theirs = Session(user_id=other.id, name="audit-theirs", seif="1:1", health="healthy")
        db.add_all([mine, theirs])
        await db.flush()
        db.add_all(
            [
                GitOperationLog(session_id=mine.id, operation="sync_worktree", outcome="success"),
                GitOperationLog(session_id=theirs.id, operation="sync_worktree", outcome="success"),
            ]
        )
        await db.commit()
        mine_id = mine.id
        theirs_id = theirs.id

    class FakeInfo:
        context = {"token": "stub"}

    from unittest.mock import patch

    with patch("app.graphql.resolvers.session.get_current_user", return_value=test_user):
        mine_rows = await session_git_audit(FakeInfo(), mine_id)
        theirs_rows = await session_git_audit(FakeInfo(), theirs_id)

    assert len(mine_rows) == 1
    assert mine_rows[0].operation == "sync_worktree"
    assert theirs_rows == []  # owner-scoped: no peek at other users' audit
