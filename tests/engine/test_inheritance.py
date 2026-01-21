"""Tests for world inheritance (truth propagation)."""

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
class TestTruthPropagation:
    """Tests for Kripke truth propagation rules."""

    def test_child_inherits_parent_assertion(self):
        """Child world should inherit facts from parent."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.load(str(WORLDS_DIR / "mechaber.lp"))
        ctl.load(str(WORLDS_DIR / "kripke_rules.lp"))

        # Add a fact in base world
        ctl.add(
            "test",
            [],
            """
            asserts(base, test_fact(foo)).
        """,
        )

        ctl.ground([("base", []), ("test", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        # mechaber should inherit test_fact(foo)
        output = "".join(atoms).replace(" ", "")
        assert "holds(test_fact(foo),mechaber)" in output

    def test_override_blocks_inheritance(self):
        """Override should block inheritance from parent."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.load(str(WORLDS_DIR / "mechaber.lp"))
        ctl.load(str(WORLDS_DIR / "kripke_rules.lp"))

        ctl.add(
            "test",
            [],
            """
            asserts(base, test_fact(bar)).
            override(mechaber, test_fact(bar), negated).
        """,
        )

        ctl.ground([("base", []), ("test", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        output = "".join(atoms).replace(" ", "")
        # mechaber should NOT have holds(test_fact(bar), mechaber)
        assert "holds(test_fact(bar),mechaber)" not in output

    def test_local_assertion_takes_precedence(self):
        """Local assertion in child should exist regardless of parent."""
        ctl = clingo.Control(["--warn=none"])
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.load(str(WORLDS_DIR / "mechaber.lp"))
        ctl.load(str(WORLDS_DIR / "kripke_rules.lp"))

        ctl.add(
            "test",
            [],
            """
            asserts(mechaber, local_fact(baz)).
        """,
        )

        ctl.ground([("base", []), ("test", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        output = "".join(atoms).replace(" ", "")
        assert "holds(local_fact(baz),mechaber)" in output
