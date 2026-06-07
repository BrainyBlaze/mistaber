"""
Tests for SA YD 87:9 — Chalav Keivah (Milk Found in the Abomasum)

Three-way machloket:
  Mechaber (Rif/Rambam): chalav_keivah = pirsha — heter for all
  Rema (Rabbenu Tam/Rosh): karush = heter, tzalul = issur d'oraita
  Rashi/Maharshal: both assur — annotation only, not encoded as rules
"""

from __future__ import annotations

from pathlib import Path

import pytest

from mistaber.engine import MistaberEngine

PROJECT_ROOT = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists())
ONTOLOGY = PROJECT_ROOT / "mistaber" / "ontology"
SCENARIO_POS = Path(__file__).parent / "scenario_pos_87_9.hll"
SCENARIO_NEG = Path(__file__).parent / "scenario_neg_87_9.hll"


@pytest.fixture(scope="module")
def engine():
    return MistaberEngine(ONTOLOGY, default_world="base")


def _facts_tzalul():
    return (
        "food(beef). food_type(beef, beheima). "
        "food(tzalul_milk). food_type(tzalul_milk, chalav_keivah_tzalul). "
        "mixture(m1). contains(m1, beef). contains(m1, tzalul_milk)."
    )


def _facts_karush():
    return (
        "food(beef2). food_type(beef2, beheima). "
        "food(karush_milk). food_type(karush_milk, chalav_keivah_karush). "
        "mixture(m2). contains(m2, beef2). contains(m2, karush_milk)."
    )


def _facts_unspecified():
    return (
        "food(beef3). food_type(beef3, beheima). "
        "food(keivah_milk). food_type(keivah_milk, chalav_keivah). "
        "mixture(m3). contains(m3, beef3). contains(m3, keivah_milk)."
    )


class TestDetectionPredicates:
    def test_tzalul_triggers_is_chalav_keivah_mixture(self, engine):
        result = engine.analyze(_facts_tzalul(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("is_chalav_keivah_mixture(m1)" in a for a in atoms), (
            f"Tzalul keivah should trigger is_chalav_keivah_mixture. Atoms: {atoms}"
        )

    def test_tzalul_triggers_tzalul_mixture(self, engine):
        result = engine.analyze(_facts_tzalul(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("is_chalav_keivah_tzalul_mixture(m1)" in a for a in atoms), (
            f"Tzalul keivah should trigger is_chalav_keivah_tzalul_mixture. Atoms: {atoms}"
        )

    def test_karush_triggers_is_chalav_keivah_mixture(self, engine):
        result = engine.analyze(_facts_karush(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("is_chalav_keivah_mixture(m2)" in a for a in atoms), (
            f"Karush keivah should trigger is_chalav_keivah_mixture. Atoms: {atoms}"
        )

    def test_karush_triggers_karush_mixture(self, engine):
        result = engine.analyze(_facts_karush(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("is_chalav_keivah_karush_mixture(m2)" in a for a in atoms), (
            f"Karush keivah should trigger is_chalav_keivah_karush_mixture. Atoms: {atoms}"
        )

    def test_chalav_keivah_does_not_trigger_mixture_has_chalav(self, engine):
        """Guard: keivah milk must not fire the general mixture_has_chalav predicate."""
        result = engine.analyze(_facts_tzalul(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert not any("mixture_has_chalav(m1)" in a for a in atoms), (
            "Tzalul keivah must NOT trigger mixture_has_chalav (guarded in base.hll)"
        )

    def test_karush_does_not_trigger_mixture_has_chalav(self, engine):
        result = engine.analyze(_facts_karush(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert not any("mixture_has_chalav(m2)" in a for a in atoms), (
            "Karush keivah must NOT trigger mixture_has_chalav"
        )

    def test_chalav_keivah_does_not_trigger_is_beheima_chalav_mixture(self, engine):
        """Guard: keivah milk must not fire the general d'oraita BB detection."""
        result = engine.analyze(_facts_tzalul(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert not any("is_beheima_chalav_mixture(m1)" in a for a in atoms), (
            "Tzalul keivah must NOT trigger is_beheima_chalav_mixture"
        )


class TestMechaberWorld:
    """Mechaber (Rif/Rambam): chalav_keivah = pirsha — heter for all states."""

    def test_mechaber_heter_bishul_for_tzalul(self, engine):
        result = engine.analyze(_facts_tzalul(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("heter(bishul,m1)" in a and "mechaber" in a for a in atoms), (
            f"Mechaber should assert heter(bishul) for tzalul. Atoms: {atoms}"
        )

    def test_mechaber_heter_achiila_for_tzalul(self, engine):
        result = engine.analyze(_facts_tzalul(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("heter(achiila,m1)" in a and "mechaber" in a for a in atoms), (
            f"Mechaber should assert heter(achiila) for tzalul. Atoms: {atoms}"
        )

    def test_mechaber_heter_for_karush(self, engine):
        result = engine.analyze(_facts_karush(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("heter(bishul,m2)" in a and "mechaber" in a for a in atoms), (
            f"Mechaber should assert heter(bishul) for karush. Atoms: {atoms}"
        )

    def test_mechaber_no_issur_for_tzalul(self, engine):
        result = engine.analyze(_facts_tzalul(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        mechaber_issur = [a for a in atoms if "issur" in a and "m1" in a and "mechaber" in a]
        assert not mechaber_issur, (
            f"Mechaber must NOT assert issur for keivah milk. Found: {mechaber_issur}"
        )

    def test_mechaber_no_issur_for_karush(self, engine):
        result = engine.analyze(_facts_karush(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        mechaber_issur = [a for a in atoms if "issur" in a and "m2" in a and "mechaber" in a]
        assert not mechaber_issur, (
            f"Mechaber must NOT assert issur for karush keivah. Found: {mechaber_issur}"
        )

    def test_mechaber_heter_unspecified_state(self, engine):
        """Unspecified chalav_keivah state also gets Mechaber heter."""
        result = engine.analyze(_facts_unspecified(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("heter(bishul,m3)" in a and "mechaber" in a for a in atoms), (
            f"Mechaber should assert heter for unspecified keivah state. Atoms: {atoms}"
        )


class TestRemaWorld:
    """Rema (Rabbenu Tam): karush = mutar, tzalul = issur d'oraita."""

    def test_rema_issur_bishul_for_tzalul(self, engine):
        result = engine.analyze(_facts_tzalul(), world="rema")
        atoms = [str(a) for a in result["atoms"]]
        assert any("issur(bishul,m1,d_oraita)" in a and "rema" in a for a in atoms), (
            f"Rema should assert issur(bishul,d_oraita) for tzalul. Atoms: {atoms}"
        )

    def test_rema_issur_achiila_for_tzalul(self, engine):
        result = engine.analyze(_facts_tzalul(), world="rema")
        atoms = [str(a) for a in result["atoms"]]
        assert any("issur(achiila,m1,d_oraita)" in a and "rema" in a for a in atoms), (
            f"Rema should assert issur(achiila,d_oraita) for tzalul. Atoms: {atoms}"
        )

    def test_rema_heter_for_karush(self, engine):
        result = engine.analyze(_facts_karush(), world="rema")
        atoms = [str(a) for a in result["atoms"]]
        assert any("heter(bishul,m2)" in a and "rema" in a for a in atoms), (
            f"Rema should assert heter(bishul) for karush. Atoms: {atoms}"
        )

    def test_rema_no_issur_for_karush(self, engine):
        result = engine.analyze(_facts_karush(), world="rema")
        atoms = [str(a) for a in result["atoms"]]
        rema_issur = [a for a in atoms if "issur" in a and "m2" in a and "rema" in a]
        assert not rema_issur, f"Rema must NOT assert issur for karush keivah. Found: {rema_issur}"


class TestMachloket:
    """Core machloket: Mechaber vs Rema on tzalul; both agree on karush."""

    def test_mechaber_and_rema_differ_on_tzalul(self, engine):
        mech = engine.analyze(_facts_tzalul(), world="mechaber")
        rema = engine.analyze(_facts_tzalul(), world="rema")
        mech_atoms = [str(a) for a in mech["atoms"]]
        rema_atoms = [str(a) for a in rema["atoms"]]

        mech_heter = any("heter(bishul,m1)" in a and "mechaber" in a for a in mech_atoms)
        rema_issur = any("issur(bishul,m1,d_oraita)" in a and "rema" in a for a in rema_atoms)

        assert mech_heter, f"Mechaber should permit tzalul. Atoms: {mech_atoms}"
        assert rema_issur, f"Rema should forbid tzalul. Atoms: {rema_atoms}"

    def test_both_agree_karush_is_mutar(self, engine):
        mech = engine.analyze(_facts_karush(), world="mechaber")
        rema = engine.analyze(_facts_karush(), world="rema")
        mech_atoms = [str(a) for a in mech["atoms"]]
        rema_atoms = [str(a) for a in rema["atoms"]]

        assert any("heter(bishul,m2)" in a and "mechaber" in a for a in mech_atoms), (
            f"Mechaber should permit karush. Atoms: {mech_atoms}"
        )
        assert any("heter(bishul,m2)" in a and "rema" in a for a in rema_atoms), (
            f"Rema should permit karush. Atoms: {rema_atoms}"
        )

    def test_regular_chalav_still_triggers_bb(self, engine):
        """Guard regression: existing BB rules must still fire for regular chalav."""
        regular_facts = (
            "food(beef_r). food_type(beef_r, beheima). "
            "food(reg_milk). food_type(reg_milk, chalav). "
            "mixture(mr). contains(mr, beef_r). contains(mr, reg_milk)."
        )
        result = engine.analyze(regular_facts, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("is_beheima_chalav_mixture(mr)" in a for a in atoms), (
            f"Regular chalav+beheima must still trigger BB. Atoms: {atoms}"
        )

    def test_scenario_pos_inline(self, engine):
        """Positive scenario: tzalul + beheima — triggers keivah mixture (inline facts)."""
        facts = (
            "food(bf_pos). food_type(bf_pos, beheima). "
            "food(tz_pos). food_type(tz_pos, chalav_keivah_tzalul). "
            "mixture(ms_pos). contains(ms_pos, bf_pos). contains(ms_pos, tz_pos)."
        )
        result = engine.analyze(facts, world="rema")
        atoms = [str(a) for a in result["atoms"]]
        assert any("is_chalav_keivah_tzalul_mixture(ms_pos)" in a for a in atoms), (
            "Positive scenario must trigger is_chalav_keivah_tzalul_mixture."
        )

    def test_scenario_neg_inline(self, engine):
        """Negative scenario: karush + beheima — triggers karush mixture (inline facts)."""
        facts = (
            "food(bf_neg). food_type(bf_neg, beheima). "
            "food(ka_neg). food_type(ka_neg, chalav_keivah_karush). "
            "mixture(mk_neg). contains(mk_neg, bf_neg). contains(mk_neg, ka_neg)."
        )
        result = engine.analyze(facts, world="rema")
        atoms = [str(a) for a in result["atoms"]]
        assert any("is_chalav_keivah_karush_mixture(mk_neg)" in a for a in atoms), (
            "Negative scenario must trigger is_chalav_keivah_karush_mixture."
        )


class TestHAL2Regression:
    """HAL-2 review finding: issur(hanaah, d_oraita) for Rema/tzalul must not regress."""

    def test_rema_issur_hanaah_for_tzalul(self, engine):
        """Rema world must assert issur(hanaah, m1, d_oraita) for tzalul keivah mixture."""
        result = engine.analyze(_facts_tzalul(), world="rema")
        atoms = [str(a) for a in result["atoms"]]
        assert any("issur(hanaah,m1,d_oraita)" in a and "rema" in a for a in atoms), (
            f"HAL-2 regression: Rema must assert issur(hanaah,d_oraita) for tzalul. Atoms: {atoms}"
        )

    def test_mechaber_no_issur_hanaah_for_tzalul(self, engine):
        """Mechaber world must NOT assert issur(hanaah) — pirsha classification gives heter."""
        result = engine.analyze(_facts_tzalul(), world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        mech_hanaah_issur = [a for a in atoms if "issur(hanaah" in a and "mechaber" in a]
        assert not mech_hanaah_issur, (
            f"Mechaber must NOT assert issur(hanaah) for tzalul. Found: {mech_hanaah_issur}"
        )
