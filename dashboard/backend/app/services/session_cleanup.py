# dashboard/backend/app/services/session_cleanup.py
"""Idempotent cleanup worker for soft-deleted sessions.

delete_session marks `deleted_at`; this module runs the physical cleanup
(worktree removal + remote branch delete) with retries + exponential
backoff. Each retry is idempotent so crashes/restarts resume cleanly.
"""

import asyncio
import logging
import os
from typing import Optional

from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import Session
from app.services.git_service import (
    delete_remote_branch,
    remove_worktree_by_path,
)
from app.services.health_reconciler import branch_exists_on_origin
from app.services.session_locks import _with_session_lock

logger = logging.getLogger(__name__)

_BACKOFF_SCHEDULE = [60, 120, 240, 480, 600, 600, 600, 600, 600, 600]


async def enqueue_cleanup(
    *,
    session_id: str,
    session_name: str,
    worktree_path: Optional[str],
    branch_name: Optional[str],
) -> None:
    """Schedule background physical cleanup for a soft-deleted session."""
    asyncio.create_task(
        _cleanup_session_resources(
            session_id=session_id,
            session_name=session_name,
            worktree_path=worktree_path,
            branch_name=branch_name,
        )
    )


async def _cleanup_session_resources(
    *,
    session_id: str,
    session_name: str,
    worktree_path: Optional[str],
    branch_name: Optional[str],
) -> None:
    async with _with_session_lock(session_id):
        for attempt, backoff in enumerate(_BACKOFF_SCHEDULE, start=1):
            try:
                if worktree_path and os.path.isdir(worktree_path):
                    ok, err = remove_worktree_by_path(worktree_path)
                    if not ok:
                        raise RuntimeError(f"remove_worktree failed: {err}")
                if branch_name:
                    # delete_remote_branch is safe on already-missing remote.
                    delete_remote_branch(branch_name)
                logger.info(
                    "session_cleanup: %s done on attempt %d",
                    session_id,
                    attempt,
                )
                return
            except Exception as e:  # noqa: BLE001
                logger.warning(
                    "session_cleanup: attempt %d/%d for %s failed: %s",
                    attempt,
                    len(_BACKOFF_SCHEDULE),
                    session_id,
                    e,
                )
                if attempt < len(_BACKOFF_SCHEDULE):
                    await asyncio.sleep(backoff)

        logger.error(
            "session_cleanup: %s exhausted retries; flagging for ops",
            session_id,
        )
        async with AsyncSessionLocal() as db:
            row = (
                await db.execute(select(Session).where(Session.id == session_id))
            ).scalar_one_or_none()
            if row:
                row.deletion_reason = (
                    f"{row.deletion_reason or ''}"
                    f" [CLEANUP_EXHAUSTED after "
                    f"{len(_BACKOFF_SCHEDULE)} attempts]"
                ).strip()
                await db.commit()


async def resume_pending_cleanups() -> None:
    """Startup hook: re-enqueue soft-deleted rows whose resources still exist."""
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Session).where(Session.deleted_at.is_not(None)))
        rows = list(result.scalars())

    for s in rows:
        needs = False
        if s.worktree_path and os.path.isdir(s.worktree_path):
            needs = True
        elif s.branch_name and branch_exists_on_origin(s.branch_name):
            needs = True
        if needs:
            await enqueue_cleanup(
                session_id=s.id,
                session_name=s.name,
                worktree_path=s.worktree_path,
                branch_name=s.branch_name,
            )
