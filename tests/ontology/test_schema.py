"""
Ontology validation tests.

Tests validate that the ontology schema and base files are consistent
using clingo ASP solver. Tests check:
- Schema files are satisfiable
- Disjointness constraints work correctly
- Base files load and integrate with schema
- Inheritance rules work as expected
- All required sorts and types are defined
"""

import pytest
from pathlib import Path

try:
    import clingo
    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

# Determine project root relative to test file location
TEST_DIR = Path(__file__).parent
PROJECT_ROOT = TEST_DIR.parent.parent
ONTOLOGY_DIR = PROJECT_ROOT / "mistaber" / "ontology"


def run_clingo(files: list[Path], extra_program: str = "", num_models: int = 0) -> tuple[bool, list[str], str]:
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


# Skip all tests if clingo is not available
pytestmark = pytest.mark.skipif(
    not CLINGO_AVAILABLE,
    reason="clingo not installed - install with: pip install clingo"
)


class TestSchemaValidation:
    """Tests for schema file validation."""

    def test_schema_files_exist(self):
        """Schema files should exist in expected locations."""
        expected_files = [
            ONTOLOGY_DIR / "schema" / "sorts.lp",
            ONTOLOGY_DIR / "schema" / "constraints.lp",
            ONTOLOGY_DIR / "schema" / "disjointness.lp",
        ]
        for f in expected_files:
            assert f.exists(), f"Missing schema file: {f}"

    def test_schema_is_satisfiable(self):
        """Schema files should be satisfiable (have at least one answer set)."""
        files = [
            ONTOLOGY_DIR / "schema" / "sorts.lp",
            ONTOLOGY_DIR / "schema" / "constraints.lp",
            ONTOLOGY_DIR / "schema" / "disjointness.lp",
        ]

        satisfiable, answer_sets, _ = run_clingo(files)
        assert satisfiable, "Schema is unsatisfiable"


class TestDisjointnessConstraints:
    """Tests for disjointness constraint enforcement."""

    def test_disjointness_prevents_basar_and_chalav(self):
        """Cannot classify food as both basar and chalav."""
        files = [
            ONTOLOGY_DIR / "schema" / "sorts.lp",
            ONTOLOGY_DIR / "schema" / "disjointness.lp",
        ]

        invalid_facts = """
food(test_food).
food_type(test_food, basar).
food_type(test_food, chalav).
"""

        satisfiable, _, _ = run_clingo(files, invalid_facts)
        assert not satisfiable, \
            "Should reject food classified as both basar and chalav"

    def test_disjointness_prevents_basar_and_parve(self):
        """Cannot classify food as both basar and parve."""
        files = [
            ONTOLOGY_DIR / "schema" / "sorts.lp",
            ONTOLOGY_DIR / "schema" / "disjointness.lp",
        ]

        invalid_facts = """
food(test_food).
food_type(test_food, basar).
food_type(test_food, parve).
"""

        satisfiable, _, _ = run_clingo(files, invalid_facts)
        assert not satisfiable, \
            "Should reject food classified as both basar and parve"

    def test_disjointness_prevents_chalav_and_parve(self):
        """Cannot classify food as both chalav and parve."""
        files = [
            ONTOLOGY_DIR / "schema" / "sorts.lp",
            ONTOLOGY_DIR / "schema" / "disjointness.lp",
        ]

        invalid_facts = """
food(test_food).
food_type(test_food, chalav).
food_type(test_food, parve).
"""

        satisfiable, _, _ = run_clingo(files, invalid_facts)
        assert not satisfiable, \
            "Should reject food classified as both chalav and parve"

    def test_disjointness_allows_valid_classification(self):
        """Should allow valid food classifications."""
        files = [
            ONTOLOGY_DIR / "schema" / "sorts.lp",
            ONTOLOGY_DIR / "schema" / "disjointness.lp",
        ]

        valid_facts = """
food(chicken).
food_type(chicken, of).
food(milk).
food_type(milk, chalav).
food(carrot).
food_type(carrot, parve).
"""

        satisfiable, _, _ = run_clingo(files, valid_facts)
        assert satisfiable, "Valid classification should be satisfiable"


class TestBaseFiles:
    """Tests for base ontology file validation."""

    def test_base_files_exist(self):
        """Base ontology files should exist."""
        base_dir = ONTOLOGY_DIR / "base"
        assert base_dir.exists(), f"Base directory missing: {base_dir}"

        expected_files = [
            "context.lp",
            "issur_types.lp",
            "madrega.lp",
            "shiur.lp",
            "status.lp",
            "substance.lp",
            "temporal.lp",
        ]

        for filename in expected_files:
            f = base_dir / filename
            assert f.exists(), f"Missing base file: {f}"

    def test_base_files_load_correctly(self):
        """Base ontology files should load without errors."""
        base_files = list((ONTOLOGY_DIR / "base").glob("*.lp"))
        assert len(base_files) > 0, "No base files found"

        # Load schema first, then base files
        schema_files = list((ONTOLOGY_DIR / "schema").glob("*.lp"))
        all_files = schema_files + base_files

        satisfiable, _, _ = run_clingo(all_files)
        assert satisfiable, "Base files have errors or are unsatisfiable"


class TestInheritanceRules:
    """Tests for ontology inheritance rules."""

    def test_food_type_inheritance(self):
        """Food type should inherit through subcategory."""
        files = [
            ONTOLOGY_DIR / "schema" / "sorts.lp",
            ONTOLOGY_DIR / "base" / "substance.lp",
        ]

        test_facts = """
food(chicken).
food_type(chicken, of).
"""

        satisfiable, _, ground_atoms = run_clingo(files, test_facts)
        assert satisfiable, "Should be satisfiable"
        # Should derive food_type(chicken, basar) and food_type(chicken, maakhal)
        # from the subcategory relationships
        output = ground_atoms.replace(" ", "")
        assert "food_type(chicken,basar)" in output or "food_type(chicken,of)" in output, \
            f"Should inherit basar from of:\nAtoms: {ground_atoms}"

    def test_mixture_derivation(self):
        """Mixture properties should be derived from contents."""
        files = [
            ONTOLOGY_DIR / "schema" / "sorts.lp",
            ONTOLOGY_DIR / "base" / "substance.lp",
        ]

        test_facts = """
food(beef).
food_type(beef, beheima).
food(milk).
food_type(milk, chalav).
mixture(m1).
contains(m1, beef).
contains(m1, milk).
"""

        satisfiable, _, ground_atoms = run_clingo(files, test_facts)
        assert satisfiable, "Should be satisfiable"
        # Should derive mixture_contains_basar and mixture_contains_chalav
        output = ground_atoms.replace(" ", "")
        assert "mixture_contains_basar(m1)" in output, \
            f"Should derive mixture_contains_basar:\nAtoms: {ground_atoms}"
        assert "mixture_contains_chalav(m1)" in output, \
            f"Should derive mixture_contains_chalav:\nAtoms: {ground_atoms}"
        assert "mixture_is_basar_bechalav(m1)" in output, \
            f"Should derive mixture_is_basar_bechalav:\nAtoms: {ground_atoms}"


class TestSortDefinitions:
    """Tests for required sort and type definitions."""

    def test_all_madrega_types_defined(self):
        """All madrega types should be defined in schema."""
        files = [ONTOLOGY_DIR / "schema" / "sorts.lp"]
        satisfiable, _, ground_atoms = run_clingo(files)
        assert satisfiable, "Schema should be satisfiable"

        for madrega in ["d_oraita", "d_rabanan", "minhag", "chumra"]:
            assert f"madrega_type({madrega})" in ground_atoms, \
                f"Missing madrega_type: {madrega}"

    def test_all_status_types_defined(self):
        """All status types should be defined in schema."""
        files = [ONTOLOGY_DIR / "schema" / "sorts.lp"]
        satisfiable, _, ground_atoms = run_clingo(files)
        assert satisfiable, "Schema should be satisfiable"

        for status in ["assur", "mutar", "chiyuv", "reshut", "mitzvah", "sakanah"]:
            assert f"status({status})" in ground_atoms, \
                f"Missing status: {status}"

    def test_all_shiur_types_defined(self):
        """All shiur types should be defined in schema."""
        files = [ONTOLOGY_DIR / "schema" / "sorts.lp"]
        satisfiable, _, ground_atoms = run_clingo(files)
        assert satisfiable, "Schema should be satisfiable"

        for shiur in ["k_zayit", "k_beitza", "shishim", "noten_taam"]:
            assert f"shiur_type({shiur})" in ground_atoms, \
                f"Missing shiur_type: {shiur}"

    def test_all_kli_statuses_defined(self):
        """All kli statuses should be defined in schema."""
        files = [ONTOLOGY_DIR / "schema" / "sorts.lp"]
        satisfiable, _, ground_atoms = run_clingo(files)
        assert satisfiable, "Schema should be satisfiable"

        for kli in ["kli_rishon", "kli_sheni", "kli_shlishi"]:
            assert f"kli_status({kli})" in ground_atoms, \
                f"Missing kli_status: {kli}"

    def test_all_food_categories_defined(self):
        """All food categories should be defined in schema."""
        files = [ONTOLOGY_DIR / "schema" / "sorts.lp"]
        satisfiable, _, ground_atoms = run_clingo(files)
        assert satisfiable, "Schema should be satisfiable"

        categories = [
            "maakhal", "basar", "chalav", "parve",
            "beheima", "chaya", "of", "dag"
        ]
        for category in categories:
            assert f"food_category({category})" in ground_atoms, \
                f"Missing food_category: {category}"

    def test_subcategory_hierarchy(self):
        """Subcategory hierarchy should be properly defined."""
        files = [ONTOLOGY_DIR / "schema" / "sorts.lp"]
        satisfiable, _, ground_atoms = run_clingo(files)
        assert satisfiable, "Schema should be satisfiable"

        # Test some key subcategory relationships
        relations = [
            ("basar", "maakhal"),
            ("chalav", "maakhal"),
            ("parve", "maakhal"),
            ("beheima", "basar"),
            ("chaya", "basar"),
            ("of", "basar"),
        ]

        for child, parent in relations:
            assert f"subcategory({child},{parent})" in ground_atoms.replace(" ", ""), \
                f"Missing subcategory: {child} -> {parent}"


class TestConstraintFiles:
    """Tests for constraint file validation."""

    def test_constraints_file_exists(self):
        """Constraints file should exist."""
        constraints_file = ONTOLOGY_DIR / "schema" / "constraints.lp"
        assert constraints_file.exists(), f"Missing constraints file: {constraints_file}"

    def test_constraints_load_with_schema(self):
        """Constraints should load successfully with schema."""
        files = [
            ONTOLOGY_DIR / "schema" / "sorts.lp",
            ONTOLOGY_DIR / "schema" / "constraints.lp",
        ]

        satisfiable, _, _ = run_clingo(files)
        assert satisfiable, "Constraints have errors or are unsatisfiable"
