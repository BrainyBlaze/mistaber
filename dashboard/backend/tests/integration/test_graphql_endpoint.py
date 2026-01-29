# dashboard/backend/tests/integration/test_graphql_endpoint.py
import pytest
from fastapi.testclient import TestClient


def test_graphql_endpoint_exists():
    import sys
    sys.path.insert(0, '/home/dev/prj/hsrs')
    from dashboard.api.main import app
    client = TestClient(app)
    response = client.post(
        "/graphql",
        json={"query": "{ health { status } }"}
    )
    assert response.status_code == 200
    assert response.json()["data"]["health"]["status"] == "ok"
