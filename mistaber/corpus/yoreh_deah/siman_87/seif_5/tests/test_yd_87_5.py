"""
Tests for SA Yoreh De'ah 87:5 — Eggs found in slaughtered poultry, status with dairy.

Three rules:
  R1: Complete egg (white+yolk) + dairy = MUTAR, even if embedded in sinews.
  R2: Yolk-only egg + dairy = ASSUR (d'rabanan; achiila only — bishul remains permitted).
  R3: Yolk-only egg eaten alone → dairy permitted immediately afterward.

Encoding decisions: ED-87-5-001 through ED-87-5-004.
"""

from pathlib import Path

import pytest

from mistaber.engine import MistaberEngine

ONTOLOGY = Path("mistaber/ontology")


@pytest.fixture(scope="module")
def engine():
    return MistaberEngine(ONTOLOGY, default_world="base")


# ---------------------------------------------------------------------------
# R1: Complete egg (white + yolk) with dairy = MUTAR
# ---------------------------------------------------------------------------


def test_r1_gmurah_egg_mutar_with_dairy(engine):
    """SA 87:5: Complete egg (chalbon+chalmon) with dairy is mutar in mechaber world."""
    facts = (
        "is_beitza_of(beitza_g). "
        "egg_has_white(beitza_g). egg_has_yolk(beitza_g). "
        "food(cow_milk). food_type(cow_milk, chalav). "
        "mixture(m1). contains(m1, beitza_g). contains(m1, cow_milk)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert any("gmurah(beitza_g)" in a for a in atoms), "Complete egg (white+yolk) should be gmurah"
    assert any("is_gmurah_egg_mixture(m1)" in a for a in atoms), (
        "Mixture of gmurah egg + dairy should be detected"
    )
    assert any("heter(achiila,m1)" in a for a in atoms), (
        "Mechaber should permit eating gmurah egg with dairy (R1)"
    )
    assert not any("issur(achiila,m1" in a for a in atoms), (
        "No issur should apply to gmurah egg + dairy mixture"
    )


def test_r1_embedded_gmurah_still_mutar(engine):
    """SA 87:5: Embedding in sinews does NOT change the gmurah ruling — still mutar."""
    facts = (
        "is_beitza_of(beitza_emb). "
        "egg_has_white(beitza_emb). egg_has_yolk(beitza_emb). "
        "is_embedded_beitza(beitza_emb). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m2). contains(m2, beitza_emb). contains(m2, milk)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert any("gmurah(beitza_emb)" in a for a in atoms), "Embedded complete egg is still gmurah"
    assert any("heter(achiila,m2)" in a for a in atoms), (
        "Embedded gmurah egg with dairy should still be mutar (SA: 'af al pi shhi meurah')"
    )


def test_r1_no_basar_qualifies_for_gmurah(engine):
    """Complete egg should NOT receive beitza_qualifies_as_basar."""
    facts = "is_beitza_of(beitza_full). egg_has_white(beitza_full). egg_has_yolk(beitza_full). "
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert not any("beitza_qualifies_as_basar(beitza_full)" in a for a in atoms), (
        "Complete egg should NOT receive the qualifier predicate"
    )


# ---------------------------------------------------------------------------
# R2: Yolk-only egg + dairy = ASSUR (d'rabanan)
# ---------------------------------------------------------------------------


def test_r2_yolk_only_egg_assur_with_dairy(engine):
    """SA 87:5: Yolk-only egg (no white) + dairy = assur d'rabanan in mechaber."""
    facts = (
        "is_beitza_of(beitza_y). "
        "egg_has_yolk(beitza_y). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m3). contains(m3, beitza_y). contains(m3, milk)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert not any("gmurah(beitza_y)" in a for a in atoms), "Yolk-only egg should NOT be gmurah"
    assert any("beitza_qualifies_as_basar(beitza_y)" in a for a in atoms), (
        "Yolk-only egg should receive qualifier predicate"
    )
    assert any("is_yolk_only_egg_mixture(m3)" in a for a in atoms), (
        "Mixture of yolk-only egg + dairy should be detected"
    )
    assert any("issur(achiila,m3,d_rabanan)" in a for a in atoms), (
        "Mechaber should forbid eating yolk-only egg with dairy (R2)"
    )


def test_r2_madrega_is_d_rabanan_not_d_oraita(engine):
    """Prohibition for yolk-only egg + dairy must be d_rabanan, never d_oraita."""
    facts = (
        "is_beitza_of(beitza_y2). "
        "egg_has_yolk(beitza_y2). "
        "food(cheese). food_type(cheese, chalav). "
        "mixture(m4). contains(m4, beitza_y2). contains(m4, cheese)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert not any("issur(achiila,m4,d_oraita)" in a for a in atoms), (
        "Yolk-only egg + dairy prohibition must be d_rabanan, not d_oraita"
    )
    assert any("issur(achiila,m4,d_rabanan)" in a for a in atoms), (
        "Prohibition should appear at d_rabanan level"
    )


# ---------------------------------------------------------------------------
# R3: Yolk-only egg eaten alone → dairy permitted afterward
# ---------------------------------------------------------------------------


def test_r3_after_eating_alone_dairy_permitted(engine):
    """SA 87:5: Yolk-only egg eaten alone creates no meat-meal restriction."""
    facts = (
        "is_beitza_of(beitza_alone). egg_has_yolk(beitza_alone). eaten_beitza_alone(beitza_alone)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert any("no_basar_waiting_restriction(beitza_alone)" in a for a in atoms), (
        "Yolk-only egg eaten alone should derive no_basar_waiting_restriction"
    )
    assert any("heter(achiila,beitza_alone)" in a for a in atoms), (
        "Mechaber: dairy permitted after eating yolk-only egg alone (R3)"
    )


def test_r3_not_triggered_without_eaten_alone(engine):
    """no_basar_waiting_restriction should NOT fire if eaten_beitza_alone is absent."""
    facts = (
        "is_beitza_of(beitza_y3). egg_has_yolk(beitza_y3). "
        # eaten_beitza_alone NOT asserted
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert not any("no_basar_waiting_restriction(beitza_y3)" in a for a in atoms), (
        "no_basar_waiting_restriction should not fire without eaten_beitza_alone"
    )


# ---------------------------------------------------------------------------
# Boundary: egg without yolk at all
# ---------------------------------------------------------------------------


def test_egg_without_yolk_also_not_gmurah(engine):
    """An egg without even yolk is not gmurah and gets the qualifier predicate."""
    facts = (
        "is_beitza_of(undeveloped_egg). "
        # neither egg_has_white nor egg_has_yolk
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert not any("gmurah(undeveloped_egg)" in a for a in atoms)
    assert any("beitza_qualifies_as_basar(undeveloped_egg)" in a for a in atoms), (
        "Undeveloped egg (no yolk, no white) also treated as basar"
    )


# ---------------------------------------------------------------------------
# Derivation trace (engine.explain)
# ---------------------------------------------------------------------------


def test_r2_issur_derivation_trace(engine):
    """engine.explain() for R2 issur should return a non-empty derivation tree."""
    facts = (
        "is_beitza_of(beitza_exp). "
        "egg_has_yolk(beitza_exp). "
        "food(milk_exp). food_type(milk_exp, chalav). "
        "mixture(m_exp). contains(m_exp, beitza_exp). contains(m_exp, milk_exp)."
    )
    result = engine.explain(
        "asserts(mechaber,issur(achiila,m_exp,d_rabanan))",
        world="mechaber",
        additional_facts=facts,
    )
    assert result is not None, "explain() should return a result"
    derivation = result.get("derivation") or result.get("tree") or result.get("raw_output")
    assert derivation, "Derivation tree must be non-empty for R2 issur atom"
