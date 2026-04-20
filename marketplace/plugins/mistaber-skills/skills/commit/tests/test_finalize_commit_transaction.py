"""Verify git_worktree_transaction preserves tracked + untracked state.

Runs in a throwaway temp repo. Confirms the isolation guarantee: bare
`stash apply` / `stash drop` are never used; a nested stash inside the
body does not corrupt the rollback target.
"""

import os
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT_DIR = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPT_DIR))

# Import using an alias that matches the file name (finalize-commit.py has a
# hyphen which isn't a valid Python module name; the file needs to be loadable
# via its path — use importlib if needed).
import importlib.util
_spec = importlib.util.spec_from_file_location(
    "finalize_commit", str(SCRIPT_DIR / "finalize-commit.py"),
)
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
git_worktree_transaction = _mod.git_worktree_transaction


def _git(cwd, *args, check=True):
    return subprocess.run(
        ["git", "-C", str(cwd), *args], check=check,
        capture_output=True, text=True,
    )


@pytest.fixture
def repo(tmp_path):
    (tmp_path / "origin.git").mkdir()
    _git(tmp_path / "origin.git", "init", "--bare", "-q")
    wt = tmp_path / "wt"
    _git(tmp_path, "clone", "-q", str(tmp_path / "origin.git"), "wt")
    _git(wt, "config", "user.email", "t@t")
    _git(wt, "config", "user.name", "t")
    (wt / "base.txt").write_text("a\n")
    _git(wt, "add", "base.txt")
    _git(wt, "commit", "-qm", "init")
    return wt


def test_success_path_preserves_untracked(repo):
    (repo / "seif.hll").write_text("rule(x).\n")
    with git_worktree_transaction(repo):
        # Body can still read the untracked file (sanity of the "apply --index"
        # rematerialization).
        assert (repo / "seif.hll").read_text() == "rule(x).\n"
    assert (repo / "seif.hll").read_text() == "rule(x).\n"


def test_rollback_restores_pre_script_state(repo):
    (repo / "base.txt").write_text("a\nmodified\n")
    (repo / "seif.hll").write_text("rule(y).\n")
    try:
        with git_worktree_transaction(repo):
            (repo / "extra.txt").write_text("script-created\n")
            _git(repo, "add", "extra.txt")
            _git(repo, "commit", "-qm", "script commit")
            raise RuntimeError("boom")
    except RuntimeError:
        pass
    assert not (repo / "extra.txt").exists()
    assert (repo / "base.txt").read_text() == "a\nmodified\n"
    assert (repo / "seif.hll").read_text() == "rule(y).\n"


def test_nested_stash_inside_body_does_not_corrupt_rollback(repo):
    """Isolation: a stash pushed inside the body and LEFT on the stack
    must not cause us to drop the wrong entry on rollback.

    This is the load-bearing isolation test: if the wrapper used bare
    stash@{0} / stash drop, it would drop the nested entry (not ours)
    and fail to rematerialize pre-script state on apply.
    """
    (repo / "seif.hll").write_text("rule(z).\n")
    try:
        with git_worktree_transaction(repo):
            # Simulate a sub-tool stashing during the body and NOT popping.
            # The nested stash entry shifts our entry to stash@{1}.
            (repo / "nested-untracked.txt").write_text("nested\n")
            _git(repo, "stash", "push", "-u", "-m", "nested-stays")
            raise RuntimeError("boom")
    except RuntimeError:
        pass
    # Pre-script untracked must be restored, nested artifact must be gone.
    assert (repo / "seif.hll").read_text() == "rule(z).\n"
    assert (repo / "base.txt").read_text() == "a\n"
    assert not (repo / "nested-untracked.txt").exists()
    # The nested stash entry is orphaned but still on the stack; our entry
    # has been dropped. The stash list should show only the nested one.
    listing = _git(repo, "stash", "list", "--format=%gs").stdout
    assert "nested-stays" in listing
    assert "finalize-commit-rollback-" not in listing
