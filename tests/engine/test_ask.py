# tests/engine/test_ask.py
"""Tests for HsrsEngine.ask() method."""

import pytest
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


class TestAskMethodExists:
    """Test ask() method exists."""

    def test_engine_has_ask_method(self):
        """HsrsEngine should have ask method."""
        from mistaber.engine.engine import HsrsEngine
        assert hasattr(HsrsEngine, "ask")


class TestAskReturnsBool:
    """Test ask() returns boolean."""

    def test_ask_returns_bool_true(self):
        """ask() should return True for existing atoms."""
        from mistaber.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = HsrsEngine(ontology_path)
        # world(base) should always exist
        result = engine.ask("world(base)")
        assert result is True

    def test_ask_returns_bool_false(self):
        """ask() should return False for non-existing atoms."""
        from mistaber.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = HsrsEngine(ontology_path)
        result = engine.ask("world(nonexistent_world_xyz)")
        assert result is False


class TestAskWithWorld:
    """Test ask() with world parameter."""

    def test_ask_with_world_parameter(self):
        """ask() should accept world parameter."""
        from mistaber.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = HsrsEngine(ontology_path)
        # This should not raise
        result = engine.ask("world(base)", world="mechaber")
        assert isinstance(result, bool)
