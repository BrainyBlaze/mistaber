# dashboard/backend/tests/integration/test_full_workflow.py
import sys

from fastapi.testclient import TestClient

sys.path.insert(0, "/home/dev/prj/hsrs")


def test_full_query_workflow():
    """Test complete workflow: health -> predicates -> query."""
    from app.main import app

    client = TestClient(app)

    # 1. Check health via GraphQL
    response = client.post("/graphql", json={"query": "{ health { status } }"})
    assert response.status_code == 200
    assert response.json()["data"]["health"]["status"] == "ok"

    # 2. Get predicates
    response = client.post("/graphql", json={"query": "{ predicates { name arity } }"})
    assert response.status_code == 200
    predicates = response.json()["data"]["predicates"]
    assert isinstance(predicates, list)

    # 3. Execute query
    response = client.post(
        "/graphql",
        json={
            "query": """
        mutation {
            executeQuery(pattern: "world(W)") {
                atoms { predicate arguments }
                solveTime
            }
        }
        """
        },
    )
    assert response.status_code == 200
    result = response.json()["data"]["executeQuery"]
    assert "atoms" in result


def test_session_workflow():
    """Test session creation and phase advancement with authentication."""
    import uuid
    from unittest.mock import MagicMock, patch

    from app.main import app

    client = TestClient(app)

    # Use unique username/email to avoid conflicts
    unique_suffix = uuid.uuid4().hex[:8]
    username = f"sessiontest_{unique_suffix}"
    email = f"session_{unique_suffix}@test.com"

    # 1. Register a user
    response = client.post(
        "/graphql",
        json={
            "query": f'''
        mutation {{
            register(username: "{username}", email: "{email}", password: "password123") {{
                token
                user {{ id username }}
            }}
        }}
        '''
        },
    )
    assert response.status_code == 200
    auth_data = response.json()["data"]["register"]
    assert auth_data["token"] is not None
    token = auth_data["token"]

    # Mock git service to avoid actual git operations
    mock_result = MagicMock()
    mock_result.success = True
    mock_result.branch_name = "test-branch"
    mock_result.worktree_path = "/tmp/test-worktree"
    mock_result.error = None

    with patch("app.graphql.resolvers.session.create_session_worktree", return_value=mock_result):
        # 2. Create session (with auth header)
        response = client.post(
            "/graphql",
            json={
                "query": """
                mutation {
                    createSession(seif: "YD_89_1") {
                        id
                        seif
                        phase
                    }
                }
                """
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data.get("errors") is None, f"GraphQL errors: {data.get('errors')}"
        session = data["data"]["createSession"]
        assert session is not None, "createSession returned None - auth may have failed"
        assert session["seif"] == "YD_89_1"
        assert session["phase"] == "CORPUS_PREP"
        session_id = session["id"]

        # 3. Advance phase
        response = client.post(
            "/graphql",
            json={
                "query": f'''
                mutation {{
                    advancePhase(sessionId: "{session_id}") {{
                        id
                        phase
                    }}
                }}
                '''
            },
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data.get("errors") is None, f"GraphQL errors: {data.get('errors')}"
        session = data["data"]["advancePhase"]
        assert session is not None, "advancePhase returned None"
        assert session["phase"] == "HLL_ENCODE"


def test_coverage_query():
    """Test coverage report query."""
    from app.main import app

    client = TestClient(app)

    response = client.post(
        "/graphql",
        json={
            "query": """
        query {
            coverage {
                code { percentage }
                api { percentage }
                aggregate
            }
        }
        """
        },
    )
    assert response.status_code == 200
    coverage = response.json()["data"]["coverage"]
    assert "aggregate" in coverage
