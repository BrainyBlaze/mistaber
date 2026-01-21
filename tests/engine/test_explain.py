"""Tests for explanation generation."""

import pytest
from mistaber.engine.explain.derivation import Derivation, DerivationBuilder


class TestDerivation:
    """Tests for Derivation dataclass."""

    def test_derivation_has_conclusion(self):
        """Derivation should have a conclusion."""
        d = Derivation(
            conclusion="forbidden(base, achiila, m1, ctx_normal)",
            rule_id="r_basar_bechalav",
            world="base",
            madrega="d_oraita",
            makor=["sa(YD:87:1)"]
        )
        assert d.conclusion == "forbidden(base, achiila, m1, ctx_normal)"

    def test_derivation_with_premises(self):
        """Derivation can have premise derivations."""
        premise = Derivation(
            conclusion="mixture_is_basar_bechalav(m1)",
            rule_id="r_mixture_classification",
            world="base",
            madrega=None,
            makor=[]
        )
        d = Derivation(
            conclusion="forbidden(base, achiila, m1, ctx_normal)",
            rule_id="r_basar_bechalav",
            world="base",
            madrega="d_oraita",
            makor=["sa(YD:87:1)"],
            premises=[premise]
        )
        assert len(d.premises) == 1
        assert d.premises[0].conclusion == "mixture_is_basar_bechalav(m1)"

    def test_derivation_tracks_inheritance(self):
        """Derivation tracks if conclusion was inherited."""
        d = Derivation(
            conclusion="permitted(ashk_mb, achiila, x, ctx_normal)",
            rule_id="r_example",
            world="ashk_mb",
            madrega="d_rabanan",
            makor=[],
            inherited_from="rema"
        )
        assert d.inherited_from == "rema"


class TestDerivationBuilder:
    """Tests for DerivationBuilder."""

    def test_builder_creates_derivation(self):
        """Builder should create a derivation."""
        builder = DerivationBuilder()
        builder.set_conclusion("test(x)")
        builder.set_rule_id("r_test")
        builder.set_world("base")

        d = builder.build()
        assert d.conclusion == "test(x)"
        assert d.rule_id == "r_test"
        assert d.world == "base"
