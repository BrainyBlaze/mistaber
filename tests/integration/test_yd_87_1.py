"""Integration tests for YD 87:1 encoding -- Basar Bechalav Core Prohibition."""

from pathlib import Path

from mistaber.engine import MistaberEngine

ONTOLOGY = Path("mistaber/ontology")


def _engine():
    return MistaberEngine(ONTOLOGY, default_world="base")


# === Positive Tests ===


def test_beheima_chalav_doraita_mechaber():
    """Beheima + chalav + derech_bishul produces d'oraita issur in mechaber."""
    engine = _engine()
    facts = (
        "food(beef). food_type(beef, beheima). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m1). contains(m1, beef). contains(m1, milk). "
        "cooking_method_of(m1, derech_bishul)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert "holds(issur(achiila,m1,d_oraita),mechaber)" in atoms
    assert "holds(issur(bishul,m1,d_oraita),mechaber)" in atoms
    assert "holds(issur(hanaah,m1,d_oraita),mechaber)" in atoms


def test_beheima_chalav_doraita_rema():
    """Beheima + chalav + derech_bishul produces d'oraita issur in rema (agreed)."""
    engine = _engine()
    facts = (
        "food(beef). food_type(beef, beheima). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m1). contains(m1, beef). contains(m1, milk). "
        "cooking_method_of(m1, derech_bishul)."
    )
    result = engine.analyze(facts, world="rema")
    atoms = result.get("atoms", [])
    assert "holds(issur(achiila,m1,d_oraita),rema)" in atoms
    assert "holds(issur(bishul,m1,d_oraita),rema)" in atoms
    assert "holds(issur(hanaah,m1,d_oraita),rema)" in atoms


def test_bb_doraita_classification():
    """bb_doraita(M) derived for beheima+chalav+derech_bishul."""
    engine = _engine()
    facts = (
        "food(beef). food_type(beef, beheima). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m1). contains(m1, beef). contains(m1, milk). "
        "cooking_method_of(m1, derech_bishul)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert "bb_doraita(m1)" in atoms
    assert "is_beheima_chalav_mixture(m1)" in atoms


def test_sheria_derabanan():
    """Beheima + chalav + sheria (soaking) produces d'rabanan issur (bishul+achiila).
    Hanaah is MUTAR per Shach sk2 (YD 87:1:2) — confirmed by encoding fix in this session.
    """
    engine = _engine()
    facts = (
        "food(beef). food_type(beef, beheima). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m2). contains(m2, beef). contains(m2, milk). "
        "cooking_method_of(m2, sheria)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert "holds(issur(achiila,m2,d_rabanan),mechaber)" in atoms
    assert "holds(issur(bishul,m2,d_rabanan),mechaber)" in atoms
    # Hanaah is mutar for non-d'oraita b'b (Shach sk2, Mechaber seif 3, Rema)
    assert "holds(heter(hanaah,m2),mechaber)" in atoms
    # GRA world endorses d'oraita hanaah for sheria (known non-blocking observation);
    # assert only mechaber world holds no issur hanaah
    assert "holds(issur(hanaah,m2,d_rabanan),mechaber)" not in atoms
    assert "holds(issur(hanaah,m2,d_oraita),mechaber)" not in atoms
    assert "bb_derabanan_method(m2)" in atoms


def test_default_no_method_assumes_derech_bishul():
    """No cooking_method_of specified defaults to derech_bishul (d'oraita)."""
    engine = _engine()
    facts = (
        "food(beef). food_type(beef, beheima). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m_def). contains(m_def, beef). contains(m_def, milk)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    assert "is_derech_bishul(m_def)" in atoms, "Default should assume derech_bishul"
    assert "bb_doraita(m_def)" in atoms, "Default should classify as d'oraita"
    assert "holds(issur(achiila,m_def,d_oraita),mechaber)" in atoms


def test_sheria_rema_mutar_hanaah():
    """Rema: beheima + chalav + sheria is mutar b'hanaah (no d'oraita hanaah issur in Rema)."""
    engine = _engine()
    facts = (
        "food(beef). food_type(beef, beheima). "
        "food(milk). food_type(milk, chalav). "
        "mixture(m3). contains(m3, beef). contains(m3, milk). "
        "cooking_method_of(m3, sheria)."
    )
    result = engine.analyze(facts, world="rema")
    atoms = result.get("atoms", [])
    assert "holds(heter(hanaah,m3),rema)" in atoms, "Rema: sheria mixture mutar b'hanaah"
    assert "holds(issur(hanaah,m3,d_oraita),rema)" not in atoms, (
        "Rema should not have d'oraita hanaah issur for sheria mixture"
    )


# === Negative Tests ===


def test_empty_mixture_no_issur():
    """Empty mixture should not trigger any issur."""
    engine = _engine()
    facts = "mixture(m_empty)."
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    issur_atoms = [a for a in atoms if "issur" in a and "m_empty" in a]
    assert len(issur_atoms) == 0, f"Unexpected issur for empty mixture: {issur_atoms}"


def test_single_component_no_issur():
    """Only meat, no milk -- should not trigger basar bechalav."""
    engine = _engine()
    facts = "food(beef). food_type(beef, beheima). mixture(m_single). contains(m_single, beef)."
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    issur_atoms = [a for a in atoms if "issur" in a and "m_single" in a]
    assert len(issur_atoms) == 0, f"Unexpected issur for single component: {issur_atoms}"


def test_only_milk_no_issur():
    """Only milk, no meat -- should not trigger basar bechalav."""
    engine = _engine()
    facts = "food(milk). food_type(milk, chalav). mixture(m_milk). contains(m_milk, milk)."
    result = engine.analyze(facts, world="mechaber")
    atoms = result.get("atoms", [])
    issur_atoms = [a for a in atoms if "issur" in a and "m_milk" in a]
    assert len(issur_atoms) == 0, f"Unexpected issur for milk-only: {issur_atoms}"
