"""Tests for Kripke world DAG validation."""

import pytest

from mistaber.engine.kripke.validation import CyclicWorldError, WorldDAGValidator


class TestWorldDAGValidator:
    """Tests for world DAG acyclicity validation."""

    def test_empty_dag_is_valid(self):
        """Empty DAG should be valid."""
        validator = WorldDAGValidator()
        assert validator.validate([]) is True

    def test_single_world_no_edges_is_valid(self):
        """Single world with no edges is valid."""
        validator = WorldDAGValidator()
        worlds = [("base", None)]
        assert validator.validate(worlds) is True

    def test_linear_chain_is_valid(self):
        """Linear chain base -> mechaber -> sefardi is valid."""
        validator = WorldDAGValidator()
        edges = [
            ("mechaber", "base"),
            ("sefardi", "mechaber"),
        ]
        assert validator.validate(edges) is True

    def test_self_loop_raises_error(self):
        """Self-loop should raise CyclicWorldError."""
        validator = WorldDAGValidator()
        edges = [("base", "base")]
        with pytest.raises(CyclicWorldError) as exc:
            validator.validate(edges)
        assert "base" in str(exc.value)

    def test_two_node_cycle_raises_error(self):
        """A -> B -> A should raise CyclicWorldError."""
        validator = WorldDAGValidator()
        edges = [
            ("a", "b"),
            ("b", "a"),
        ]
        with pytest.raises(CyclicWorldError):
            validator.validate(edges)

    def test_diamond_is_valid(self):
        """Diamond pattern (no cycle) is valid."""
        validator = WorldDAGValidator()
        edges = [
            ("mechaber", "base"),
            ("rema", "base"),
            ("combined", "mechaber"),
            ("combined", "rema"),
        ]
        assert validator.validate(edges) is True
