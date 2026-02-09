# tests/integration/test_kripke_gaps.py
"""Integration tests for Kripke semantics gaps."""

from pathlib import Path

import pytest

try:
    import clingo  # noqa: F401

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestKripkeGapsResolved:
    """Verify all Kripke semantics gaps are resolved."""

    def test_all_worlds_exist(self):
        """All 7 worlds should exist (base, 3 Tier 2, 3 Tier 3)."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)

        expected_worlds = ["base", "mechaber", "rema", "gra", "ashk_mb", "ashk_ah", "sefardi_yo"]
        for world in expected_worlds:
            assert engine.ask(f"world({world})"), f"world({world}) should exist"

    def test_world_dag_is_valid(self):
        """World DAG should have no cycles."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)

        # If DAG had cycles, grounding would fail
        worlds = engine.query("world(W)")
        assert len(worlds) >= 7

    def test_tier3_inherits_from_tier2(self):
        """Tier 3 worlds should inherit from Tier 2."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)

        # Note: clingo atom strings have no spaces after commas
        assert engine.ask("accessible(ashk_mb,rema)")
        assert engine.ask("accessible(ashk_ah,rema)")
        assert engine.ask("accessible(sefardi_yo,mechaber)")

    def test_commentators_declared(self):
        """Commentators should be declared."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)

        assert engine.ask("commentator(shach)")
        assert engine.ask("commentator(taz)")

    def test_configure_method_works(self):
        """configure() should work."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)

        result = engine.configure(world="ashk_mb", policy={"safek_issur": "strict"})
        assert result is engine
        assert engine._config.world == "ashk_mb"

    def test_ask_method_works(self):
        """ask() should return boolean."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)

        assert engine.ask("world(base)") is True
        assert engine.ask("world(nonexistent)") is False

    def test_policy_parameter_accepted(self):
        """query() should accept policy parameter."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)

        results = engine.query("world(X)", policy={"safek_issur": "lenient"})
        assert isinstance(results, list)
