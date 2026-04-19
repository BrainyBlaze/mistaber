"""Tests for API-key / legacy-JWT dependency injection."""

import uuid
from unittest.mock import MagicMock

import pytest
from app.api.deps.legacy_jwt import legacy_require_jwt
from app.api.deps.session_key import SessionPrincipal, require_session_key
from app.db.models import Session, SessionApiKey
from app.services import session_api_key_service
from fastapi import BackgroundTasks, HTTPException
from sqlalchemy import select


@pytest.mark.asyncio
async def test_legacy_require_jwt_missing_header_raises_401():
    request = MagicMock()
    request.headers = {}
    with pytest.raises(HTTPException) as exc:
        await legacy_require_jwt(session_id="s1", request=request, db=None)
    assert exc.value.status_code == 401


def _build_request(headers: dict | None = None):
    request = MagicMock()
    request.headers = headers or {}
    return request


@pytest.mark.asyncio
async def test_require_session_key_missing_header(test_session):
    request = _build_request()
    with pytest.raises(HTTPException) as exc:
        await require_session_key(
            session_id="does-not-matter",
            request=request,
            db=test_session,
            background=None,
        )
    assert exc.value.status_code == 401
    assert "X-API-Key" in exc.value.detail


@pytest.mark.asyncio
async def test_require_session_key_unknown_key(test_session):
    request = _build_request({"X-API-Key": "does-not-exist"})
    with pytest.raises(HTTPException) as exc:
        await require_session_key(
            session_id="does-not-matter",
            request=request,
            db=test_session,
            background=None,
        )
    assert exc.value.status_code == 401


@pytest.mark.asyncio
async def test_require_session_key_wrong_session(test_session, test_user):
    sess_a = Session(
        id=str(uuid.uuid4()),
        user_id=test_user.id,
        name="a",
        seif="87:1",
        status="active",
    )
    sess_b = Session(
        id=str(uuid.uuid4()),
        user_id=test_user.id,
        name="b",
        seif="87:2",
        status="active",
    )
    test_session.add_all([sess_a, sess_b])
    await test_session.commit()

    plaintext, _ = await session_api_key_service.mint(
        test_session, session_id=sess_a.id
    )
    request = _build_request({"X-API-Key": plaintext})

    with pytest.raises(HTTPException) as exc:
        await require_session_key(
            session_id=sess_b.id,
            request=request,
            db=test_session,
            background=BackgroundTasks(),
        )
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_require_session_key_happy_path(test_session, test_user):
    sess = Session(
        id=str(uuid.uuid4()),
        user_id=test_user.id,
        name="happy",
        seif="87:3",
        status="active",
    )
    test_session.add(sess)
    await test_session.commit()

    plaintext, row = await session_api_key_service.mint(
        test_session, session_id=sess.id
    )
    request = _build_request({"X-API-Key": plaintext})

    principal = await require_session_key(
        session_id=sess.id,
        request=request,
        db=test_session,
        background=BackgroundTasks(),
    )
    assert isinstance(principal, SessionPrincipal)
    assert principal.session_id == sess.id
    assert principal.key_id == row.id


@pytest.mark.asyncio
async def test_require_session_key_touches_last_used(
    test_session, test_user, mock_async_session_local
):
    """The background task runs _touch_last_used; verify last_used_at is set."""
    sess = Session(
        id=str(uuid.uuid4()),
        user_id=test_user.id,
        name="touch",
        seif="87:1",
        status="active",
    )
    test_session.add(sess)
    await test_session.commit()

    plaintext, row = await session_api_key_service.mint(
        test_session, session_id=sess.id
    )
    request = _build_request({"X-API-Key": plaintext})
    background = BackgroundTasks()

    await require_session_key(
        session_id=sess.id,
        request=request,
        db=test_session,
        background=background,
    )

    # BackgroundTasks is awaitable — this runs the queued _touch_last_used task.
    await background()

    # Re-read the row via a fresh query and verify last_used_at was written.
    refreshed = (
        await test_session.execute(
            select(SessionApiKey).where(SessionApiKey.id == row.id)
        )
    ).scalar_one()
    # Force refresh from DB (the update happened in a separate session).
    await test_session.refresh(refreshed)
    assert refreshed.last_used_at is not None
