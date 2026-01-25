"""Tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """Create test client."""
    from dashboard.api.main import app
    return TestClient(app)


class TestEngineAPI:
    """Test engine API endpoints."""

    def test_query_endpoint(self, client):
        """POST /api/query should return results."""
        response = client.post(
            "/api/query",
            json={"pattern": "world(X)"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "results" in data
        assert "count" in data
        assert isinstance(data["results"], list)

    def test_worlds_endpoint(self, client):
        """GET /api/ontology/worlds should return world graph."""
        response = client.get("/api/ontology/worlds")
        assert response.status_code == 200
        data = response.json()
        assert "worlds" in data
        assert len(data["worlds"]) >= 7

    def test_predicates_endpoint(self, client):
        """GET /api/ontology/predicates should return predicate registry."""
        response = client.get("/api/ontology/predicates")
        assert response.status_code == 200
        data = response.json()
        assert "predicates" in data
        assert "sorts" in data
        # Should have known predicates
        pred_names = [p["name"] for p in data["predicates"]]
        assert "issur" in pred_names or "holds" in pred_names
