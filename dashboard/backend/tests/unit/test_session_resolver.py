# dashboard/backend/tests/unit/test_session_resolver.py
"""Tests for session management GraphQL queries and mutations."""

import pytest


def test_sessions_query_returns_list():
    """Test that sessions query returns a list."""
    from app.graphql.schema import schema

    query = """
    query {
        sessions {
            id
            seif
            phase
        }
    }
    """
    result = schema.execute_sync(query)
    assert result.errors is None
    assert isinstance(result.data["sessions"], list)


def test_create_session_mutation():
    """Test that createSession mutation creates a new session."""
    from app.graphql.schema import schema

    mutation = """
    mutation {
        createSession(seif: "YD_89_1") {
            id
            seif
            phase
        }
    }
    """
    result = schema.execute_sync(mutation)
    assert result.errors is None
    assert result.data["createSession"]["seif"] == "YD_89_1"
    assert result.data["createSession"]["phase"] == "CORPUS_PREP"


def test_session_query_by_id():
    """Test that session query returns a session by ID."""
    from app.graphql.schema import schema

    # First create a session
    create_mutation = """
    mutation {
        createSession(seif: "YD_89_2") {
            id
        }
    }
    """
    create_result = schema.execute_sync(create_mutation)
    assert create_result.errors is None
    session_id = create_result.data["createSession"]["id"]

    # Then query for it
    query = f"""
    query {{
        session(id: "{session_id}") {{
            id
            seif
            phase
            checkpoints {{
                phase
                completed
            }}
            artifacts {{
                path
                type
                size
            }}
        }}
    }}
    """
    result = schema.execute_sync(query)
    assert result.errors is None
    assert result.data["session"] is not None
    assert result.data["session"]["id"] == session_id
    assert result.data["session"]["seif"] == "YD_89_2"


def test_session_query_not_found():
    """Test that session query returns None for non-existent ID."""
    from app.graphql.schema import schema

    query = """
    query {
        session(id: "nonexistent-id") {
            id
            seif
        }
    }
    """
    result = schema.execute_sync(query)
    assert result.errors is None
    assert result.data["session"] is None


def test_active_session_query():
    """Test that activeSession returns the most recent in-progress session."""
    from app.graphql.schema import schema

    # Create a session - it should be active
    mutation = """
    mutation {
        createSession(seif: "YD_89_3") {
            id
            seif
        }
    }
    """
    create_result = schema.execute_sync(mutation)
    assert create_result.errors is None
    created_id = create_result.data["createSession"]["id"]

    # Query for active session
    query = """
    query {
        activeSession {
            id
            seif
            phase
        }
    }
    """
    result = schema.execute_sync(query)
    assert result.errors is None
    # Should have an active session
    assert result.data["activeSession"] is not None


def test_advance_phase_mutation():
    """Test that advancePhase moves session to next phase."""
    from app.graphql.schema import schema

    # Create a session
    create_mutation = """
    mutation {
        createSession(seif: "YD_89_4") {
            id
            phase
        }
    }
    """
    create_result = schema.execute_sync(create_mutation)
    assert create_result.errors is None
    session_id = create_result.data["createSession"]["id"]
    assert create_result.data["createSession"]["phase"] == "CORPUS_PREP"

    # Advance the phase
    advance_mutation = f"""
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
    """
    advance_result = schema.execute_sync(advance_mutation)
    assert advance_result.errors is None
    assert advance_result.data["advancePhase"]["phase"] == "HLL_ENCODE"

    # Verify the first checkpoint is marked completed
    checkpoints = advance_result.data["advancePhase"]["checkpoints"]
    corpus_prep_checkpoint = next(
        (cp for cp in checkpoints if cp["phase"] == "CORPUS_PREP"), None
    )
    assert corpus_prep_checkpoint is not None
    assert corpus_prep_checkpoint["completed"] is True


def test_advance_phase_not_found():
    """Test that advancePhase returns None for non-existent session."""
    from app.graphql.schema import schema

    mutation = """
    mutation {
        advancePhase(sessionId: "nonexistent-id") {
            id
        }
    }
    """
    result = schema.execute_sync(mutation)
    assert result.errors is None
    assert result.data["advancePhase"] is None


def test_session_has_created_at():
    """Test that created session has a created_at timestamp."""
    from app.graphql.schema import schema

    mutation = """
    mutation {
        createSession(seif: "YD_89_5") {
            id
            createdAt
        }
    }
    """
    result = schema.execute_sync(mutation)
    assert result.errors is None
    assert result.data["createSession"]["createdAt"] is not None


def test_session_initializes_with_checkpoints():
    """Test that new session has all phase checkpoints initialized."""
    from app.graphql.schema import schema

    mutation = """
    mutation {
        createSession(seif: "YD_89_6") {
            id
            checkpoints {
                phase
                completed
            }
        }
    }
    """
    result = schema.execute_sync(mutation)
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
