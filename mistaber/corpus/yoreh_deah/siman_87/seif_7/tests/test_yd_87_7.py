"""Tests for YD 87:7 — Shlil and Exempt Animal Parts (Basar BeChalav).

Tests verify (33 total):
1.  Shlil (fetal tissue) + chalav = d'oraita in mechaber world (all three issurim)
2.  Ben pekua classified as is_shlil via food_part_type(ben_pekua)
3.  Ben pekua + chalav = d'oraita in ashk_ah (AH §28)
4.  Exempt parts (non_basar_behema_part) + chalav = d'rabanan ONLY (no d'oraita)
5.  Exempt parts: heter hanaah (Rema YD 87:1)
6.  Hard bones (atzamot) + chalav = d'rabanan (no safek without usually_has_marrow)
7.  Special skins (or_shlil) + chalav = safek d'oraita (PMG SD 87:22:2)
8.  Hollow bone + usually_has_marrow + chalav = safek d'oraita (AH §29)
9.  Hollow bone WITHOUT usually_has_marrow: no marrow safek d'oraita (BeleiYosef §99)
10. is_basar_for_bb = true for shlil (beheima)
11. is_non_basar_part = true for shilya; NOT is_basar_for_bb
12. B.3 Inheritance: shlil d'oraita mechaber → sefardi_yo (holds_via inherited(mechaber))
13. B.3 Inheritance: shilya d'rabanan rema → ashk_mb (holds_via inherited(rema))
14. B.3 Inheritance: ashk_ah asserts ben_pekua d'oraita (AH §28); ashk_mb asserts directly
15. B.3 Override: shilya never d'oraita in any of 5 worlds
16. Endorse chain: asserts(mechaber,P) → holds(P,mechaber); holds_via(asserted,...)
17. Endorse chain: asserts(rema,P) → holds(P,rema); holds_via(asserted,...)
18. C.5 Machloket consensus: shlil d'oraita in all worlds (asserts vs holds_via modes)
19. C.5 Machloket consensus: shilya d'rabanan in all worlds, never d'oraita
20. C.5 Machloket: BeleiYosef meikel annotation present (hollow bone dispute)
21. C.5 Machloket: ashk_ah opposing view annotation present (ben pekua dispute)
22. ED-87-7-005: explicit moach + chalav = d'oraita in mechaber (holds_via asserted)
23. ED-87-7-005: two paths — explicit moach → beheima; usually_has_marrow → safek
24. ED-87-7-005: moach d'oraita propagates to sefardi_yo (holds_via inherited(mechaber))
25. ED-87-7-005: moach d'oraita in rema (holds_via asserted, own beheima rule)
26. ED-87-7-005: moach d'oraita in ashk_mb (holds_via asserted, own beheima rule)
27. ED-87-7-005: moach d'oraita in ashk_ah (holds() via multi-parent Kripke)
28. ED-87-7-005: moach holds_via modes in all worlds verified
29. Negative: atzamot (no food_part_type moach) + chalav = d'rabanan only (no is_moach)
30. Negative: atzamot WITHOUT usually_has_marrow + chalav = no safek d'oraita (BeleiYosef §99)
31. ED-87-7-006: soft bone (bone_texture rakhim) + chalav → requires_shishim_bitul in ashk_ah
32. ED-87-7-006: hard bone (bone_texture kashim) + chalav → NO requires_shishim_bitul (AH §29)
33. ED-87-7-006: bone without bone_texture → no requires_shishim_bitul (CWA)
"""

from pathlib import Path

import pytest

from mistaber.engine import MistaberEngine


@pytest.fixture(scope="module")
def engine():
    return MistaberEngine(Path("mistaber/ontology"), default_world="base")


def _analyze(engine, facts: str, world: str = "mechaber"):
    result = engine.analyze(facts, world=world)
    return result.get("atoms", [])


# ---------------------------------------------------------------------------
# Test 1: Shlil + chalav = d'oraita (inherited from beheima)
# ---------------------------------------------------------------------------


def test_shlil_doraita_mechaber(engine):
    facts = (
        "food(shlil_veal). food_type(shlil_veal, beheima). food_part_type(shlil_veal, shlil). "
        "food(cow_milk). food_type(cow_milk, chalav). "
        "mixture(m1). contains(m1, shlil_veal). contains(m1, cow_milk)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    assert "is_shlil(shlil_veal)" in atoms, "is_shlil should be derived from food_part_type(shlil)"
    assert "is_beheima_chalav_mixture(m1)" in atoms, (
        "shlil + chalav should form beheima_chalav_mixture"
    )
    assert any("asserts(mechaber,issur(achiila,m1,d_oraita))" in a for a in atoms), (
        "Mechaber should assert d'oraita issur achiila for shlil+chalav"
    )
    assert any("asserts(mechaber,issur(bishul,m1,d_oraita))" in a for a in atoms), (
        "Mechaber should assert d'oraita issur bishul for shlil+chalav"
    )
    assert any("asserts(mechaber,issur(hanaah,m1,d_oraita))" in a for a in atoms), (
        "Mechaber should assert d'oraita issur hanaah for shlil+chalav"
    )


# ---------------------------------------------------------------------------
# Test 2: Ben pekua is_shlil (food_part_type ben_pekua)
# ---------------------------------------------------------------------------


def test_ben_pekua_is_shlil(engine):
    facts = (
        "food(bp). food_type(bp, beheima). food_part_type(bp, ben_pekua). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m_bp). contains(m_bp, bp). contains(m_bp, milk)."
    )
    # world="mechaber" — is_shlil — corpus helper, доступний у normative world контексті
    atoms = _analyze(engine, facts, "mechaber")
    assert "is_shlil(bp)" in atoms, "Ben pekua should be classified as is_shlil"


def test_ben_pekua_doraita_ashk_ah(engine):
    facts = (
        "food(bp). food_type(bp, beheima). food_part_type(bp, ben_pekua). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m_bp). contains(m_bp, bp). contains(m_bp, milk)."
    )
    atoms = _analyze(engine, facts, "ashk_ah")
    assert any("asserts(ashk_ah,issur(achiila,m_bp,d_oraita))" in a for a in atoms), (
        "AH §28: ben pekua + chalav = d'oraita in ashk_ah world"
    )


# ---------------------------------------------------------------------------
# Test 3: Exempt parts (non_basar_behema_part) = d'rabanan only
# ---------------------------------------------------------------------------


def test_shilya_derabanan_only_mechaber(engine):
    facts = (
        "food(shilya). food_type(shilya, non_basar_behema_part). food_part_type(shilya, shilya). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m2). contains(m2, shilya). contains(m2, milk)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    assert "is_non_basar_part_chalav_mixture(m2)" in atoms, (
        "Shilya+chalav = is_non_basar_part_chalav_mixture"
    )
    assert any("asserts(mechaber,issur(achiila,m2,d_rabanan))" in a for a in atoms), (
        "Shilya + chalav = d'rabanan issur achiila (Shach §22)"
    )
    assert any("asserts(mechaber,issur(bishul,m2,d_rabanan))" in a for a in atoms), (
        "Shilya + chalav = d'rabanan issur bishul (Shach §22)"
    )
    assert not any("asserts(mechaber,issur(achiila,m2,d_oraita))" in a for a in atoms), (
        "Shilya + chalav must NOT trigger d'oraita (patur min hatorah)"
    )


def test_shilya_heter_hanaah(engine):
    facts = (
        "food(shilya). food_type(shilya, non_basar_behema_part). food_part_type(shilya, shilya). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m2). contains(m2, shilya). contains(m2, milk)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    assert any("asserts(mechaber,heter(hanaah,m2))" in a for a in atoms), (
        "Shilya + chalav: hanaah mutar (Rema YD 87:1)"
    )


# ---------------------------------------------------------------------------
# Test 4: Hard bones (atzamot) = d'rabanan (no distinction soft/hard)
# ---------------------------------------------------------------------------


def test_atzamot_derabanan(engine):
    facts = (
        "food(hard_bone). food_type(hard_bone, non_basar_behema_part). food_part_type(hard_bone, atzamot). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m_bone). contains(m_bone, hard_bone). contains(m_bone, milk)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    assert any("asserts(mechaber,issur(achiila,m_bone,d_rabanan))" in a for a in atoms), (
        "Hard bones (atzamot) = d'rabanan per PMG SD 87:22 (no distinction soft/hard)"
    )
    assert not any("is_marrow_safek_doraita(m_bone)" in a for a in atoms), (
        "Bone WITHOUT usually_has_marrow must NOT trigger safek d'oraita"
    )


# ---------------------------------------------------------------------------
# Test 5: Special skins = safek d'oraita (PMG/PT/AH)
# ---------------------------------------------------------------------------


def test_or_shlil_safek_doraita(engine):
    facts = (
        "food(fetal_skin). food_type(fetal_skin, non_basar_behema_part). food_part_type(fetal_skin, or_shlil). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m_skin). contains(m_skin, fetal_skin). contains(m_skin, milk)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    assert "is_special_skin(fetal_skin)" in atoms, "or_shlil should be is_special_skin"
    assert "is_special_skin_chalav_mixture(m_skin)" in atoms, (
        "Special skin + chalav = is_special_skin_chalav_mixture"
    )
    assert any("asserts(mechaber,issur(achiila,m_skin,d_oraita))" in a for a in atoms), (
        "Special skin + chalav = safek d'oraita issur achiila (PMG SD 87:22:2)"
    )
    assert any("asserts(mechaber,issur(hanaah,m_skin,d_oraita))" in a for a in atoms), (
        "Special skin + chalav = safek d'oraita issur hanaah (PMG)"
    )


# ---------------------------------------------------------------------------
# Test 6: Hollow bone + usually_has_marrow = safek d'oraita (AH §29)
# ---------------------------------------------------------------------------


def test_hollow_bone_marrow_safek_doraita(engine):
    facts = (
        "food(hollow_femur). food_type(hollow_femur, non_basar_behema_part). "
        "food_part_type(hollow_femur, atzamot). is_hollow_bone(hollow_femur). usually_has_marrow(hollow_femur). "
        "food(butter). food_type(butter, chalav). "
        "mixture(m3). contains(m3, hollow_femur). contains(m3, butter)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    assert "is_hollow_bone_mixture(m3)" in atoms, (
        "Hollow bone (is_hollow_bone marker) in dairy dish = is_hollow_bone_mixture"
    )
    assert "is_marrow_safek_doraita(m3)" in atoms, (
        "usually_has_marrow + dairy = is_marrow_safek_doraita"
    )
    assert any("asserts(mechaber,issur(achiila,m3,d_oraita))" in a for a in atoms), (
        "Hollow bone + usually_has_marrow + chalav = safek d'oraita (AH §29 + M\"Y)"
    )


def test_hollow_bone_no_marrow_no_safek(engine):
    facts = (
        "food(dry_bone). food_type(dry_bone, non_basar_behema_part). "
        "food_part_type(dry_bone, atzamot). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m_dry). contains(m_dry, dry_bone). contains(m_dry, milk)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    assert not any("is_marrow_safek_doraita(m_dry)" in a for a in atoms), (
        "Bone WITHOUT usually_has_marrow: no marrow safek d'oraita (Bl\"Y: lo machzikinun)"
    )


# ---------------------------------------------------------------------------
# Test 7: is_basar_for_bb predicate
# ---------------------------------------------------------------------------


def test_is_basar_for_bb_shlil(engine):
    facts = "food(fetus). food_type(fetus, beheima). food_part_type(fetus, shlil)."
    # world="mechaber" — is_basar_for_bb — corpus helper, тестується в normative world контексті
    atoms = _analyze(engine, facts, "mechaber")
    assert "is_basar_for_bb(fetus)" in atoms, "Shlil (beheima) should have is_basar_for_bb = true"


def test_is_non_basar_part_shilya(engine):
    facts = "food(placenta). food_type(placenta, non_basar_behema_part). food_part_type(placenta, shilya)."
    # world="mechaber" — is_non_basar_part — corpus helper, тестується в normative world контексті
    atoms = _analyze(engine, facts, "mechaber")
    assert "is_non_basar_part(placenta)" in atoms, "Shilya should be is_non_basar_part"
    assert not any("is_basar_for_bb(placenta)" in a for a in atoms), (
        "Shilya must NOT be is_basar_for_bb"
    )


# ---------------------------------------------------------------------------
# Test 8 (B.3): World Inheritance — mechaber → sefardi_yo (Kripke propagation)
# Pattern 5: Inheritance Test Pattern from validate/references/test-patterns.md
# ---------------------------------------------------------------------------


def test_shlil_doraita_inherits_sefardi_yo(engine):
    """Shlil+chalav = d'oraita в mechaber → propagates via Kripke to sefardi_yo."""
    facts = (
        "food(shlil_s). food_type(shlil_s, beheima). food_part_type(shlil_s, shlil). "
        "food(milk_s). food_type(milk_s, chalav). "
        "mixture(m_sy). contains(m_sy, shlil_s). contains(m_sy, milk_s)."
    )
    atoms = _analyze(engine, facts, "sefardi_yo")
    # holds() is derived via Kripke: accessible(sefardi_yo, mechaber) → holds propagates
    normalized = [a.replace(" ", "") for a in atoms]
    assert any("holds(issur(achiila,m_sy,d_oraita),sefardi_yo)" in a for a in normalized), (
        "D'oraita issur achiila от mechaber должен propagate в sefardi_yo через Kripke"
    )
    assert any("holds(issur(bishul,m_sy,d_oraita),sefardi_yo)" in a for a in normalized), (
        "D'oraita issur bishul от mechaber должен propagate в sefardi_yo через Kripke"
    )
    # holds_via mode = inherited(mechaber): sefardi_yo — дочерний мир mechaber
    assert any(
        "holds_via(inherited(mechaber),issur(achiila,m_sy,d_oraita),sefardi_yo)" in a
        for a in normalized
    ), "holds_via mode для sefardi_yo должен быть inherited(mechaber)"


def test_derabanan_inherits_ashk_mb(engine):
    """Shilya+chalav = d'rabanan в rema → propagates via Kripke to ashk_mb."""
    facts = (
        "food(shilya_a). food_type(shilya_a, non_basar_behema_part). food_part_type(shilya_a, shilya). "
        "food(milk_a). food_type(milk_a, chalav). "
        "mixture(m_am). contains(m_am, shilya_a). contains(m_am, milk_a)."
    )
    atoms = _analyze(engine, facts, "ashk_mb")
    normalized = [a.replace(" ", "") for a in atoms]
    assert any("holds(issur(achiila,m_am,d_rabanan),ashk_mb)" in a for a in normalized), (
        "D'rabanan issur от mechaber/rema должен propagate в ashk_mb через Kripke"
    )
    # holds_via mode = inherited(rema): ashk_mb — дочерний мир rema; rema asserts d'rabanan для shilya
    assert any(
        "holds_via(inherited(rema),issur(achiila,m_am,d_rabanan),ashk_mb)" in a for a in normalized
    ), "holds_via mode для ashk_mb должен быть inherited(rema) для shilya d'rabanan"


def test_ashk_ah_inherits_ben_pekua_doraita(engine):
    """AH §28: ashk_ah has own rule for ben_pekua; ashk_mb asserts directly via beheima rule.

    ben_pekua has food_type=beheima, so ashk_mb fires its own r_mb_bb_beheima rule.
    Both ashk_ah and ashk_mb assert d'oraita, but via different rules.
    """
    facts = (
        "food(bp_ah). food_type(bp_ah, beheima). food_part_type(bp_ah, ben_pekua). "
        "food(milk_ah). food_type(milk_ah, chalav). "
        "mixture(m_ah2). contains(m_ah2, bp_ah). contains(m_ah2, milk_ah)."
    )
    # ashk_ah asserts via its own specific ben_pekua rule (AH §28)
    atoms_ah = _analyze(engine, facts, "ashk_ah")
    normalized_ah = [a.replace(" ", "") for a in atoms_ah]
    assert any("asserts(ashk_ah,issur(achiila,m_ah2,d_oraita))" in a for a in normalized_ah), (
        "ashk_ah должен assertить d'oraita для ben_pekua (AH §28)"
    )
    assert any(
        "holds_via(asserted,issur(achiila,m_ah2,d_oraita),ashk_ah)" in a for a in normalized_ah
    ), "holds_via mode для ashk_ah должен быть asserted (own rule r_ben_pekua_doraita_ashk_ah)"
    # ashk_mb also asserts directly via its general beheima rule (ben_pekua has food_type=beheima)
    atoms_mb = _analyze(engine, facts, "ashk_mb")
    normalized_mb = [a.replace(" ", "") for a in atoms_mb]
    assert any("holds(issur(achiila,m_ah2,d_oraita),ashk_mb)" in a for a in normalized_mb), (
        "ashk_mb должен holds d'oraita для ben_pekua"
    )
    assert any(
        "holds_via(asserted,issur(achiila,m_ah2,d_oraita),ashk_mb)" in a for a in normalized_mb
    ), (
        "holds_via mode для ashk_mb должен быть asserted (general beheima rule, т.к. ben_pekua=beheima)"
    )


# ---------------------------------------------------------------------------
# Test 9 (B.3): Override Verification — non_basar_behema_part никогда не d'oraita
# Проверяем, что ни один мир не добавляет d'oraita override для shilya
# ---------------------------------------------------------------------------


def test_no_doraita_override_for_shilya_any_world(engine):
    """Shilya никогда не имеет d'oraita даже в самых machmir мирах."""
    facts = (
        "food(shilya_ov). food_type(shilya_ov, non_basar_behema_part). food_part_type(shilya_ov, shilya). "
        "food(milk_ov). food_type(milk_ov, chalav). "
        "mixture(m_ov). contains(m_ov, shilya_ov). contains(m_ov, milk_ov)."
    )
    for world in ["mechaber", "rema", "ashk_ah", "ashk_mb", "sefardi_yo"]:
        atoms = _analyze(engine, facts, world)
        normalized = [a.replace(" ", "") for a in atoms]
        assert not any("issur(achiila,m_ov,d_oraita)" in a for a in normalized), (
            f"Shilya не должна иметь d'oraita ни в каком мире (проверен {world})"
        )


# ---------------------------------------------------------------------------
# Test 10 (Endorse): asserts(W, P) → holds(P, W) endorsement chain
# Validates that endorsement (explicit assert in own world) propagates to holds()
# ---------------------------------------------------------------------------


def test_endorse_chain_mechaber_shlil(engine):
    """asserts(mechaber, P) → holds(P, mechaber): endorsement chain для d'oraita."""
    facts = (
        "food(shlil_e). food_type(shlil_e, beheima). food_part_type(shlil_e, shlil). "
        "food(milk_e). food_type(milk_e, chalav). "
        "mixture(m_e). contains(m_e, shlil_e). contains(m_e, milk_e)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    normalized = [a.replace(" ", "") for a in atoms]
    assert any("asserts(mechaber,issur(achiila,m_e,d_oraita))" in a for a in normalized), (
        "mechaber должен assertить d'oraita (endorse)"
    )
    assert any("holds(issur(achiila,m_e,d_oraita),mechaber)" in a for a in normalized), (
        "holds() должен быть derived из asserts() в mechaber (endorsement → holds в том же мире)"
    )
    # holds_via mode = asserted: mechaber owns the rule directly (not inherited, not endorsed)
    assert any(
        "holds_via(asserted,issur(achiila,m_e,d_oraita),mechaber)" in a for a in normalized
    ), "holds_via mode для mechaber должен быть asserted (прямое правило в mechaber.hll)"


def test_endorse_chain_rema_derabanan(engine):
    """asserts(rema, P) → holds(P, rema): endorsement chain для d'rabanan (shilya)."""
    facts = (
        "food(shilya_e). food_type(shilya_e, non_basar_behema_part). food_part_type(shilya_e, shilya). "
        "food(milk_e2). food_type(milk_e2, chalav). "
        "mixture(m_e2). contains(m_e2, shilya_e). contains(m_e2, milk_e2)."
    )
    atoms = _analyze(engine, facts, "rema")
    normalized = [a.replace(" ", "") for a in atoms]
    assert any("asserts(rema,issur(achiila,m_e2,d_rabanan))" in a for a in normalized), (
        "rema должен assertить d'rabanan для shilya (endorse)"
    )
    assert any("holds(issur(achiila,m_e2,d_rabanan),rema)" in a for a in normalized), (
        "holds() должен быть derived из asserts(rema,...) в rema (endorsement chain)"
    )
    # holds_via mode = asserted: rema owns the rule directly
    assert any("holds_via(asserted,issur(achiila,m_e2,d_rabanan),rema)" in a for a in normalized), (
        "holds_via mode для rema должен быть asserted (прямое правило в rema.hll)"
    )


# ---------------------------------------------------------------------------
# Test 11 (C.5): Machloket Tests — Cross-World Dispute Verification
# Pattern 4: Machloket Test Pattern from validate/references/test-patterns.md
# ---------------------------------------------------------------------------


def test_machloket_consensus_shlil_all_worlds(engine):
    """Shlil+chalav = d'oraita — консенсус во всех мирах (machloket отсутствует).

    mechaber/rema: asserts() via beheima path (прямые правила в mechaber.hll).
    ashk_ah: нет собственного правила для generic shlil, d'oraita через holds() (Kripke от mechaber).
    Все три мира СОГЛАШАЮТСЯ на d'oraita — machloket на этой теме отсутствует.
    """
    facts = (
        "food(shlil_mach). food_type(shlil_mach, beheima). food_part_type(shlil_mach, shlil). "
        "food(milk_mach). food_type(milk_mach, chalav). "
        "mixture(m_mach_c). contains(m_mach_c, shlil_mach). contains(m_mach_c, milk_mach)."
    )
    # mechaber и rema: asserts() напрямую (есть собственные правила через beheima)
    for world in ["mechaber", "rema"]:
        atoms = _analyze(engine, facts, world)
        normalized = [a.replace(" ", "") for a in atoms]
        assert any(f"asserts({world},issur(achiila,m_mach_c,d_oraita))" in a for a in normalized), (
            f"Shlil d'oraita — консенсус, asserts() должен быть в {world}"
        )
    # ashk_ah: нет собственного правила для generic shlil, использует holds() (Kripke от mechaber)
    atoms_ah = _analyze(engine, facts, "ashk_ah")
    normalized_ah = [a.replace(" ", "") for a in atoms_ah]
    assert any("holds(issur(achiila,m_mach_c,d_oraita),ashk_ah)" in a for a in normalized_ah), (
        "Shlil d'oraita в ashk_ah через holds() — Kripke inheritance от mechaber (consensus)"
    )


def test_machloket_consensus_shilya_all_worlds(engine):
    """Shilya+chalav = d'rabanan — консенсус. Ни один мир не даёт shilya d'oraita."""
    facts = (
        "food(shilya_mach). food_type(shilya_mach, non_basar_behema_part). food_part_type(shilya_mach, shilya). "
        "food(milk_mach2). food_type(milk_mach2, chalav). "
        "mixture(m_mach_s). contains(m_mach_s, shilya_mach). contains(m_mach_s, milk_mach2)."
    )
    for world in ["mechaber", "rema", "ashk_ah"]:
        atoms = _analyze(engine, facts, world)
        normalized = [a.replace(" ", "") for a in atoms]
        # d'rabanan присутствует
        assert any(
            f"asserts({world},issur(achiila,m_mach_s,d_rabanan))" in a for a in normalized
        ), f"Shilya d'rabanan должен быть в {world} (консенсус)"
        # d'oraita отсутствует — machloket, который добавлял бы d'oraita, не существует
        assert not any(
            f"asserts({world},issur(achiila,m_mach_s,d_oraita))" in a for a in normalized
        ), f"Shilya НЕ должна быть d'oraita в {world} — это было бы ложным machloket"


def test_machloket_hollow_bone_belei_yosef_annotation(engine):
    """Belei Yosef мейкель аннотация должна быть в онтологии (machloket по hollow bone)."""
    # Machloket: Minchat Yaakov §16 (machmir, safek d'oraita) vs Belei Yosef §99 (meikel, lo machzikinun)
    # Закодовано как annotation, а не отдельный мир
    results = engine.query("annotation(belei_yosef, R, meikel_lo_machzikinun_issura_bly_99_mutar)")
    assert len(results) > 0, (
        "Belei Yosef §99 мейкель аннотация должна присутствовать в онтологии. "
        "Machloket по hollow bone + marrow: MinchatYaakov (machmir) vs BeleiYosef (meikel)."
    )


def test_machloket_ben_pekua_opposing_view_annotation(engine):
    """Opposing view аннотация для ben pekua должна быть в онтологии (machloket AH §28)."""
    # AH §28 (Nodeh BiYehuda Tinyana §36): ben pekua d'oraita
    # Opposing view: like chalav shechuta — patur
    results = engine.query(
        "annotation(ashk_ah, R, machloket_opposing_view_like_chalav_shchuta_patur)"
    )
    assert len(results) > 0, (
        "Machloket аннотация для ben pekua должна быть в онтологии. "
        "AH §28 endorses d'oraita; opposing view (chalav shechuta analogy) = patur."
    )


# ---------------------------------------------------------------------------
# Test 12 (ED-87-7-005): Moach (מוח) как явный food_part_type
# Вариант А+: moach = basar mamash d'oraita (АШ 87:29)
# ---------------------------------------------------------------------------


def test_moach_explicit_is_beheima(engine):
    """Явный moach (food_part_type moach) → food_type beheima → d'oraita без сафека."""
    facts = (
        "food(moach_f). food_part_type(moach_f, moach). "
        "food(milk_m). food_type(milk_m, chalav). "
        "mixture(m_moach). contains(m_moach, moach_f). contains(m_moach, milk_m)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    normalized = [a.replace(" ", "") for a in atoms]
    assert "is_moach(moach_f)" in atoms, "is_moach должен быть derived из food_part_type(F, moach)"
    assert "is_basar_for_bb(moach_f)" in atoms, (
        "Moach is_basar_for_bb = true (basar mamash d'oraita)"
    )
    assert "is_beheima_chalav_mixture(m_moach)" in atoms, (
        "Явный moach + chalav = is_beheima_chalav_mixture (прямой д'орайта, без сафека)"
    )
    assert any("asserts(mechaber,issur(achiila,m_moach,d_oraita))" in a for a in atoms), (
        "Явный moach + chalav = d'oraita issur achiila в mechaber (АШ 87:29)"
    )
    # holds_via mode = asserted: mechaber owns the beheima rule that fires via is_moach → food_type beheima
    assert any(
        "holds_via(asserted,issur(achiila,m_moach,d_oraita),mechaber)" in a for a in normalized
    ), "holds_via mode для mechaber+moach должен быть asserted"


def test_moach_vs_usually_has_marrow_distinction(engine):
    """Явный moach → прямой д'орайта; usually_has_marrow кость → сафек д'орайта.

    Два разных пути кодирования (ED-87-7-005):
    - food_part_type(F, moach): моах явно присутствует → беhема → д'орайта
    - usually_has_marrow(B): кость обычно содержит моах → сафек → д'орайта л'хумра
    """
    # Путь 1: явный моах
    facts_explicit = (
        "food(moach_x). food_part_type(moach_x, moach). "
        "food(milk_x). food_type(milk_x, chalav). "
        "mixture(m_ex). contains(m_ex, moach_x). contains(m_ex, milk_x)."
    )
    atoms_ex = _analyze(engine, facts_explicit, "mechaber")
    assert "is_beheima_chalav_mixture(m_ex)" in atoms_ex, "Явный moach: d'oraita через beheima path"
    assert not any("is_marrow_safek_doraita(m_ex)" in a for a in atoms_ex), (
        "Явный moach: is_marrow_safek_doraita не должен срабатывать (это не полая кость)"
    )

    # Путь 2: полая кость с usually_has_marrow
    facts_safek = (
        "food(bone_x). food_type(bone_x, non_basar_behema_part). "
        "food_part_type(bone_x, atzamot). is_hollow_bone(bone_x). usually_has_marrow(bone_x). "
        "food(milk_x2). food_type(milk_x2, chalav). "
        "mixture(m_sk). contains(m_sk, bone_x). contains(m_sk, milk_x2)."
    )
    atoms_sk = _analyze(engine, facts_safek, "mechaber")
    assert "is_marrow_safek_doraita(m_sk)" in atoms_sk, (
        "Полая кость + usually_has_marrow: сафек путь"
    )
    assert "is_beheima_chalav_mixture(m_sk)" not in atoms_sk, (
        "Кость — не beheima: is_beheima_chalav_mixture не срабатывает (не прямой д'орайта)"
    )


# ---------------------------------------------------------------------------
# Test 13 (ED-87-7-005, B.3): Moach наследование — d'oraita во всех мирах
# holds_via/3 verifies propagation mode for each world
# ---------------------------------------------------------------------------


def test_moach_inherits_sefardi_yo(engine):
    """Moach+chalav = d'oraita в mechaber → propagates via Kripke to sefardi_yo."""
    facts = (
        "food(moach_sy). food_part_type(moach_sy, moach). "
        "food(milk_sy). food_type(milk_sy, chalav). "
        "mixture(m_msy). contains(m_msy, moach_sy). contains(m_msy, milk_sy)."
    )
    atoms = _analyze(engine, facts, "sefardi_yo")
    normalized = [a.replace(" ", "") for a in atoms]
    assert any("holds(issur(achiila,m_msy,d_oraita),sefardi_yo)" in a for a in normalized), (
        "Moach d'oraita должен propagate в sefardi_yo через Kripke"
    )
    assert any(
        "holds_via(inherited(mechaber),issur(achiila,m_msy,d_oraita),sefardi_yo)" in a
        for a in normalized
    ), "holds_via mode для sefardi_yo+moach должен быть inherited(mechaber)"


def test_moach_doraita_rema(engine):
    """Явный moach+chalav = d'oraita в rema (rema имеет собственные beheima правила)."""
    facts = (
        "food(moach_rm). food_part_type(moach_rm, moach). "
        "food(milk_rm). food_type(milk_rm, chalav). "
        "mixture(m_rm). contains(m_rm, moach_rm). contains(m_rm, milk_rm)."
    )
    atoms = _analyze(engine, facts, "rema")
    normalized = [a.replace(" ", "") for a in atoms]
    assert any("holds(issur(achiila,m_rm,d_oraita),rema)" in a for a in normalized), (
        "Moach+chalav = d'oraita в rema"
    )
    assert any("holds_via(asserted,issur(achiila,m_rm,d_oraita),rema)" in a for a in normalized), (
        "rema+moach: holds_via должен быть asserted (r_rema_bb_beheima_achiila)"
    )


def test_moach_doraita_ashk_mb(engine):
    """Явный moach+chalav = d'oraita в ashk_mb (ashk_mb имеет собственные beheima правила)."""
    facts = (
        "food(moach_am). food_part_type(moach_am, moach). "
        "food(milk_am). food_type(milk_am, chalav). "
        "mixture(m_am_m). contains(m_am_m, moach_am). contains(m_am_m, milk_am)."
    )
    atoms = _analyze(engine, facts, "ashk_mb")
    normalized = [a.replace(" ", "") for a in atoms]
    assert any("holds(issur(achiila,m_am_m,d_oraita),ashk_mb)" in a for a in normalized), (
        "Moach+chalav = d'oraita в ashk_mb"
    )
    assert any(
        "holds_via(asserted,issur(achiila,m_am_m,d_oraita),ashk_mb)" in a for a in normalized
    ), "ashk_mb+moach: holds_via должен быть asserted (r_mb_bb_beheima_achiila)"


def test_moach_doraita_ashk_ah(engine):
    """Явный moach+chalav = d'oraita в ashk_ah (через multi-parent Kripke: gra/rema/levush)."""
    facts = (
        "food(moach_ah). food_part_type(moach_ah, moach). "
        "food(milk_ah2). food_type(milk_ah2, chalav). "
        "mixture(m_ah_m). contains(m_ah_m, moach_ah). contains(m_ah_m, milk_ah2)."
    )
    atoms = _analyze(engine, facts, "ashk_ah")
    normalized = [a.replace(" ", "") for a in atoms]
    assert any("holds(issur(achiila,m_ah_m,d_oraita),ashk_ah)" in a for a in normalized), (
        "Moach+chalav = d'oraita в ashk_ah (через inherited от gra/rema/levush)"
    )


def test_moach_holds_via_all_worlds(engine):
    """Moach d'oraita в каждом мире — правильный holds_via mode (АШ 87:29).

    mechaber: asserted (own rule r_bb_beheima_achiila, triggered via is_moach→food_type beheima)
    rema: asserted (own rule r_rema_bb_beheima_achiila)
    ashk_mb: asserted (own rule r_mb_bb_beheima_achiila — ashk_mb has beheima rules)
    sefardi_yo: inherited(mechaber) — дочерний мир mechaber
    ashk_ah: inherited(gra) or inherited(rema) — multi-parent world, inherits from endorsed gra
    """
    facts = (
        "food(moach_all). food_part_type(moach_all, moach). "
        "food(milk_all). food_type(milk_all, chalav). "
        "mixture(m_all). contains(m_all, moach_all). contains(m_all, milk_all)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    normalized = [a.replace(" ", "") for a in atoms]

    # mechaber: asserted directly
    assert any(
        "holds_via(asserted,issur(achiila,m_all,d_oraita),mechaber)" in a for a in normalized
    ), "mechaber+moach: holds_via должен быть asserted"

    # rema: asserted directly (has own beheima rules)
    assert any("holds_via(asserted,issur(achiila,m_all,d_oraita),rema)" in a for a in normalized), (
        "rema+moach: holds_via должен быть asserted (rema имеет собственные правила beheima)"
    )

    # ashk_mb: asserted directly (has own beheima rules r_mb_bb_*)
    assert any(
        "holds_via(asserted,issur(achiila,m_all,d_oraita),ashk_mb)" in a for a in normalized
    ), "ashk_mb+moach: holds_via должен быть asserted (ashk_mb имеет собственные правила beheima)"

    # sefardi_yo: inherited from mechaber
    assert any(
        "holds_via(inherited(mechaber),issur(achiila,m_all,d_oraita),sefardi_yo)" in a
        for a in normalized
    ), "sefardi_yo+moach: holds_via должен быть inherited(mechaber)"

    # ashk_ah: holds() via multi-parent inheritance (gra endorses, levush/rema inherit)
    assert any("holds(issur(achiila,m_all,d_oraita),ashk_ah)" in a for a in normalized), (
        "ashk_ah+moach: holds() должен быть present (через Kripke от родительских миров)"
    )


# ---------------------------------------------------------------------------
# Test 14 (Negative): Негативные сценарии для moach и костей
# Соответствуют scenario_neg_moach_87_7.hll и scenario_neg_atzamot_87_7.hll
# ---------------------------------------------------------------------------


def test_neg_moach_atzamot_no_doraita(engine):
    """Atzamot (без explicit moach food_part_type) + chalav = d'rabanan only.

    Кость без food_part_type=moach → is_moach не срабатывает →
    food_type остаётся non_basar_behema_part → только d'rabanan.
    Соответствует scenario_neg_moach_87_7.hll.
    """
    facts = (
        "food(hard_bone_item). food_type(hard_bone_item, non_basar_behema_part). "
        "food_part_type(hard_bone_item, atzamot). "
        "food(milk_neg). food_type(milk_neg, chalav). "
        "mixture(m_neg_moach). contains(m_neg_moach, hard_bone_item). contains(m_neg_moach, milk_neg)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    normalized = [a.replace(" ", "") for a in atoms]
    assert not any("is_moach(hard_bone_item)" in a for a in atoms), (
        "Atzamot без food_part_type=moach: is_moach не должен срабатывать"
    )
    assert not any("is_beheima_chalav_mixture(m_neg_moach)" in a for a in atoms), (
        "Atzamot (не beheima): is_beheima_chalav_mixture не должна срабатывать"
    )
    assert not any(
        "asserts(mechaber,issur(achiila,m_neg_moach,d_oraita))" in a for a in normalized
    ), "Atzamot без moach: d'oraita не должен быть (только d'rabanan)"
    assert any("asserts(mechaber,issur(achiila,m_neg_moach,d_rabanan))" in a for a in normalized), (
        "Atzamot+chalav: d'rabanan должен быть (non_basar_behema_part path)"
    )


def test_neg_atzamot_no_marrow_no_safek_doraita(engine):
    """Кость БЕЗ is_hollow_bone и БЕЗ usually_has_marrow + chalav = d'rabanan only.

    После ED-87-7-006 fix: is_hollow_bone_mixture требует is_hollow_bone(F) маркер.
    Сухая кость (dry_bone_item) без is_hollow_bone → is_hollow_bone_mixture НЕ срабатывает.
    is_marrow_safek_doraita тоже не срабатывает (нет полой кости, нет usually_has_marrow).
    is_non_basar_part_chalav_mixture срабатывает → d'rabanan (базовое правило для костей).
    AH YD 87:29: только полые кости (עצם חלול) входят в hollow-bone reasoning.
    """
    facts = (
        "food(dry_bone_item). food_type(dry_bone_item, non_basar_behema_part). "
        "food_part_type(dry_bone_item, atzamot). "
        "food(milk_atz). food_type(milk_atz, chalav). "
        "mixture(m_neg_atz). contains(m_neg_atz, dry_bone_item). contains(m_neg_atz, milk_atz)."
    )
    atoms = _analyze(engine, facts, "mechaber")
    normalized = [a.replace(" ", "") for a in atoms]
    # Без is_hollow_bone маркера — is_hollow_bone_mixture НЕ срабатывает
    assert "is_hollow_bone_mixture(m_neg_atz)" not in atoms, (
        "Кость без is_hollow_bone маркера: is_hollow_bone_mixture не должна срабатывать"
    )
    # is_marrow_safek_doraita тоже не срабатывает
    assert not any("is_marrow_safek_doraita(m_neg_atz)" in a for a in atoms), (
        "Кость без usually_has_marrow: is_marrow_safek_doraita не должна срабатывать (BeleiYosef §99)"
    )
    assert not any(
        "asserts(mechaber,issur(achiila,m_neg_atz,d_oraita))" in a for a in normalized
    ), "Atzamot без usually_has_marrow: d'oraita не должен быть (только d'rabanan)"
    assert any("asserts(mechaber,issur(achiila,m_neg_atz,d_rabanan))" in a for a in normalized), (
        "Atzamot+chalav: d'rabanan должен быть в любом случае (базовое правило для костей)"
    )


# ---------------------------------------------------------------------------
# Tests 31-33: ED-87-7-006 — requires_shishim_bitul (AH YD 87:29)
# ---------------------------------------------------------------------------


def test_soft_bone_requires_shishim_ashk_ah(engine):
    """ED-87-7-006: Soft bone (bone_texture rakhim) in milk → requires_shishim_bitul in ashk_ah.

    AH YD 87:29: 'ובעצם רך נראה דצריך שישים' — soft bone requires 60x bitul bedieved.
    Issur level remains d'rabanan; only bitul threshold differs.
    """
    facts = (
        "food(soft_bone). food_type(soft_bone, non_basar_behema_part). "
        "food_part_type(soft_bone, atzamot). bone_texture(soft_bone, rakhim). "
        "food(milk_sb). food_type(milk_sb, chalav). "
        "mixture(m_sb). contains(m_sb, soft_bone). contains(m_sb, milk_sb)."
    )
    atoms = _analyze(engine, facts, "ashk_ah")
    normalized = [a.replace(" ", "") for a in atoms]
    assert "mixture_has_soft_bone(m_sb)" in atoms, (
        "mixture_has_soft_bone должна сработать для soft bone (bone_texture rakhim) + chalav"
    )
    assert any("asserts(ashk_ah,requires_shishim_bitul(m_sb))" in a for a in normalized), (
        "АШ 87:29: мягкая кость в молоке требует шишим бедиэвед (requires_shishim_bitul)"
    )
    assert any("asserts(ashk_ah,issur(achiila,m_sb,d_rabanan))" in a for a in normalized), (
        "Мягкая кость остаётся d'rabanan по иссуру (не d'oraita)"
    )
    assert not any("asserts(ashk_ah,issur(achiila,m_sb,d_oraita))" in a for a in normalized), (
        "Мягкая кость: d'oraita не должен быть (только d'rabanan + shishim для битуля)"
    )


def test_hard_bone_no_shishim_ashk_ah(engine):
    """ED-87-7-006: Hard bone (bone_texture kashim) in milk → NO requires_shishim_bitul.

    AH YD 87:29: 'דמשום העצם בלבד אם היא קשה נראה דאין צריך שישים בדיעבד'
    Hard bone alone does NOT require shishim bedieved. D'rabanan issur still applies.
    """
    facts = (
        "food(hard_bone). food_type(hard_bone, non_basar_behema_part). "
        "food_part_type(hard_bone, atzamot). bone_texture(hard_bone, kashim). "
        "food(milk_hb). food_type(milk_hb, chalav). "
        "mixture(m_hb). contains(m_hb, hard_bone). contains(m_hb, milk_hb)."
    )
    atoms = _analyze(engine, facts, "ashk_ah")
    normalized = [a.replace(" ", "") for a in atoms]
    assert not any("mixture_has_soft_bone(m_hb)" in a for a in atoms), (
        "Твёрдая кость (kashim): mixture_has_soft_bone не должна срабатывать"
    )
    assert not any("asserts(ashk_ah,requires_shishim_bitul(m_hb))" in a for a in normalized), (
        "АШ 87:29: твёрдая кость НЕ требует шишим бедиэвед"
    )
    assert any("asserts(ashk_ah,issur(achiila,m_hb,d_rabanan))" in a for a in normalized), (
        "Твёрдая кость: d'rabanan иссур присутствует (даже без shishim)"
    )


def test_no_bone_texture_no_shishim(engine):
    """ED-87-7-006: Bone without bone_texture declaration → no requires_shishim_bitul (CWA).

    CWA: if bone_texture not declared, mixture_has_soft_bone does not fire.
    requires_shishim_bitul is not derived = bitul question left open.
    """
    facts = (
        "food(plain_bone). food_type(plain_bone, non_basar_behema_part). "
        "food_part_type(plain_bone, atzamot). "
        "food(milk_pb). food_type(milk_pb, chalav). "
        "mixture(m_pb). contains(m_pb, plain_bone). contains(m_pb, milk_pb)."
    )
    atoms = _analyze(engine, facts, "ashk_ah")
    normalized = [a.replace(" ", "") for a in atoms]
    assert not any("mixture_has_soft_bone(m_pb)" in a for a in atoms), (
        "Без bone_texture: mixture_has_soft_bone не должна срабатывать (CWA)"
    )
    assert not any("asserts(ashk_ah,requires_shishim_bitul(m_pb))" in a for a in normalized), (
        "Без bone_texture: requires_shishim_bitul не выводится (вопрос битуля открыт)"
    )
    assert any("asserts(ashk_ah,issur(achiila,m_pb,d_rabanan))" in a for a in normalized), (
        "Без bone_texture: d'rabanan иссур всё равно присутствует"
    )
