# dashboard/backend/tests/unit/test_session_cleanup.py
from pathlib import Path

import pytest
from app.services.session_cleanup import (
    _cleanup_session_resources,
    resume_pending_cleanups,
)


@pytest.mark.asyncio
async def test_cleanup_is_idempotent(tmp_path, monkeypatch):
    """The cleanup worker is idempotent — second run is a no-op."""
    wt = tmp_path / "wt"
    wt.mkdir()

    calls: list[str] = []

    def fake_remove_worktree(path):
        calls.append(f"remove-{path}")
        Path(path).rmdir()
        return True, None

    def fake_delete_remote(branch):
        calls.append(f"delete-{branch}")
        return True, None

    monkeypatch.setattr(
        "app.services.session_cleanup.remove_worktree_by_path",
        fake_remove_worktree,
    )
    monkeypatch.setattr(
        "app.services.session_cleanup.delete_remote_branch",
        fake_delete_remote,
    )

    await _cleanup_session_resources(
        session_id="s1",
        session_name="s1",
        worktree_path=str(wt),
        branch_name="session/u/s1",
    )
    # Second run must not re-remove the worktree (already gone).
    await _cleanup_session_resources(
        session_id="s1",
        session_name="s1",
        worktree_path=str(wt),
        branch_name="session/u/s1",
    )
    assert calls.count(f"remove-{wt}") == 1
    # delete_remote_branch is safe to call twice; exact count isn't asserted.


@pytest.mark.asyncio
async def test_resume_enqueues_only_rows_with_resources(
    test_engine,
    mock_async_session_local,
    test_user,
    tmp_path,
    monkeypatch,
):
    from datetime import datetime, timezone

    from app.db.database import AsyncSessionLocal
    from app.db.models import Session

    async with AsyncSessionLocal() as db:
        # Row whose worktree still exists on disk → must be enqueued.
        live = tmp_path / "live"
        live.mkdir()
        s1 = Session(
            user_id=test_user.id,
            name="s1",
            seif="87:3",
            deleted_at=datetime.now(timezone.utc),
            deletion_reason="user",
            health="deleted",
            worktree_path=str(live),
            branch_name="session/u/s1",
        )
        # Row whose resources are already gone → no enqueue.
        s2 = Session(
            user_id=test_user.id,
            name="s2",
            seif="87:4",
            deleted_at=datetime.now(timezone.utc),
            deletion_reason="user",
            health="deleted",
            worktree_path=str(tmp_path / "gone"),
            branch_name="session/u/s2",
        )
        db.add_all([s1, s2])
        await db.commit()
        s1_id = s1.id

    monkeypatch.setattr(
        "app.services.session_cleanup.branch_exists_on_origin",
        lambda n: False,
    )

    enqueued: list[str] = []

    async def fake_enqueue(**kwargs):
        enqueued.append(kwargs["session_id"])

    monkeypatch.setattr(
        "app.services.session_cleanup.enqueue_cleanup",
        fake_enqueue,
    )
    await resume_pending_cleanups()
    assert enqueued == [s1_id]
