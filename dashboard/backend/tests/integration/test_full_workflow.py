# dashboard/backend/tests/integration/test_full_workflow.py
import pytest
from fastapi.testclient import TestClient
import sys
sys.path.insert(0, '/home/dev/prj/hsrs')


def test_full_query_workflow():
    """Test complete workflow: health -> predicates -> query."""
    from dashboard.api.main import app
    client = TestClient(app)

    # 1. Check health via GraphQL
    response = client.post("/graphql", json={
        "query": "{ health { status } }"
    })
    assert response.status_code == 200
    assert response.json()["data"]["health"]["status"] == "ok"

    # 2. Get predicates
    response = client.post("/graphql", json={
        "query": "{ predicates { name arity } }"
    })
    assert response.status_code == 200
    predicates = response.json()["data"]["predicates"]
    assert isinstance(predicates, list)

    # 3. Execute query
    response = client.post("/graphql", json={
        "query": '''
        mutation {
            executeQuery(pattern: "world(W)") {
                atoms { predicate arguments }
                solveTime
            }
        }
        '''
    })
    assert response.status_code == 200
    result = response.json()["data"]["executeQuery"]
    assert "atoms" in result


def test_session_workflow():
    """Test session creation and phase advancement."""
    from dashboard.api.main import app
    client = TestClient(app)

    # Clear any existing sessions
    from app.graphql.resolvers.session import clear_sessions
    clear_sessions()

    # 1. Create session
    response = client.post("/graphql", json={
        "query": '''
        mutation {
            createSession(seif: "YD_89_1") {
                id
                seif
                phase
            }
        }
        '''
    })
    assert response.status_code == 200
    session = response.json()["data"]["createSession"]
    assert session["seif"] == "YD_89_1"
    assert session["phase"] == "CORPUS_PREP"
    session_id = session["id"]

    # 2. Advance phase
    response = client.post("/graphql", json={
        "query": f'''
        mutation {{
            advancePhase(sessionId: "{session_id}") {{
                id
                phase
            }}
        }}
        '''
    })
    assert response.status_code == 200
    session = response.json()["data"]["advancePhase"]
    assert session["phase"] == "HLL_ENCODE"


def test_coverage_query():
    """Test coverage report query."""
    from dashboard.api.main import app
    client = TestClient(app)

    response = client.post("/graphql", json={
        "query": '''
        query {
            coverage {
                code { percentage }
                api { percentage }
                aggregate
            }
        }
        '''
    })
    assert response.status_code == 200
    coverage = response.json()["data"]["coverage"]
    assert "aggregate" in coverage
