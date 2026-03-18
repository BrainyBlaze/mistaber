# dashboard/backend/tests/unit/test_auth_routes.py
"""Tests for auth REST endpoints (refresh, revoke)."""

import pytest
import pytest_asyncio
from app.db.models import User
from app.services.auth_service import login_user
from app.utils.security import hash_password
from httpx import ASGITransport, AsyncClient


@pytest.fixture
def app_client(mock_async_session_local):
    from app.main import app

    return app


@pytest_asyncio.fixture
async def login_tokens(test_session, mock_async_session_local):
    user = User(
        username="authtest",
        email="auth@test.com",
        password_hash=hash_password("password123"),
        status="active",
    )
    test_session.add(user)
    await test_session.commit()
    await test_session.refresh(user)
    user, access, refresh = await login_user(test_session, "authtest", "password123")
    return user, access, refresh


@pytest.mark.asyncio
async def test_refresh_returns_new_tokens(app_client, login_tokens):
    user, access, refresh = login_tokens
    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        resp = await client.post("/api/auth/refresh", json={"refresh_token": refresh})
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["refresh_token"] != refresh


@pytest.mark.asyncio
async def test_refresh_invalid_token_returns_401(app_client, mock_async_session_local):
    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        resp = await client.post("/api/auth/refresh", json={"refresh_token": "invalid-token"})
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_refresh_replay_returns_401(app_client, login_tokens):
    user, access, refresh = login_tokens
    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        resp1 = await client.post("/api/auth/refresh", json={"refresh_token": refresh})
        assert resp1.status_code == 200
        resp2 = await client.post("/api/auth/refresh", json={"refresh_token": refresh})
        assert resp2.status_code == 401


@pytest.mark.asyncio
async def test_revoke_requires_auth(app_client, mock_async_session_local):
    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        resp = await client.delete("/api/auth/refresh")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_revoke_clears_all_tokens(app_client, login_tokens):
    user, access, refresh = login_tokens
    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        resp = await client.delete(
            "/api/auth/refresh", headers={"Authorization": f"Bearer {access}"}
        )
        assert resp.status_code == 200
        resp2 = await client.post("/api/auth/refresh", json={"refresh_token": refresh})
        assert resp2.status_code == 401


@pytest.mark.asyncio
async def test_rate_limit_returns_429(app_client, mock_async_session_local):
    from app.api.auth_routes import _refresh_attempts

    _refresh_attempts.clear()

    async with AsyncClient(
        transport=ASGITransport(app=app_client), base_url="http://test"
    ) as client:
        for i in range(11):
            resp = await client.post(
                "/api/auth/refresh", json={"refresh_token": "same-token-for-rate-test"}
            )
            if i < 10:
                assert resp.status_code == 401
            else:
                assert resp.status_code == 429
