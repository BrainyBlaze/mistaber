# tests/engine/test_engine_config.py
"""Tests for EngineConfig dataclass."""

import pytest


class TestEngineConfigExists:
    """Test EngineConfig can be imported and instantiated."""

    def test_engine_config_importable(self):
        """EngineConfig should be importable."""
        from mistaber.engine.config import EngineConfig
        assert EngineConfig is not None

    def test_engine_config_has_default_world(self):
        """EngineConfig should have default world."""
        from mistaber.engine.config import EngineConfig
        config = EngineConfig()
        assert config.world == "base"

    def test_engine_config_has_interpretation_precedence(self):
        """EngineConfig should have interpretation_precedence list."""
        from mistaber.engine.config import EngineConfig
        config = EngineConfig()
        assert isinstance(config.interpretation_precedence, list)
        assert "shach" in config.interpretation_precedence

    def test_engine_config_has_safek_resolution(self):
        """EngineConfig should have safek_resolution."""
        from mistaber.engine.config import EngineConfig
        config = EngineConfig()
        assert config.safek_resolution in ["madrega", "chumra", "kula"]

    def test_engine_config_has_context(self):
        """EngineConfig should have context."""
        from mistaber.engine.config import EngineConfig
        config = EngineConfig()
        assert config.context in ["lechatchila", "bediavad"]

    def test_engine_config_has_policy_dict(self):
        """EngineConfig should have policy dict."""
        from mistaber.engine.config import EngineConfig
        config = EngineConfig()
        assert isinstance(config.policy, dict)
        assert "safek_issur" in config.policy


class TestEngineConfigToAsp:
    """Test EngineConfig.to_asp_facts() method."""

    def test_to_asp_facts_returns_string(self):
        """to_asp_facts should return string."""
        from mistaber.engine.config import EngineConfig
        config = EngineConfig()
        result = config.to_asp_facts()
        assert isinstance(result, str)

    def test_to_asp_facts_contains_world(self):
        """to_asp_facts should contain config_world fact."""
        from mistaber.engine.config import EngineConfig
        config = EngineConfig(world="rema")
        result = config.to_asp_facts()
        assert 'config_world("rema")' in result

    def test_to_asp_facts_contains_policy(self):
        """to_asp_facts should contain config_policy facts."""
        from mistaber.engine.config import EngineConfig
        config = EngineConfig(policy={"safek_issur": "strict"})
        result = config.to_asp_facts()
        assert 'config_policy("safek_issur", "strict")' in result

    def test_to_asp_facts_contains_precedence(self):
        """to_asp_facts should contain interpretation precedence."""
        from mistaber.engine.config import EngineConfig
        config = EngineConfig(interpretation_precedence=["shach", "taz"])
        result = config.to_asp_facts()
        assert 'config_interp_precedence("shach", 1)' in result
        assert 'config_interp_precedence("taz", 2)' in result
