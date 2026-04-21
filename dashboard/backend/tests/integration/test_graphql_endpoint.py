# dashboard/backend/tests/integration/test_graphql_endpoint.py
from fastapi.testclient import TestClient

from app.main import app


def test_graphql_endpoint_exists():
    client = TestClient(app)
    response = client.post("/graphql", json={"query": "{ health { status } }"})
    assert response.status_code == 200
    assert response.json()["data"]["health"]["status"] == "ok"
