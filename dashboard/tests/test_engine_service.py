"""Tests for engine service."""

from pathlib import Path

import pytest

try:
    import clingo  # noqa: F401

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestEngineService:
    """Test engine service wrapper."""

    def test_engine_initializes(self):
        """Engine should initialize with ontology path."""
        from dashboard.api.services.engine_service import EngineService

        ontology_path = Path(__file__).parent.parent.parent / "mistaber" / "ontology"
        if not ontology_path.exists():
            pytest.skip("Ontology not found")

        service = EngineService(ontology_path)
        assert service.is_loaded

    def test_query_returns_results(self):
        """Query should return list of results."""
        from dashboard.api.services.engine_service import EngineService

        ontology_path = Path(__file__).parent.parent.parent / "mistaber" / "ontology"
        if not ontology_path.exists():
            pytest.skip("Ontology not found")

        service = EngineService(ontology_path)
        results = service.query("world(X)")

        assert isinstance(results, list)
        assert len(results) >= 7  # At least 7 worlds
