# tests/engine/test_asprin.py
"""Tests for asprin preference-based outcome selection.

asprin is a preference handling framework for clingo that allows specifying
preferences between answer sets to get deterministic outcomes.

For HSRS, preferences are used to select rulings based on:
1. madrega (obligation level): d_oraita > d_rabanan > minhag > chumra
2. world priority: explicit priority declarations between worlds
3. rule specificity: more conditions = more specific = preferred

Per HSRS Design Doc Section 9.2
"""

import re
import subprocess
from pathlib import Path
from typing import Set

import pytest

from mistaber.engine.external_tools import find_tool

try:
    ASPRIN_BIN = find_tool("asprin")
    if ASPRIN_BIN is None:
        ASPRIN_AVAILABLE = False
    else:
        result = subprocess.run(
            [ASPRIN_BIN, "--version"], capture_output=True, text=True, timeout=5
        )
        ASPRIN_AVAILABLE = result.returncode == 0
except (OSError, subprocess.TimeoutExpired):
    ASPRIN_AVAILABLE = False
    ASPRIN_BIN = None

try:
    import clingo

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_PATH = PROJECT_ROOT / "mistaber" / "ontology"
ENGINE_PATH = PROJECT_ROOT / "mistaber" / "engine"


def create_control_with_preferences():
    """Create clingo control with all engine rules loaded.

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

    # Load engine rules
    safek_path = ENGINE_PATH / "safek.lp"
    if safek_path.exists():
        ctl.load(str(safek_path))

    priorities_path = ENGINE_PATH / "priorities.lp"
    if priorities_path.exists():
        ctl.load(str(priorities_path))

    return ctl


def get_shown_atoms(ctl, program_parts=None) -> Set[str]:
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
            break

    return atoms


class TestPreferencesFileExists:
    """Tests for preferences.lp file existence and basic structure."""

    def test_preferences_file_exists(self):
        """preferences.lp should exist in core/engine directory."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        assert prefs_path.exists(), f"preferences.lp should exist at {prefs_path}"

    def test_preferences_file_not_empty(self):
        """preferences.lp should have content."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if prefs_path.exists():
            content = prefs_path.read_text()
            assert len(content.strip()) > 0, "preferences.lp should not be empty"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestPreferencesSyntax:
    """Tests for asprin syntax validity in preferences.lp."""

    def test_preferences_has_valid_asp_base(self):
        """Non-asprin parts should be valid ASP syntax."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        content = prefs_path.read_text()

        # Remove asprin-specific blocks for base ASP check
        # asprin blocks: #preference(...) { ... }. and #optimize(...).
        lines = []
        in_preference_block = False
        brace_depth = 0

        for line in content.split("\n"):
            stripped = line.strip()

            # Skip #optimize directives
            if stripped.startswith("#optimize"):
                continue

            # Track #preference blocks which span multiple lines
            if stripped.startswith("#preference"):
                in_preference_block = True
                brace_depth = 0

            if in_preference_block:
                # Count braces to find end of block
                brace_depth += stripped.count("{") - stripped.count("}")
                # Block ends when we see closing brace and period
                if "}." in stripped or (brace_depth <= 0 and stripped.endswith(".")):
                    in_preference_block = False
                continue

            lines.append(line)

        asp_content = "\n".join(lines)

        # Test parse with clingo
        ctl = clingo.Control(["--warn=none"])
        try:
            ctl.add("test", [], asp_content)
            # If no exception, syntax is valid
        except Exception as e:
            pytest.fail(f"Invalid ASP syntax in preferences.lp: {e}")

    def test_preferences_has_madrega_weights(self):
        """preferences.lp should define madrega weight mappings."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        content = prefs_path.read_text()

        assert "madrega_weight" in content, "Should define madrega_weight predicate"
        assert "d_oraita" in content, "Should reference d_oraita"
        assert "d_rabanan" in content, "Should reference d_rabanan"

    def test_preferences_has_preference_declarations(self):
        """preferences.lp should have #preference declarations."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        content = prefs_path.read_text()

        assert "#preference" in content, "Should have #preference declarations for asprin"

    def test_preferences_has_optimize_directive(self):
        """preferences.lp should have #optimize directive."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        content = prefs_path.read_text()

        assert "#optimize" in content, "Should have #optimize directive for asprin"


@pytest.mark.skipif(not ASPRIN_AVAILABLE, reason="asprin not installed")
@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestAsprinIntegration:
    """Tests for asprin command-line integration."""

    def test_asprin_syntax_check(self):
        """preferences.lp should pass asprin syntax validation."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        assert ASPRIN_BIN is not None

        # Print-programs forces parsing/translation and exits without solving.
        result = subprocess.run(
            [ASPRIN_BIN, str(prefs_path), "--print-programs"],
            capture_output=True,
            text=True,
            timeout=30,
        )

        assert result.returncode == 0, f"Invalid asprin syntax: {result.stderr}"

    def test_asprin_can_run_with_ontology(self):
        """asprin should be able to process preferences.lp with ontology."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        assert ASPRIN_BIN is not None

        # Pass actual file paths to preserve #include relative resolution.
        schema_files = sorted((ONTOLOGY_PATH / "schema").glob("*.lp"))
        base_files = sorted((ONTOLOGY_PATH / "base").glob("*.lp"))
        world_files = sorted((ONTOLOGY_PATH / "worlds").glob("*.lp"))
        engine_files = [ENGINE_PATH / p for p in ("safek.lp", "priorities.lp", "preferences.lp")]

        args = [ASPRIN_BIN, "-n", "1"]
        args.extend(str(p) for p in schema_files + base_files + world_files)
        args.extend(str(p) for p in engine_files if p.exists())

        result = subprocess.run(args, capture_output=True, text=True, timeout=30)

        # Should not crash (returncode 0 or 10/20/30 for sat/unsat/unknown)
        assert result.returncode in [0, 10, 20, 30], f"asprin failed unexpectedly: {result.stderr}"


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestMadregaPreferenceOrdering:
    """Tests for madrega-based preference semantics."""

    def test_madrega_weight_d_oraita_highest(self):
        """d_oraita should have the highest weight."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        content = prefs_path.read_text()

        # Extract weights using regex
        weight_pattern = r"madrega_weight\((\w+),\s*(\d+)\)"
        weights = {}
        for match in re.finditer(weight_pattern, content):
            madrega, weight = match.groups()
            weights[madrega] = int(weight)

        assert "d_oraita" in weights, "d_oraita weight should be defined"
        assert "d_rabanan" in weights, "d_rabanan weight should be defined"

        assert weights["d_oraita"] > weights["d_rabanan"], (
            "d_oraita should have higher weight than d_rabanan"
        )

    def test_madrega_weight_hierarchy(self):
        """Weights should follow: d_oraita > d_rabanan > minhag > chumra."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        content = prefs_path.read_text()

        weight_pattern = r"madrega_weight\((\w+),\s*(\d+)\)"
        weights = {}
        for match in re.finditer(weight_pattern, content):
            madrega, weight = match.groups()
            weights[madrega] = int(weight)

        # Check full hierarchy
        expected_order = ["d_oraita", "d_rabanan", "minhag", "chumra"]
        for i in range(len(expected_order) - 1):
            higher = expected_order[i]
            lower = expected_order[i + 1]
            if higher in weights and lower in weights:
                assert weights[higher] > weights[lower], (
                    f"{higher} (weight {weights[higher]}) should have higher "
                    f"weight than {lower} (weight {weights[lower]})"
                )


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestWorldPriorityPreference:
    """Tests for world priority preference semantics."""

    def test_world_priority_preference_defined(self):
        """World priority preference should be defined."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        content = prefs_path.read_text()

        assert "world_priority" in content or "priority" in content, (
            "Should define world priority preference"
        )


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestSpecificityPreference:
    """Tests for rule specificity preference semantics."""

    def test_specificity_preference_defined(self):
        """Specificity preference should be defined."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        content = prefs_path.read_text()

        assert "specificity" in content or "condition_count" in content, (
            "Should define specificity-based preference"
        )


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestEngineQueryPreferred:
    """Tests for MistaberEngine.query_preferred method."""

    def test_engine_has_query_preferred_method(self):
        """MistaberEngine should have query_preferred method."""
        from mistaber.engine.engine import MistaberEngine

        assert hasattr(MistaberEngine, "query_preferred"), (
            "MistaberEngine should have query_preferred method"
        )

    def test_query_preferred_callable(self):
        """query_preferred should be a callable method."""
        from mistaber.engine.engine import MistaberEngine

        if not hasattr(MistaberEngine, "query_preferred"):
            pytest.skip("query_preferred not yet implemented")

        engine = MistaberEngine(ONTOLOGY_PATH)
        assert callable(getattr(engine, "query_preferred")), "query_preferred should be callable"

    def test_query_preferred_returns_list(self):
        """query_preferred should return a list."""
        from mistaber.engine.engine import MistaberEngine

        if not hasattr(MistaberEngine, "query_preferred"):
            pytest.skip("query_preferred not yet implemented")

        engine = MistaberEngine(ONTOLOGY_PATH)
        result = engine.query_preferred("world(W)")

        assert isinstance(result, list), "query_preferred should return a list"

    def test_query_preferred_with_pattern(self):
        """query_preferred should handle atom patterns."""
        from mistaber.engine.engine import MistaberEngine

        if not hasattr(MistaberEngine, "query_preferred"):
            pytest.skip("query_preferred not yet implemented")

        engine = MistaberEngine(ONTOLOGY_PATH)
        result = engine.query_preferred("world(W)")

        # Should return list of dicts with bindings
        if result:
            assert all(isinstance(r, dict) for r in result), "Results should be dicts"

    def test_query_preferred_fallback_without_asprin(self):
        """query_preferred should fallback to regular query without asprin."""
        from mistaber.engine.engine import MistaberEngine

        if not hasattr(MistaberEngine, "query_preferred"):
            pytest.skip("query_preferred not yet implemented")

        engine = MistaberEngine(ONTOLOGY_PATH)

        # This should work even without asprin (fallback behavior)
        result = engine.query_preferred("world(W)")

        # Should return some results (worlds exist in ontology)
        assert isinstance(result, list), "Should return list even in fallback mode"

    def test_asprin_show_directive_for_wildcard(self):
        """Wildcard pattern should show all atoms for asprin parsing."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        assert engine._asprin_show_for_pattern("_") == "#show.\n"

    def test_asprin_show_directive_for_predicate(self):
        """Pattern should produce a predicate-specific #show directive for efficiency."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        assert engine._asprin_show_for_pattern("world(W)") == "#show world/1.\n"

    def test_asprin_show_directive_for_nested_pattern(self):
        """Nested patterns should show the top-level predicate only."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        assert engine._asprin_show_for_pattern("holds(issur(achiila,M,B),W)") == "#show holds/2.\n"

    @pytest.mark.skipif(not ASPRIN_AVAILABLE, reason="asprin not installed")
    def test_engine_detects_asprin_when_installed_in_venv(self):
        """Engine should detect asprin even when venv bin/ is not on PATH."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)
        assert engine._check_asprin_available() is True

    @pytest.mark.skipif(not ASPRIN_AVAILABLE, reason="asprin not installed")
    def test_query_preferred_uses_asprin_when_available(self, monkeypatch):
        """When asprin is available, query_preferred should not fall back to query()."""
        from mistaber.engine.engine import MistaberEngine

        engine = MistaberEngine(ONTOLOGY_PATH)

        def _boom(*_args, **_kwargs):
            raise AssertionError("query_preferred fell back to query() unexpectedly")

        monkeypatch.setattr(engine, "query", _boom)
        result = engine.query_preferred("world(W)")
        assert isinstance(result, list)

    def test_query_preferred_with_nested_pattern(self):
        """query_preferred should handle patterns with nested terms."""
        from mistaber.engine.engine import MistaberEngine

        if not hasattr(MistaberEngine, "query_preferred"):
            pytest.skip("query_preferred not yet implemented")

        engine = MistaberEngine(ONTOLOGY_PATH)
        # Should not crash on complex patterns with nested terms
        result = engine.query_preferred("derives(W, forbidden(A, F, C))")
        assert isinstance(result, list)


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestCombinedPreference:
    """Tests for combined preference ordering."""

    def test_combined_preference_defined(self):
        """Combined preference should aggregate all criteria."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        content = prefs_path.read_text()

        # Should have a combined/aggregate preference
        assert "combined" in content or "pareto" in content, (
            "Should define combined preference ordering"
        )

    def test_optimize_uses_combined(self):
        """#optimize should reference the combined preference."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        content = prefs_path.read_text()

        # Find the #optimize directive
        optimize_match = re.search(r"#optimize\((\w+)\)", content)
        if optimize_match:
            optimized_pref = optimize_match.group(1)
            assert optimized_pref in content, (
                f"Optimized preference '{optimized_pref}' should be defined"
            )


def extract_pure_asp_from_preferences(content: str) -> str:
    """Extract pure ASP code from preferences.lp, removing asprin-specific syntax.

    Args:
        content: Full content of preferences.lp

    Returns:
        ASP code that can be parsed by clingo.
    """
    lines = []
    in_preference_block = False
    brace_depth = 0

    for line in content.split("\n"):
        stripped = line.strip()

        # Skip #optimize directives
        if stripped.startswith("#optimize"):
            continue

        # Track #preference blocks which span multiple lines
        if stripped.startswith("#preference"):
            in_preference_block = True
            brace_depth = 0

        if in_preference_block:
            # Count braces to find end of block
            brace_depth += stripped.count("{") - stripped.count("}")
            # Block ends when we see closing brace and period
            if "}." in stripped or (brace_depth <= 0 and stripped.endswith(".")):
                in_preference_block = False
            continue

        lines.append(line)

    return "\n".join(lines)


@pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")
class TestPreferencesLoadsWithOntology:
    """Integration tests for loading preferences with full ontology."""

    def test_preferences_pure_asp_loads_without_grounding_errors(self):
        """Pure ASP parts of preferences.lp should load with ontology."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        ctl = create_control_with_preferences()

        # Extract and load only pure ASP parts (without asprin directives)
        content = prefs_path.read_text()
        pure_asp = extract_pure_asp_from_preferences(content)

        # Add the pure ASP content
        ctl.add("preferences", [], pure_asp)

        # Try to ground - should not raise
        try:
            ctl.ground([("base", []), ("preferences", [])])
        except Exception as e:
            pytest.fail(f"Grounding failed with preferences: {e}")

    def test_preferences_pure_asp_does_not_break_existing_atoms(self):
        """Adding pure ASP preferences should not affect basic atom derivation."""
        prefs_path = ENGINE_PATH / "preferences.lp"
        if not prefs_path.exists():
            pytest.skip("preferences.lp not yet created")

        # Get atoms without preferences
        ctl_without = create_control_with_preferences()
        atoms_without = get_shown_atoms(ctl_without)

        # Get atoms with preferences (pure ASP only)
        ctl_with = create_control_with_preferences()
        content = prefs_path.read_text()
        pure_asp = extract_pure_asp_from_preferences(content)
        ctl_with.add("preferences", [], pure_asp)
        atoms_with = get_shown_atoms(ctl_with, [("base", []), ("preferences", [])])

        # Core atoms should still be present
        world_atoms_without = {a for a in atoms_without if a.startswith("world(")}
        world_atoms_with = {a for a in atoms_with if a.startswith("world(")}

        # World atoms should be unchanged
        # (preferences may add new atoms but shouldn't remove existing ones)
        assert (
            world_atoms_without.issubset(world_atoms_with)
            or world_atoms_without == world_atoms_with
        ), "Preferences should not remove existing world atoms"
