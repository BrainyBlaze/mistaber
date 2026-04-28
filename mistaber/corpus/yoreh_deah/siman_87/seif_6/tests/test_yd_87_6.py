"""
Tests for SA Yoreh De'ah 87:6 — Exempt Cases from Basar BeChalav.

Six cases patur from d'oraita lashes; Rema's three-level normative distinction:
  Level 1 — chalav zachar adam  → heter (Rema: lo mikri chalav)
  Level 2 — chalav zachar behema → derabanan (mechaber, inferred via Maggid Mishneh)
  Level 3 — chalav meitah + mei chalav → derabanan (mechaber + rema)
  Level 4 — smoked / thermal water / dam+chalav → safek Torah (smoked/thermal) or d'oraita (dam)

Seven mixture predicates (ED-87-6-002).
Yesh omrim: 4 Rema chumrot; mix_wash_waters conditional on hot_rinse.
is_non_qualifying_bishul_method: explicit marker for non-qualifying cooking method.

Encoding decisions: ED-87-6-001 through ED-87-6-005.
"""

from pathlib import Path

import pytest

from mistaber.engine import MistaberEngine

ONTOLOGY = Path("mistaber/ontology")


@pytest.fixture(scope="module")
def engine():
    return MistaberEngine(ONTOLOGY, default_world="base")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _beheima_chalav(method: str | None = None) -> str:
    facts = (
        "is_food(beef). food_cat(beef, beheima). food(beef). food_type(beef, beheima). "
        "is_food(milk). food_cat(milk, chalav). food(milk). food_type(milk, chalav). "
        "mixture(m1). contains(m1, beef). contains(m1, milk). "
    )
    if method:
        facts += f"cooking_method_of(m1, {method}). "
    return facts


def _nq_chalav(cat: str) -> str:
    return (
        f"is_food(meat). food_cat(meat, beheima). food(meat). food_type(meat, beheima). "
        f"is_food(special_milk). food_cat(special_milk, {cat}). food(special_milk). food_type(special_milk, {cat}). "
        f"mixture(m2). contains(m2, meat). contains(m2, special_milk). "
    )


# ===========================================================================
# LEVEL 4 — SMOKED MIXTURE
# ===========================================================================


def test_smoked_mixture_detected(engine):
    """is_smoked_mixture fires for beheima+chalav with cooking_method_of(M, itan)."""
    result = engine.analyze(_beheima_chalav("itan"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("is_smoked_mixture(m1)" in a for a in atoms), (
        "is_smoked_mixture should be detected for itan method"
    )


def test_smoked_doraita_achiila_mechaber(engine):
    """Maggid Mishneh on Rambam 9:6: smoked = safek Torah (beit d'lo ifshita Yerushalmi Nedarim 6).

    Safek d'oraita l'chumra → d_oraita madrega; patur min hamelakot (safek = no lashes).
    Shach §13 states patur-aval-assur for other cases, but agrees smoked = safek Torah.
    """
    result = engine.analyze(_beheima_chalav("itan"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m1,d_oraita)" in a for a in atoms), (
        "Mechaber: smoked mixture — safek Torah → d_oraita issur achiila"
    )
    assert not any("heter(achiila,m1)" in a for a in atoms), (
        "Mechaber: smoked mixture must NOT have heter achiila"
    )


def test_smoked_issur_hanaah_mechaber(engine):
    """Safek Torah extends to hanaah: smoked → issur(hanaah, d_oraita) in mechaber world."""
    result = engine.analyze(_beheima_chalav("itan"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("issur(hanaah,m1,d_oraita)" in a for a in atoms), (
        "Mechaber: safek Torah → hanaah also assur (safek l'chumra)"
    )
    assert not any("asserts(mechaber,heter(hanaah,m1))" in a for a in atoms), (
        "Mechaber: must NOT assert heter(hanaah) for smoked mixture"
    )


def test_smoked_doraita_patur_malkot_mechaber(engine):
    """Safek Torah = d_oraita level but patur min hamelakot (no lashes — safek)."""
    result = engine.analyze(_beheima_chalav("itan"), world="mechaber")
    atoms = result.get("atoms", [])
    # d_oraita fires (safek l'chumra)
    assert any("issur(achiila,m1,d_oraita)" in a for a in atoms), (
        "Smoked: safek Torah must fire at d_oraita level"
    )
    # Annotation present: safek nature documented
    assert any("safek_doraita_patur_malkot" in a for a in atoms), (
        "Annotation must document patur min hamelakot for safek"
    )


def test_smoked_is_non_qualifying_bishul(engine):
    """is_non_qualifying_bishul_method fires for smoked mixture (derived from is_safek_bishul_method)."""
    result = engine.analyze(_beheima_chalav("itan"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("is_non_qualifying_bishul_method(m1)" in a for a in atoms), (
        "Smoked method should be marked as non-qualifying bishul (l'chumra from safek)"
    )


def test_smoked_is_safek_bishul_method(engine):
    """Smoked mixture fires is_safek_bishul_method: itan's bishul status is uncertain (Yerushalmi Nedarim 6 open).

    This is the precise predicate: we do NOT know whether smoking = bishul.
    The safek is why it is safek Torah. is_non_qualifying_bishul_method is derived
    from this predicate l'chumra in mechaber/rema world.
    """
    result = engine.analyze(_beheima_chalav("itan"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("is_safek_bishul_method(m1)" in a for a in atoms), (
        "Smoking: bishul status uncertain (Yeru. Nedarim 6 left open) → is_safek_bishul_method"
    )


def test_thermal_not_safek_bishul_method(engine):
    """Chamei tiberya does NOT fire is_safek_bishul_method — it is confirmed non-bishul (Gra §14)."""
    result = engine.analyze(_beheima_chalav("chamei_tiberya"), world="mechaber")
    atoms = result.get("atoms", [])
    assert not any("is_safek_bishul_method(m1)" in a for a in atoms), (
        "Thermal waters: confirmed non-bishul (no dispute, Gra §14) — not a safek method"
    )
    assert any("is_non_qualifying_bishul_method(m1)" in a for a in atoms), (
        "Thermal waters: still non-qualifying bishul (confirmed, not safek)"
    )


# ===========================================================================
# LEVEL 4 — THERMAL WATER MIXTURE
# ===========================================================================


def test_thermal_mixture_detected(engine):
    """is_thermal_water_mixture fires for chamei_tiberya method."""
    result = engine.analyze(_beheima_chalav("chamei_tiberya"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("is_thermal_water_mixture(m1)" in a for a in atoms)


def test_thermal_doraita_mechaber(engine):
    """Maggid Mishneh on Rambam 9:6: thermal water = same status as smoked = safek Torah.

    Shabbat 40b + Pesachim 41a establish thermal ≠ bishul (for Shabbat leniency reasoning).
    Safek Torah l'chumra → d_oraita issur; patur min hamelakot; hanaah also assur.
    """
    result = engine.analyze(_beheima_chalav("chamei_tiberya"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m1,d_oraita)" in a for a in atoms), (
        "Thermal water: safek Torah → d_oraita issur achiila"
    )
    assert any("issur(hanaah,m1,d_oraita)" in a for a in atoms), (
        "Thermal water: safek Torah extends to hanaah"
    )
    assert not any("heter(achiila,m1)" in a for a in atoms), (
        "Mechaber: thermal mixture must NOT have heter achiila"
    )


def test_thermal_is_non_qualifying_bishul(engine):
    """chamei_tiberya also marked as non-qualifying bishul method."""
    result = engine.analyze(_beheima_chalav("chamei_tiberya"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("is_non_qualifying_bishul_method(m1)" in a for a in atoms)


# ===========================================================================
# LEVEL 4 — BLOOD + MILK
# ===========================================================================


def test_dam_chalav_detected(engine):
    """is_dam_chalav_mixture fires for dam + chalav (blood is food_cat dam)."""
    facts = (
        "is_food(blood). food_cat(blood, dam). food(blood). food_type(blood, dam). "
        "is_food(milk_d). food_cat(milk_d, chalav). food(milk_d). food_type(milk_d, chalav). "
        "mixture(m3). contains(m3, blood). contains(m3, milk_d). "
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert any("is_dam_chalav_mixture(m3)" in a for a in atoms)


def test_dam_chalav_doraita_mechaber(engine):
    """Rambam 9:6 + Maggid Mishneh comment 2: blood+milk → d'oraita issur achiila from issur DAM.

    Blood is excluded from basar bechalav d'oraita (Chullin 113b gedi derivation).
    But eating blood is d'oraita assur (issur dam). Maggid Mishneh: 'פטור אבל אסור' — the
    issur is the dam prohibition (d'oraita), not basar bechalav.
    No bishul issur from basar bechalav (dam ≠ basar). Hanaah: mutar (dam has no hanaah issur).
    Shach §15 MACHLOKET: says derabanan — annotated, not the mechaber ruling.
    """
    facts = (
        "is_food(blood). food_cat(blood, dam). food(blood). food_type(blood, dam). "
        "is_food(milk_d). food_cat(milk_d, chalav). food(milk_d). food_type(milk_d, chalav). "
        "mixture(m3). contains(m3, blood). contains(m3, milk_d). "
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m3,d_oraita)" in a for a in atoms), (
        "Blood+milk: d'oraita issur achiila from issur dam (Rambam/Mechaber)"
    )
    assert not any("heter(achiila,m3)" in a for a in atoms), (
        "Blood+milk: must NOT have heter achiila"
    )
    assert any("heter(hanaah,m3)" in a for a in atoms), (
        "Blood+milk: hanaah must be permitted (dam has no hanaah issur)"
    )
    assert any("asserts(mechaber,heter(bishul,m3))" in a for a in atoms), (
        "Blood+milk: no basar bechalav bishul issur — mechaber asserts heter(bishul)"
    )


def test_dam_no_beheima_chalav(engine):
    """Blood does not trigger is_beheima_chalav_mixture (dam ≠ beheima)."""
    facts = (
        "is_food(blood2). food_cat(blood2, dam). food(blood2). food_type(blood2, dam). "
        "is_food(milk_d2). food_cat(milk_d2, chalav). food(milk_d2). food_type(milk_d2, chalav). "
        "mixture(m3b). contains(m3b, blood2). contains(m3b, milk_d2). "
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert not any("is_beheima_chalav_mixture(m3b)" in a for a in atoms), (
        "Blood + milk must NOT trigger is_beheima_chalav_mixture"
    )


# ===========================================================================
# LEVEL 3 — CHALAV MEITAH (MECHABER)
# ===========================================================================


def test_chalav_meitah_detected(engine):
    """is_chalav_meitah_mixture fires for basar + food_cat(chalav_meitah)."""
    result = engine.analyze(_nq_chalav("chalav_meitah"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("is_chalav_meitah_mixture(m2)" in a for a in atoms)


def test_chalav_meitah_derabanan_achiila_mechaber(engine):
    """SA 87:6 + Shabbat 97b + Chullin 111a: chalav meitah = derabanan issur achiila."""
    result = engine.analyze(_nq_chalav("chalav_meitah"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m2,d_rabanan)" in a for a in atoms), (
        "Chalav meitah must have derabanan issur achiila in mechaber world"
    )


def test_chalav_meitah_no_doraita(engine):
    """Chalav meitah must be patur d'oraita — mechaber world must NOT hold d'oraita issur."""
    result = engine.analyze(_nq_chalav("chalav_meitah"), world="mechaber")
    atoms = result.get("atoms", [])
    assert not any("holds(issur(achiila,m2,d_oraita),mechaber)" in a for a in atoms), (
        "Chalav meitah must NOT have d'oraita issur in mechaber world (patur min hamelakot)"
    )


def test_chalav_meitah_heter_hanaah_mechaber(engine):
    """Derabanan BB has no issur hanaah (Rema YD 87:1 principle)."""
    result = engine.analyze(_nq_chalav("chalav_meitah"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("heter(hanaah,m2)" in a for a in atoms), (
        "Chalav meitah: hanaah must be permitted (non-d'oraita BB = mutar b'hanaah)"
    )


def test_chalav_meitah_derabanan_rema(engine):
    """Rema also holds derabanan for chalav meitah ('אוסרים המאכל כחלב ממש')."""
    result = engine.analyze(_nq_chalav("chalav_meitah"), world="rema")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m2,d_rabanan)" in a for a in atoms), (
        "Rema world: chalav meitah also derabanan assur"
    )


# ===========================================================================
# LEVEL 3 — MEI CHALAV / THIN WHEY (MECHABER + REMA)
# ===========================================================================


def test_mei_chalav_detected(engine):
    """is_mei_chalav_mixture fires for basar + food_cat(mei_chalav_thin)."""
    result = engine.analyze(_nq_chalav("mei_chalav_thin"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("is_mei_chalav_mixture(m2)" in a for a in atoms)


def test_mei_chalav_derabanan_mechaber(engine):
    """SA 87:6 + Chullin 114a + Pesachim 43a: thin whey = derabanan issur."""
    result = engine.analyze(_nq_chalav("mei_chalav_thin"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m2,d_rabanan)" in a for a in atoms)
    assert not any("holds(issur(achiila,m2,d_oraita),mechaber)" in a for a in atoms)


def test_mei_chalav_heter_hanaah(engine):
    """Thin whey: hanaah permitted (derabanan principle)."""
    result = engine.analyze(_nq_chalav("mei_chalav_thin"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("heter(hanaah,m2)" in a for a in atoms)


def test_mei_chalav_derabanan_rema(engine):
    """Rema: thin whey also derabanan (same as mechaber for Level 3)."""
    result = engine.analyze(_nq_chalav("mei_chalav_thin"), world="rema")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m2,d_rabanan)" in a for a in atoms)


# ===========================================================================
# LEVEL 2 — CHALAV ZACHAR BEHEMA (MECHABER)
# ===========================================================================


def test_chalav_zachar_behema_detected(engine):
    """is_chalav_zachar_behema_mixture fires for basar + food_cat(chalav_zachar_behema)."""
    result = engine.analyze(_nq_chalav("chalav_zachar_behema"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("is_chalav_zachar_behema_mixture(m2)" in a for a in atoms)


def test_chalav_zachar_behema_derabanan_mechaber(engine):
    """SA 87:6 (via Rambam/Maggid Mishneh/Shach §16): zachar behema = derabanan in mechaber."""
    result = engine.analyze(_nq_chalav("chalav_zachar_behema"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m2,d_rabanan)" in a for a in atoms), (
        "Zachar behema: mechaber world must have derabanan issur achiila"
    )


def test_chalav_zachar_behema_no_doraita(engine):
    """Zachar behema: no d'oraita issur (patur min hamelakot per SA text)."""
    result = engine.analyze(_nq_chalav("chalav_zachar_behema"), world="mechaber")
    atoms = result.get("atoms", [])
    assert not any("holds(issur(achiila,m2,d_oraita),mechaber)" in a for a in atoms), (
        "SA says 'patur' — mechaber world must NOT hold d'oraita issur for zachar behema"
    )


def test_chalav_zachar_behema_heter_hanaah(engine):
    """Zachar behema: hanaah permitted (derabanan principle, Rema 87:1)."""
    result = engine.analyze(_nq_chalav("chalav_zachar_behema"), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("heter(hanaah,m2)" in a for a in atoms)


# ===========================================================================
# LEVEL 1 — CHALAV ZACHAR ADAM (REMA — FULL HETER)
# ===========================================================================


def test_chalav_zachar_adam_detected(engine):
    """is_chalav_zachar_adam_mixture fires for food_cat(chalav_zachar_adam)."""
    facts = (
        "is_food(human_milk). food_cat(human_milk, chalav_zachar_adam). "
        "food(human_milk). food_type(human_milk, chalav_zachar_adam). "
        "mixture(m4). contains(m4, human_milk). "
    )
    result = engine.analyze(facts, world="rema")
    atoms = result.get("atoms", [])
    assert any("is_chalav_zachar_adam_mixture(m4)" in a for a in atoms)


def test_chalav_zachar_adam_heter_rema(engine):
    """Rema: 'lo mikri chalav klal' — zachar adam = full heter achiila."""
    facts = (
        "is_food(human_milk). food_cat(human_milk, chalav_zachar_adam). "
        "food(human_milk). food_type(human_milk, chalav_zachar_adam). "
        "mixture(m4). contains(m4, human_milk). "
    )
    result = engine.analyze(facts, world="rema")
    atoms = result.get("atoms", [])
    assert any("heter(achiila,m4)" in a for a in atoms), (
        "Rema: chalav zachar adam must have full heter achiila"
    )
    assert any("heter(bishul,m4)" in a for a in atoms), "Rema: pot not forbidden — heter bishul"
    assert any("heter(hanaah,m4)" in a for a in atoms), "Rema: heter hanaah for zachar adam"


def test_chalav_zachar_adam_no_issur(engine):
    """Zachar adam: absolutely no issur of any kind in rema world."""
    facts = (
        "is_food(human_milk2). food_cat(human_milk2, chalav_zachar_adam). "
        "food(human_milk2). food_type(human_milk2, chalav_zachar_adam). "
        "is_food(beef_za). food_cat(beef_za, beheima). food(beef_za). food_type(beef_za, beheima). "
        "mixture(m4b). contains(m4b, human_milk2). contains(m4b, beef_za). "
    )
    result = engine.analyze(facts, world="rema")
    atoms = result.get("atoms", [])
    assert not any("holds(issur(achiila,m4b" in a for a in atoms), (
        "Zachar adam: no issur at all — not even derabanan (Rema: lo mikri chalav)"
    )


# ===========================================================================
# YESH OMRIM — FOUR REMA CHUMROT
# ===========================================================================


def test_yesh_omrim_stoke_goy_pot(engine):
    """Rema: stoke_goy_pot is a yesh omrim chumra_only."""
    result = engine.analyze("", world="rema")
    atoms = result.get("atoms", [])
    assert any("yesh_omrim_chumra_only(stoke_goy_pot)" in a for a in atoms)


def test_yesh_omrim_winter_oven_pots(engine):
    """Rema: winter_oven_pots is a yesh omrim chumra_only."""
    result = engine.analyze("", world="rema")
    atoms = result.get("atoms", [])
    assert any("yesh_omrim_chumra_only(winter_oven_pots)" in a for a in atoms)


def test_yesh_omrim_head_wash_vessel(engine):
    """Rema: head_wash_vessel is a yesh omrim chumra_only (Shach §20 permits outright)."""
    result = engine.analyze("", world="rema")
    atoms = result.get("atoms", [])
    assert any("yesh_omrim_chumra_only(head_wash_vessel)" in a for a in atoms)


def test_yesh_omrim_mix_wash_waters_with_hot_rinse(engine):
    """Rema + Shach §19: mix_wash_waters chumra ONLY when hot_rinse_condition holds."""
    facts = "hot_rinse_condition(mix_wash_waters). "
    result = engine.analyze(facts, world="rema")
    atoms = result.get("atoms", [])
    assert any("yesh_omrim_chumra_only(mix_wash_waters)" in a for a in atoms), (
        "mix_wash_waters chumra must fire when hot_rinse_condition is set"
    )


def test_yesh_omrim_mix_wash_waters_without_hot_rinse(engine):
    """Shach §19: mix_wash_waters chumra must NOT fire without hot_rinse_condition."""
    result = engine.analyze("", world="rema")
    atoms = result.get("atoms", [])
    assert not any("yesh_omrim_chumra_only(mix_wash_waters)" in a for a in atoms), (
        "mix_wash_waters chumra must NOT fire without hot_rinse_condition"
    )


def test_yesh_omrim_bedieved_heter_all_contexts(engine):
    """Rema: 'ein lachush' — bedieved_heter for all four yesh omrim contexts."""
    result = engine.analyze("", world="rema")
    atoms = result.get("atoms", [])
    for ctx in ["stoke_goy_pot", "mix_wash_waters", "head_wash_vessel", "winter_oven_pots"]:
        assert any(f"bedieved_heter({ctx})" in a for a in atoms), (
            f"bedieved_heter({ctx}) must be asserted in rema world"
        )


# ===========================================================================
# LEVEL 4 — REMA WORLD (smoked/thermal = safek Torah d_oraita; dam = d_oraita from issur dam)
# ===========================================================================


def test_smoked_doraita_achiila_rema(engine):
    """Rema also holds safek Torah for smoked (Rema's gloss does not dispute Mechaber here)."""
    result = engine.analyze(_beheima_chalav("itan"), world="rema")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m1,d_oraita)" in a for a in atoms), (
        "Rema world: smoked mixture — safek Torah → d_oraita issur achiila"
    )
    assert any("issur(hanaah,m1,d_oraita)" in a for a in atoms), (
        "Rema world: safek Torah extends to hanaah"
    )


def test_thermal_doraita_achiila_rema(engine):
    """Rema also holds safek Torah for thermal water."""
    result = engine.analyze(_beheima_chalav("chamei_tiberya"), world="rema")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m1,d_oraita)" in a for a in atoms), (
        "Rema world: thermal mixture — safek Torah → d_oraita issur achiila"
    )


def test_dam_chalav_doraita_achiila_rema(engine):
    """Rema also holds d'oraita issur achiila for blood+milk (from issur dam)."""
    facts = (
        "is_food(blood). food_cat(blood, dam). food(blood). food_type(blood, dam). "
        "is_food(milk_d). food_cat(milk_d, chalav). food(milk_d). food_type(milk_d, chalav). "
        "mixture(m3). contains(m3, blood). contains(m3, milk_d). "
    )
    result = engine.analyze(facts, world="rema")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m3,d_oraita)" in a for a in atoms), (
        "Rema world: blood+milk — d'oraita issur from issur dam"
    )
    assert any("heter(hanaah,m3)" in a for a in atoms), (
        "Rema world: hanaah must be permitted for blood+milk"
    )


# ===========================================================================
# BOUNDARY — STANDARD BEHEIMA+CHALAV NOT AFFECTED BY SEIF 6
# ===========================================================================


def test_standard_beheima_chalav_still_doraita(engine):
    """Standard beheima+chalav (no seif 6 markers) still gets d'oraita issur."""
    result = engine.analyze(_beheima_chalav(), world="mechaber")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m1,d_oraita)" in a for a in atoms), (
        "Standard beheima+chalav mixture must still be d'oraita assur"
    )
    assert not any("is_smoked_mixture(m1)" in a for a in atoms)


def test_standard_beheima_chalav_not_non_qualifying(engine):
    """Standard beheima+chalav must NOT receive is_non_qualifying_bishul_method."""
    result = engine.analyze(_beheima_chalav(), world="mechaber")
    atoms = result.get("atoms", [])
    assert not any("is_non_qualifying_bishul_method(m1)" in a for a in atoms)


def test_non_qualifying_chalav_types_no_beheima_chalav_mixture(engine):
    """Chalav_meitah food does NOT trigger is_beheima_chalav_mixture."""
    result = engine.analyze(_nq_chalav("chalav_meitah"), world="mechaber")
    atoms = result.get("atoms", [])
    assert not any("is_beheima_chalav_mixture(m2)" in a for a in atoms), (
        "chalav_meitah is a separate food_cat — must NOT activate standard beheima+chalav rules"
    )


# ── LEVEL 4 — ASHK_AH WORLD (Arukh HaShulchan §87:25) ────────────────────────
# ArHaSh: safek Torah → assur b'achiila/bishul/hanaah at d_oraita level.
# Consistent with mechaber/rema (both also safek Torah per Maggid Mishneh on Rambam 9:6).
# Ashk_ah rules preserved for provenance: ArHaSh §87:25 explicitly argues from Yerushalmi
# Nedarim 6:1, rejects Shach/Levush (derabanan), and rejects Pri Chadash (lashes).


def test_smoked_doraita_ashk_ah(engine):
    """ArHaSh §87:25: smoked mixture → issur(achiila, d_oraita) in ashk_ah."""
    result = engine.analyze(_beheima_chalav("itan"), world="ashk_ah")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m1,d_oraita)" in a for a in atoms), (
        "ArHaSh §87:25: safek Torah → issur achiila d'oraita"
    )


def test_smoked_hanaah_assur_ashk_ah(engine):
    """ArHaSh §87:25: smoked mixture → issur(hanaah, d_oraita) in ashk_ah world."""
    result = engine.analyze(_beheima_chalav("itan"), world="ashk_ah")
    atoms = result.get("atoms", [])
    assert any("issur(hanaah,m1,d_oraita)" in a for a in atoms), (
        "ArHaSh §87:25: gam b'hanaah assur (safek Torah extends to hanaah — same as mechaber/rema)"
    )
    # ashk_ah world must NOT assert heter(hanaah) — mechaber/rema legitimately still do
    assert not any("asserts(ashk_ah,heter(hanaah,m1))" in a for a in atoms), (
        "ArHaSh §87:25: ashk_ah world must not assert heter(hanaah)"
    )


def test_thermal_doraita_ashk_ah(engine):
    """ArHaSh §87:25: thermal water mixture → issur(achiila, d_oraita) in ashk_ah."""
    result = engine.analyze(_beheima_chalav("chamei_tiberya"), world="ashk_ah")
    atoms = result.get("atoms", [])
    assert any("issur(achiila,m1,d_oraita)" in a for a in atoms), (
        "ArHaSh §87:25: thermal = safek Torah → issur achiila d'oraita"
    )


def test_thermal_hanaah_assur_ashk_ah(engine):
    """ArHaSh §87:25: thermal water → issur(hanaah, d_oraita) in ashk_ah."""
    result = engine.analyze(_beheima_chalav("chamei_tiberya"), world="ashk_ah")
    atoms = result.get("atoms", [])
    assert any("issur(hanaah,m1,d_oraita)" in a for a in atoms), (
        "ArHaSh §87:25: gam b'hanaah assur for thermal too"
    )


def test_smoked_bishul_issur_ashk_ah(engine):
    """ArHaSh §87:25: smoked mixture → issur(bishul, d_oraita) in ashk_ah.

    Safek Torah extends to all three prohibitions: achiila, bishul, hanaah.
    ArHaSh rejects partial prohibition — safek d'oraita l'chumra applies fully.
    """
    result = engine.analyze(_beheima_chalav("itan"), world="ashk_ah")
    atoms = result.get("atoms", [])
    assert any("issur(bishul,m1,d_oraita)" in a for a in atoms), (
        "ArHaSh §87:25: safek Torah → bishul also assur at d_oraita level"
    )
