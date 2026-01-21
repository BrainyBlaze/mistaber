"""Tests for safek (doubt) handling."""

import pytest

from mistaber.engine.safek.policy import SafekPolicy, SafekResolution


class TestSafekPolicy:
    """Tests for SafekPolicy class."""

    def test_default_d_oraita_is_chumra(self):
        """D'oraita doubt should default to stringent."""
        policy = SafekPolicy()
        resolution = policy.resolve("d_oraita")
        assert resolution == SafekResolution.L_CHUMRA

    def test_default_d_rabanan_is_kula(self):
        """D'rabanan doubt should default to lenient."""
        policy = SafekPolicy()
        resolution = policy.resolve("d_rabanan")
        assert resolution == SafekResolution.L_KULA

    def test_custom_policy_override(self):
        """Can override default policy."""
        policy = SafekPolicy(overrides={"d_rabanan": SafekResolution.L_CHUMRA})
        resolution = policy.resolve("d_rabanan")
        assert resolution == SafekResolution.L_CHUMRA

    def test_sfek_sfeika_is_kula(self):
        """Double doubt should be lenient."""
        policy = SafekPolicy()
        resolution = policy.resolve("sfek_sfeika")
        assert resolution == SafekResolution.L_KULA

    def test_unknown_madrega_raises(self):
        """Unknown madrega should raise error."""
        policy = SafekPolicy()
        with pytest.raises(ValueError):
            policy.resolve("unknown_madrega")
