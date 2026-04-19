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


async def test_v1_rate_limit_returns_429(
    mock_async_session_local, seeded_session_with_api_key
):
    """Over-limit requests to the v1 mount return 429."""
    import app.middleware.session_rate_limit as srl
    from app.middleware.session_rate_limit import SessionRateLimiter

    # Fresh limiter with low rpm so the test finishes quickly.
    srl.limiter = SessionRateLimiter(rpm=5, write_rps=15, maxsize=64)

    session, plaintext = seeded_session_with_api_key
    headers = {"X-API-Key": plaintext}
    async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
        for _ in range(5):
            resp = await client.get(
                f"/api/v1/session/{session.id}/state", headers=headers
            )
            assert resp.status_code == 200
        resp = await client.get(
            f"/api/v1/session/{session.id}/state", headers=headers
        )
        assert resp.status_code == 429


async def test_v1_post_idempotent_with_same_key(
    mock_async_session_local, seeded_session_with_api_key
):
    """Two POSTs to /notes with the same Idempotency-Key produce one note row."""
    # Reset the rate limiter to defaults in case the prior test left it low.
    import app.middleware.session_rate_limit as srl
    from app.middleware.session_rate_limit import SessionRateLimiter
    srl.limiter = SessionRateLimiter()

    # Reset the idempotency cache so prior test runs don't bleed in.
    import app.middleware.idempotency as idem_mod
    from app.middleware.idempotency import IdempotencyCache
    idem_mod.cache = IdempotencyCache()

    session, plaintext = seeded_session_with_api_key
    headers = {"X-API-Key": plaintext, "Idempotency-Key": "same-key-twice"}
    body = {"phase": "corpus-prep", "note": "idempotent test note"}

    async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
        r1 = await client.post(
            f"/api/v1/session/{session.id}/notes", headers=headers, json=body
        )
        r2 = await client.post(
            f"/api/v1/session/{session.id}/notes", headers=headers, json=body
        )
        assert r1.status_code == 201
        assert r2.status_code == 201
        # Second response should be the cached first response — same body
        assert r1.json() == r2.json()

        # And the backend should have exactly ONE note matching our text.
        r = await client.get(
            f"/api/v1/session/{session.id}/notes", headers={"X-API-Key": plaintext}
        )
        matching = [n for n in r.json() if n.get("note") == body["note"]]
        assert len(matching) == 1
