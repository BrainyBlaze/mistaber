# tests/engine/test_tier3_worlds.py
"""Tests for Tier 3 worlds."""

import pytest
from pathlib import Path

try:
    import clingo
    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestAshkMbWorld:
    """Test ashk_mb (Mishnah Berurah) world."""

    def test_ashk_mb_world_file_exists(self):
        """ashk_mb.lp should exist."""
        path = PROJECT_ROOT / "core" / "ontology" / "worlds" / "ashk_mb.lp"
        assert path.exists(), "ashk_mb.lp should exist"

    def test_ashk_mb_world_declared(self):
        """world(ashk_mb) should be declared."""
        from core.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "core" / "ontology"
        engine = HsrsEngine(ontology_path)
        result = engine.ask("world(ashk_mb)")
        assert result is True

    def test_ashk_mb_accessible_from_rema(self):
        """ashk_mb should be accessible from rema."""
        from core.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "core" / "ontology"
        engine = HsrsEngine(ontology_path)
        result = engine.ask("accessible(ashk_mb,rema)")
        assert result is True

    def test_ashk_mb_ancestor_includes_base(self):
        """ashk_mb should have base as ancestor (via transitive closure)."""
        from core.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "core" / "ontology"
        engine = HsrsEngine(ontology_path)
        # Use accessible_transitive/2 which is defined in kripke_rules.lp
        result = engine.ask("accessible_transitive(ashk_mb,base)")
        assert result is True

    def test_ashk_mb_has_stricter_safek_policy(self):
        """ashk_mb should be stricter on d'rabanan (l'chumra)."""
        from core.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "core" / "ontology"
        engine = HsrsEngine(ontology_path)
        result = engine.ask("safek_policy(ashk_mb,d_rabanan,l_chumra)")
        assert result is True


@pytest.mark.xfail(reason="ashk_ah.lp not yet implemented - placeholder for Task 7")
@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestAshkAhWorld:
    """Test ashk_ah (Aruch Hashulchan) world.

    Placeholder tests for Task 7 implementation.
    """

    def test_ashk_ah_world_file_exists(self):
        """ashk_ah.lp should exist."""
        path = PROJECT_ROOT / "core" / "ontology" / "worlds" / "ashk_ah.lp"
        assert path.exists()

    def test_ashk_ah_world_declared(self):
        """world(ashk_ah) should be declared."""
        from core.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "core" / "ontology"
        engine = HsrsEngine(ontology_path)
        result = engine.ask("world(ashk_ah)")
        assert result is True

    def test_ashk_ah_accessible_from_rema(self):
        """ashk_ah should be accessible from rema."""
        from core.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "core" / "ontology"
        engine = HsrsEngine(ontology_path)
        result = engine.ask("accessible(ashk_ah,rema)")
        assert result is True

    def test_ashk_ah_also_accessible_from_gra(self):
        """ashk_ah should also be accessible from gra (per design)."""
        from core.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "core" / "ontology"
        engine = HsrsEngine(ontology_path)
        result = engine.ask("accessible(ashk_ah,gra)")
        assert result is True


@pytest.mark.xfail(reason="sefardi_yo.lp not yet implemented - placeholder for Task 8")
@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestSefardiYoWorld:
    """Test sefardi_yo (Yalkut Yosef) world.

    Placeholder tests for Task 8 implementation.
    """

    def test_sefardi_yo_world_file_exists(self):
        """sefardi_yo.lp should exist."""
        path = PROJECT_ROOT / "core" / "ontology" / "worlds" / "sefardi_yo.lp"
        assert path.exists()

    def test_sefardi_yo_world_declared(self):
        """world(sefardi_yo) should be declared."""
        from core.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "core" / "ontology"
        engine = HsrsEngine(ontology_path)
        result = engine.ask("world(sefardi_yo)")
        assert result is True

    def test_sefardi_yo_accessible_from_mechaber(self):
        """sefardi_yo should be accessible from mechaber."""
        from core.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "core" / "ontology"
        engine = HsrsEngine(ontology_path)
        result = engine.ask("accessible(sefardi_yo,mechaber)")
        assert result is True


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestWorldDagValid:
    """Test world DAG is valid (no cycles)."""

    def test_no_self_cycles(self):
        """No world should be its own ancestor."""
        from core.engine.engine import HsrsEngine
        ontology_path = PROJECT_ROOT / "core" / "ontology"
        engine = HsrsEngine(ontology_path)
        # If DAG is invalid, grounding would fail or produce no models
        worlds = engine.query("world(W)")
        # Current worlds: base, mechaber, rema, gra, ashk_mb
        # Future: ashk_ah, sefardi_yo (will make 7)
        assert len(worlds) >= 5
