# dashboard/backend/tests/unit/test_session_health_models.py
import pytest
from app.db.models import GitOperationLog, Session
from sqlalchemy import select


@pytest.mark.asyncio
async def test_session_has_health_fields(test_session, test_user):
    s = Session(
        user_id=test_user.id,
        name="yd-87-3",
        seif="87:3",
        health="healthy",
    )
    test_session.add(s)
    await test_session.commit()
    got = (await test_session.execute(select(Session).where(Session.id == s.id))).scalar_one()
    assert got.deleted_at is None
    assert got.deletion_reason is None
    assert got.last_health_check is None
    assert got.health == "healthy"


@pytest.mark.asyncio
async def test_git_operation_log_round_trip(test_session, test_user):
    s = Session(user_id=test_user.id, name="s1", seif="87:3", health="healthy")
    test_session.add(s)
    await test_session.flush()
    log = GitOperationLog(
        session_id=s.id,
        operation="create_session_worktree",
        outcome="success",
        branch_name="session/u/s1",
        duration_ms=42,
    )
    test_session.add(log)
    await test_session.commit()
    got = (
        await test_session.execute(
            select(GitOperationLog).where(GitOperationLog.session_id == s.id)
        )
    ).scalar_one()
    assert got.operation == "create_session_worktree"
    assert got.outcome == "success"
    assert got.error is None
