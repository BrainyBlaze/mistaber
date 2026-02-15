# dashboard/backend/tests/integration/test_full_workflow.py
from fastapi.testclient import TestClient


def test_full_query_workflow():
    """Test complete workflow: health -> predicates -> query."""
    from app.main import app
    from app.utils.security import create_access_token

    client = TestClient(app)
    token = create_access_token("test-user-id", "testuser")
    auth_headers = {"Authorization": f"Bearer {token}"}

    # 1. Check health via GraphQL
    response = client.post("/graphql", json={"query": "{ health { status } }"})
    assert response.status_code == 200
    assert response.json()["data"]["health"]["status"] == "ok"

    # 2. Get predicates
    response = client.post(
        "/graphql",
        json={"query": "{ predicates { name arity } }"},
        headers=auth_headers,
    )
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
        headers=auth_headers,
    )
    assert response.status_code == 200
    result = response.json()["data"]["executeQuery"]
    assert "atoms" in result


def test_session_workflow():
    """Test session creation and phase advancement with authentication."""
    import asyncio
    import uuid
    from unittest.mock import MagicMock, patch

    from app.db.database import Base
    from app.db.models import User
    from app.main import app
    from app.utils.security import create_access_token, hash_password
    from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
    from sqlalchemy.pool import StaticPool

    # Use a fresh in-memory DB with StaticPool to share connections
    test_engine = create_async_engine(
        "sqlite+aiosqlite:///:memory:",
        echo=False,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    TestSessionLocal = async_sessionmaker(test_engine, class_=AsyncSession, expire_on_commit=False)

    async def _setup():
        async with test_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    asyncio.get_event_loop().run_until_complete(_setup())

    # Use unique username/email to avoid conflicts
    unique_suffix = uuid.uuid4().hex[:8]
    username = f"sessiontest_{unique_suffix}"
    email = f"session_{unique_suffix}@test.com"

    # 1. Create an active user directly in DB and generate a token
    async def _create_active_user():
        async with TestSessionLocal() as db:
            user = User(
                username=username,
                email=email,
                password_hash=hash_password("password123"),
                status="active",
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
            return create_access_token(user.id, user.username)

    token = asyncio.get_event_loop().run_until_complete(_create_active_user())

    # Mock git service to avoid actual git operations
    mock_result = MagicMock()
    mock_result.success = True
    mock_result.branch_name = "test-branch"
    mock_result.worktree_path = "/tmp/test-worktree"
    mock_result.error = None

    with (
        patch("app.graphql.resolvers.session.create_session_worktree", return_value=mock_result),
        patch("app.db.database.AsyncSessionLocal", TestSessionLocal),
        patch("app.graphql.resolvers.session.AsyncSessionLocal", TestSessionLocal),
        patch("app.api.session_state.AsyncSessionLocal", TestSessionLocal),
    ):
        client = TestClient(app)

        # 2. Create session (with auth header)
        response = client.post(
            "/graphql",
            json={
                "query": """
                mutation {
                    createSession(name: "YD_89_1") {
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
    from app.utils.security import create_access_token

    client = TestClient(app)
    token = create_access_token("test-user-id", "testuser")
    auth_headers = {"Authorization": f"Bearer {token}"}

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
        headers=auth_headers,
    )
    assert response.status_code == 200
    coverage = response.json()["data"]["coverage"]
    assert "aggregate" in coverage
