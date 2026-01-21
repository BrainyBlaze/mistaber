# tests/engine/test_taz_interpretations.py
"""Tests for Taz interpretations."""

import pytest
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


class TestTazFileExists:
    """Test Taz interpretation file exists."""

    def test_taz_lp_exists(self):
        """taz.lp should exist in interpretations/."""
        path = PROJECT_ROOT / "mistaber" / "ontology" / "interpretations" / "taz.lp"
        assert path.exists()

    def test_taz_has_fish_dairy_interpretation(self):
        """Taz should have interpretation on fish+dairy rule."""
        path = PROJECT_ROOT / "mistaber" / "ontology" / "interpretations" / "taz.lp"
        content = path.read_text()
        assert "r_bb_dag_sakana" in content or "fish" in content.lower()
