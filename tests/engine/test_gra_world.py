# tests/engine/test_gra_world.py
"""Tests for GRA (Vilna Gaon) world."""

from pathlib import Path

import pytest

try:
    import clingo  # noqa: F401

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestGraWorld:
    """Test gra (Vilna Gaon) world."""

    def test_gra_world_file_exists(self):
        """gra.lp should exist."""
        path = PROJECT_ROOT / "mistaber" / "ontology" / "worlds" / "gra.lp"
        assert path.exists(), "gra.lp should exist"

    def test_gra_world_declared(self):
        """world(gra) should be declared."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        result = engine.ask("world(gra)")
        assert result is True

    def test_gra_accessible_from_base(self):
        """gra should be accessible from base."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        result = engine.ask("accessible(gra,base)")
        assert result is True

    def test_gra_is_tier2(self):
        """gra should be Tier 2 (same level as mechaber, rema)."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        # gra should NOT be accessible from mechaber or rema (peer relationship)
        result_from_mechaber = engine.ask("accessible(gra,mechaber)")
        result_from_rema = engine.ask("accessible(gra,rema)")
        assert result_from_mechaber is False
        assert result_from_rema is False
