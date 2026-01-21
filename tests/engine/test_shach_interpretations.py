# tests/engine/test_shach_interpretations.py
"""Tests for Shach interpretations."""

import pytest
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.parent


class TestShachFileExists:
    """Test Shach interpretation file exists."""

    def test_shach_lp_exists(self):
        """shach.lp should exist in interpretations/."""
        path = PROJECT_ROOT / "mistaber" / "ontology" / "interpretations" / "shach.lp"
        assert path.exists()


class TestShachInterpretations:
    """Test Shach interpretation content."""

    def test_shach_has_fish_dairy_interpretation(self):
        """Shach should have interpretation on fish+dairy rule."""
        path = PROJECT_ROOT / "mistaber" / "ontology" / "interpretations" / "shach.lp"
        content = path.read_text()
        assert "r_bb_dag_sakana" in content or "fish" in content.lower()
