"""Guard the --resume fallback: when the claude-creds volume is reset
(e.g. token rotation, manual wipe), stored claude_session_ids in the DB
point at conversation JSONLs that no longer exist. Attempting
`claude --resume <gone_id>` in that state prints

    No conversation found with session ID: <id>

and the PTY never reaches the prompt. Before launching, we check whether
the conversation file is actually on disk."""


import pytest


@pytest.fixture
def fake_home(tmp_path, monkeypatch):
    """Isolate ~/.claude layout per test — no real filesystem."""
    monkeypatch.setenv("HOME", str(tmp_path))
    return tmp_path


def test_returns_false_when_projects_dir_missing(fake_home):
    from app.main import _claude_conversation_exists

    assert _claude_conversation_exists("any-id") is False


def test_returns_true_when_jsonl_exists_in_a_slug(fake_home):
    from app.main import _claude_conversation_exists

    sid = "abc-123"
    slug = fake_home / ".claude" / "projects" / "-app"
    slug.mkdir(parents=True)
    (slug / f"{sid}.jsonl").write_text("{}\n")
    assert _claude_conversation_exists(sid) is True


def test_returns_false_when_jsonl_missing_but_slug_dirs_exist(fake_home):
    from app.main import _claude_conversation_exists

    slug = fake_home / ".claude" / "projects" / "-app"
    slug.mkdir(parents=True)
    # Some other session's jsonl, but not the one we're looking for.
    (slug / "other-session.jsonl").write_text("{}\n")
    assert _claude_conversation_exists("missing-id") is False


def test_finds_jsonl_across_multiple_slugs(fake_home):
    from app.main import _claude_conversation_exists

    sid = "deep-session"
    root = fake_home / ".claude" / "projects"
    # Simulate several worktree slugs; the session lives in one of them.
    for slug in [
        "-app",
        "-app-.worktrees-sessions-uid1-wt1",
        "-app-.worktrees-sessions-uid2-wt2",
    ]:
        (root / slug).mkdir(parents=True)
    (root / "-app-.worktrees-sessions-uid2-wt2" / f"{sid}.jsonl").write_text("{}\n")
    assert _claude_conversation_exists(sid) is True


def test_ignores_non_directory_entries(fake_home):
    from app.main import _claude_conversation_exists

    root = fake_home / ".claude" / "projects"
    root.mkdir(parents=True)
    # A stray file alongside the slug dirs shouldn't crash the iteration.
    (root / "stray.log").write_text("noise\n")
    slug = root / "-app"
    slug.mkdir()
    sid = "real-id"
    (slug / f"{sid}.jsonl").write_text("{}\n")
    assert _claude_conversation_exists(sid) is True
    assert _claude_conversation_exists("other-id") is False
