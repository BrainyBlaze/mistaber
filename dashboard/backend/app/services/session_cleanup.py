# dashboard/backend/app/services/session_cleanup.py
"""Stub — full implementation in Task 3.5."""

from typing import Optional


async def enqueue_cleanup(
    *,
    session_id: str,
    session_name: str,
    worktree_path: Optional[str],
    branch_name: Optional[str],
) -> None:
    """Enqueue physical resource cleanup for a soft-deleted session."""
    return None  # overwritten by Task 3.5
