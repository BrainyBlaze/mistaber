"""Integration tests for YD 87 Derech Bishul encoding."""
from pathlib import Path

import pytest

try:
    import clingo
    CLINGO_AVAILABLE = True
except ImportError:
    CLINGO_AVAILABLE = False

PROJECT_ROOT = Path(__file__).parent.parent.parent
ONTOLOGY_DIR = PROJECT_ROOT / "mistaber" / "ontology"

POLICY_FACTS = "config_policy(shiur_system, rav_chaim_naeh). config_policy(safek_issur, strict)."


def get_ontology_files():
    files = []
    for d in ["schema", "base", "worlds", "engine", "interpretations", "corpus"]:
        dp = ONTOLOGY_DIR / d
        if dp.exists():
            for f in dp.rglob("*.lp"):
                if "preferences" not in f.name and "constraints" not in f.name:
                    files.append(f)
    meta = ONTOLOGY_DIR / "meta.lp"
    if meta.exists():
        files.append(meta)
    return files


def solve(scenario: str) -> tuple[bool, set[str]]:
    ctl = clingo.Control(["--warn=none", "0"])
    for f in get_ontology_files():
        ctl.load(str(f))
    ctl.add("base", [], scenario + "\n" + POLICY_FACTS)
    ctl.ground([("base", [])])
    atoms = set()
    sat = False
    with ctl.solve(yield_=True) as handle:
        for model in handle:
            sat = True
            atoms = {str(a) for a in model.symbols(shown=True)}
            break
    return sat, atoms


pytestmark = pytest.mark.skipif(not CLINGO_AVAILABLE, reason="clingo not installed")


class TestDerechBishulPositive:
    """bishul_al_ha_esh should produce d_oraita in mechaber."""

    SCENARIO = """
    food(beef). food_type(beef, basar). food_type(beef, beheima).
    food(milk). food_type(milk, chalav).
    mixture(m1). contains(m1, beef). contains(m1, milk).
    cooking_method_of(m1, bishul_al_ha_esh).
    """

    def test_sat(self):
        sat, _ = solve(self.SCENARIO)
        assert sat

    def test_mechaber_doraita_achiila(self):
        _, atoms = solve(self.SCENARIO)
        assert "asserts(mechaber,issur(achiila,m1,d_oraita))" in atoms

    def test_mechaber_doraita_bishul(self):
        _, atoms = solve(self.SCENARIO)
        assert "asserts(mechaber,issur(bishul,m1,d_oraita))" in atoms

    def test_mechaber_doraita_hanaah(self):
        _, atoms = solve(self.SCENARIO)
        assert "asserts(mechaber,issur(hanaah,m1,d_oraita))" in atoms

    def test_also_has_drabanan_bekhol_inyan(self):
        _, atoms = solve(self.SCENARIO)
        assert "asserts(mechaber,issur(achiila,m1,d_rabanan))" in atoms

    def test_derech_bishul_class_inherited(self):
        _, atoms = solve(self.SCENARIO)
        assert "holds(derech_bishul_class(bishul_al_ha_esh,vadai_ken),mechaber)" in atoms


class TestDerechBishulNegative:
    """tzonein should produce only d_rabanan, NOT d_oraita in mechaber."""

    SCENARIO = """
    food(beef). food_type(beef, basar). food_type(beef, beheima).
    food(milk). food_type(milk, chalav).
    mixture(m2). contains(m2, beef). contains(m2, milk).
    cooking_method_of(m2, tzonein).
    """

    def test_sat(self):
        sat, _ = solve(self.SCENARIO)
        assert sat

    def test_mechaber_no_doraita(self):
        _, atoms = solve(self.SCENARIO)
        assert "asserts(mechaber,issur(achiila,m2,d_oraita))" not in atoms

    def test_mechaber_has_drabanan(self):
        _, atoms = solve(self.SCENARIO)
        assert "asserts(mechaber,issur(achiila,m2,d_rabanan))" in atoms


class TestDerechBishulSafek:
    """meusshan should produce safek_issur (textual) + d_rabanan."""

    SCENARIO = """
    food(beef). food_type(beef, basar). food_type(beef, beheima).
    food(milk). food_type(milk, chalav).
    mixture(m3). contains(m3, beef). contains(m3, milk).
    cooking_method_of(m3, meusshan).
    """

    def test_sat(self):
        sat, _ = solve(self.SCENARIO)
        assert sat

    def test_safek_issur_textual(self):
        _, atoms = solve(self.SCENARIO)
        assert "asserts(mechaber,safek_issur(achiila,m3,d_oraita,textual))" in atoms

    def test_also_drabanan(self):
        _, atoms = solve(self.SCENARIO)
        assert "asserts(mechaber,issur(achiila,m3,d_rabanan))" in atoms

    def test_no_definite_doraita(self):
        _, atoms = solve(self.SCENARIO)
        assert "asserts(mechaber,issur(achiila,m3,d_oraita))" not in atoms


class TestFactualSafek:
    """Unknown cooking method should produce factual safek."""

    SCENARIO = """
    food(beef). food_type(beef, basar). food_type(beef, beheima).
    food(milk). food_type(milk, chalav).
    mixture(m4). contains(m4, beef). contains(m4, milk).
    unknown_cooking_method(m4).
    """

    def test_safek_issur_factual(self):
        _, atoms = solve(self.SCENARIO)
        assert "asserts(mechaber,safek_issur(achiila,m4,d_oraita,factual))" in atoms


class TestRashbaInterpretation:
    """shita_rashba should add kli_sheni classification and gezera."""

    SCENARIO_TZONEIN = """
    food(beef). food_type(beef, basar). food_type(beef, beheima).
    food(milk). food_type(milk, chalav).
    mixture(m5). contains(m5, beef). contains(m5, milk).
    cooking_method_of(m5, tzonein).
    """

    def test_rashba_kli_sheni_interpreted(self):
        """Rashba's kli_sheni classification lives in interpretation layer, not as world fact."""
        _, atoms = solve(self.SCENARIO_TZONEIN)
        assert "interpreted_derech_bishul_class(rashba,kli_sheni,vadai_lo)" in atoms

    def test_rashba_agrees_bekhol_inyan(self):
        """Rashba agrees with bekhol inyan — de-rabanan comes from mechaber, not Rashba override."""
        _, atoms = solve(self.SCENARIO_TZONEIN)
        # De-rabanan comes from mechaber's bekhol inyan rule (inherited, not overridden by Rashba)
        assert "asserts(mechaber,issur(achiila,m5,d_rabanan))" in atoms

    def test_rashba_no_override_on_drabanan(self):
        """Rashba does NOT override mechaber's de-rabanan — ta'am is rationale, not restriction."""
        _, atoms = solve(self.SCENARIO_TZONEIN)
        # No override from shita_rashba on d_rabanan
        override_atoms = [a for a in atoms if "override(shita_rashba" in a and "d_rabanan" in a]
        assert len(override_atoms) == 0, f"Unexpected Rashba override on d_rabanan: {override_atoms}"


class TestBlockedLimud:
    """Rava's limiter should be present."""

    def test_blocked_limud_exists(self):
        _, atoms = solve("food(x). food_type(x, basar).")
        assert "blocked_limud(from(basar_bechalav),to(taamo_ke_ikaro_deoraita),reason(noten_taam_consequence_of_derech_bishul))" in atoms
