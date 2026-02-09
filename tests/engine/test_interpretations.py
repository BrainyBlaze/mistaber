# tests/engine/test_interpretations.py
"""Tests for interpretation layer."""

from pathlib import Path

import pytest

try:
    import clingo

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestInterpretationLayerExists:
    """Test interpretation layer file exists."""

    def test_interpretations_lp_exists(self):
        """interpretations.lp should exist."""
        path = PROJECT_ROOT / "mistaber" / "engine" / "interpretations.lp"
        assert path.exists()

    def test_interpretations_lp_loads(self):
        """interpretations.lp should load without error."""
        ctl = clingo.Control()
        path = PROJECT_ROOT / "mistaber" / "engine" / "interpretations.lp"
        ctl.load(str(path))  # Should not raise


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestCommentatorDeclarations:
    """Test commentator declarations."""

    def test_shach_declared(self):
        """commentator(shach) should exist."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        result = engine.ask("commentator(shach)")
        assert result is True

    def test_taz_declared(self):
        """commentator(taz) should exist."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        result = engine.ask("commentator(taz)")
        assert result is True


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestInterpretationRelations:
    """Test interprets/2 relations."""

    def test_shach_interprets_mechaber(self):
        """Shach interprets Mechaber."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        result = engine.ask("interprets(shach,mechaber)")
        assert result is True

    def test_taz_interprets_mechaber(self):
        """Taz interprets Mechaber."""
        from mistaber.engine.engine import MistaberEngine

        ontology_path = PROJECT_ROOT / "mistaber" / "ontology"
        engine = MistaberEngine(ontology_path)
        result = engine.ask("interprets(taz,mechaber)")
        assert result is True
