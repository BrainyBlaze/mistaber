from pathlib import Path
from unittest.mock import patch

import pytest

from app.db.models import Session
from app.services.health_reconciler import (
    branch_exists_on_origin,
    refresh_session_health,
)


def _make_session(**kwargs) -> Session:
    defaults = dict(id="s1", user_id="u1", name="n", seif="87:3",
                    health="healthy", worktree_path=None, branch_name=None)
    defaults.update(kwargs)
    return Session(**defaults)


@pytest.mark.asyncio
async def test_healthy_when_worktree_exists_and_branch_current(tmp_path):
    wt = tmp_path / "wt"
    wt.mkdir()
    s = _make_session(worktree_path=str(wt), branch_name="session/u/s1")
    with patch.object(__import__("app.services.health_reconciler", fromlist=["_"]),
                      "_branch_matches_remote", return_value=True), \
         patch("app.services.health_reconciler.branch_exists_on_origin",
               return_value=True):
        await refresh_session_health(s)
    assert s.health == "healthy"
    assert s.last_health_check is not None


@pytest.mark.asyncio
async def test_stale_when_worktree_exists_but_behind(tmp_path):
    wt = tmp_path / "wt"
    wt.mkdir()
    s = _make_session(worktree_path=str(wt), branch_name="session/u/s2")
    with patch.object(__import__("app.services.health_reconciler", fromlist=["_"]),
                      "_branch_matches_remote", return_value=False), \
         patch("app.services.health_reconciler.branch_exists_on_origin",
               return_value=True):
        await refresh_session_health(s)
    assert s.health == "stale"


@pytest.mark.asyncio
async def test_missing_worktree(tmp_path):
    s = _make_session(worktree_path=str(tmp_path / "gone"),
                      branch_name="session/u/s3")
    with patch("app.services.health_reconciler.branch_exists_on_origin",
               return_value=True):
        await refresh_session_health(s)
    assert s.health == "missing_worktree"


@pytest.mark.asyncio
async def test_missing_branch(tmp_path):
    wt = tmp_path / "wt"
    wt.mkdir()
    s = _make_session(worktree_path=str(wt), branch_name="session/u/s4")
    with patch("app.services.health_reconciler.branch_exists_on_origin",
               return_value=False):
        await refresh_session_health(s)
    assert s.health == "missing_branch"


@pytest.mark.asyncio
async def test_unrecoverable(tmp_path):
    s = _make_session(worktree_path=str(tmp_path / "gone"),
                      branch_name="session/u/s5")
    with patch("app.services.health_reconciler.branch_exists_on_origin",
               return_value=False):
        await refresh_session_health(s)
    assert s.health == "unrecoverable"
