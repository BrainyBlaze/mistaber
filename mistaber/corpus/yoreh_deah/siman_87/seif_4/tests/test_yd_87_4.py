"""Tests for YD 87:4 — Chalav Isha and Tamei Mixtures: Mara'it Ayin.

Covers:
- Mechaber: issur(bishul, d_rabanan) for chalav isha via mara'it ayin
- Bitul machloket: mashehu (mechaber/peri_toar) vs rov (levush/ashk_ah)
- Taz: heter for tamei-tahor beheima mixture (removes mara'it ayin)
- Shach: issur for of+chalav (disputes Rema's exemption)
- Rema: of+chalav NOT subject to seif 4 mara'it ayin extension; issur achiila d'rabanan (87:3) still applies, bishul/hanaah heter
- d'oraita NOT triggered for chalav isha (Chullin 113b exemption)
- World inheritance: peri_toar←mechaber, ashk_ah←levush
"""

from pathlib import Path

import pytest

from mistaber.engine import MistaberEngine


@pytest.fixture(scope="module")
def engine():
    return MistaberEngine(Path("mistaber/ontology"), default_world="base")


# ─── Shared scenario facts ────────────────────────────────────────────────────

ISHA_BEEF_FACTS = (
    "is_food(human_milk). food_cat(human_milk, chalav_isha). "
    "food(human_milk). food_type(human_milk, chalav_isha). "
    "is_food(beef). food_cat(beef, beheima). food(beef). food_type(beef, beheima). "
    "mixture(m_isha). contains(m_isha, human_milk). contains(m_isha, beef)."
)

TAMEI_BEEF_FACTS = (
    "is_food(tamei_milk). food_cat(tamei_milk, chalav). "
    "food(tamei_milk). food_type(tamei_milk, chalav). "
    "is_food(beef). food_cat(beef, beheima). food(beef). food_type(beef, beheima). "
    "mixture(m_tamei). contains(m_tamei, tamei_milk). contains(m_tamei, beef). "
    "is_tamei_tahor_cross_mixture(m_tamei). mixture_has_basar(m_tamei, beheima)."
)

OF_CHALAV_FACTS = (
    "is_food(chicken). food_cat(chicken, of). food(chicken). food_type(chicken, of). "
    "is_food(cow_milk). food_cat(cow_milk, chalav). food(cow_milk). food_type(cow_milk, chalav). "
    "mixture(m_of). contains(m_of, chicken). contains(m_of, cow_milk)."
)


# ─── 1. Mixture detection ─────────────────────────────────────────────────────


class TestMixtureDetection:
    def test_is_isha_chalav_mixture_detected(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("is_isha_chalav_mixture(m_isha)" in a for a in atoms), (
            "is_isha_chalav_mixture should fire for beef + chalav_isha"
        )

    def test_is_beheima_chalav_not_fired_for_chalav_isha(self, engine):
        """Chullin 113b: chalav isha is d'oraita exempt."""
        result = engine.analyze(ISHA_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert not any("is_beheima_chalav_mixture(m_isha)" in a for a in atoms), (
            "is_beheima_chalav_mixture must NOT fire for chalav_isha (d'oraita exempt)"
        )

    def test_is_of_chalav_mixture_detected(self, engine):
        result = engine.analyze(OF_CHALAV_FACTS, world="rema")
        atoms = [str(a) for a in result["atoms"]]
        assert any("is_of_chalav_mixture(m_of)" in a for a in atoms)


# ─── 2. Mechaber — issur bishul via mara'it ayin ─────────────────────────────


class TestMecharberIsurBishul:
    def test_mechaber_asserts_issur_bishul_d_rabanan(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("asserts(mechaber,issur(bishul,m_isha,d_rabanan))" in a for a in atoms), (
            "Mechaber should assert d_rabanan issur(bishul) for chalav isha"
        )

    def test_no_doraita_issur_for_chalav_isha(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert not any("holds(issur(bishul,m_isha,d_oraita)" in a for a in atoms), (
            "d_oraita issur must NOT hold for chalav_isha mixture (Chullin 113b)"
        )

    def test_issur_reason_is_marit_ayin(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("issur_reason(r_isha_bishul,marit_ayin)" in a for a in atoms)


# ─── 3. Bitul machloket: mashehu vs rov ──────────────────────────────────────
#
# Engine models bitul RULES, not APPLICATION.
#
# The engine emits:
#   rule_bitul_shiur(r_isha_bitul,        mashehu)  — Mechaber/Peri Toar position
#   rule_bitul_shiur(r_isha_bitul_levush, rov)       — Levush/Aruch HaShulchan position
#   asserts(mechaber, bitul(m_isha, mashehu))
#   asserts(levush,   bitul(m_isha, rov))
#
# Interpretation-layer distinction (Q011 vs Q012):
#   Q011 (50/50 mixture): rov NOT satisfied → genuine dispute — Levush forbids, Mechaber permits
#   Q012 (clear minority): rov IS satisfied → universal agreement — even Levush permits
# The engine provides identical output for both; a human reviewer applies rule_bitul_shiur
# to the known ratio and determines the practical outcome.


class TestBitulMachloket:
    # ── 3a. Rule declarations (Q011 + Q012: engine output is identical for both) ──

    def test_rule_bitul_shiur_mashehu(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("rule_bitul_shiur(r_isha_bitul,mashehu)" in a for a in atoms), (
            "Mechaber bitul rule: no shiur required (mashehu)"
        )

    def test_rule_bitul_shiur_rov(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("rule_bitul_shiur(r_isha_bitul_levush,rov)" in a for a in atoms), (
            "Levush bitul rule: rov majority required"
        )

    # ── 3b. World-level bitul assertions ──────────────────────────────────────

    def test_mechaber_bitul_mashehu(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("holds(bitul(m_isha,mashehu),mechaber)" in a for a in atoms), (
            "Mechaber: bitul without shiur (mashehu)"
        )

    def test_peri_toar_bitul_mashehu(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="peri_toar")
        atoms = [str(a) for a in result["atoms"]]
        assert any("holds(bitul(m_isha,mashehu),peri_toar)" in a for a in atoms), (
            "Peri Toar endorses mashehu"
        )

    def test_levush_bitul_rov(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="levush")
        atoms = [str(a) for a in result["atoms"]]
        assert any("holds(bitul(m_isha,rov),levush)" in a for a in atoms), "Levush requires rov"

    def test_ashk_ah_inherits_rov_from_levush(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="ashk_ah")
        atoms = [str(a) for a in result["atoms"]]
        assert any("holds(bitul(m_isha,rov),ashk_ah)" in a for a in atoms), (
            "Aruch HaShulchan inherits rov from Levush"
        )
        assert any(
            "inherited(levush)" in a and "bitul(m_isha,rov)" in a and "ashk_ah" in a for a in atoms
        ), "Inheritance path must be via levush"

    def test_no_bitul_conflict_in_any_world(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        for w in ["mechaber", "peri_toar", "levush", "ashk_ah", "rema"]:
            mashehu = any(f"holds(bitul(m_isha,mashehu),{w})" in a for a in atoms)
            rov = any(f"holds(bitul(m_isha,rov),{w})" in a for a in atoms)
            assert not (mashehu and rov), f"World {w} has conflicting bitul: both mashehu and rov"

    def test_dispute_levush_peri_toar(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("dispute(levush,peri_toar,isha_chalav_bitul_shiur)" in a for a in atoms)


# ─── 4. Rema: of+chalav exempt from mara'it ayin ─────────────────────────────


class TestRemaOfExemption:
    def test_rema_of_not_seif4_marit_ayin(self, engine):
        result = engine.analyze(OF_CHALAV_FACTS, world="rema")
        atoms = [str(a) for a in result["atoms"]]
        # issur achiila d'rabanan (SA 87:3) still applies — of+milk is NOT a heter
        assert any("asserts(rema,issur(achiila,m_of,d_rabanan))" in a for a in atoms), (
            "Rema: of+chalav still has issur achiila d'rabanan from SA 87:3"
        )
        # bishul and hanaah are heter (seif 4 mara'it ayin extension does NOT apply)
        assert any("asserts(rema,heter(bishul,m_of))" in a for a in atoms), (
            "Rema: bishul heter for of+chalav (not subject to seif 4 mara'it ayin)"
        )

    def test_shach_disputes_rema_of_exemption(self, engine):
        result = engine.analyze(OF_CHALAV_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("dispute(shach,rema,of_beheima_marit_ayin_scope)" in a for a in atoms)


# ─── 5. Taz: heter for tamei-tahor cross mixture ─────────────────────────────


class TestTazTameiHeter:
    def test_taz_disputes_rema_on_tamei(self, engine):
        result = engine.analyze(TAMEI_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any("dispute(taz,rema,chalav_temei_marit_ayin)" in a for a in atoms)

    def test_rema_asserts_issur_tamei_beheima(self, engine):
        result = engine.analyze(TAMEI_BEEF_FACTS, world="rema")
        atoms = [str(a) for a in result["atoms"]]
        assert any("asserts(rema,issur(bishul,m_tamei,d_rabanan))" in a for a in atoms), (
            "Rema: issur bishul for tamei-tahor beheima cross-mixture"
        )


# ─── 6. World inheritance sanity ─────────────────────────────────────────────


class TestWorldInheritance:
    def test_peri_toar_inherits_mechaber_issur(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="peri_toar")
        atoms = [str(a) for a in result["atoms"]]
        assert any("holds(issur(bishul,m_isha,d_rabanan),peri_toar)" in a for a in atoms), (
            "Peri Toar inherits d_rabanan issur from Mechaber"
        )

    def test_rema_silence_annotation(self, engine):
        result = engine.analyze(ISHA_BEEF_FACTS, world="mechaber")
        atoms = [str(a) for a in result["atoms"]]
        assert any(
            "annotation(rema,r_isha_bitul,silent_probably_follows_peri_toar)" in a for a in atoms
        )
