# tests/engine/test_configure.py
"""Tests for HsrsEngine.configure() method."""

import pytest
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


class TestConfigureMethodExists:
    """Test configure() method exists."""

    def test_engine_has_configure_method(self):
        """HsrsEngine should have configure method."""
        from mistaber.engine.engine import HsrsEngine
        assert hasattr(HsrsEngine, "configure")

    def test_configure_returns_self(self):
        """configure() should return self for chaining."""
        from mistaber.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = HsrsEngine(ontology_path)
        result = engine.configure(world="rema")
        assert result is engine


class TestConfigureWorld:
    """Test configure() world parameter."""

    def test_configure_sets_world(self):
        """configure(world=X) should set config world."""
        from mistaber.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = HsrsEngine(ontology_path)
        engine.configure(world="mechaber")
        assert engine._config.world == "mechaber"


class TestConfigurePolicy:
    """Test configure() policy parameter."""

    def test_configure_updates_policy(self):
        """configure(policy=X) should update policy dict."""
        from mistaber.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = HsrsEngine(ontology_path)
        engine.configure(policy={"safek_issur": "lenient"})
        assert engine._config.policy["safek_issur"] == "lenient"

    def test_configure_merges_policy(self):
        """configure(policy=X) should merge, not replace."""
        from mistaber.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = HsrsEngine(ontology_path)
        original_shiur = engine._config.policy.get("shiur_system")
        engine.configure(policy={"safek_issur": "lenient"})
        assert engine._config.policy.get("shiur_system") == original_shiur


class TestConfigureInterpretation:
    """Test configure() interpretation_precedence parameter."""

    def test_configure_sets_interpretation_precedence(self):
        """configure(interpretation_precedence=X) should set precedence."""
        from mistaber.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = HsrsEngine(ontology_path)
        engine.configure(interpretation_precedence=["pri_chadash", "shach", "taz"])
        assert engine._config.interpretation_precedence == ["pri_chadash", "shach", "taz"]


class TestConfigureChaining:
    """Test configure() method chaining."""

    def test_configure_chaining(self):
        """configure() should support chaining."""
        from mistaber.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = HsrsEngine(ontology_path)
        engine.configure(world="rema").configure(context="bediavad")
        assert engine._config.world == "rema"
        assert engine._config.context == "bediavad"
