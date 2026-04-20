"""Compute and persist Session.health from disk + remote state.

Called from:
  - app.main.cleanup_orphaned_sessions (startup reconciliation)
  - app.graphql.resolvers.session_resolver.session (refresh_health=True
    or when last_health_check is older than REFRESH_TTL_SECONDS)

Never sets deleted_at. Only updates health, last_health_check, and the
legacy status/error_message fields for backward compatibility with
existing UI code during the transition.
"""

import logging
import os
import subprocess
from datetime import datetime, timezone
from pathlib import Path

from app.db.models import Session

logger = logging.getLogger(__name__)

REFRESH_TTL_SECONDS = 60


def branch_exists_on_origin(branch_name: str, repo_root: str | Path = "/app") -> bool:
    if not branch_name:
        return False
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_root), "rev-parse", f"origin/{branch_name}"],
            capture_output=True,
            text=True,
            check=False,
        )
        return proc.returncode == 0
    except Exception:  # pragma: no cover
        return False


def _branch_matches_remote(worktree_path: str, branch_name: str) -> bool:
    # stderr is silenced because this is a read-only probe — a stale
    # worktree .git pointer makes git print "fatal: not a git repository:
    # <admin_path>" on every call, which floods the backend logs during
    # reconciliation without changing the outcome (we return False).
    try:
        local = subprocess.check_output(
            ["git", "-C", worktree_path, "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        remote = subprocess.check_output(
            ["git", "-C", worktree_path, "rev-parse", f"origin/{branch_name}"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
        return local == remote
    except Exception:
        return False


async def refresh_session_health(session: Session) -> None:
    worktree_exists = bool(session.worktree_path and os.path.isdir(session.worktree_path))
    branch_exists = bool(session.branch_name and branch_exists_on_origin(session.branch_name))

    if worktree_exists and branch_exists:
        assert session.worktree_path is not None  # narrowed by worktree_exists
        assert session.branch_name is not None  # narrowed by branch_exists
        if _branch_matches_remote(session.worktree_path, session.branch_name):
            session.health = "healthy"
            session.error_message = None
        else:
            session.health = "stale"
            session.error_message = "worktree is behind origin"
    elif worktree_exists and not branch_exists:
        session.health = "missing_branch"
        session.error_message = "remote branch not found"
    elif not worktree_exists and branch_exists:
        session.health = "missing_worktree"
        session.error_message = "worktree directory missing; restore from remote"
    else:
        session.health = "unrecoverable"
        session.error_message = "worktree gone and branch not on origin"

    session.last_health_check = datetime.now(timezone.utc)
