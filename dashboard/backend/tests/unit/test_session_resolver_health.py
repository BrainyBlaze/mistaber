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
    hf = next(f for f in SessionGQL.__strawberry_definition__.fields
              if f.name == "health")
    # Strawberry wraps enums in StrawberryEnumDefinition, check wrapped_cls
    assert hf.type.wrapped_cls == HealthState or hf.type == HealthState


@pytest.mark.asyncio
async def test_sessions_hides_soft_deleted(
    test_engine, mock_async_session_local, test_user,
):
    """The default sessions query filters out deleted_at IS NOT NULL rows."""
    from app.db.database import AsyncSessionLocal
    from app.db.models import Session
    from app.services.session_service import SessionService

    async with AsyncSessionLocal() as db:
        live = Session(user_id=test_user.id, name="live", seif="87:3", health="healthy")
        gone = Session(
            user_id=test_user.id, name="gone", seif="87:4",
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
    test_engine, mock_async_session_local, test_user,
):
    """restore_deleted_session returns the row for the owner; None for others."""
    from app.db.database import AsyncSessionLocal
    from app.db.models import Session, User
    from app.services.session_service import SessionService

    async with AsyncSessionLocal() as db:
        other = User(username="other", email="o@ex.com", password_hash="x",
                     status="active")
        db.add(other)
        await db.flush()
        mine = Session(
            user_id=test_user.id, name="mine", seif="87:3",
            health="deleted",
            deleted_at=datetime.now(timezone.utc), deletion_reason="user",
        )
        theirs = Session(
            user_id=other.id, name="theirs", seif="87:4",
            health="deleted",
            deleted_at=datetime.now(timezone.utc), deletion_reason="user",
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
