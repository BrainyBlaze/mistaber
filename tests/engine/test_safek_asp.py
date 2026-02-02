# tests/engine/test_safek_asp.py
"""Tests for ASP-level safek (uncertainty) handling.

These tests verify the production-grade safek.lp rules that implement
uncertainty handling under Open World Assumption (OWA) at the ASP level.

Key concepts tested:
- unknown/2: Explicit markers for unknown predicates
- safek/5: Safek (doubt) propagation when OWA predicates are unknown
- safek_resolved/4: Resolution based on policy (d'oraita vs d'rabanan)
- sfek_sfeika/4: Double doubt handling
"""

from pathlib import Path

import pytest

try:
    import clingo

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"


def create_control_with_safek():
    """Create clingo control with safek rules loaded.

    Loads in order:
    1. Schema files (sorts, constraints, disjointness)
    2. Base ontology files (substance, context, etc.)
    3. World definitions (base, mechaber, rema, kripke_rules)
    4. Safek rules from mistaber/engine/safek.lp
    5. Policy layer from mistaber/engine/policy.lp

    Returns:
        clingo.Control: Configured control object ready for grounding.
    """
    ctl = clingo.Control(["--warn=none"])

    # Load schema
    schema_dir = ONTOLOGY_PATH / "schema"
    for lp_file in sorted(schema_dir.glob("*.lp")):
        ctl.load(str(lp_file))

    # Load base ontology
    base_dir = ONTOLOGY_PATH / "base"
    for lp_file in sorted(base_dir.glob("*.lp")):
        ctl.load(str(lp_file))

    # Load worlds
    worlds_dir = ONTOLOGY_PATH / "worlds"
    for lp_file in sorted(worlds_dir.glob("*.lp")):
        ctl.load(str(lp_file))

    # Load safek rules
    safek_path = PROJECT_ROOT / "mistaber" / "engine" / "safek.lp"
    ctl.load(str(safek_path))

    # Load policy layer (used by safek resolution + global policy constraints).
    policy_path = PROJECT_ROOT / "mistaber" / "engine" / "policy.lp"
    ctl.load(str(policy_path))

    # Provide required global policy defaults so the combined program is satisfiable.
    ctl.add("base", [], "config_policy(shiur_system, chazon_ish).")

    return ctl


def get_shown_atoms(ctl, program_parts=None):
    """Ground and solve, returning all shown atoms.

    Args:
        ctl: clingo.Control object with programs loaded
        program_parts: List of (name, args) tuples to ground. Defaults to [("base", [])].

    Returns:
        set: Set of atom strings from the first model.
    """
    if program_parts is None:
        program_parts = [("base", [])]

    ctl.ground(program_parts)

    atoms = set()
    with ctl.solve(yield_=True) as handle:
        for model in handle:
            for atom in model.symbols(shown=True):
                atoms.add(str(atom))
            break  # Only need first model

    return atoms


def atom_matches(atoms, name, *args):
    """Check if any atom matches the given predicate name and arguments.

    Args:
        atoms: Set of atom strings
        name: Predicate name to match
        *args: Arguments to match (None for wildcard)

    Returns:
        bool: True if a matching atom was found.
    """
    for atom_str in atoms:
        if not atom_str.startswith(name + "("):
            continue
        # Parse arguments
        inner = atom_str[len(name) + 1 : -1]  # Strip "name(" and ")"
        # Handle nested parentheses
        parts = []
        depth = 0
        current = ""
        for char in inner:
            if char == "(":
                depth += 1
                current += char
            elif char == ")":
                depth -= 1
                current += char
            elif char == "," and depth == 0:
                parts.append(current.strip())
                current = ""
            else:
                current += char
        if current:
            parts.append(current.strip())

        if len(parts) != len(args):
            continue

        match = True
        for expected, actual in zip(args, parts):
            if expected is not None and str(expected) != actual:
                match = False
                break
        if match:
            return True
    return False


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestUnknownMarkers:
    """Tests for unknown/2 predicate derivation."""

    def test_unknown_food_type_detected(self):
        """unknown(food_type, F) derived when food has no known type."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            % Declare a food with no food_type
            food(mystery_food).
            classification_unknown(mystery_food).  % Required by constraints.lp
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        assert atom_matches(atoms, "unknown", "food_type", "mystery_food"), (
            f"Should detect unknown food_type for mystery_food. Atoms: {sorted(atoms)}"
        )

    def test_known_food_type_not_unknown(self):
        """Food with known type should not be marked unknown."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(chicken).
            food_type(chicken, of).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        # Should not have unknown(food_type, chicken)
        assert not atom_matches(atoms, "unknown", "food_type", "chicken"), (
            f"Known food should not be marked unknown. Atoms: {sorted(atoms)}"
        )

    def test_unknown_temperature_detected(self):
        """unknown(temperature, F) derived when food has no known temperature."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(hot_food).
            food_type(hot_food, parve).
            % No temperature declared
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        assert atom_matches(atoms, "unknown", "temperature", "hot_food"), (
            f"Should detect unknown temperature. Atoms: {sorted(atoms)}"
        )

    def test_known_temperature_not_unknown(self):
        """Food with known temperature should not be marked unknown."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(hot_soup).
            food_type(hot_soup, parve).
            temperature(hot_soup, cham).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        assert not atom_matches(atoms, "unknown", "temperature", "hot_soup"), (
            f"Known temperature should not be marked unknown. Atoms: {sorted(atoms)}"
        )

    def test_unknown_contains_for_empty_mixture(self):
        """unknown(contains, M) derived when mixture has no declared contents."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            mixture(mystery_mixture).
            % Override the constraint requiring contents
            has_contents(mystery_mixture).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        assert atom_matches(atoms, "unknown", "contains", "mystery_mixture"), (
            f"Should detect unknown contains for empty mixture. Atoms: {sorted(atoms)}"
        )


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestSafekPropagation:
    """Tests for safek/5 propagation from unknown predicates."""

    def test_safek_from_unknown_food_type_with_potentially_forbidden(self):
        """safek(forbidden, ...) derived when food_type unknown affects prohibition."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            % A mystery meat in a mixture with milk
            food(mystery_meat).
            classification_unknown(mystery_meat).

            food(milk1).
            food_type(milk1, chalav).

            mixture(m1).
            contains(m1, mystery_meat).
            contains(m1, milk1).

            % Mark this scenario as potentially forbidden
            % (If mystery_meat is basar, then basar b'chalav applies)
            potentially_forbidden(W, achiila, m1, ctx_normal) :-
                world(W),
                mixture(m1),
                unknown(food_type, mystery_meat).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        # Should derive safek(forbidden, base, achiila, m1, ctx_normal)
        assert atom_matches(atoms, "safek", "forbidden", "base", "achiila", "m1", "ctx_normal"), (
            f"Should derive safek when food_type unknown. Atoms with safek: {[a for a in sorted(atoms) if 'safek' in a]}"
        )

    def test_safek_for_mixture_with_unknown_ingredient(self):
        """Safek propagates when mixture contains ingredient with unknown type."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(ingredient_x).
            classification_unknown(ingredient_x).

            mixture(dish).
            contains(dish, ingredient_x).

            % Define potentially_forbidden_mixture for this scenario
            potentially_forbidden_mixture(W, achiila, dish, ctx_normal) :-
                world(W),
                mixture(dish),
                contains(dish, F),
                unknown(food_type, F).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        # Should derive safek for the mixture
        has_safek = any("safek(forbidden" in a and "dish" in a for a in atoms)
        assert has_safek, (
            f"Should derive safek for mixture with unknown ingredient. Atoms: {sorted(atoms)}"
        )


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestSafekResolution:
    """Tests for safek resolution based on policy and madrega."""

    def test_safek_doraita_resolved_strict(self):
        """Safek d'oraita resolves strictly (l'chumra) with strict policy."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(item1).
            classification_unknown(item1).

            % Direct safek declaration with d'oraita madrega
            safek(forbidden, base, achiila, item1, ctx_normal).
            madrega_of_safek(base, achiila, item1, ctx_normal, d_oraita).

            % Set strict policy
            config_policy(safek_issur, strict).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        # With strict policy on d'oraita, should derive forbidden
        has_derives_forbidden = any(
            "derives(base,forbidden(achiila,item1,ctx_normal))" in a for a in atoms
        )
        assert has_derives_forbidden, (
            f"Safek d'oraita with strict policy should derive forbidden. Atoms: {sorted(atoms)}"
        )

    def test_safek_rabanan_resolved_lenient(self):
        """Safek d'rabanan resolves leniently (l'kula) with lenient policy."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(item2).
            classification_unknown(item2).

            % Direct safek declaration - default madrega is d_rabanan
            safek(forbidden, base, achiila, item2, ctx_normal).

            % Set lenient policy
            config_policy(safek_issur, lenient).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        # Should resolve leniently (safek_resolved)
        has_resolved = atom_matches(
            atoms, "safek_resolved", "base", "achiila", "item2", "ctx_normal"
        )
        assert has_resolved, (
            f"Safek d'rabanan with lenient policy should be resolved. Atoms: {sorted(atoms)}"
        )

    def test_default_madrega_is_rabanan(self):
        """When no explicit madrega, default is d'rabanan."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(item3).
            classification_unknown(item3).

            % Safek with no explicit madrega
            safek(forbidden, base, achiila, item3, ctx_normal).

            % Set lenient policy
            config_policy(safek_issur, lenient).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        # Default madrega should be d_rabanan
        has_default_rabanan = atom_matches(
            atoms, "madrega_of_safek", "base", "achiila", "item3", "ctx_normal", "d_rabanan"
        )
        assert has_default_rabanan, f"Default madrega should be d_rabanan. Atoms: {sorted(atoms)}"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestSfekSfeika:
    """Tests for sfek sfeika (double doubt) handling."""

    def test_sfek_sfeika_with_two_independent_doubts(self):
        """sfek_sfeika derived when two independent doubts exist."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(item4).
            classification_unknown(item4).

            % Safek with two independent doubt reasons
            safek(forbidden, base, achiila, item4, ctx_normal).

            % Two independent reasons for doubt
            doubt_reason(base, achiila, item4, ctx_normal, unknown_type).
            doubt_reason(base, achiila, item4, ctx_normal, unknown_source).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        # Should derive sfek_sfeika
        has_sfek_sfeika = atom_matches(
            atoms, "sfek_sfeika", "base", "achiila", "item4", "ctx_normal"
        )
        assert has_sfek_sfeika, (
            f"Should derive sfek_sfeika with two independent doubts. Atoms: {sorted(atoms)}"
        )

    def test_sfek_sfeika_resolved_leniently(self):
        """Sfek sfeika generally resolves leniently."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(item5).
            classification_unknown(item5).

            safek(forbidden, base, achiila, item5, ctx_normal).

            % Two independent doubts -> sfek sfeika
            doubt_reason(base, achiila, item5, ctx_normal, reason1).
            doubt_reason(base, achiila, item5, ctx_normal, reason2).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        # Sfek sfeika should be resolved (leniently)
        has_resolved = atom_matches(
            atoms, "safek_resolved", "base", "achiila", "item5", "ctx_normal"
        )
        assert has_resolved, f"Sfek sfeika should be resolved leniently. Atoms: {sorted(atoms)}"

    def test_single_doubt_not_sfek_sfeika(self):
        """Single doubt should not create sfek sfeika."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(item6).
            classification_unknown(item6).

            safek(forbidden, base, achiila, item6, ctx_normal).

            % Only one doubt reason
            doubt_reason(base, achiila, item6, ctx_normal, single_reason).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        # Should NOT derive sfek_sfeika with only one doubt
        has_sfek_sfeika = atom_matches(
            atoms, "sfek_sfeika", "base", "achiila", "item6", "ctx_normal"
        )
        assert not has_sfek_sfeika, (
            f"Single doubt should not be sfek_sfeika. Atoms: {sorted(atoms)}"
        )


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestMutarFromAbsenceConstraint:
    """Tests for constraint preventing mutar derivation when safek exists."""

    def test_no_mutar_from_absence_with_safek(self):
        """Cannot derive permitted from absence when safek exists."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(item7).
            classification_unknown(item7).

            % There's a safek on this item
            safek(forbidden, base, achiila, item7, ctx_normal).

            % Some rule that would normally derive permitted from lack of issur
            % This should be blocked by the constraint
            derives(base, permitted(achiila, item7, ctx_normal)) :-
                food(item7),
                not forbidden(base, achiila, item7, ctx_normal).
        """,
        )

        # This should either fail to have a model (UNSAT) or not include
        # the permitted derivation
        ctl.ground([("base", []), ("test", [])])

        result = ctl.solve()
        # If SAT, check that permitted wasn't derived
        if result.satisfiable:
            atoms = set()
            with ctl.solve(yield_=True) as handle:
                for model in handle:
                    atoms = {str(a) for a in model.symbols(shown=True)}
                    break

            # The permitted derivation should be blocked when safek exists
            # and safek is not resolved
            has_permitted = any("permitted(achiila,item7,ctx_normal)" in a for a in atoms)
            has_resolved = atom_matches(
                atoms, "safek_resolved", "base", "achiila", "item7", "ctx_normal"
            )

            if not has_resolved:
                assert not has_permitted, (
                    f"Should not derive permitted when unresolved safek exists. Atoms: {sorted(atoms)}"
                )


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestIntegration:
    """Integration tests for safek rules with full ontology."""

    def test_safek_rules_load_with_ontology(self):
        """Safek rules load cleanly with full ontology."""
        ctl = create_control_with_safek()
        ctl.ground([("base", [])])

        # Should have a satisfiable model
        result = ctl.solve()
        assert result.satisfiable, "Safek rules should be satisfiable with ontology"

    def test_worlds_have_safek_predicates_available(self):
        """All worlds can use safek predicates."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(test_food).
            classification_unknown(test_food).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        # Should have unknown marker for all foods without type
        assert atom_matches(atoms, "unknown", "food_type", "test_food"), (
            f"unknown predicate should work. Atoms: {sorted(atoms)}"
        )

    def test_mechaber_world_safek_with_policy(self):
        """Mechaber world can use safek rules with its policies."""
        ctl = create_control_with_safek()
        ctl.add(
            "test",
            [],
            """
            food(mech_item).
            classification_unknown(mech_item).

            safek(forbidden, mechaber, achiila, mech_item, ctx_normal).
            config_policy(safek_issur, strict).
            madrega_of_safek(mechaber, achiila, mech_item, ctx_normal, d_oraita).
        """,
        )
        atoms = get_shown_atoms(ctl, [("base", []), ("test", [])])

        # Should derive forbidden in mechaber world with strict d'oraita
        has_derives = any("derives(mechaber,forbidden" in a for a in atoms)
        assert has_derives, (
            f"Mechaber world should derive forbidden with strict d'oraita safek. Atoms: {sorted(atoms)}"
        )
