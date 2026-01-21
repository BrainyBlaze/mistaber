# tests/engine/test_engine.py
"""Tests for HsrsEngine."""

from pathlib import Path

import pytest

try:
    import clingo  # noqa: F401

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

from mistaber.engine.engine import HsrsEngine

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestHsrsEngineInit:
    """Tests for HsrsEngine initialization."""

    def test_engine_creates_with_ontology_path(self):
        """Engine should initialize with ontology path."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        assert engine is not None

    def test_engine_loads_schema(self):
        """Engine should load schema files."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        assert engine.is_loaded

    def test_engine_default_world_is_base(self):
        """Default world should be 'base'."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        assert engine.default_world == "base"

    def test_engine_custom_default_world(self):
        """Can specify custom default world."""
        engine = HsrsEngine(ONTOLOGY_PATH, default_world="ashk_mb")
        assert engine.default_world == "ashk_mb"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestHsrsEngineBasicQuery:
    """Tests for basic query functionality."""

    def test_query_returns_results(self):
        """Basic query should return results."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        results = engine.query("world(X)")
        assert len(results) > 0

    def test_query_finds_base_world(self):
        """Query should find base world."""
        engine = HsrsEngine(ONTOLOGY_PATH)
        results = engine.query("world(X)")
        worlds = [r["X"] for r in results]
        assert "base" in worlds
