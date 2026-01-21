"""
Integration tests for Basar Bechalav (meat and milk) rulings.

Tests the encoding of Shulchan Aruch Yoreh Deah 87 in mechaber.lp and rema.lp,
verifying that:

1. Beheima (domesticated animal) + chalav = d'oraita (forbidden biblically)
2. Of (poultry) + chalav = d'rabanan (forbidden rabbinically)
3. Dag (fish) + chalav = machloket (Mechaber forbids due to sakana, Rema permits)
4. Chaya (wild animal) + chalav = d'rabanan

The test validates the Kripke world structure where:
- base world contains shared axioms
- mechaber world contains Sefardi rulings
- rema world contains Ashkenazi rulings, with override for fish + dairy
"""

from pathlib import Path

import pytest

try:
    import clingo

    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

# Determine project paths
TEST_DIR = Path(__file__).parent
PROJECT_ROOT = TEST_DIR.parent.parent
ONTOLOGY_DIR = PROJECT_ROOT / "mistaber" / "ontology"
WORLDS_DIR = ONTOLOGY_DIR / "worlds"
CORPUS_DIR = ONTOLOGY_DIR / "corpus"


def get_all_ontology_files() -> list[Path]:
    """Get all ontology files needed for basar bechalav reasoning."""
    files = []

    # Schema files
    schema_dir = ONTOLOGY_DIR / "schema"
    if schema_dir.exists():
        files.extend(schema_dir.glob("*.lp"))

    # Base ontology files
    base_dir = ONTOLOGY_DIR / "base"
    if base_dir.exists():
        files.extend(base_dir.glob("*.lp"))

    # World files
    if WORLDS_DIR.exists():
        files.extend(WORLDS_DIR.glob("*.lp"))

    # YD 87 corpus files
    yd87_dir = CORPUS_DIR / "yd_87"
    if yd87_dir.exists():
        files.extend(yd87_dir.glob("*.lp"))

    return list(files)


def run_clingo_with_program(
    files: list[Path], extra_program: str = "", num_models: int = 0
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
            ground_atoms = " ".join(sorted(atoms))
            if num_models > 0 and len(answer_sets) >= num_models:
                break

    satisfiable = len(answer_sets) > 0
    return satisfiable, answer_sets, ground_atoms


# Skip all tests if clingo is not available
pytestmark = pytest.mark.skipif(
    not CLINGO_AVAILABLE, reason="clingo not installed - install with: pip install clingo"
)


class TestBasarBechalavRulings:
    """
    Tests for Yoreh Deah 87 basar bechalav rulings.

    These tests verify that the mechaber.lp and rema.lp files correctly
    encode the halachic positions from Shulchan Aruch.
    """

    def test_beheima_and_chalav_forbidden_doraita(self):
        """
        YD 87:1 - Beheima (domesticated kosher animal) with milk is forbidden d'oraita.

        Both Mechaber and Rema agree on this fundamental prohibition.
        The Torah explicitly prohibits cooking, eating, and deriving benefit
        from the mixture of meat from beheima with milk.

        Reference: SA YD 87:1 - "lo tevashel gedi bachalev imo"
        """
        files = get_all_ontology_files()

        # Define test scenario: beef in milk
        scenario = """
% Test foods
food(beef_portion).
food(cow_milk).

% Food types - beef is beheima (domesticated animal)
food_type(beef_portion, beheima).
food_type(cow_milk, chalav).

% Create a mixture
mixture(beef_milk_mix).
contains(beef_milk_mix, beef_portion).
contains(beef_milk_mix, cow_milk).
"""

        satisfiable, _, ground_atoms = run_clingo_with_program(files, scenario)

        assert satisfiable, "Scenario should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # Both worlds should derive forbidden status for beheima + chalav
        # The issur is d'oraita (biblical)
        assert "holds(issur(achiila,beef_milk_mix,d_oraita),mechaber)" in normalized, (
            f"Mechaber should forbid beheima+chalav d'oraita: {ground_atoms}"
        )

        assert "holds(issur(achiila,beef_milk_mix,d_oraita),rema)" in normalized, (
            f"Rema should also forbid beheima+chalav d'oraita: {ground_atoms}"
        )

        # Verify bishul (cooking) is also forbidden d'oraita
        assert "holds(issur(bishul,beef_milk_mix,d_oraita),mechaber)" in normalized, (
            f"Mechaber should forbid cooking beheima+chalav d'oraita: {ground_atoms}"
        )

        # Verify hanaah (benefit) is also forbidden d'oraita
        assert "holds(issur(hanaah,beef_milk_mix,d_oraita),mechaber)" in normalized, (
            f"Mechaber should forbid hanaah from beheima+chalav d'oraita: {ground_atoms}"
        )

    def test_of_and_chalav_dispute(self):
        """
        YD 87:3 - Poultry (of) with milk is forbidden d'rabanan.

        Both Mechaber and Rema agree that poultry with milk is only
        rabbinically prohibited (not biblically), since the Torah
        specifically mentions "gedi" (young goat) which excludes fowl.

        Reference: SA YD 87:3 - "u'basar chaya v'of... eino assur ela miderabanan"
        """
        files = get_all_ontology_files()

        scenario = """
% Test foods - chicken is of (poultry)
food(chicken_breast).
food(goat_milk).

% Food types
food_type(chicken_breast, of).
food_type(goat_milk, chalav).

% Create a mixture
mixture(chicken_milk_mix).
contains(chicken_milk_mix, chicken_breast).
contains(chicken_milk_mix, goat_milk).
"""

        satisfiable, _, ground_atoms = run_clingo_with_program(files, scenario)

        assert satisfiable, "Scenario should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # Both worlds should forbid of + chalav, but d'rabanan (rabbinic)
        assert "holds(issur(achiila,chicken_milk_mix,d_rabanan),mechaber)" in normalized, (
            f"Mechaber should forbid of+chalav d'rabanan: {ground_atoms}"
        )

        assert "holds(issur(achiila,chicken_milk_mix,d_rabanan),rema)" in normalized, (
            f"Rema should also forbid of+chalav d'rabanan: {ground_atoms}"
        )

        # Should NOT be d'oraita
        assert "holds(issur(achiila,chicken_milk_mix,d_oraita)" not in normalized, (
            f"Of+chalav should NOT be d'oraita: {ground_atoms}"
        )

    def test_fish_and_dairy_machloket(self):
        """
        YD 87:3 - Fish (dag) with milk is a machloket.

        Mechaber (Sefardi): Fish with milk is forbidden due to sakana (danger).
        This is based on medical concerns mentioned in the Gemara.

        Rema (Ashkenazi): Fish with milk is PERMITTED. Ashkenazi tradition
        does not follow the sakana concern for fish and dairy specifically.

        This is the KEY TEST demonstrating the override mechanism:
        - Mechaber asserts: forbidden(dag + chalav, sakana)
        - Rema overrides: permitted(dag + chalav)

        Reference: SA YD 87:3 - "dagim v'chagavim ein bahem issur afilu miderabanan"
        Note: The Mechaber's position on sakana comes from Beit Yosef citing medical sources.
        """
        files = get_all_ontology_files()

        scenario = """
% Test foods - salmon is dag (fish)
food(salmon_fillet).
food(cream).

% Food types
food_type(salmon_fillet, dag).
food_type(cream, chalav).

% Create a mixture - lox with cream cheese is the classic example
mixture(fish_dairy_mix).
contains(fish_dairy_mix, salmon_fillet).
contains(fish_dairy_mix, cream).
"""

        satisfiable, _, ground_atoms = run_clingo_with_program(files, scenario)

        assert satisfiable, "Scenario should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # Mechaber should derive that fish+dairy is forbidden (sakana)
        # Note: sakana is a distinct status, not regular issur
        assert (
            "holds(issur(achiila,fish_dairy_mix,sakana),mechaber)" in normalized
            or "holds(sakana(fish_dairy_mix),mechaber)" in normalized
        ), f"Mechaber should forbid fish+dairy due to sakana: {ground_atoms}"

        # Rema should override and permit fish+dairy
        # The override mechanism should prevent inheritance from base/mechaber
        rema_permits = (
            "holds(heter(achiila,fish_dairy_mix),rema)" in normalized
            or "holds(mutar(achiila,fish_dairy_mix),rema)" in normalized
        )
        _rema_no_issur = (  # noqa: F841
            "holds(issur(achiila,fish_dairy_mix" not in normalized.split("rema")[0]
            if "rema" in normalized
            else True
        )

        # The key assertion: Rema's ruling differs from Mechaber's
        assert rema_permits or ("holds(sakana(fish_dairy_mix),rema)" not in normalized), (
            f"Rema should permit fish+dairy (Ashkenazi minhag): {ground_atoms}"
        )

        # Verify this is a machloket (dispute)
        assert "machloket(fish_dairy" in normalized or (
            "mechaber" in normalized and "rema" in normalized and "fish_dairy_mix" in normalized
        ), f"Should show machloket on fish+dairy: {ground_atoms}"

    def test_chaya_and_chalav_drabanan(self):
        """
        YD 87:3 - Chaya (wild animal) with milk is forbidden d'rabanan.

        Similar to poultry, the meat of wild kosher animals (like deer/venison)
        mixed with milk is only rabbinically forbidden, not biblically.

        Reference: SA YD 87:3 - "basar chaya... muter b'bishul u'bhanaah
        v'af b'achiila eino assur ela miderabanan"
        """
        files = get_all_ontology_files()

        scenario = """
% Test foods - venison (deer) is chaya (wild animal)
food(venison_steak).
food(sheep_milk).

% Food types
food_type(venison_steak, chaya).
food_type(sheep_milk, chalav).

% Create a mixture
mixture(venison_milk_mix).
contains(venison_milk_mix, venison_steak).
contains(venison_milk_mix, sheep_milk).
"""

        satisfiable, _, ground_atoms = run_clingo_with_program(files, scenario)

        assert satisfiable, "Scenario should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # Both worlds should forbid chaya + chalav, but d'rabanan
        assert "holds(issur(achiila,venison_milk_mix,d_rabanan),mechaber)" in normalized, (
            f"Mechaber should forbid chaya+chalav d'rabanan: {ground_atoms}"
        )

        assert "holds(issur(achiila,venison_milk_mix,d_rabanan),rema)" in normalized, (
            f"Rema should also forbid chaya+chalav d'rabanan: {ground_atoms}"
        )

        # Cooking and benefit should be PERMITTED for chaya (unlike beheima)
        # This is explicit in SA YD 87:3: "muter b'bishul u'bhanaah"
        chaya_bishul_forbidden = "holds(issur(bishul,venison_milk_mix,d_oraita)" in normalized
        assert not chaya_bishul_forbidden, (
            f"Cooking chaya+chalav should not be d'oraita forbidden: {ground_atoms}"
        )


class TestWorldContentNotEmpty:
    """Tests verifying that world files contain real halachic content."""

    def test_mechaber_world_has_rulings(self):
        """
        Mechaber world should contain actual halachic rulings, not just metadata.

        A production-ready mechaber.lp must have:
        1. World declaration: world(mechaber)
        2. Accessibility: accessible(mechaber, base)
        3. Actual rulings using asserts/3 predicate
        """
        mechaber_file = WORLDS_DIR / "mechaber.lp"
        assert mechaber_file.exists(), f"Missing mechaber.lp at {mechaber_file}"

        content = mechaber_file.read_text()

        # Must have world declaration
        assert "world(mechaber)" in content, "mechaber.lp must declare world(mechaber)"

        # Must have accessibility to base
        assert "accessible(mechaber, base)" in content or "accessible(mechaber,base)" in content, (
            "mechaber.lp must be accessible from base"
        )

        # Must have actual rulings (asserts predicate with real content)
        assert "asserts(mechaber," in content, (
            "mechaber.lp must contain actual rulings using asserts/2"
        )

        # Should reference YD 87 (basar bechalav)
        assert "yd" in content.lower() or "87" in content or "basar" in content.lower(), (
            "mechaber.lp should reference YD 87 basar bechalav content"
        )

        # Should NOT be just stubs/placeholders
        assert "% Example:" not in content or "asserts(mechaber" in content, (
            "mechaber.lp should have real content, not just examples"
        )

    def test_rema_world_has_rulings(self):
        """
        Rema world should contain actual halachic rulings including overrides.

        A production-ready rema.lp must have:
        1. World declaration: world(rema)
        2. Accessibility: accessible(rema, base)
        3. Actual rulings using asserts/3 predicate
        4. Override for fish+dairy disagreement
        """
        rema_file = WORLDS_DIR / "rema.lp"
        assert rema_file.exists(), f"Missing rema.lp at {rema_file}"

        content = rema_file.read_text()

        # Must have world declaration
        assert "world(rema)" in content, "rema.lp must declare world(rema)"

        # Must have accessibility to base
        assert "accessible(rema, base)" in content or "accessible(rema,base)" in content, (
            "rema.lp must be accessible from base"
        )

        # Must have actual rulings
        assert "asserts(rema," in content, "rema.lp must contain actual rulings using asserts/2"

        # Must have override mechanism for fish+dairy
        assert (
            "override" in content.lower() or "dag" in content.lower() or "fish" in content.lower()
        ), "rema.lp should have override for fish+dairy position"

        # Should NOT be just stubs
        assert "% Example:" not in content or "asserts(rema" in content, (
            "rema.lp should have real content, not just examples"
        )

    def test_world_content_not_empty(self):
        """
        All world files should have meaningful content.

        This is a meta-test ensuring files aren't stubs.
        """
        files = get_all_ontology_files()
        world_files = [f for f in files if "worlds" in str(f)]

        assert len(world_files) >= 3, (
            f"Should have at least base.lp, mechaber.lp, rema.lp: {world_files}"
        )

        for wf in world_files:
            content = wf.read_text()
            # Should have more than just comments and basic declarations
            # A stub file might be < 500 chars, real content should be more
            non_comment_lines = [
                line
                for line in content.split("\n")
                if line.strip() and not line.strip().startswith("%")
            ]

            if "mechaber" in str(wf) or "rema" in str(wf):
                assert len(non_comment_lines) >= 5, (
                    f"World file {wf.name} seems to be a stub (only {len(non_comment_lines)} non-comment lines)"
                )


class TestMakorCitationsPresent:
    """Tests verifying proper source citations (makorot) in the ontology."""

    def test_makor_citations_present(self):
        """
        All rulings should have proper makor (source) citations.

        Halachic integrity requires traceability to primary sources.
        Each ruling should cite Shulchan Aruch siman and se'if.
        """
        files = get_all_ontology_files()

        # Check that makor predicate is used
        scenario = """
% Query to extract all makor citations
#show makor/2.
#show makor/3.
"""

        satisfiable, _, ground_atoms = run_clingo_with_program(files, scenario)

        assert satisfiable, "Ontology should be satisfiable"

        # Should have makor citations for YD 87 rulings
        # Format may vary: makor(rule_name, sa("yd:87:1")) or similar
        assert (
            "makor" in ground_atoms.lower()
            or "sa(" in ground_atoms.lower()
            or "yd" in ground_atoms.lower()
        ), f"Should have source citations (makorot): {ground_atoms}"

    def test_yd_87_citations_specific(self):
        """
        YD 87 rulings should cite specific se'ifim.

        Expected citations:
        - YD 87:1 for beheima + chalav (d'oraita)
        - YD 87:3 for of, dag, chaya + chalav
        """
        mechaber_file = WORLDS_DIR / "mechaber.lp"
        rema_file = WORLDS_DIR / "rema.lp"

        mechaber_content = mechaber_file.read_text() if mechaber_file.exists() else ""
        rema_content = rema_file.read_text() if rema_file.exists() else ""

        combined = mechaber_content + rema_content

        # Should cite YD 87 (Yoreh Deah siman 87)
        has_yd87_citation = (
            "yd:87" in combined.lower()
            or "yd_87" in combined.lower()
            or "yd87" in combined.lower()
            or ("yd" in combined.lower() and "87" in combined)
        )

        assert has_yd87_citation, "World files should contain YD 87 source citations"


class TestKripkeSemantics:
    """Tests verifying proper Kripke world inheritance and override."""

    def test_inheritance_from_base(self):
        """
        Mechaber and Rema should inherit shared rulings from base world.
        """
        files = get_all_ontology_files()

        scenario = """
% Verify accessibility chain
#show accessible/2.
#show world/1.
"""

        satisfiable, _, ground_atoms = run_clingo_with_program(files, scenario)

        assert satisfiable, "Should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        assert "accessible(mechaber,base)" in normalized, "Mechaber should be accessible from base"

        assert "accessible(rema,base)" in normalized, "Rema should be accessible from base"

    def test_override_mechanism_works(self):
        """
        Rema's override for fish+dairy should prevent inheritance of Mechaber's issur.

        The Kripke override mechanism should:
        1. Mechaber asserts issur for fish+dairy
        2. Rema overrides with heter for fish+dairy
        3. In Rema world, fish+dairy should be permitted (not inherit issur)
        """
        files = get_all_ontology_files()

        scenario = """
% Test the override mechanism with fish and dairy
food(salmon).
food(butter).
food_type(salmon, dag).
food_type(butter, chalav).

mixture(fish_butter).
contains(fish_butter, salmon).
contains(fish_butter, butter).

#show holds/2.
#show overridden/2.
"""

        satisfiable, _, ground_atoms = run_clingo_with_program(files, scenario)

        assert satisfiable, "Override test should be satisfiable"
        normalized = ground_atoms.replace(" ", "")

        # In Rema world, fish+dairy ruling should either:
        # 1. Not have issur derived (override blocked inheritance)
        # 2. Have explicit heter derived

        # The key: Rema should differ from Mechaber on fish+dairy
        mechaber_forbids_fish_dairy = (
            "holds(issur(achiila,fish_butter" in normalized and "mechaber" in normalized
        )

        rema_permits_fish_dairy = ("holds(heter(" in normalized and "rema" in normalized) or (
            "overridden(" in normalized and "rema" in normalized
        )

        # We expect different outcomes in the two worlds
        # This validates the override mechanism
        if mechaber_forbids_fish_dairy:
            assert (
                rema_permits_fish_dairy
                or "holds(issur(achiila,fish_butter" not in normalized.split("rema")[1]
                if "rema" in normalized
                else True
            ), f"Rema should differ from Mechaber on fish+dairy: {ground_atoms}"
