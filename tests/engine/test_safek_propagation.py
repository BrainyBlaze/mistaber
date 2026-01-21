"""Tests for safek (doubt) propagation through derivations."""

import pytest
from mistaber.engine.safek.propagation import CertaintyPropagator, Certainty
from mistaber.engine.explain.derivation import Derivation


class TestCertainty:
    """Tests for Certainty enum."""

    def test_certainty_ordering(self):
        """Certainty has proper ordering: vadai > safek > sfek_sfeika."""
        assert Certainty.VADAI.value > Certainty.SAFEK.value
        assert Certainty.SAFEK.value > Certainty.SFEK_SFEIKA.value


class TestCertaintyPropagator:
    """Tests for CertaintyPropagator class."""

    def test_vadai_premises_give_vadai_conclusion(self):
        """All vadai premises should give vadai conclusion."""
        propagator = CertaintyPropagator()
        premise1 = Derivation(
            conclusion="fact1", rule_id="r1", world="base", certainty="vadai"
        )
        premise2 = Derivation(
            conclusion="fact2", rule_id="r2", world="base", certainty="vadai"
        )
        result = propagator.compute_certainty([premise1, premise2])
        assert result == Certainty.VADAI

    def test_safek_premise_propagates(self):
        """One safek premise makes conclusion safek."""
        propagator = CertaintyPropagator()
        premise1 = Derivation(
            conclusion="fact1", rule_id="r1", world="base", certainty="vadai"
        )
        premise2 = Derivation(
            conclusion="fact2", rule_id="r2", world="base", certainty="safek"
        )
        result = propagator.compute_certainty([premise1, premise2])
        assert result == Certainty.SAFEK

    def test_two_independent_safeks_give_sfek_sfeika(self):
        """Two independent safek premises give sfek_sfeika."""
        propagator = CertaintyPropagator()
        premise1 = Derivation(
            conclusion="fact1", rule_id="r1", world="base", certainty="safek"
        )
        premise2 = Derivation(
            conclusion="fact2", rule_id="r2", world="base", certainty="safek"
        )
        # Mark as independent doubts
        result = propagator.compute_certainty(
            [premise1, premise2], independent_doubts=True
        )
        assert result == Certainty.SFEK_SFEIKA

    def test_empty_premises_is_vadai(self):
        """No premises means vadai (base fact)."""
        propagator = CertaintyPropagator()
        result = propagator.compute_certainty([])
        assert result == Certainty.VADAI
