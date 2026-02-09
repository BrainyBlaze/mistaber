# tests/engine/test_compare.py
"""Tests for comparative query mode."""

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
class TestCompareMode:
    """Tests for engine.compare() method."""

    def test_compare_returns_dict_per_world(self):
        """compare() should return dict with world keys."""
        engine = MistaberEngine(ONTOLOGY_PATH)
        result = engine.compare("world(X)", worlds=["base", "mechaber", "rema"])
        assert "base" in result
        assert "mechaber" in result
        assert "rema" in result

    def test_compare_shows_differences(self):
        """compare() should highlight differences between worlds."""
        engine = MistaberEngine(ONTOLOGY_PATH)

        # Add divergent facts and re-ground with kripke rules
        # to ensure holds/2 is derived from asserts/2
        engine._ctl.add(
            "test",
            [],
            """
            asserts(mechaber, ruling(fish_dairy, forbidden)).
            asserts(rema, ruling(fish_dairy, permitted)).

            % Re-include holds derivation rule for new facts
            holds(Prop, W) :- asserts(W, Prop), world(W).
        """,
        )
        engine._ctl.ground([("test", [])])

        result = engine.compare("holds(ruling(fish_dairy, X), W)", worlds=["mechaber", "rema"])

        # Should show different values
        assert result["mechaber"] != result["rema"]

    def test_compare_default_all_worlds(self):
        """compare() with no worlds arg uses all defined worlds."""
        engine = MistaberEngine(ONTOLOGY_PATH)
        result = engine.compare("world(X)")
        # Should have entries for base, mechaber, rema at minimum
        assert len(result) >= 3
