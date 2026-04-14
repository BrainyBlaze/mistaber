"""Integration tests for YD 87:2 scope-expansion encoding.

SA YD 87:2 widens the semantic scope of the Torah terms 'גדי' and 'חלב אמו':
  (s1) 'גדי' is not species-specific — ANY kosher beheima category counts.
  (s2) 'חלב אמו' is not source-specific — ANY chalav counts, regardless of
       whether it comes from the mother animal or a different source.
  (s3) This widening is justified by the hermeneutic principle
       'דבר הכתוב בהווה' (the verse speaks of the common case).

Because the widening is semantic (category-level), not species-level, the
test facts deliberately use ONLY category information — `food_type(X, beheima)`
and `food_type(X, chalav)` — with no species tags and no mother-relation.
That is exactly what 87:2 says is sufficient for d_oraita BB.
"""
from pathlib import Path

from mistaber.engine import MistaberEngine

ONTOLOGY = Path("mistaber/ontology")


def _atoms(result):
    return [str(a) for a in result.get("atoms", [])]


# ---------------------------------------------------------------------------
# Part 1 — Scope-expansion declarative facts from seif_2.hll
# ---------------------------------------------------------------------------

def test_beheima_species_enum_populated():
    """s1 formal side: the three species that 'גדי' is expanded to."""
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    species = sorted({r["X"] for r in engine.query("is_beheima_species(X)")})
    assert species == ["cow", "goat", "sheep"], (
        f"Torah expansion of גדי must enumerate cow/sheep/goat; got {species}"
    )


def test_d_oraita_basar_scope_is_beheima_category_only():
    """s1 boundary: only the `beheima` *category* is inside d_oraita BB scope."""
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    scope = sorted({r["X"] for r in engine.query("bb_d_oraita_basar_scope(X)")})
    assert scope == ["beheima"]


def test_d_oraita_excludes_chaya_of_dag():
    """s1 boundary: chaya/of/dag are explicitly OUTSIDE 87:2's d_oraita scope."""
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    excluded = sorted({r["X"] for r in engine.query("bb_d_oraita_excludes(X)")})
    assert excluded == ["chaya", "dag", "of"]


def test_chalav_source_unrestricted():
    """s2: chalav is not mother-specific / not source-specific."""
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    result = engine.query("chalav_source_unrestricted(X)")
    assert any(r["X"] == "chalav" for r in result)


def test_hermeneutic_principle_dibber_bahoveh():
    """s3: the widening of s1/s2 is tagged with the derivation principle."""
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    hp = engine.query("hermeneutic_principle_applied(R, P)")
    assert len(hp) == 1
    assert hp[0]["R"] == "r_yd87_2_scope_expansion"
    assert hp[0]["P"] == "dibber_hakatuv_bahoveh"


def test_provenance_chain_reaches_torah_and_sa():
    """Full chain: Torah → Mishnah → Gemara 113b/114a → Rambam → SA."""
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    sources = engine.query("scope_expansion_source(r_yd87_2_scope_expansion, S)")
    assert len(sources) == 9, f"expected 9 sources, got {len(sources)}"
    raw = [str(r["S"]) for r in sources]
    assert any("torah" in s for s in raw), "chain must include Torah"
    assert any("sa(" in s for s in raw), "chain must include SA"
    assert any("chullin:113b" in s for s in raw), "chain must cite Chullin 113b"
    assert any("chullin:114a" in s for s in raw), "chain must cite Chullin 114a"


# ---------------------------------------------------------------------------
# Part 2 — Integration: category-only facts trigger d_oraita BB in mechaber
# ---------------------------------------------------------------------------

def test_pos_category_beheima_plus_category_chalav_triggers_d_oraita():
    """POS: food_type(X, beheima) + food_type(Y, chalav) → d_oraita BB in mechaber.

    Deliberately uses neutral identifiers (`basar_item`, `chalav_item`) and
    only category-level typing — no species, no mother-relation. This is the
    exact scenario 87:2 widens to d_oraita.
    """
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    facts = (
        "food(basar_item). food_type(basar_item, beheima). "
        "food(chalav_item). food_type(chalav_item, chalav). "
        "mixture(m1). contains(m1, basar_item). contains(m1, chalav_item)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = _atoms(result)
    assert any("is_beheima_chalav_mixture(m1)" in a for a in atoms)
    assert any("basar_chalav_madrega(m1,d_oraita)" in a for a in atoms)
    for action in ("achiila", "bishul", "hanaah"):
        needle = f"asserts(mechaber,issur({action},m1,d_oraita))"
        assert any(needle in a for a in atoms), f"missing {needle}"


def test_s2_parity_mother_milk_vs_other_milk_indistinguishable():
    """s2 parity: two mixtures — one with a 'shared source' pairing
    (basar_a + chalav_a), one with 'other milk' (basar_b + chalav_c) —
    must both derive d_oraita BB identically. 87:2 asserts no mother-relation
    requirement, so the rules must treat them the same.
    """
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    facts = (
        # Scenario A: 'mother's milk' conceptually (same conceptual source)
        "food(basar_a). food_type(basar_a, beheima). "
        "food(chalav_a). food_type(chalav_a, chalav). "
        "mixture(m_mother). contains(m_mother, basar_a). contains(m_mother, chalav_a). "
        # Scenario B: 'other milk' conceptually (different conceptual source)
        "food(basar_b). food_type(basar_b, beheima). "
        "food(chalav_c). food_type(chalav_c, chalav). "
        "mixture(m_other). contains(m_other, basar_b). contains(m_other, chalav_c)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = _atoms(result)

    for mix in ("m_mother", "m_other"):
        assert any(f"is_beheima_chalav_mixture({mix})" in a for a in atoms), (
            f"{mix} must be d_oraita BB — 87:2 says mother-relation is irrelevant"
        )
        assert any(f"basar_chalav_madrega({mix},d_oraita)" in a for a in atoms)
        for action in ("achiila", "bishul", "hanaah"):
            needle = f"asserts(mechaber,issur({action},{mix},d_oraita))"
            assert any(needle in a for a in atoms), (
                f"parity broken — {mix} missing {needle}"
            )


def test_s1_boundary_chaya_category_not_d_oraita_bb():
    """Boundary s1: food_type(X, chaya) + chalav → NOT d_oraita BB
    (per 87:2 exclusion; handled d_rabanan in 87:3)."""
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    facts = (
        "food(basar_item). food_type(basar_item, chaya). "
        "food(chalav_item). food_type(chalav_item, chalav). "
        "mixture(m2). contains(m2, basar_item). contains(m2, chalav_item)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = _atoms(result)
    assert not any("is_beheima_chalav_mixture(m2)" in a for a in atoms)
    assert any("is_chaya_chalav_mixture(m2)" in a for a in atoms)
    assert not any("basar_chalav_madrega(m2,d_oraita)" in a for a in atoms)


def test_s1_boundary_of_category_not_d_oraita_bb():
    """Boundary s1: food_type(X, of) + chalav → NOT d_oraita BB."""
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    facts = (
        "food(basar_item). food_type(basar_item, of). "
        "food(chalav_item). food_type(chalav_item, chalav). "
        "mixture(m3). contains(m3, basar_item). contains(m3, chalav_item)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = _atoms(result)
    assert not any("is_beheima_chalav_mixture(m3)" in a for a in atoms)
    assert any("is_of_chalav_mixture(m3)" in a for a in atoms)
    assert not any("basar_chalav_madrega(m3,d_oraita)" in a for a in atoms)


def test_s1_boundary_dag_category_not_d_oraita_bb():
    """Boundary s1: food_type(X, dag) + chalav → NOT d_oraita BB
    (further disputed in 87:3: Mechaber sakana, Rema mutar)."""
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    facts = (
        "food(basar_item). food_type(basar_item, dag). "
        "food(chalav_item). food_type(chalav_item, chalav). "
        "mixture(m4). contains(m4, basar_item). contains(m4, chalav_item)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = _atoms(result)
    assert not any("is_beheima_chalav_mixture(m4)" in a for a in atoms)
    assert any("is_dag_chalav_mixture(m4)" in a for a in atoms)
    assert not any("basar_chalav_madrega(m4,d_oraita)" in a for a in atoms)


def test_derivation_trace_beheima_category_issur():
    """xclingo trace on a purely category-level beheima+chalav mixture."""
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    facts = (
        "food(basar_item). food_type(basar_item, beheima). "
        "food(chalav_item). food_type(chalav_item, chalav). "
        "mixture(m). contains(m, basar_item). contains(m, chalav_item)."
    )
    result = engine.explain(
        "asserts(mechaber, issur(achiila, m, d_oraita))",
        world="mechaber",
        additional_facts=facts,
    )
    assert result is not None
    assert result.get("derivation") or result.get("tree") or result.get("raw_output")


# ---------------------------------------------------------------------------
# Part 3 — Meta-consistency between seif_2 metadata and yd_87/base.hll behavior
#
# NOTE: Per ED-87-2-001 (and user-approved option A during review of Phase 3),
# seif_2.hll is a pure *metadata* layer. The d_oraita classification lives in
# yd_87/base.hll (written in seif 1), and those rules do NOT reference any
# predicate introduced by seif_2.hll. The tests below therefore do NOT prove
# that seif_2.hll *drives* any derivation — they would pass even if seif_2
# were deleted. What they DO prove is that the metadata in seif_2 (declared
# scope + declared exclusions) is internally CONSISTENT with how base.hll
# actually classifies mixtures. If some future edit of base.hll drifts away
# from 87:2's declared scope, these tests will fail and surface the drift.
# ---------------------------------------------------------------------------

def _mk_mixture_facts(mix_id: str, basar_category: str):
    """Return ASP facts for a mixture with one basar-of-category + one chalav."""
    basar_id = f"basar_{mix_id}"
    chalav_id = f"chalav_{mix_id}"
    return (
        f"food({basar_id}). food_type({basar_id}, {basar_category}). "
        f"food({chalav_id}). food_type({chalav_id}, chalav). "
        f"mixture({mix_id}). contains({mix_id}, {basar_id}). "
        f"contains({mix_id}, {chalav_id})."
    )


def test_consistency_declared_basar_scope_is_classified_d_oraita_by_base_hll():
    """For every category that seif_2.hll declares in bb_d_oraita_basar_scope,
    yd_87/base.hll must actually classify (basar_of_that_category + chalav) as
    is_beheima_chalav_mixture with madrega d_oraita. This is a consistency
    check — it ensures seif_2's metadata isn't lying about base.hll.
    """
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    declared_in_scope = sorted({r["X"] for r in engine.query("bb_d_oraita_basar_scope(X)")})
    assert declared_in_scope, "seif_2 must declare at least one in-scope category"

    for idx, category in enumerate(declared_in_scope):
        mix_id = f"m_consistent_{idx}"
        facts = _mk_mixture_facts(mix_id, category)
        result = engine.analyze(facts, world="mechaber")
        atoms = [str(a) for a in result.get("atoms", [])]

        assert any(f"is_beheima_chalav_mixture({mix_id})" in a for a in atoms), (
            f"INCONSISTENCY: seif_2 declares bb_d_oraita_basar_scope({category}) "
            f"but base.hll does NOT classify a {category}+chalav mixture as "
            f"is_beheima_chalav_mixture."
        )
        assert any(f"basar_chalav_madrega({mix_id},d_oraita)" in a for a in atoms), (
            f"INCONSISTENCY: {category} is in-scope per seif_2, but base.hll "
            f"does not assign d_oraita madrega to {category}+chalav."
        )


def test_consistency_declared_exclusions_are_not_classified_d_oraita_by_base_hll():
    """For every category that seif_2.hll declares in bb_d_oraita_excludes,
    yd_87/base.hll must NOT classify (basar_of_that_category + chalav) as
    is_beheima_chalav_mixture and must NOT assign d_oraita madrega. This
    ensures seif_2's documented boundary matches base.hll's actual boundary.
    """
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    declared_excluded = sorted({r["X"] for r in engine.query("bb_d_oraita_excludes(X)")})
    assert declared_excluded, "seif_2 must declare at least one excluded category"

    for idx, category in enumerate(declared_excluded):
        mix_id = f"m_excluded_{idx}"
        facts = _mk_mixture_facts(mix_id, category)
        result = engine.analyze(facts, world="mechaber")
        atoms = [str(a) for a in result.get("atoms", [])]

        assert not any(f"is_beheima_chalav_mixture({mix_id})" in a for a in atoms), (
            f"INCONSISTENCY: seif_2 declares bb_d_oraita_excludes({category}) "
            f"but base.hll DOES classify a {category}+chalav mixture as "
            f"is_beheima_chalav_mixture."
        )
        assert not any(f"basar_chalav_madrega({mix_id},d_oraita)" in a for a in atoms), (
            f"INCONSISTENCY: {category} is excluded per seif_2, but base.hll "
            f"still assigns d_oraita madrega to {category}+chalav."
        )


def test_consistency_no_category_is_both_in_scope_and_excluded():
    """Internal sanity: no food_category appears in BOTH bb_d_oraita_basar_scope
    AND bb_d_oraita_excludes. Prevents self-contradictory metadata."""
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    in_scope = {r["X"] for r in engine.query("bb_d_oraita_basar_scope(X)")}
    excluded = {r["X"] for r in engine.query("bb_d_oraita_excludes(X)")}
    overlap = in_scope & excluded
    assert not overlap, f"seif_2 inconsistency: {overlap} in both scope and excludes"
