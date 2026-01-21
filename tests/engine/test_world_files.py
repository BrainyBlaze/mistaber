"""Tests for world definition files."""

from pathlib import Path

import pytest

try:
    import clingo

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
WORLDS_DIR = PROJECT_ROOT / "mistaber" / "ontology" / "worlds"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestWorldFiles:
    """Tests for world definition ASP files."""

    def test_worlds_directory_exists(self):
        """Worlds directory should exist."""
        assert WORLDS_DIR.exists(), f"Missing: {WORLDS_DIR}"

    def test_base_world_file_exists(self):
        """base.lp should exist."""
        assert (WORLDS_DIR / "base.lp").exists()

    def test_mechaber_world_file_exists(self):
        """mechaber.lp should exist."""
        assert (WORLDS_DIR / "mechaber.lp").exists()

    def test_rema_world_file_exists(self):
        """rema.lp should exist."""
        assert (WORLDS_DIR / "rema.lp").exists()

    def test_base_world_declares_world(self):
        """base.lp should declare world(base)."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.ground([("base", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        assert "world(base)" in atoms

    def test_mechaber_accessible_to_base(self):
        """mechaber should be accessible to base."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.load(str(WORLDS_DIR / "mechaber.lp"))
        ctl.ground([("base", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        assert "accessible(mechaber,base)" in "".join(atoms).replace(" ", "")

    def test_rema_accessible_to_base(self):
        """rema should be accessible to base."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.load(str(WORLDS_DIR / "rema.lp"))
        ctl.ground([("base", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        assert "accessible(rema,base)" in "".join(atoms).replace(" ", "")
