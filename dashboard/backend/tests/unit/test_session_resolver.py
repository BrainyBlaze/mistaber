# dashboard/backend/tests/unit/test_session_resolver.py
"""Tests for session management GraphQL queries and mutations.

These tests verify the auth-based async session system.
"""

import pytest
from unittest.mock import MagicMock, AsyncMock, patch

from app.graphql.schema import schema
from app.graphql.types.session import Phase
from tests.conftest import create_test_user_with_token


pytestmark = pytest.mark.asyncio


@pytest.fixture
def mock_info():
    """Create a mock Info object for resolver tests."""
    info = MagicMock()
    info.context = {}
    return info


class TestSessionsQuery:
    """Tests for the sessions query."""

    async def test_sessions_query_returns_empty_without_auth(
        self, test_engine, mock_async_session_local
    ):
        """Test that sessions query returns empty list without authentication."""
        result = await schema.execute(
            "query { sessions { id seif phase } }",
            context_value={},
        )
        assert result.errors is None
        assert result.data["sessions"] == []

    async def test_sessions_query_returns_user_sessions(
        self, test_engine, mock_async_session_local, mock_git_service
    ):
        """Test that sessions query returns sessions for authenticated user."""
        from app.db.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            user, token = await create_test_user_with_token(db)

            # Create a session via GraphQL
            create_result = await schema.execute(
                'mutation { createSession(seif: "YD_89_1") { id seif phase } }',
                context_value={"token": token},
            )
            assert create_result.errors is None

            # Query sessions
            result = await schema.execute(
                "query { sessions { id seif phase } }",
                context_value={"token": token},
            )
            assert result.errors is None
            assert isinstance(result.data["sessions"], list)
            assert len(result.data["sessions"]) >= 1


class TestCreateSessionMutation:
    """Tests for the createSession mutation."""

    async def test_create_session_requires_auth(
        self, test_engine, mock_async_session_local
    ):
        """Test that createSession returns None without authentication."""
        result = await schema.execute(
            'mutation { createSession(seif: "YD_89_1") { id seif } }',
            context_value={},
        )
        assert result.errors is None
        assert result.data["createSession"] is None

    async def test_create_session_with_auth(
        self, test_engine, mock_async_session_local, mock_git_service
    ):
        """Test that createSession creates a session for authenticated user."""
        from app.db.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            user, token = await create_test_user_with_token(db)

        result = await schema.execute(
            'mutation { createSession(seif: "YD_89_1") { id seif phase } }',
            context_value={"token": token},
        )
        assert result.errors is None
        assert result.data["createSession"] is not None
        assert result.data["createSession"]["seif"] == "YD_89_1"
        assert result.data["createSession"]["phase"] == "CORPUS_PREP"

    async def test_create_session_has_created_at(
        self, test_engine, mock_async_session_local, mock_git_service
    ):
        """Test that created session has a createdAt timestamp."""
        from app.db.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            user, token = await create_test_user_with_token(db)

        result = await schema.execute(
            'mutation { createSession(seif: "YD_89_2") { id createdAt } }',
            context_value={"token": token},
        )
        assert result.errors is None
        assert result.data["createSession"]["createdAt"] is not None

    async def test_create_session_initializes_with_checkpoints(
        self, test_engine, mock_async_session_local, mock_git_service
    ):
        """Test that new session has all phase checkpoints initialized."""
        from app.db.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            user, token = await create_test_user_with_token(db)

        result = await schema.execute(
            """
            mutation {
                createSession(seif: "YD_89_3") {
                    id
                    checkpoints {
                        phase
                        completed
                    }
                }
            }
            """,
            context_value={"token": token},
        )
        assert result.errors is None
        checkpoints = result.data["createSession"]["checkpoints"]

        # Should have 5 checkpoints (one for each phase)
        assert len(checkpoints) == 5

        # All should be uncompleted initially
        for cp in checkpoints:
            assert cp["completed"] is False

        # Check all phases are represented
        phases = {cp["phase"] for cp in checkpoints}
        expected_phases = {"CORPUS_PREP", "HLL_ENCODE", "VALIDATE", "REVIEW", "COMMIT"}
        assert phases == expected_phases


class TestSessionQuery:
    """Tests for the session query (by ID)."""

    async def test_session_query_requires_auth(
        self, test_engine, mock_async_session_local
    ):
        """Test that session query returns None without authentication."""
        result = await schema.execute(
            'query { session(id: "some-id") { id seif } }',
            context_value={},
        )
        assert result.errors is None
        assert result.data["session"] is None

    async def test_session_query_by_id(
        self, test_engine, mock_async_session_local, mock_git_service
    ):
        """Test that session query returns a session by ID."""
        from app.db.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            user, token = await create_test_user_with_token(db)

        # First create a session
        create_result = await schema.execute(
            'mutation { createSession(seif: "YD_89_4") { id } }',
            context_value={"token": token},
        )
        assert create_result.errors is None
        session_id = create_result.data["createSession"]["id"]

        # Then query for it
        result = await schema.execute(
            f"""
            query {{
                session(id: "{session_id}") {{
                    id
                    seif
                    phase
                    checkpoints {{
                        phase
                        completed
                    }}
                }}
            }}
            """,
            context_value={"token": token},
        )
        assert result.errors is None
        assert result.data["session"] is not None
        assert result.data["session"]["id"] == session_id
        assert result.data["session"]["seif"] == "YD_89_4"

    async def test_session_query_not_found(
        self, test_engine, mock_async_session_local
    ):
        """Test that session query returns None for non-existent ID."""
        from app.db.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            user, token = await create_test_user_with_token(db)

        result = await schema.execute(
            'query { session(id: "nonexistent-id") { id seif } }',
            context_value={"token": token},
        )
        assert result.errors is None
        assert result.data["session"] is None

    async def test_session_query_wrong_owner(
        self, test_engine, mock_async_session_local, mock_git_service
    ):
        """Test that session query returns None if user doesn't own the session."""
        from app.db.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            # Create first user and session
            user1, token1 = await create_test_user_with_token(
                db, username="user1", email="user1@example.com"
            )

        create_result = await schema.execute(
            'mutation { createSession(seif: "YD_89_5") { id } }',
            context_value={"token": token1},
        )
        session_id = create_result.data["createSession"]["id"]

        async with AsyncSessionLocal() as db:
            # Create second user
            user2, token2 = await create_test_user_with_token(
                db, username="user2", email="user2@example.com"
            )

        # Try to access session with second user's token
        result = await schema.execute(
            f'query {{ session(id: "{session_id}") {{ id seif }} }}',
            context_value={"token": token2},
        )
        assert result.errors is None
        assert result.data["session"] is None


class TestActiveSessionQuery:
    """Tests for the activeSession query."""

    async def test_active_session_requires_auth(
        self, test_engine, mock_async_session_local
    ):
        """Test that activeSession returns None without authentication."""
        result = await schema.execute(
            "query { activeSession { id seif } }",
            context_value={},
        )
        assert result.errors is None
        assert result.data["activeSession"] is None

    async def test_active_session_returns_latest(
        self, test_engine, mock_async_session_local, mock_git_service
    ):
        """Test that activeSession returns the most recent active session."""
        from app.db.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            user, token = await create_test_user_with_token(db)

        # Create a session
        await schema.execute(
            'mutation { createSession(seif: "YD_89_6") { id } }',
            context_value={"token": token},
        )

        # Query for active session
        result = await schema.execute(
            "query { activeSession { id seif phase } }",
            context_value={"token": token},
        )
        assert result.errors is None
        assert result.data["activeSession"] is not None


class TestAdvancePhaseMutation:
    """Tests for the advancePhase mutation."""

    async def test_advance_phase_requires_auth(
        self, test_engine, mock_async_session_local
    ):
        """Test that advancePhase returns None without authentication."""
        result = await schema.execute(
            'mutation { advancePhase(sessionId: "some-id") { id } }',
            context_value={},
        )
        assert result.errors is None
        assert result.data["advancePhase"] is None

    async def test_advance_phase_moves_to_next_phase(
        self, test_engine, mock_async_session_local, mock_git_service
    ):
        """Test that advancePhase moves session to next phase."""
        from app.db.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            user, token = await create_test_user_with_token(db)

        # Create a session
        create_result = await schema.execute(
            'mutation { createSession(seif: "YD_89_7") { id phase } }',
            context_value={"token": token},
        )
        assert create_result.data["createSession"]["phase"] == "CORPUS_PREP"
        session_id = create_result.data["createSession"]["id"]

        # Advance the phase
        advance_result = await schema.execute(
            f"""
            mutation {{
                advancePhase(sessionId: "{session_id}") {{
                    id
                    phase
                    checkpoints {{
                        phase
                        completed
                    }}
                }}
            }}
            """,
            context_value={"token": token},
        )
        assert advance_result.errors is None
        assert advance_result.data["advancePhase"]["phase"] == "HLL_ENCODE"

        # Verify the first checkpoint is marked completed
        checkpoints = advance_result.data["advancePhase"]["checkpoints"]
        corpus_prep_checkpoint = next(
            (cp for cp in checkpoints if cp["phase"] == "CORPUS_PREP"), None
        )
        assert corpus_prep_checkpoint is not None
        assert corpus_prep_checkpoint["completed"] is True

    async def test_advance_phase_not_found(
        self, test_engine, mock_async_session_local
    ):
        """Test that advancePhase returns None for non-existent session."""
        from app.db.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            user, token = await create_test_user_with_token(db)

        result = await schema.execute(
            'mutation { advancePhase(sessionId: "nonexistent-id") { id } }',
            context_value={"token": token},
        )
        assert result.errors is None
        assert result.data["advancePhase"] is None

    async def test_advance_phase_wrong_owner(
        self, test_engine, mock_async_session_local, mock_git_service
    ):
        """Test that advancePhase returns None if user doesn't own the session."""
        from app.db.database import AsyncSessionLocal

        async with AsyncSessionLocal() as db:
            user1, token1 = await create_test_user_with_token(
                db, username="user3", email="user3@example.com"
            )

        create_result = await schema.execute(
            'mutation { createSession(seif: "YD_89_8") { id } }',
            context_value={"token": token1},
        )
        session_id = create_result.data["createSession"]["id"]

        async with AsyncSessionLocal() as db:
            user2, token2 = await create_test_user_with_token(
                db, username="user4", email="user4@example.com"
            )

        # Try to advance with wrong user
        result = await schema.execute(
            f'mutation {{ advancePhase(sessionId: "{session_id}") {{ id }} }}',
            context_value={"token": token2},
        )
        assert result.errors is None
        assert result.data["advancePhase"] is None
