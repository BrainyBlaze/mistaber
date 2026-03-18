"""Tests for refresh token service functions."""

from datetime import datetime, timedelta, timezone

import pytest
import pytest_asyncio
from app.db.models import RefreshToken, User
from app.services.auth_service import (
    AuthError,
    login_user,
    refresh_access_token,
    revoke_user_tokens,
)
from app.utils.security import hash_password, hash_refresh_token


@pytest_asyncio.fixture
async def active_user(test_session):
    user = User(
        username="refreshuser",
        email="refresh@test.com",
        password_hash=hash_password("password123"),
        status="active",
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    return user


@pytest.mark.asyncio
async def test_login_returns_refresh_token(test_session, active_user):
    user, access_token, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    assert access_token is not None
    assert refresh_token is not None
    assert len(refresh_token) >= 32


@pytest.mark.asyncio
async def test_refresh_returns_new_tokens(test_session, active_user):
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    new_access, new_refresh = await refresh_access_token(test_session, refresh_token)
    assert new_access is not None
    assert new_refresh is not None
    assert new_refresh != refresh_token  # rotated


@pytest.mark.asyncio
async def test_refresh_revokes_old_token(test_session, active_user):
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    await refresh_access_token(test_session, refresh_token)
    with pytest.raises(AuthError, match="revoked"):
        await refresh_access_token(test_session, refresh_token)


@pytest.mark.asyncio
async def test_refresh_replay_revokes_family(test_session, active_user):
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    _, new_refresh = await refresh_access_token(test_session, refresh_token)
    with pytest.raises(AuthError, match="revoked"):
        await refresh_access_token(test_session, refresh_token)
    with pytest.raises(AuthError, match="revoked"):
        await refresh_access_token(test_session, new_refresh)


@pytest.mark.asyncio
async def test_refresh_expired_token_fails(test_session, active_user):
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    token_hash = hash_refresh_token(refresh_token)
    from sqlalchemy import update
    await test_session.execute(
        update(RefreshToken)
        .where(RefreshToken.token_hash == token_hash)
        .values(expires_at=datetime.now(timezone.utc) - timedelta(hours=1))
    )
    await test_session.commit()
    with pytest.raises(AuthError, match="expired"):
        await refresh_access_token(test_session, refresh_token)


@pytest.mark.asyncio
async def test_refresh_invalid_token_fails(test_session):
    with pytest.raises(AuthError, match="Invalid"):
        await refresh_access_token(test_session, "bogus-token")


@pytest.mark.asyncio
async def test_revoke_user_tokens(test_session, active_user):
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    count = await revoke_user_tokens(test_session, active_user.id)
    assert count >= 1
    with pytest.raises(AuthError, match="revoked"):
        await refresh_access_token(test_session, refresh_token)


@pytest.mark.asyncio
async def test_logout_revokes_tokens_via_service(test_session, active_user):
    """Verify that revoke_user_tokens (used by logout) invalidates refresh tokens."""
    _, _, refresh_token = await login_user(
        test_session, "refreshuser", "password123"
    )
    count = await revoke_user_tokens(test_session, active_user.id)
    assert count >= 1
    with pytest.raises(AuthError, match="revoked"):
        await refresh_access_token(test_session, refresh_token)
