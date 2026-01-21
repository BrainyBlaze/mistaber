# tests/engine/test_world_activation.py
"""Tests for world activation, overrides, and priority resolution.

This module tests the Kripke-style multi-world reasoning implementation
per HSRS Design Doc Sections 7.2, 7.3, 7.4:
- Rule activation through world hierarchies
- Override semantics (unconditional and conditional)
- Diamond inheritance conflict detection and priority-based resolution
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


def create_control_with_priorities():
    """Create clingo control with priority rules loaded.

    Loads:
    - Schema files (sorts, constraints, disjointness)
    - Base ontology files (context, status, etc.)
    - World definitions (base, mechaber, rema, kripke_rules)
    - Priority rules (priorities.lp)
    """
    ctl = clingo.Control(["--warn=none"])

    # Load schema files
    schema_dir = ONTOLOGY_PATH / "schema"
    for lp_file in schema_dir.glob("*.lp"):
        ctl.load(str(lp_file))

    # Load base ontology files
    base_dir = ONTOLOGY_PATH / "base"
    for lp_file in base_dir.glob("*.lp"):
        ctl.load(str(lp_file))

    # Load world definitions
    worlds_dir = ONTOLOGY_PATH / "worlds"
    for lp_file in worlds_dir.glob("*.lp"):
        ctl.load(str(lp_file))

    # Load priority rules
    priorities_path = PROJECT_ROOT / "mistaber" / "engine" / "priorities.lp"
    ctl.load(str(priorities_path))

    return ctl


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestWorldActivation:
    """Tests for active_in_world/2 predicate.

    Verifies that rules are properly activated based on:
    - Direct scope assignment
    - Inheritance from parent worlds
    """

    def test_rule_active_in_scoped_world(self):
        """Rule is active in the world it's scoped to."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            % Declare a test rule scoped to base
            rule(r_test).
            scope(r_test, base).
            makor(r_test, test_source).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        found = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "active_in_world":
                        if str(atom.arguments[0]) == "r_test":
                            if str(atom.arguments[1]) == "base":
                                found = True
                break

        assert found, "Rule should be active in scoped world"

    def test_rule_inherits_to_child_world(self):
        """Rule scoped to parent is active in child world via inheritance."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            % Rule scoped to base should be active in mechaber (child of base)
            rule(r_parent_rule).
            scope(r_parent_rule, base).
            makor(r_parent_rule, test_source).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        # mechaber inherits from base (defined in mechaber.lp)
        found_mechaber = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "active_in_world":
                        if str(atom.arguments[0]) == "r_parent_rule":
                            if str(atom.arguments[1]) == "mechaber":
                                found_mechaber = True
                break

        assert found_mechaber, "Parent rule should be active in child world (mechaber)"

    def test_rule_inherits_to_grandchild_world(self):
        """Rule scoped to grandparent is active in grandchild world."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            % Create a grandchild world
            world(grandchild).
            accessible(grandchild, mechaber).

            % Rule scoped to base should propagate to grandchild
            rule(r_grandparent_rule).
            scope(r_grandparent_rule, base).
            makor(r_grandparent_rule, test_source).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        found_grandchild = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "active_in_world":
                        if str(atom.arguments[0]) == "r_grandparent_rule":
                            if str(atom.arguments[1]) == "grandchild":
                                found_grandchild = True
                break

        assert found_grandchild, "Rule should propagate through transitive inheritance"

    def test_rule_not_active_in_sibling_world(self):
        """Rule scoped to one child is not active in sibling world."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            % Rule scoped only to mechaber
            rule(r_mechaber_only).
            scope(r_mechaber_only, mechaber).
            makor(r_mechaber_only, test_source).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        # rema is sibling to mechaber (both inherit from base)
        found_in_rema = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "active_in_world":
                        if str(atom.arguments[0]) == "r_mechaber_only":
                            if str(atom.arguments[1]) == "rema":
                                found_in_rema = True
                break

        assert not found_in_rema, "Rule should not be active in sibling world"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestOverrideSemantics:
    """Tests for override mechanism.

    Verifies:
    - Unconditional overrides block parent rules
    - Conditional overrides apply only when condition holds
    - Overridden rules are not active in child world
    """

    def test_override_blocks_parent_rule(self):
        """Override in child world blocks parent rule."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            % Parent rule in base
            rule(r_parent).
            scope(r_parent, base).
            makor(r_parent, test_source).

            % Child rule in mechaber that overrides parent
            rule(r_child).
            scope(r_child, mechaber).
            makor(r_child, test_source).
            overrides(r_child, r_parent, mechaber, always).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        parent_active_in_mechaber = False
        child_active_in_mechaber = False

        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "active_in_world":
                        rule = str(atom.arguments[0])
                        world = str(atom.arguments[1])
                        if world == "mechaber":
                            if rule == "r_parent":
                                parent_active_in_mechaber = True
                            if rule == "r_child":
                                child_active_in_mechaber = True
                break

        assert child_active_in_mechaber, "Child rule should be active"
        assert not parent_active_in_mechaber, "Parent rule should be overridden in mechaber"

    def test_override_does_not_affect_parent_world(self):
        """Override in child does not affect rule in parent world."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            rule(r_parent).
            scope(r_parent, base).
            makor(r_parent, test_source).

            rule(r_child).
            scope(r_child, mechaber).
            makor(r_child, test_source).
            overrides(r_child, r_parent, mechaber, always).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        parent_active_in_base = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "active_in_world":
                        rule = str(atom.arguments[0])
                        world = str(atom.arguments[1])
                        if world == "base" and rule == "r_parent":
                            parent_active_in_base = True
                break

        assert parent_active_in_base, "Parent rule should still be active in base world"

    def test_conditional_override_applies_when_condition_holds(self):
        """Conditional override applies when condition is true."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            rule(r_base).
            scope(r_base, base).
            makor(r_base, test_source).

            rule(r_override).
            scope(r_override, mechaber).
            makor(r_override, test_source).
            overrides(r_override, r_base, mechaber, condition(hefsed_merubeh)).

            % Condition DOES hold
            condition_holds(hefsed_merubeh).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        base_active = False
        override_active = False

        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "active_in_world":
                        rule = str(atom.arguments[0])
                        world = str(atom.arguments[1])
                        if world == "mechaber":
                            if rule == "r_base":
                                base_active = True
                            if rule == "r_override":
                                override_active = True
                break

        assert override_active, "Override rule should be active"
        assert not base_active, "Base rule should be overridden when condition holds"

    def test_conditional_override_inactive_when_condition_false(self):
        """Conditional override does not apply when condition is false."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            rule(r_base).
            scope(r_base, base).
            makor(r_base, test_source).

            rule(r_override).
            scope(r_override, mechaber).
            makor(r_override, test_source).
            overrides(r_override, r_base, mechaber, condition(hefsed_merubeh)).

            % Condition does NOT hold (commented out)
            % condition_holds(hefsed_merubeh).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        base_active = False
        override_active = False

        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "active_in_world":
                        rule = str(atom.arguments[0])
                        world = str(atom.arguments[1])
                        if world == "mechaber":
                            if rule == "r_base":
                                base_active = True
                            if rule == "r_override":
                                override_active = True
                break

        assert base_active, "Base rule should be active when condition doesn't hold"
        assert override_active, "Override rule itself should be active (scope)"

    def test_overridden_in_predicate(self):
        """Verify overridden_in/2 is correctly derived."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            rule(r_parent).
            scope(r_parent, base).
            makor(r_parent, test_source).

            rule(r_child).
            scope(r_child, mechaber).
            makor(r_child, test_source).
            overrides(r_child, r_parent, mechaber, always).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        overridden = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "overridden_in":
                        if str(atom.arguments[0]) == "r_parent":
                            if str(atom.arguments[1]) == "mechaber":
                                overridden = True
                break

        assert overridden, "overridden_in(r_parent, mechaber) should be derived"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestDiamondResolution:
    """Tests for diamond inheritance priority resolution.

    Diamond inheritance occurs when a world inherits from two parents
    that have conflicting conclusions. Resolution requires explicit
    priority/3 declarations.
    """

    def test_conflict_detected_without_priority(self):
        """Conflict detected when diamond inheritance has no priority."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            % Create a diamond: base -> parent_a, base -> parent_b
            %                   diamond_child -> parent_a, diamond_child -> parent_b
            world(parent_a).
            world(parent_b).
            world(diamond_child).
            accessible(parent_a, base).
            accessible(parent_b, base).
            accessible(diamond_child, parent_a).
            accessible(diamond_child, parent_b).

            % Conflicting rules in parent worlds
            rule(r_a).
            rule(r_b).
            scope(r_a, parent_a).
            scope(r_b, parent_b).
            makor(r_a, source_a).
            makor(r_b, source_b).

            % Same topic, different conclusions
            rule_concludes(r_a, position(topic1, view_a)).
            rule_concludes(r_b, position(topic1, view_b)).

            % No priority declared - should cause conflict
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        has_conflict = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "conflict":
                        has_conflict = True
                break

        assert has_conflict, "Should detect diamond conflict without priority"

    def test_priority_resolves_conflict(self):
        """Priority declaration resolves diamond conflict."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            world(parent_a).
            world(parent_b).
            world(diamond_child).
            accessible(parent_a, base).
            accessible(parent_b, base).
            accessible(diamond_child, parent_a).
            accessible(diamond_child, parent_b).

            rule(r_a).
            rule(r_b).
            scope(r_a, parent_a).
            scope(r_b, parent_b).
            makor(r_a, source_a).
            makor(r_b, source_b).
            rule_concludes(r_a, position(topic1, view_a)).
            rule_concludes(r_b, position(topic1, view_b)).

            % Declare priority: parent_a wins in diamond_child context
            priority(parent_a, parent_b, diamond_child).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        has_resolution = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "has_resolution":
                        has_resolution = True
                break

        assert has_resolution, "Priority should provide resolution"

    def test_priority_determines_winning_rule(self):
        """Priority determines which parent's rule is effective."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            world(parent_a).
            world(parent_b).
            world(diamond_child).
            accessible(parent_a, base).
            accessible(parent_b, base).
            accessible(diamond_child, parent_a).
            accessible(diamond_child, parent_b).

            rule(r_a).
            rule(r_b).
            scope(r_a, parent_a).
            scope(r_b, parent_b).
            makor(r_a, source_a).
            makor(r_b, source_b).
            rule_concludes(r_a, position(topic1, view_a)).
            rule_concludes(r_b, position(topic1, view_b)).

            % parent_a has priority over parent_b in diamond_child
            priority(parent_a, parent_b, diamond_child).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        # Check which rule wins
        r_a_wins = False
        r_b_wins = False

        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "priority_winner":
                        rule = str(atom.arguments[0])
                        world = str(atom.arguments[1])
                        if world == "diamond_child":
                            if rule == "r_a":
                                r_a_wins = True
                            if rule == "r_b":
                                r_b_wins = True
                break

        assert r_a_wins, "Rule from priority world should win"
        assert not r_b_wins, "Rule from non-priority world should not win"

    def test_no_conflict_without_contradiction(self):
        """No conflict when parent rules don't contradict."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            world(parent_a).
            world(parent_b).
            world(diamond_child).
            accessible(parent_a, base).
            accessible(parent_b, base).
            accessible(diamond_child, parent_a).
            accessible(diamond_child, parent_b).

            rule(r_a).
            rule(r_b).
            scope(r_a, parent_a).
            scope(r_b, parent_b).
            makor(r_a, source_a).
            makor(r_b, source_b).

            % Different topics - no conflict
            rule_concludes(r_a, position(topic1, view_a)).
            rule_concludes(r_b, position(topic2, view_b)).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        has_conflict = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "conflict":
                        has_conflict = True
                break

        assert not has_conflict, "No conflict when rules address different topics"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestAncestorRelation:
    """Tests for the ancestor/2 transitive relation."""

    def test_direct_parent_is_ancestor(self):
        """Direct parent world is an ancestor."""
        ctl = create_control_with_priorities()
        ctl.add("test", [], "")
        ctl.ground([("base", []), ("test", [])])

        # mechaber -> base (from mechaber.lp)
        found = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "ancestor":
                        if str(atom.arguments[0]) == "mechaber":
                            if str(atom.arguments[1]) == "base":
                                found = True
                break

        assert found, "Direct parent should be ancestor"

    def test_transitive_ancestor(self):
        """Grandparent world is ancestor via transitivity."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            world(grandchild).
            accessible(grandchild, mechaber).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        # grandchild -> mechaber -> base
        found = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "ancestor":
                        if str(atom.arguments[0]) == "grandchild":
                            if str(atom.arguments[1]) == "base":
                                found = True
                break

        assert found, "Grandparent should be ancestor via transitivity"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestDerivation:
    """Tests for derives/2 predicate."""

    def test_derives_from_active_rule(self):
        """Active rule with met conditions derives its conclusion."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            rule(r_derives_test).
            scope(r_derives_test, base).
            makor(r_derives_test, test_source).
            rule_concludes(r_derives_test, test_conclusion).
            rule_conditions_met(r_derives_test).
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        found = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "derives":
                        if str(atom.arguments[0]) == "base":
                            if str(atom.arguments[1]) == "test_conclusion":
                                found = True
                break

        assert found, "Active rule should derive its conclusion"

    def test_no_derivation_without_conditions_met(self):
        """Rule without conditions_met does not derive conclusion."""
        ctl = create_control_with_priorities()
        ctl.add(
            "test",
            [],
            """
            rule(r_no_conditions).
            scope(r_no_conditions, base).
            makor(r_no_conditions, test_source).
            rule_concludes(r_no_conditions, unreached_conclusion).
            % rule_conditions_met is NOT declared
        """,
        )
        ctl.ground([("base", []), ("test", [])])

        found = False
        with ctl.solve(yield_=True) as handle:
            for model in handle:
                for atom in model.symbols(shown=True):
                    if atom.name == "derives":
                        if str(atom.arguments[0]) == "base":
                            if str(atom.arguments[1]) == "unreached_conclusion":
                                found = True
                break

        assert not found, "Rule should not derive without conditions_met"
