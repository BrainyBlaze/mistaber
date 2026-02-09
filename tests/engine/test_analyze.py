# tests/engine/test_analyze.py
"""Tests for push mode (scenario analysis)."""

from pathlib import Path

import pytest

try:
    import clingo  # noqa: F401

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

from mistaber.engine.engine import MistaberEngine

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestAnalyzeMode:
    """Tests for engine.analyze() method."""

    def test_analyze_with_scenario(self):
        """analyze() should evaluate a scenario."""
        engine = MistaberEngine(ONTOLOGY_PATH)

        scenario = """
            mixture(cholent).
            contains(cholent, beef).
            food_type(beef, basar).
        """

        result = engine.analyze(scenario, world="base")
        assert "atoms" in result
        assert isinstance(result["atoms"], list)

    def test_analyze_returns_derived_facts(self):
        """analyze() should return derived facts from scenario."""
        engine = MistaberEngine(ONTOLOGY_PATH)

        scenario = """
            asserts(base, test_scenario_fact(123)).
        """

        result = engine.analyze(scenario, world="base")
        atoms_str = " ".join(result["atoms"])
        assert "test_scenario_fact" in atoms_str or "holds" in atoms_str

    def test_analyze_respects_world(self):
        """analyze() should respect the specified world."""
        engine = MistaberEngine(ONTOLOGY_PATH)

        scenario = """
            asserts(mechaber, mechaber_specific(yes)).
        """

        result = engine.analyze(scenario, world="mechaber")
        assert result["world"] == "mechaber"
