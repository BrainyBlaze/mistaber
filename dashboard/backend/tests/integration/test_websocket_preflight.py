# dashboard/backend/tests/integration/test_websocket_preflight.py
"""WebSocket terminal preflight: refuses to open a PTY when worktree is missing."""

import json

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def ws_client(test_engine, mock_async_session_local, monkeypatch):
    # Avoid real terminal spawning if we ever fall through (we shouldn't).
    monkeypatch.setenv("TERMINAL_TEST_MODE", "1")
    from app.main import app

    with TestClient(app) as c:
        yield c


@pytest.mark.asyncio
async def test_missing_worktree_closes_with_structured_error(
    ws_client,
    test_user,
    tmp_path,
):
    """When worktree_path points at a missing directory, the WS sends a
    structured error payload and closes with code 4011."""
    from app.db.database import AsyncSessionLocal
    from app.db.models import Session
    from app.utils.security import create_access_token

    # Create a session with a worktree_path that does NOT exist on disk.
    async with AsyncSessionLocal() as db:
        s = Session(
            user_id=test_user.id,
            name="gone",
            seif="87:3",
            worktree_path=str(tmp_path / "never-existed"),
            branch_name="session/u/gone",
            health="missing_worktree",
            error_message="worktree directory missing; restore from remote",
        )
        db.add(s)
        await db.commit()
        sid = s.id

    token = create_access_token(test_user.id, test_user.username)

    with ws_client.websocket_connect(f"/ws/terminal/{sid}?token={token}") as ws:
        msg = json.loads(ws.receive_text())
        assert msg["type"] == "error"
        assert msg["code"] == "worktree_missing"
        assert msg["detail"] == "worktree directory missing; restore from remote"
        assert msg["restore_available"] is True

        # After receive_text returns the error, the server closes with 4011.
        # Starlette's TestClient returns WebSocketDisconnect on next recv.
        from starlette.websockets import WebSocketDisconnect

        with pytest.raises(WebSocketDisconnect) as exc_info:
            ws.receive_text()
        assert exc_info.value.code == 4011


@pytest.mark.asyncio
async def test_unrecoverable_has_restore_false(
    ws_client,
    test_user,
    tmp_path,
):
    """When health is 'unrecoverable', restore_available=False."""
    from app.db.database import AsyncSessionLocal
    from app.db.models import Session
    from app.utils.security import create_access_token

    async with AsyncSessionLocal() as db:
        s = Session(
            user_id=test_user.id,
            name="dead",
            seif="87:3",
            worktree_path=str(tmp_path / "gone"),
            branch_name="session/u/dead",
            health="unrecoverable",
            error_message="worktree gone and branch not on origin",
        )
        db.add(s)
        await db.commit()
        sid = s.id

    token = create_access_token(test_user.id, test_user.username)
    with ws_client.websocket_connect(f"/ws/terminal/{sid}?token={token}") as ws:
        msg = json.loads(ws.receive_text())
        assert msg["code"] == "worktree_missing"
        assert msg["restore_available"] is False
