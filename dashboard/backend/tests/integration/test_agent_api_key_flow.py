"""End-to-end: mint → call /api/v1 route with X-API-Key → 200.

Verifies the dual-mount: /api/session (legacy JWT) stays alive,
/api/v1/session (new API-key) is now reachable.
"""

import pytest
import pytest_asyncio
from app.main import app
from app.services import session_api_key_service
from app.services.session_service import SessionService
from app.utils.security import create_access_token
from httpx import ASGITransport, AsyncClient

pytestmark = pytest.mark.asyncio

TRANSPORT = ASGITransport(app=app)


@pytest_asyncio.fixture
async def seeded_session_with_api_key(test_session, test_user):
    """Create a session + mint an API key for it. Returns (session, plaintext_key)."""
    svc = SessionService(test_session)
    session = await svc.create_session(
        user_id=test_user.id,
        name="API-Key Test Session",
        seif="YD_87_1",
    )
    plaintext, _ = await session_api_key_service.mint(
        test_session, session_id=session.id
    )
    return session, plaintext


async def test_v1_state_with_valid_key(
    mock_async_session_local, seeded_session_with_api_key
):
    session, plaintext = seeded_session_with_api_key
    async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
        resp = await client.get(
            f"/api/v1/session/{session.id}/state",
            headers={"X-API-Key": plaintext},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == session.id


async def test_v1_state_wrong_key_returns_401(
    mock_async_session_local, seeded_session_with_api_key
):
    session, _ = seeded_session_with_api_key
    async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
        resp = await client.get(
            f"/api/v1/session/{session.id}/state",
            headers={"X-API-Key": "not-the-right-key"},
        )
    assert resp.status_code == 401


async def test_legacy_jwt_mount_still_works(
    mock_async_session_local, test_session, test_user
):
    """The /api/session/* legacy tree continues serving JWT-authed requests."""
    svc = SessionService(test_session)
    session = await svc.create_session(
        user_id=test_user.id,
        name="Legacy Test Session",
        seif="YD_89_1",
    )
    token = create_access_token(test_user.id, test_user.username)
    async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
        resp = await client.get(
            f"/api/session/{session.id}/state",
            headers={"Authorization": f"Bearer {token}"},
        )
    assert resp.status_code == 200
    assert resp.json()["id"] == session.id
