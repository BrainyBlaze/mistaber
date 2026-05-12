"""Regression: create_session_worktree must publish the new branch to origin.

Without the push step, sessions appear in the dashboard with branch_name set
and a usable local worktree, but the branch is invisible on GitHub until
commit phase or an explicit publish_session call. The user-visible symptom
is "session created in dashboard but not in git".
"""

from unittest.mock import patch

from app.services.git_service import create_session_worktree


def test_create_session_worktree_pushes_new_branch(tmp_path):
    """The new local branch must be pushed to origin so it appears on GitHub
    immediately after session creation."""
    with patch("app.services.git_service._find_repo_root", return_value=tmp_path):
        with patch("app.services.git_service._run_git_command") as mock_git:
            with patch("shutil.copy2"):
                # Sequence: rev-parse --verify (branch missing) → worktree add → push
                mock_git.side_effect = [
                    (False, "", "fatal: not a valid ref"),  # rev-parse: branch missing
                    (True, "", ""),  # worktree add -b
                    (True, "", ""),  # push -u origin
                ]

                result = create_session_worktree("YD 87:3", "user123")

            assert result.success is True
            assert result.branch_name == "session/user123/YD_87_3"

            # Last call must be the push.
            push_args = mock_git.call_args_list[-1].args[0]
            assert push_args[0] == "push", f"expected push, got: {push_args}"
            assert "-u" in push_args, f"-u upstream flag missing: {push_args}"
            assert "origin" in push_args, f"origin remote missing: {push_args}"
            assert result.branch_name in push_args, (
                f"branch name missing from push args: {push_args}"
            )


def test_create_session_worktree_succeeds_when_push_fails(tmp_path):
    """If push fails (no remote, network, branch protection), the worktree is
    still created and reported as success — local-only branch is usable.
    publish_session can retry the push later."""
    with patch("app.services.git_service._find_repo_root", return_value=tmp_path):
        with patch("app.services.git_service._run_git_command") as mock_git:
            with patch("shutil.copy2"):
                mock_git.side_effect = [
                    (False, "", "fatal: not a valid ref"),  # rev-parse: branch missing
                    (True, "", ""),  # worktree add -b
                    (False, "", "fatal: unable to access remote"),  # push fails
                ]

                result = create_session_worktree("YD 87:3", "user123")

            # Worktree creation still reports success; user can retry push
            # via publish_session. The push failure is logged to stderr.
            assert result.success is True
            assert result.error is None
