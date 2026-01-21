# tests/engine/test_machloket.py
"""Tests for machloket (dispute) detection."""

import pytest
from pathlib import Path

try:
    import clingo
    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"

from mistaber.engine.engine import HsrsEngine
from mistaber.engine.machloket.detection import MachloketDetector, Machloket


def create_engine_with_facts(ontology_path: Path, extra_facts: str) -> HsrsEngine:
    """
    Create an HsrsEngine with additional facts grounded together.

    This helper ensures facts are available when kripke rules are grounded,
    which is required for holds/2 derivation to work correctly.
    """
    from mistaber.engine.config import EngineConfig

    engine = HsrsEngine.__new__(HsrsEngine)
    engine.ontology_path = Path(ontology_path)
    engine.default_world = "base"
    engine._is_loaded = False
    engine._config = EngineConfig(world="base")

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
class TestMachloketDetector:
    """Tests for MachloketDetector class."""

    def test_no_machloket_when_worlds_agree(self):
        """No machloket when all worlds have same conclusion."""
        engine = create_engine_with_facts(
            ONTOLOGY_PATH,
            "asserts(base, status(item1, permitted))."
        )
        detector = MachloketDetector(engine)

        machloket = detector.find_machloket("status(item1, X)")
        assert len(machloket) == 0

    def test_detects_cross_world_machloket(self):
        """Should detect when mechaber and rema disagree."""
        engine = create_engine_with_facts(
            ONTOLOGY_PATH,
            """
            asserts(mechaber, status(fish_dairy, forbidden)).
            asserts(rema, status(fish_dairy, permitted)).
            """
        )
        detector = MachloketDetector(engine)

        machloket = detector.find_machloket_between(
            "status(fish_dairy, X)",
            worlds=["mechaber", "rema"]
        )

        assert len(machloket) == 1
        assert machloket[0].topic == "fish_dairy"
        assert "mechaber" in machloket[0].opinions
        assert "rema" in machloket[0].opinions
