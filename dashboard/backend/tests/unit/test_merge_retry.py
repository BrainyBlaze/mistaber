# dashboard/backend/tests/unit/test_merge_retry.py
"""Retry + backoff + conflict-error semantics for merge_branch_into_main."""

import pytest
from app.services import git_service


def test_retries_up_to_three_times_on_remote_advance(
    test_engine,
    mock_async_session_local,
    monkeypatch,
):
    calls = {"push": 0}

    def fake_run(args, cwd):
        if args[:2] == ["push", "origin"]:
            calls["push"] += 1
            if calls["push"] < 3:
                return (False, "", "Updates were rejected because the remote contains work")
            return (True, "", "")
        return (True, "", "")

    monkeypatch.setattr(git_service, "_run_git_command", fake_run)
    monkeypatch.setattr(git_service, "_find_repo_root", lambda: "/tmp/fake")
    monkeypatch.setattr(git_service.time, "sleep", lambda s: None)

    ok, err = git_service.merge_branch_into_main("session/u/s1")
    assert ok is True
    assert err is None
    assert calls["push"] == 3


def test_raises_merge_conflict_error(
    test_engine,
    mock_async_session_local,
    monkeypatch,
):
    def fake_run(args, cwd):
        if args[:2] == ["merge", "--no-ff"]:
            return (False, "", "CONFLICT (content): Merge conflict in foo")
        return (True, "", "")

    monkeypatch.setattr(git_service, "_run_git_command", fake_run)
    monkeypatch.setattr(git_service, "_find_repo_root", lambda: "/tmp/fake")

    with pytest.raises(git_service.MergeConflictError):
        git_service.merge_branch_into_main("session/u/s2")


def test_raises_exhaustion_after_three_push_failures(
    test_engine,
    mock_async_session_local,
    monkeypatch,
):
    def fake_run(args, cwd):
        if args[:2] == ["push", "origin"]:
            return (False, "", "Updates were rejected")
        return (True, "", "")

    monkeypatch.setattr(git_service, "_run_git_command", fake_run)
    monkeypatch.setattr(git_service, "_find_repo_root", lambda: "/tmp/fake")
    monkeypatch.setattr(git_service.time, "sleep", lambda s: None)

    with pytest.raises(git_service.MergePushExhaustedError):
        git_service.merge_branch_into_main("session/u/s3")
