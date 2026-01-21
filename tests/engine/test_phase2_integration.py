# tests/engine/test_phase2_integration.py
"""Integration tests for Phase 2 Kripke semantics."""

import pytest
from pathlib import Path

try:
    import clingo
    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

from mistaber.engine.engine import HsrsEngine
from mistaber.engine.machloket.detection import MachloketDetector
from mistaber.engine.safek.policy import SafekPolicy, SafekResolution
from mistaber.engine.safek.propagation import CertaintyPropagator, Certainty
from mistaber.engine.explain.derivation import Derivation, DerivationBuilder
from mistaber.engine.explain.formatter import ExplanationFormatter

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"


def create_engine_with_facts(ontology_path: Path, extra_facts: str) -> HsrsEngine:
    """
    Create an HsrsEngine with additional facts grounded together.

    This helper ensures facts are available when kripke rules are grounded,
    which is required for holds/2 derivation to work correctly.
    """
    engine = HsrsEngine.__new__(HsrsEngine)
    engine.ontology_path = Path(ontology_path)
    engine.default_world = "base"
    engine._is_loaded = False

    # Create fresh control
    engine._ctl = clingo.Control(["--warn=none"])

    # Load schema files
    schema_dir = engine.ontology_path / "schema"
    if schema_dir.exists():
        for lp_file in schema_dir.glob("*.lp"):
            engine._ctl.load(str(lp_file))

    # Load base ontology files
    base_dir = engine.ontology_path / "base"
    if base_dir.exists():
        for lp_file in base_dir.glob("*.lp"):
            engine._ctl.load(str(lp_file))

    # Load world definitions
    worlds_dir = engine.ontology_path / "worlds"
    if worlds_dir.exists():
        for lp_file in worlds_dir.glob("*.lp"):
            engine._ctl.load(str(lp_file))

    # Add extra facts BEFORE grounding
    engine._ctl.add("test", [], extra_facts)

    # Ground everything together
    engine._ctl.ground([("base", []), ("test", [])])
    engine._is_loaded = True

    return engine


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestPhase2Integration:
    """End-to-end integration tests for Phase 2."""

    def test_full_workflow_query_to_explanation(self):
        """Test complete workflow: query -> detect machloket -> explain."""
        engine = HsrsEngine(ONTOLOGY_PATH)

        # Query for worlds
        worlds = engine.query("world(X)")
        assert len(worlds) >= 3  # base, mechaber, rema

        # Compare across worlds
        comparison = engine.compare("world(X)")
        assert "base" in comparison

    def test_machloket_detection_workflow(self):
        """Test detecting and analyzing a machloket."""
        # Create engine with dispute facts grounded together with kripke rules
        engine = create_engine_with_facts(
            ONTOLOGY_PATH,
            """
            asserts(mechaber, position(topic1, view_a)).
            asserts(rema, position(topic1, view_b)).
            """
        )
        detector = MachloketDetector(engine)

        # Detect machloket
        disputes = detector.find_machloket_between(
            "position(topic1, X)",
            worlds=["mechaber", "rema"]
        )

        assert len(disputes) == 1
        assert disputes[0].topic == "topic1"

    def test_safek_policy_integration(self):
        """Test safek policy with real scenarios."""
        policy = SafekPolicy()

        # D'oraita doubt -> stringent
        assert policy.resolve("d_oraita") == SafekResolution.L_CHUMRA

        # D'rabanan doubt -> lenient
        assert policy.resolve("d_rabanan") == SafekResolution.L_KULA

        # Custom override
        strict_policy = SafekPolicy(
            overrides={"d_rabanan": SafekResolution.L_CHUMRA}
        )
        assert strict_policy.resolve("d_rabanan") == SafekResolution.L_CHUMRA

    def test_derivation_with_explanation(self):
        """Test building and formatting a derivation."""
        # Build a derivation
        premise = (
            DerivationBuilder()
            .set_conclusion("mixture_is_basar_bechalav(m1)")
            .set_rule_id("r_classify")
            .set_world("base")
            .build()
        )

        conclusion = (
            DerivationBuilder()
            .set_conclusion("forbidden(base, achiila, m1, ctx_normal)")
            .set_rule_id("r_basar_bechalav")
            .set_world("base")
            .set_madrega("d_oraita")
            .add_makor("SA YD 87:1")
            .add_premise(premise)
            .build()
        )

        # Format it
        formatter = ExplanationFormatter()
        explanation = formatter.format(conclusion)

        assert "forbidden" in explanation
        assert "D'Oraita" in explanation  # Formatted display
        assert "SA YD 87:1" in explanation
        assert "mixture_is_basar_bechalav" in explanation

    def test_scenario_analysis_workflow(self):
        """Test analyzing a scenario with the engine."""
        engine = HsrsEngine(ONTOLOGY_PATH)

        scenario = """
            asserts(base, scenario_test(works)).
        """

        result = engine.analyze(scenario, world="base")
        assert result["world"] == "base"
        assert len(result["atoms"]) > 0

    def test_certainty_through_derivation_chain(self):
        """Test certainty propagation through derivations."""
        propagator = CertaintyPropagator()

        # Vadai premises
        vadai_premise = Derivation(
            conclusion="fact1", rule_id="r1", world="base", certainty="vadai"
        )
        assert propagator.compute_certainty([vadai_premise]) == Certainty.VADAI

        # Safek premise
        safek_premise = Derivation(
            conclusion="fact2", rule_id="r2", world="base", certainty="safek"
        )
        assert propagator.compute_certainty([safek_premise]) == Certainty.SAFEK

        # Mixed -> safek wins
        mixed = propagator.compute_certainty([vadai_premise, safek_premise])
        assert mixed == Certainty.SAFEK
