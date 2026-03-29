"""Tests for enriched Kripke semantics with holds_via/3.

Tests the three holding modes (asserted, endorsed, inherited),
holding strength classification, inheritance source tracing,
and backward compatibility with holds/2.
"""

from pathlib import Path

import pytest

try:
    import clingo

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
WORLDS_DIR = PROJECT_ROOT / "mistaber" / "ontology" / "worlds"
KRIPKE_RULES = WORLDS_DIR / "kripke_rules.lp"


def solve(extra_asp: str, show_all: bool = False) -> list[str]:
    """Run clingo with kripke_rules.lp and extra ASP, return shown atoms."""
    ctl = clingo.Control(["--warn=none", "0"])
    ctl.load(str(KRIPKE_RULES))
    ctl.add("test", [], extra_asp)
    ctl.ground([("base", []), ("test", [])])

    atoms = []
    with ctl.solve(yield_=True) as handle:
        for model in handle:
            atoms = [str(a) for a in model.symbols(shown=True)]
    return atoms


def atoms_contain(atoms: list[str], pattern: str) -> bool:
    """Check if any atom matches the pattern (whitespace-insensitive)."""
    normalized = [a.replace(" ", "") for a in atoms]
    return pattern.replace(" ", "") in normalized


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestBackwardCompatibility:
    """Existing holds/2 behavior must remain unchanged."""

    def test_child_inherits_parent_assertion(self):
        """Child world inherits asserted facts from parent via holds/2."""
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(base, test_fact(foo)).
            """
        )
        assert atoms_contain(atoms, "holds(test_fact(foo),child)")
        assert atoms_contain(atoms, "holds(test_fact(foo),base)")

    def test_override_blocks_inheritance(self):
        """Override blocks inheritance — same as original behavior."""
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(base, test_fact(bar)).
            override(child, test_fact(bar), negated).
            """
        )
        assert atoms_contain(atoms, "holds(test_fact(bar),base)")
        assert not atoms_contain(atoms, "holds(test_fact(bar),child)")

    def test_local_assertion_holds(self):
        """Local assertion in child world produces holds/2."""
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(child, local_fact(baz)).
            """
        )
        assert atoms_contain(atoms, "holds(local_fact(baz),child)")

    def test_transitive_inheritance(self):
        """Grandchild inherits through chain: grandchild <- child <- base."""
        atoms = solve(
            """
            world(base). world(child). world(grandchild).
            accessible(child, base).
            accessible(grandchild, child).
            asserts(base, deep_fact(x)).
            """
        )
        assert atoms_contain(atoms, "holds(deep_fact(x),grandchild)")
        assert atoms_contain(atoms, "holds(deep_fact(x),child)")
        assert atoms_contain(atoms, "holds(deep_fact(x),base)")


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestHoldsVia:
    """Test the three holding modes in holds_via/3."""

    def test_asserted_mode(self):
        """Local assertion produces holds_via(asserted, ...)."""
        atoms = solve(
            """
            world(base).
            asserts(base, fact_a(1)).
            """
        )
        assert atoms_contain(atoms, "holds_via(asserted,fact_a(1),base)")

    def test_endorsed_mode(self):
        """Endorsement produces holds_via(endorsed, ...)."""
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(base, fact_b(2)).
            endorses(child, fact_b(2)).
            """
        )
        assert atoms_contain(atoms, "holds_via(endorsed,fact_b(2),child)")
        # Child should NOT also have inherited mode for the same fact
        assert not atoms_contain(atoms, "holds_via(inherited(base),fact_b(2),child)")

    def test_inherited_mode(self):
        """Pure inheritance produces holds_via(inherited(parent), ...)."""
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(base, fact_c(3)).
            """
        )
        assert atoms_contain(atoms, "holds_via(inherited(base),fact_c(3),child)")
        # Should NOT be asserted in child
        assert not atoms_contain(atoms, "holds_via(asserted,fact_c(3),child)")

    def test_asserted_excludes_inherited(self):
        """If child asserts the same fact as parent, no inherited mode for child."""
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(base, fact_d(4)).
            asserts(child, fact_d(4)).
            """
        )
        assert atoms_contain(atoms, "holds_via(asserted,fact_d(4),child)")
        assert atoms_contain(atoms, "holds_via(asserted,fact_d(4),base)")
        assert not atoms_contain(atoms, "holds_via(inherited(base),fact_d(4),child)")

    def test_endorsed_excludes_inherited(self):
        """If child endorses, no inherited mode for that child."""
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(base, fact_e(5)).
            endorses(child, fact_e(5)).
            """
        )
        assert atoms_contain(atoms, "holds_via(endorsed,fact_e(5),child)")
        assert not atoms_contain(atoms, "holds_via(inherited(base),fact_e(5),child)")

    def test_holds_is_union_of_all_modes(self):
        """holds/2 includes asserted, endorsed, and inherited facts."""
        atoms = solve(
            """
            world(w1). world(w2). world(w3).
            accessible(w2, w1).
            accessible(w3, w1).
            asserts(w1, p(a)).
            endorses(w2, p(a)).
            % w3 inherits p(a) silently
            """
        )
        assert atoms_contain(atoms, "holds(p(a),w1)")
        assert atoms_contain(atoms, "holds(p(a),w2)")
        assert atoms_contain(atoms, "holds(p(a),w3)")

    def test_override_blocks_all_modes(self):
        """Override blocks inheritance for holds_via too."""
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(base, fact_f(6)).
            override(child, fact_f(6), negated).
            """
        )
        assert not atoms_contain(atoms, "holds_via(inherited(base),fact_f(6),child)")
        assert not atoms_contain(atoms, "holds(fact_f(6),child)")


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestHoldingStrength:
    """Test holding_strength/3 classification."""

    def test_asserted_is_strong(self):
        atoms = solve(
            """
            world(base).
            asserts(base, p(1)).
            """
        )
        assert atoms_contain(atoms, "holding_strength(strong,p(1),base)")

    def test_endorsed_is_strong(self):
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(base, p(2)).
            endorses(child, p(2)).
            """
        )
        assert atoms_contain(atoms, "holding_strength(strong,p(2),child)")

    def test_inherited_from_asserter_is_moderate(self):
        """Inherited from direct parent who asserted → moderate."""
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(base, p(3)).
            """
        )
        assert atoms_contain(atoms, "holding_strength(moderate,p(3),child)")

    def test_inherited_from_endorser_is_moderate(self):
        """Inherited from direct parent who endorsed → moderate."""
        atoms = solve(
            """
            world(w1). world(w2). world(w3).
            accessible(w2, w1).
            accessible(w3, w2).
            asserts(w1, p(4)).
            endorses(w2, p(4)).
            """
        )
        assert atoms_contain(atoms, "holding_strength(moderate,p(4),w3)")

    def test_deep_chain_inheritance_is_weak(self):
        """Inherited through chain where no direct parent asserted → weak."""
        atoms = solve(
            """
            world(w1). world(w2). world(w3).
            accessible(w2, w1).
            accessible(w3, w2).
            asserts(w1, p(5)).
            % w2 inherits from w1 (moderate — direct parent asserted)
            % w3 inherits from w2 (weak — w2 only inherited, didn't assert)
            """
        )
        assert atoms_contain(atoms, "holding_strength(moderate,p(5),w2)")
        assert atoms_contain(atoms, "holding_strength(weak,p(5),w3)")


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestInheritanceSource:
    """Test inheritance_source/3 provenance tracing."""

    def test_asserted_source_is_self(self):
        atoms = solve(
            """
            world(base).
            asserts(base, p(1)).
            """
        )
        assert atoms_contain(atoms, "inheritance_source(p(1),base,base)")

    def test_endorsed_source_is_self(self):
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(base, p(2)).
            endorses(child, p(2)).
            """
        )
        assert atoms_contain(atoms, "inheritance_source(p(2),child,child)")

    def test_inherited_traces_to_original(self):
        """Inherited fact traces back to the world that asserted it."""
        atoms = solve(
            """
            world(base). world(child).
            accessible(child, base).
            asserts(base, p(3)).
            """
        )
        assert atoms_contain(atoms, "inheritance_source(p(3),child,base)")

    def test_deep_chain_traces_to_origin(self):
        """Three-level chain traces back to original asserter."""
        atoms = solve(
            """
            world(w1). world(w2). world(w3).
            accessible(w2, w1).
            accessible(w3, w2).
            asserts(w1, p(4)).
            """
        )
        assert atoms_contain(atoms, "inheritance_source(p(4),w3,w1)")
        assert atoms_contain(atoms, "inheritance_source(p(4),w2,w1)")
        assert atoms_contain(atoms, "inheritance_source(p(4),w1,w1)")


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestAccessibilityTransitive:
    """Test transitive accessibility (unchanged from original)."""

    def test_direct_accessibility(self):
        atoms = solve(
            """
            world(a). world(b).
            accessible(b, a).
            """
        )
        assert atoms_contain(atoms, "accessible_transitive(b,a)")

    def test_transitive_accessibility(self):
        atoms = solve(
            """
            world(a). world(b). world(c).
            accessible(b, a).
            accessible(c, b).
            """
        )
        assert atoms_contain(atoms, "accessible_transitive(c,a)")


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestWithRealWorldFiles:
    """Integration tests using actual world files from the ontology."""

    def test_mechaber_inherits_from_base(self):
        """mechaber inherits from base via holds/2 — backward compat."""
        atoms = solve(
            """
            #include "{base}".
            #include "{mechaber}".
            asserts(base, test_integration_fact(42)).
            """.format(
                base=str(WORLDS_DIR / "base.lp"),
                mechaber=str(WORLDS_DIR / "mechaber.lp"),
            )
        )
        assert atoms_contain(atoms, "holds(test_integration_fact(42),mechaber)")

    def test_mechaber_assertions_are_asserted_mode(self):
        """mechaber's asserts/2 produce holds_via(asserted, ...)."""
        ctl = clingo.Control(["--warn=none", "0"])
        ctl.load(str(KRIPKE_RULES))
        ctl.load(str(WORLDS_DIR / "base.lp"))
        ctl.load(str(WORLDS_DIR / "mechaber.lp"))

        # Add test mixture to trigger mechaber's rules
        ctl.add(
            "test",
            [],
            """
            is_beheima_chalav_mixture(test_mix).
            is_derech_bishul(test_mix).
            #show holds_via/3.
            """,
        )
        ctl.ground([("base", []), ("test", [])])

        atoms = []
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                atoms = [str(a) for a in model.symbols(shown=True)]

        # mechaber's assertion should show as asserted mode
        normalized = [a.replace(" ", "") for a in atoms]
        has_asserted = any(
            "holds_via(asserted,issur(achiila,test_mix,d_oraita),mechaber)" in a for a in normalized
        )
        assert has_asserted, f"Expected asserted mode for mechaber's issur rule. Got: {atoms}"
