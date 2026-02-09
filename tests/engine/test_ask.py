# tests/engine/test_ask.py
"""Tests for MistaberEngine.ask() method."""

from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


class TestAskMethodExists:
    """Test ask() method exists."""

    def test_engine_has_ask_method(self):
        """MistaberEngine should have ask method."""
        from mistaber.engine.engine import MistaberEngine

        assert hasattr(MistaberEngine, "ask")


class TestAskReturnsBool:
    """Test ask() returns boolean."""

    def test_ask_returns_bool_true(self):
        """ask() should return True for existing atoms."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        # world(base) should always exist
        result = engine.ask("world(base)")
        assert result is True

    def test_ask_returns_bool_false(self):
        """ask() should return False for non-existing atoms."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        result = engine.ask("world(nonexistent_world_xyz)")
        assert result is False


class TestAskWithWorld:
    """Test ask() with world parameter."""

    def test_ask_with_world_parameter(self):
        """ask() should accept world parameter."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        # This should not raise
        result = engine.ask("world(base)", world="mechaber")
        assert isinstance(result, bool)
