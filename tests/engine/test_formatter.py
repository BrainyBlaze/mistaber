"""Tests for explanation formatting."""

import pytest
from mistaber.engine.explain.derivation import Derivation
from mistaber.engine.explain.formatter import ExplanationFormatter


class TestExplanationFormatter:
    """Tests for ExplanationFormatter class."""

    def test_format_simple_derivation(self):
        """Format a simple derivation."""
        d = Derivation(
            conclusion="forbidden(base, achiila, m1, ctx_normal)",
            rule_id="r_basar_bechalav",
            world="base",
            madrega="d_oraita",
            makor=["SA YD 87:1"]
        )
        formatter = ExplanationFormatter()
        output = formatter.format(d)

        assert "forbidden" in output
        assert "base" in output
        assert "D'Oraita" in output or "d_oraita" in output

    def test_format_includes_sources(self):
        """Formatter should include makor sources."""
        d = Derivation(
            conclusion="test(x)",
            rule_id="r_test",
            world="base",
            makor=["SA YD 87:1", "Rambam Maachalot Asurot 9:1"]
        )
        formatter = ExplanationFormatter()
        output = formatter.format(d)

        assert "SA YD 87:1" in output
        assert "Rambam" in output

    def test_format_with_premises(self):
        """Formatter should show premise chain."""
        premise = Derivation(
            conclusion="mixture_is_basar_bechalav(m1)",
            rule_id="r_classify",
            world="base"
        )
        d = Derivation(
            conclusion="forbidden(base, achiila, m1, ctx_normal)",
            rule_id="r_basar_bechalav",
            world="base",
            premises=[premise]
        )
        formatter = ExplanationFormatter()
        output = formatter.format(d)

        assert "mixture_is_basar_bechalav" in output

    def test_format_shows_inheritance(self):
        """Formatter should note inherited conclusions."""
        d = Derivation(
            conclusion="permitted(ashk_mb, achiila, x, ctx_normal)",
            rule_id="r_example",
            world="ashk_mb",
            inherited_from="rema"
        )
        formatter = ExplanationFormatter()
        output = formatter.format(d)

        assert "inherited" in output.lower() or "rema" in output
