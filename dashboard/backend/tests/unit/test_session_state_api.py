# dashboard/backend/tests/unit/test_session_state_api.py
"""Tests for the REST session state API router.

Exercises endpoints under /api/session/{session_id}/... used by agent hooks
running inside tmux.
"""

import pytest
import pytest_asyncio
from app.main import app
from app.services.session_service import SessionService
from app.utils.security import create_access_token
from httpx import ASGITransport, AsyncClient

pytestmark = pytest.mark.asyncio

TRANSPORT = ASGITransport(app=app)


@pytest_asyncio.fixture
async def seeded_session(test_session, test_user):
    """Create a session with checkpoints in the test DB and return (session, token)."""
    svc = SessionService(test_session)
    session = await svc.create_session(
        user_id=test_user.id,
        name="API Test Session",
        seif="YD_89_api",
    )
    token = create_access_token(test_user.id, test_user.username)
    return session, token


def _auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


# ---------------------------------------------------------------------------
# GET /state
# ---------------------------------------------------------------------------


class TestGetState:
    async def test_returns_full_state(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.get(
                f"/api/session/{session.id}/state",
                headers=_auth(token),
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["id"] == session.id
        assert data["name"] == "API Test Session"
        assert data["seif"] == "YD_89_api"
        assert "checkpoints" in data
        assert len(data["checkpoints"]) == 5
        assert "source_chain" in data
        assert "notes" in data

    async def test_unauthenticated_returns_401(self, mock_async_session_local, seeded_session):
        session, _ = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.get(f"/api/session/{session.id}/state")
        assert resp.status_code == 401

    async def test_invalid_token_returns_401(self, mock_async_session_local, seeded_session):
        session, _ = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.get(
                f"/api/session/{session.id}/state",
                headers=_auth("invalid-token"),
            )
        assert resp.status_code == 401

    async def test_wrong_user_returns_404(
        self, mock_async_session_local, seeded_session, test_session
    ):
        """A valid token for a different user should yield 404."""
        session, _ = seeded_session
        other_token = create_access_token("other-user-id", "otheruser")
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.get(
                f"/api/session/{session.id}/state",
                headers=_auth(other_token),
            )
        assert resp.status_code == 404


# ---------------------------------------------------------------------------
# PUT /phase
# ---------------------------------------------------------------------------


class TestUpdatePhase:
    async def test_update_phase(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.put(
                f"/api/session/{session.id}/phase",
                headers=_auth(token),
                json={"phase": "hll-encode"},
            )
        assert resp.status_code == 200
        assert resp.json()["phase"] == "hll-encode"


# ---------------------------------------------------------------------------
# PUT /status
# ---------------------------------------------------------------------------


class TestUpdateStatus:
    async def test_update_status(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.put(
                f"/api/session/{session.id}/status",
                headers=_auth(token),
                json={"status": "running"},
            )
        assert resp.status_code == 200
        assert resp.json()["status"] == "running"

    async def test_update_status_with_error(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.put(
                f"/api/session/{session.id}/status",
                headers=_auth(token),
                json={"status": "error", "error_message": "Something broke"},
            )
        assert resp.status_code == 200
        assert resp.json()["status"] == "error"


# ---------------------------------------------------------------------------
# GET / PUT /checkpoint/{phase}
# ---------------------------------------------------------------------------


class TestCheckpoint:
    async def test_get_checkpoint(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.get(
                f"/api/session/{session.id}/checkpoint/corpus-prep",
                headers=_auth(token),
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["phase"] == "corpus-prep"
        assert data["status"] == "not_started"

    async def test_get_checkpoint_not_found(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.get(
                f"/api/session/{session.id}/checkpoint/nonexistent",
                headers=_auth(token),
            )
        assert resp.status_code == 404

    async def test_update_checkpoint_status(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.put(
                f"/api/session/{session.id}/checkpoint/corpus-prep",
                headers=_auth(token),
                json={"status": "in_progress"},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["phase"] == "corpus-prep"
        assert data["status"] == "in_progress"
        assert data["completed_at"] is None

    async def test_update_checkpoint_approved_sets_completed_at(
        self, mock_async_session_local, seeded_session
    ):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            # Walk through valid transitions: not_started -> in_progress -> pending_review -> approved
            resp = await client.put(
                f"/api/session/{session.id}/checkpoint/validate",
                headers=_auth(token),
                json={"status": "in_progress"},
            )
            assert resp.status_code == 200
            resp = await client.put(
                f"/api/session/{session.id}/checkpoint/validate",
                headers=_auth(token),
                json={"status": "pending_review"},
            )
            assert resp.status_code == 200
            resp = await client.put(
                f"/api/session/{session.id}/checkpoint/validate",
                headers=_auth(token),
                json={"status": "approved", "approved_by": "reviewer1"},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "approved"
        assert data["approved_by"] == "reviewer1"
        assert data["completed_at"] is not None

    async def test_invalid_transition_returns_400(
        self, mock_async_session_local, seeded_session
    ):
        """Jumping from not_started directly to approved should fail."""
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.put(
                f"/api/session/{session.id}/checkpoint/corpus-prep",
                headers=_auth(token),
                json={"status": "approved"},
            )
        assert resp.status_code == 400
        assert "Invalid transition" in resp.json()["detail"]


# ---------------------------------------------------------------------------
# POST / GET /source-chain
# ---------------------------------------------------------------------------


class TestSourceChain:
    async def test_create_source_chain_entry(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.post(
                f"/api/session/{session.id}/source-chain",
                headers=_auth(token),
                json={"tool": "sefaria", "reference": "YD 89:1", "category": "primary"},
            )
        assert resp.status_code == 201
        data = resp.json()
        assert data["tool"] == "sefaria"
        assert data["reference"] == "YD 89:1"
        assert data["category"] == "primary"
        assert "id" in data

    async def test_get_source_chain(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            # Create two entries
            await client.post(
                f"/api/session/{session.id}/source-chain",
                headers=_auth(token),
                json={"tool": "sefaria", "reference": "YD 89:1", "category": "primary"},
            )
            await client.post(
                f"/api/session/{session.id}/source-chain",
                headers=_auth(token),
                json={"tool": "hebrewbooks", "reference": "Shakh 89:1"},
            )
            resp = await client.get(
                f"/api/session/{session.id}/source-chain",
                headers=_auth(token),
            )
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 2
        assert data[0]["tool"] == "sefaria"
        assert data[1]["tool"] == "hebrewbooks"


# ---------------------------------------------------------------------------
# POST / GET /notes
# ---------------------------------------------------------------------------


class TestNotes:
    async def test_create_note(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.post(
                f"/api/session/{session.id}/notes",
                headers=_auth(token),
                json={"phase": "corpus-prep", "note": "Found ambiguous source"},
            )
        assert resp.status_code == 201
        data = resp.json()
        assert data["phase"] == "corpus-prep"
        assert data["note"] == "Found ambiguous source"
        assert "id" in data

    async def test_get_notes(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            await client.post(
                f"/api/session/{session.id}/notes",
                headers=_auth(token),
                json={"phase": "corpus-prep", "note": "Note A"},
            )
            await client.post(
                f"/api/session/{session.id}/notes",
                headers=_auth(token),
                json={"phase": "hll-encode", "note": "Note B"},
            )
            resp = await client.get(
                f"/api/session/{session.id}/notes",
                headers=_auth(token),
            )
        assert resp.status_code == 200
        data = resp.json()
        assert len(data) == 2


# ---------------------------------------------------------------------------
# PUT /complexity
# ---------------------------------------------------------------------------


class TestComplexity:
    async def test_update_complexity(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.put(
                f"/api/session/{session.id}/complexity",
                headers=_auth(token),
                json={"score": 7, "factors": {"sources": 3, "disputes": 2}},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["score"] == 7
        assert data["factors"]["sources"] == 3


# ---------------------------------------------------------------------------
# PUT /metrics
# ---------------------------------------------------------------------------


class TestMetrics:
    async def test_update_metrics_merge(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            # Set initial metrics
            await client.put(
                f"/api/session/{session.id}/metrics",
                headers=_auth(token),
                json={"lines_encoded": 10, "accuracy": 0.95},
            )
            # Merge additional fields
            resp = await client.put(
                f"/api/session/{session.id}/metrics",
                headers=_auth(token),
                json={"lines_encoded": 20, "coverage": 0.8},
            )
        assert resp.status_code == 200
        data = resp.json()
        # lines_encoded updated, accuracy preserved, coverage added
        assert data["lines_encoded"] == 20
        assert data["accuracy"] == 0.95
        assert data["coverage"] == 0.8


# ---------------------------------------------------------------------------
# PUT /dependencies
# ---------------------------------------------------------------------------


class TestDependencies:
    async def test_update_dependencies(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.put(
                f"/api/session/{session.id}/dependencies",
                headers=_auth(token),
                json={"required": ["YD_88"], "optional": ["YD_90"]},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["required"] == ["YD_88"]
        assert data["optional"] == ["YD_90"]


# ---------------------------------------------------------------------------
# PUT /questions
# ---------------------------------------------------------------------------


class TestQuestions:
    async def test_update_questions(self, mock_async_session_local, seeded_session):
        session, token = seeded_session
        async with AsyncClient(transport=TRANSPORT, base_url="http://test") as client:
            resp = await client.put(
                f"/api/session/{session.id}/questions",
                headers=_auth(token),
                json={"pending": 3, "resolved": 1},
            )
        assert resp.status_code == 200
        data = resp.json()
        assert data["pending"] == 3
        assert data["resolved"] == 1
