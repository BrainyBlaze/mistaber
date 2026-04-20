# dashboard/backend/tests/unit/test_branch_reaper.py
"""reap_stale_branches archives + deletes branches for sessions
soft-deleted >=180 days ago. Active or recent sessions are untouched."""

from datetime import datetime, timedelta, timezone
from unittest.mock import patch

import pytest
from app.services.branch_reaper import reap_stale_branches


@pytest.mark.asyncio
async def test_reaps_old_deleted_sessions(
    test_engine,
    mock_async_session_local,
    test_user,
):
    from app.db.database import AsyncSessionLocal
    from app.db.models import Session

    old = datetime.now(timezone.utc) - timedelta(days=181)
    recent = datetime.now(timezone.utc) - timedelta(days=100)

    async with AsyncSessionLocal() as db:
        s_old = Session(
            user_id=test_user.id,
            name="old-del",
            seif="1:1",
            branch_name="session/u/old",
            health="deleted",
            deleted_at=old,
            deletion_reason="user",
        )
        s_recent = Session(
            user_id=test_user.id,
            name="recent-del",
            seif="1:2",
            branch_name="session/u/recent",
            health="deleted",
            deleted_at=recent,
            deletion_reason="user",
        )
        s_active = Session(
            user_id=test_user.id,
            name="active",
            seif="1:3",
            branch_name="session/u/active",
            health="healthy",
        )
        db.add_all([s_old, s_recent, s_active])
        await db.commit()

    called_with: list[str] = []

    def fake_archive(branch_name):
        called_with.append(branch_name)

    with patch(
        "app.services.branch_reaper._archive_and_delete_branch",
        side_effect=fake_archive,
    ):
        await reap_stale_branches()

    assert called_with == ["session/u/old"]
