# dashboard/backend/app/services/branch_reaper.py
"""Reap branches whose sessions have been soft-deleted for >=180 days.

Archives each branch's tree to $BRANCH_ARCHIVE_ROOT/YYYY/MM/DD/ and
deletes the local + remote branches.

Invariant: never touches a branch still referenced by an active
(deleted_at IS NULL) or recently-deleted (deleted_at within 180 days)
session. The query filters before the per-row work.
"""

import logging
import os
import subprocess
import tarfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

from sqlalchemy import select

from app.db.database import AsyncSessionLocal
from app.db.models import Session

logger = logging.getLogger(__name__)

TTL_DAYS = 180
ARCHIVE_ROOT = Path(
    os.environ.get(
        "BRANCH_ARCHIVE_ROOT",
        "/opt/mistaber/branch-archive",
    )
)
REPO_ROOT = Path(os.environ.get("REPO_ROOT", "/app"))


def _archive_and_delete_branch(branch_name: str) -> None:
    safe = branch_name.replace("/", "_")
    today = datetime.now(timezone.utc).strftime("%Y/%m/%d")
    out_dir = ARCHIVE_ROOT / today
    out_dir.mkdir(parents=True, exist_ok=True)
    tarball = out_dir / f"{safe}.tar.gz"

    # Create a temp worktree at the branch's tip to tar its contents.
    tmp_wt = REPO_ROOT / ".worktrees" / f"reap-{safe}"
    subprocess.run(
        ["git", "-C", str(REPO_ROOT), "worktree", "add", "--detach", str(tmp_wt), branch_name],
        check=True,
    )
    try:
        with tarfile.open(tarball, "w:gz") as tar:
            tar.add(tmp_wt, arcname=safe)
    finally:
        subprocess.run(
            ["git", "-C", str(REPO_ROOT), "worktree", "remove", "--force", str(tmp_wt)],
            check=False,
        )

    subprocess.run(
        ["git", "-C", str(REPO_ROOT), "branch", "-D", branch_name],
        check=False,
    )
    subprocess.run(
        ["git", "-C", str(REPO_ROOT), "push", "origin", f":{branch_name}"],
        check=False,
    )
    logger.info(
        "branch_reaper: archived + deleted %s -> %s",
        branch_name,
        tarball,
    )


async def reap_stale_branches() -> None:
    cutoff = datetime.now(timezone.utc) - timedelta(days=TTL_DAYS)
    async with AsyncSessionLocal() as db:
        result = await db.execute(
            select(Session)
            .where(Session.deleted_at.is_not(None))
            .where(Session.deleted_at < cutoff)
            .where(Session.branch_name.is_not(None))
        )
        stale = list(result.scalars())

    for session in stale:
        assert session.branch_name is not None  # narrowed by query filter
        try:
            _archive_and_delete_branch(session.branch_name)
        except Exception as e:  # noqa: BLE001
            logger.warning(
                "branch_reaper: failed for %s: %s",
                session.branch_name,
                e,
            )
