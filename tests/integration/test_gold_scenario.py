"""
Gold Scenario Integration Tests.

Tests the complete HLL-to-ASP pipeline:
1. Write HLL source code
2. Compile it to ASP using compile_hll()
3. Run the ASP with ontology files using clingo
4. Verify expected results (forbidden/permitted derivations)

These tests validate end-to-end functionality of the HSRS system.

NOTE: The HLL compiler's type checker uses a simplified vocabulary (arity-1 predicates)
while the ontology uses richer predicates (e.g., forbidden/4). Tests that need the
full ontology predicates write ASP directly, while tests that validate the HLL
compiler use the simplified vocabulary.
"""

import pytest
import yaml
from pathlib import Path
from typing import Optional

try:
    import clingo
    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

from mistaber.dsl.compiler import compile_hll, CompileError

# Determine project paths
TEST_DIR = Path(__file__).parent
PROJECT_ROOT = TEST_DIR.parent.parent
ONTOLOGY_DIR = PROJECT_ROOT / "mistaber" / "ontology"
SCENARIOS_DIR = TEST_DIR / "gold_scenarios"


def run_clingo_with_program(
    files: list[Path],
    extra_program: str = "",
    num_models: int = 0
) -> tuple[bool, list[str], str]:
    """
    Run clingo on the given files using the Python API.

    Args:
        files: List of ASP files to process
        extra_program: Optional additional ASP code to include
        num_models: Number of models to compute (0 = all)

    Returns:
        Tuple of (satisfiable, answer_sets, ground_atoms)
        - satisfiable: True if at least one answer set exists
        - answer_sets: List of answer sets as strings
        - ground_atoms: String representation of all ground atoms
    """
    ctl = clingo.Control(["--warn=none"])

    # Load all files
    for f in files:
        ctl.load(str(f))

    # Add extra program if provided
    if extra_program:
        ctl.add("base", [], extra_program)

    # Ground the program
    ctl.ground([("base", [])])

    # Solve and collect results
    answer_sets = []
    ground_atoms = ""

    with ctl.solve(yield_=True) as handle:
        for model in handle:
            atoms = [str(a) for a in model.symbols(shown=True)]
            answer_sets.append(" ".join(sorted(atoms)))
            ground_atoms = " ".join(sorted(atoms))  # Keep last model's atoms
            if num_models > 0 and len(answer_sets) >= num_models:
                break

    satisfiable = len(answer_sets) > 0
    return satisfiable, answer_sets, ground_atoms


def load_scenario(name: str) -> dict:
    """Load a gold scenario from YAML."""
    path = SCENARIOS_DIR / f"{name}.yaml"
    with open(path) as f:
        return yaml.safe_load(f)


def get_ontology_files() -> list[Path]:
    """Get all ontology files (schema + base)."""
    schema_files = list((ONTOLOGY_DIR / "schema").glob("*.lp"))
    base_files = list((ONTOLOGY_DIR / "base").glob("*.lp"))
    return schema_files + base_files


# Skip all tests if clingo is not available
pytestmark = pytest.mark.skipif(
    not CLINGO_AVAILABLE,
    reason="clingo not installed - install with: pip install clingo"
)


class TestGoldScenarioInfrastructure:
    """Tests for gold scenario test infrastructure."""

    def test_scenarios_directory_exists(self):
        """Scenarios directory should exist."""
        assert SCENARIOS_DIR.exists(), f"Missing scenarios directory: {SCENARIOS_DIR}"

    def test_ontology_files_exist(self):
        """Ontology files should be available."""
        files = get_ontology_files()
        assert len(files) > 0, "No ontology files found"

    def test_can_load_basar_bechalav_scenario(self):
        """Should be able to load the basar bechalav scenario."""
        scenario = load_scenario("basar_bechalav")
        assert scenario is not None
        assert "scenario" in scenario
        assert "facts" in scenario
        assert "expected" in scenario


class TestBasarBechalavScenario:
    """
    Gold scenario tests for basar b'chalav (meat and milk).

    This tests the fundamental prohibition of mixing meat and milk,
    validating that the ontology correctly identifies such mixtures.
    """

    def test_mixture_classification(self):
        """Test that a meat-milk mixture is correctly classified."""
        scenario = load_scenario("basar_bechalav")

        # Build facts string
        facts_content = "\n".join(scenario["facts"])

        # Run with ontology
        files = get_ontology_files()
        satisfiable, _, ground_atoms = run_clingo_with_program(
            files,
            extra_program=facts_content
        )

        assert satisfiable, "Scenario should be satisfiable"

        # Check expected derivations
        expected = scenario["expected"]["base"]
        normalized_output = ground_atoms.replace(" ", "")

        for must_derive in expected.get("must_derive", []):
            normalized_derive = must_derive.replace(" ", "")
            assert normalized_derive in normalized_output, \
                f"Expected to derive {must_derive}, got: {ground_atoms}"

    def test_food_type_inheritance(self):
        """Test that food types inherit through subcategory hierarchy."""
        facts = """
food(beef_1).
food_type(beef_1, beheima).
"""
        files = get_ontology_files()
        satisfiable, _, ground_atoms = run_clingo_with_program(
            files,
            extra_program=facts
        )

        assert satisfiable, "Should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # beheima -> basar -> maakhal
        assert "food_type(beef_1,basar)" in normalized, \
            f"beheima should inherit basar: {ground_atoms}"
        assert "food_type(beef_1,maakhal)" in normalized, \
            f"basar should inherit maakhal: {ground_atoms}"


class TestHLLCompilerIntegration:
    """
    Integration tests for the HLL compiler with clingo.

    Tests the complete pipeline: HLL source -> compile_hll() -> ASP -> clingo -> results

    NOTE: These tests use the vocabulary-compliant predicates (arity-1 forbidden/permitted)
    which are different from the ontology predicates (arity-4). The compiler is designed
    to work with the simplified vocabulary for type checking.
    """

    def test_compile_basic_food_declaration(self):
        """Test compiling a basic food type declaration."""
        # Use vocabulary-compliant predicates only (no forbidden/permitted rules)
        source = """
@world(base)
@rule(r_chicken)
@makor([sa("yd:87:1")])
food_type(chicken, of).
"""
        # Compile HLL to ASP
        asp = compile_hll(source)

        # Should contain the facts
        assert "food_type(chicken, of)" in asp or "food_type(chicken,of)" in asp

        # Run with ontology to verify derivations
        # Add food declaration since we're testing inheritance
        test_facts = "food(chicken).\n"
        files = get_ontology_files()
        satisfiable, _, ground_atoms = run_clingo_with_program(
            files,
            extra_program=asp + "\n" + test_facts
        )

        assert satisfiable, "Compiled ASP should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # Verify inheritance: of -> basar -> maakhal
        assert "food_type(chicken,basar)" in normalized, \
            f"of should inherit basar: {ground_atoms}"

    def test_compile_surface_syntax_normalization(self):
        """Test that surface syntax (basar, chalav) gets normalized."""
        # Use vocabulary-compliant predicates
        source = """
@world(base)
@rule(r_test)
@makor([sa("yd:87:1")])
basar(meat_item).
"""
        # Compile HLL to ASP
        asp = compile_hll(source)

        # basar(X) should be normalized to food_type(X, basar)
        assert "food_type(meat_item, basar)" in asp or "food_type(meat_item,basar)" in asp, \
            f"basar() should be normalized to food_type(): {asp}"


class TestOntologyNormativeRules:
    """
    Tests for normative rules using the ontology's full predicate vocabulary.

    These tests write ASP directly to test the 4-arity forbidden/permitted
    predicates defined in the ontology, bypassing the HLL type checker.
    """

    def test_forbidden_rule_derivation(self):
        """Test that forbidden status is correctly derived for basar b'chalav."""
        # Write ASP rule directly using ontology predicates
        asp_rules = """
% Rule: Eating basar b'chalav mixture is forbidden
rule(r_basar_bechalav_issur).
scope(r_basar_bechalav_issur, base).
makor(r_basar_bechalav_issur, sa("yd:87:1")).
madrega(r_basar_bechalav_issur, d_oraita).

forbidden(W, achiila, M, ctx_normal) :-
    mixture(M),
    mixture_is_basar_bechalav(M),
    world(W).
"""

        # Define scenario facts
        scenario_facts = """
food(beef).
food_type(beef, beheima).
food(milk).
food_type(milk, chalav).
mixture(m1).
contains(m1, beef).
contains(m1, milk).
world(base).
"""

        files = get_ontology_files()
        satisfiable, _, ground_atoms = run_clingo_with_program(
            files,
            extra_program=asp_rules + "\n" + scenario_facts
        )

        assert satisfiable, "Should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # Should derive the forbidden status
        assert "forbidden(base,achiila,m1,ctx_normal)" in normalized, \
            f"Should derive forbidden for basar bechalav mixture: {ground_atoms}"

    def test_permitted_rule_derivation(self):
        """Test that permitted status is correctly derived for parve food."""
        asp_rules = """
% Rule: Eating parve food is permitted
rule(r_parve_mutar).
scope(r_parve_mutar, base).
makor(r_parve_mutar, sa("yd:87:1")).

permitted(W, achiila, F, ctx_normal) :-
    food(F),
    food_type(F, parve),
    world(W).
"""

        scenario_facts = """
food(carrot).
food_type(carrot, parve).
world(base).
"""

        files = get_ontology_files()
        satisfiable, _, ground_atoms = run_clingo_with_program(
            files,
            extra_program=asp_rules + "\n" + scenario_facts
        )

        assert satisfiable, "Should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # Should derive permitted status for parve food
        assert "permitted(base,achiila,carrot,ctx_normal)" in normalized, \
            f"Should derive permitted for parve food: {ground_atoms}"


class TestEndToEndPipeline:
    """
    Complete end-to-end pipeline tests.

    These tests exercise the full workflow from scenario definition to
    verified halachic derivations using the ontology directly.
    """

    def test_basar_bechalav_complete_pipeline(self):
        """
        Complete pipeline test for basar b'chalav prohibition.

        This is the "gold scenario" that validates:
        1. Ontology correctly classifies mixtures
        2. Normative rules derive correctly
        3. Both positive and negative cases work
        """
        # Define the halachic rule in ASP (using ontology predicates)
        asp_rules = """
% Rule metadata
rule(r_basar_bechalav_issur).
scope(r_basar_bechalav_issur, base).
makor(r_basar_bechalav_issur, sa("yd:87:1")).
madrega(r_basar_bechalav_issur, d_oraita).

% Eating basar b'chalav is forbidden d'oraita
forbidden(W, achiila, M, ctx_normal) :-
    mixture(M),
    mixture_is_basar_bechalav(M),
    world(W).
"""

        # Define scenario facts
        scenario_facts = """
% Foods
food(beef_piece).
food(cow_milk).
food(vegetable).

% Food types
food_type(beef_piece, beheima).
food_type(cow_milk, chalav).
food_type(vegetable, parve).

% Mixtures
mixture(meat_milk_mix).
contains(meat_milk_mix, beef_piece).
contains(meat_milk_mix, cow_milk).

mixture(parve_mix).
contains(parve_mix, vegetable).

% Worlds
world(base).
"""

        # Combine and run
        full_program = asp_rules + "\n" + scenario_facts
        files = get_ontology_files()
        satisfiable, _, ground_atoms = run_clingo_with_program(
            files,
            extra_program=full_program
        )

        assert satisfiable, "Complete scenario should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # Positive test: meat-milk mixture should be forbidden
        assert "mixture_is_basar_bechalav(meat_milk_mix)" in normalized, \
            f"Should identify meat-milk mixture: {ground_atoms}"
        assert "forbidden(base,achiila,meat_milk_mix,ctx_normal)" in normalized, \
            f"Meat-milk mixture should be forbidden: {ground_atoms}"

        # Negative test: parve mixture should NOT be forbidden
        assert "mixture_is_basar_bechalav(parve_mix)" not in normalized, \
            f"Parve mixture should not be basar bechalav: {ground_atoms}"

    def test_multiple_worlds(self):
        """
        Test scenario with multiple halachic worlds/opinions.

        Different poskim may have different rulings.
        """
        asp_rules = """
% Strict rule - forbids any basar mixture
rule(r_strict_rule).
scope(r_strict_rule, strict_world).
makor(r_strict_rule, sa("yd:87:1")).

forbidden(strict_world, achiila, M, ctx_normal) :-
    mixture(M),
    mixture_contains_basar(M).

% Lenient rule - only forbids actual basar+chalav
rule(r_lenient_rule).
scope(r_lenient_rule, lenient_world).
makor(r_lenient_rule, sa("yd:87:1")).

forbidden(lenient_world, achiila, M, ctx_normal) :-
    mixture(M),
    mixture_is_basar_bechalav(M).
"""

        scenario_facts = """
food(chicken).
food_type(chicken, of).
mixture(chicken_only).
contains(chicken_only, chicken).
world(strict_world).
world(lenient_world).
"""

        full_program = asp_rules + "\n" + scenario_facts
        files = get_ontology_files()
        satisfiable, _, ground_atoms = run_clingo_with_program(
            files,
            extra_program=full_program
        )

        assert satisfiable, "Multi-world scenario should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # Strict world forbids any basar mixture
        assert "forbidden(strict_world,achiila,chicken_only,ctx_normal)" in normalized, \
            f"Strict world should forbid basar-only mixture: {ground_atoms}"

        # Lenient world only forbids basar+chalav
        assert "forbidden(lenient_world,achiila,chicken_only,ctx_normal)" not in normalized, \
            f"Lenient world should not forbid basar-only mixture: {ground_atoms}"

    def test_context_sensitivity(self):
        """
        Test that context affects normative conclusions.

        A prohibition that applies in ctx_normal may have different
        treatment in ctx_hefsed (significant loss).
        """
        asp_rules = """
% Rule: basar b'chalav forbidden in normal context
rule(r_bb_normal).
scope(r_bb_normal, base).
makor(r_bb_normal, sa("yd:87:1")).

forbidden(W, achiila, M, ctx_normal) :-
    mixture(M),
    mixture_is_basar_bechalav(M),
    world(W).

% Rule: In hefsed context, bediavad may apply (simplified)
rule(r_bb_hefsed).
scope(r_bb_hefsed, base).
makor(r_bb_hefsed, sa("yd:92:4")).

bediavad_applies(M, ctx_hefsed) :-
    mixture(M),
    mixture_is_basar_bechalav(M),
    context_active(ctx_hefsed).
"""

        scenario_facts = """
food(beef).
food_type(beef, beheima).
food(milk).
food_type(milk, chalav).
mixture(m1).
contains(m1, beef).
contains(m1, milk).
world(base).
context_active(ctx_hefsed).
"""

        full_program = asp_rules + "\n" + scenario_facts
        files = get_ontology_files()
        satisfiable, _, ground_atoms = run_clingo_with_program(
            files,
            extra_program=full_program
        )

        assert satisfiable, "Context-sensitive scenario should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # Normal context still forbids
        assert "forbidden(base,achiila,m1,ctx_normal)" in normalized, \
            f"Should be forbidden in normal context: {ground_atoms}"

        # Hefsed context triggers bediavad consideration
        assert "bediavad_applies(m1,ctx_hefsed)" in normalized, \
            f"Should recognize hefsed context: {ground_atoms}"


class TestYAMLScenarioRunner:
    """
    Tests that run scenarios defined in YAML files.
    """

    def test_all_yaml_scenarios_satisfiable(self):
        """All defined YAML scenarios should be satisfiable."""
        yaml_files = list(SCENARIOS_DIR.glob("*.yaml"))

        for yaml_file in yaml_files:
            with open(yaml_file) as f:
                scenario = yaml.safe_load(f)

            if scenario is None:
                continue  # Skip empty files

            facts_content = "\n".join(scenario.get("facts", []))
            files = get_ontology_files()

            satisfiable, _, ground_atoms = run_clingo_with_program(
                files,
                extra_program=facts_content
            )

            assert satisfiable, \
                f"Scenario {yaml_file.name} is unsatisfiable"

    def test_all_yaml_scenarios_derive_expected(self):
        """All YAML scenarios should derive their expected atoms."""
        yaml_files = list(SCENARIOS_DIR.glob("*.yaml"))

        for yaml_file in yaml_files:
            with open(yaml_file) as f:
                scenario = yaml.safe_load(f)

            if scenario is None:
                continue

            facts_content = "\n".join(scenario.get("facts", []))
            files = get_ontology_files()

            satisfiable, _, ground_atoms = run_clingo_with_program(
                files,
                extra_program=facts_content
            )

            assert satisfiable, f"Scenario {yaml_file.name} unsatisfiable"

            normalized = ground_atoms.replace(" ", "")

            # Check expected derivations for each world
            for world, expectations in scenario.get("expected", {}).items():
                for must_derive in expectations.get("must_derive", []):
                    normalized_derive = must_derive.replace(" ", "")
                    assert normalized_derive in normalized, \
                        f"Scenario {yaml_file.name}, world {world}: " \
                        f"expected {must_derive}, got: {ground_atoms}"

                for must_not_derive in expectations.get("must_not_derive", []):
                    normalized_not = must_not_derive.replace(" ", "")
                    assert normalized_not not in normalized, \
                        f"Scenario {yaml_file.name}, world {world}: " \
                        f"should not derive {must_not_derive}, but did"
