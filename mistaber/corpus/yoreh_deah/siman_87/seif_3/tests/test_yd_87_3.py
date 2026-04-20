"""Integration tests for YD 87:3 encoding.

Test philosophy:
  - Assertions use `holds/2` (semantic result via Kripke accessibility),
    not `asserts/2` (raw rule-firing). `holds/2` is what downstream
    queries and `engine.ask()` consume.
  - Every negative test has a POSITIVE CONTROL that confirms the relevant
    predicate signature is active in the engine's output. Without a control,
    a negative check trivially passes if the predicate is misspelled,
    renamed, or filtered out entirely.
  - Scenario facts (food, mixture, contains) are injected via analyze();
    structural rules live in the ontology itself.
"""

from pathlib import Path

import pytest

from mistaber.engine import MistaberEngine

_here = Path(__file__).resolve()
ONTOLOGY = (
    next(p for p in [_here, *_here.parents] if (p / "pyproject.toml").exists())
    / "mistaber"
    / "ontology"
)


@pytest.fixture(scope="module")
def engine():
    return MistaberEngine(ONTOLOGY, default_world="base")


TAXONOMY = (
    "food(beef). is_food(beef). food_type(beef,beheima). food_cat(beef,beheima). kashrut_status(beef,tahor). "
    "food(chicken). is_food(chicken). food_type(chicken,of). food_cat(chicken,of). kashrut_status(chicken,tahor). "
    "food(venison). is_food(venison). food_type(venison,chaya). food_cat(venison,chaya). kashrut_status(venison,tahor). "
    "food(salmon). is_food(salmon). food_type(salmon,dag). food_cat(salmon,dag). kashrut_status(salmon,tahor). "
    "food(locust). is_food(locust). food_type(locust,chagav). food_cat(locust,chagav). kashrut_status(locust,tahor). chagav_type(locust). "
    "food(cow_milk). is_food(cow_milk). food_type(cow_milk,chalav). food_cat(cow_milk,chalav). kashrut_status(cow_milk,tahor). "
    "food(camel_milk). is_food(camel_milk). food_type(camel_milk,chalav). food_cat(camel_milk,chalav). kashrut_status(camel_milk,tamei). "
    "food(almond_milk). is_food(almond_milk). food_type(almond_milk,parve). food_cat(almond_milk,parve). is_chalav_substitute(almond_milk). "
)


def _atoms(engine, scenario, world):
    r = engine.analyze(scenario, world=world)
    return [str(a).replace(" ", "") for a in r.get("atoms", [])]


def _holds_in(atoms, world):
    """Return atoms of form holds(_, <world>) — used as POSITIVE CONTROL
    to prove the holds/2 signature is active in this world's output."""
    suffix = f",{world})"
    return [a for a in atoms if a.startswith("holds(") and a.endswith(suffix)]


def _asserts_in(atoms, world):
    """Return atoms of form asserts(<world>, _) — used as POSITIVE CONTROL
    to prove the asserts/2 signature is active for this world."""
    prefix = f"asserts({world},"
    return [a for a in atoms if a.startswith(prefix)]


# ----------------------------------------------------------------------------
# Canonical d'oraita (beheima + chalav)
# ----------------------------------------------------------------------------


def test_beheima_chalav_holds_doraita_in_mechaber(engine):
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m1). is_mixture(m1). contains(m1,beef). contains(m1,cow_milk).",
        "mechaber",
    )
    assert _holds_in(atoms, "mechaber"), "holds/2 signature must be active for world=mechaber"
    assert "holds(issur(achiila,m1,d_oraita),mechaber)" in atoms
    assert "holds(issur(bishul,m1,d_oraita),mechaber)" in atoms
    assert "holds(issur(hanaah,m1,d_oraita),mechaber)" in atoms


def test_beheima_chalav_holds_doraita_in_rema(engine):
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m1). is_mixture(m1). contains(m1,beef). contains(m1,cow_milk).",
        "rema",
    )
    assert _holds_in(atoms, "rema"), "holds/2 signature must be active for world=rema"
    assert "holds(issur(achiila,m1,d_oraita),rema)" in atoms


# ----------------------------------------------------------------------------
# Dag + chalav: fully mutar (Taz 87:3 textual correction)
# ----------------------------------------------------------------------------


def test_dag_chalav_holds_full_heter_mechaber(engine):
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m2). is_mixture(m2). contains(m2,salmon). contains(m2,cow_milk).",
        "mechaber",
    )
    assert _holds_in(atoms, "mechaber")
    assert "holds(heter(bishul,m2),mechaber)" in atoms
    assert "holds(heter(achiila,m2),mechaber)" in atoms
    assert "holds(heter(hanaah,m2),mechaber)" in atoms


def test_dag_chalav_no_sakana_in_any_canonical_world(engine):
    """Regression: the erroneous r_bb_dag_sakana rule must stay removed.

    Positive control: confirm heter(_, m2) holds in mechaber. If the heter
    predicate signature itself changed, this test would otherwise pass vacuously.
    """
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m2). is_mixture(m2). contains(m2,salmon). contains(m2,cow_milk).",
        "mechaber",
    )
    # POSITIVE CONTROL: heter(_, m2) must hold somewhere
    assert any("holds(heter(" in a and ",m2)" in a for a in atoms), (
        "heter/2 not emitted at all -- negative check cannot discriminate"
    )
    # ACTUAL NEGATIVE: no sakana should hold for m2 in mechaber
    assert "holds(sakana(m2),mechaber)" not in atoms
    assert "holds(issur(achiila,m2,sakana),mechaber)" not in atoms

    atoms_rema = _atoms(
        engine,
        TAXONOMY + "mixture(m2). is_mixture(m2). contains(m2,salmon). contains(m2,cow_milk).",
        "rema",
    )
    assert "holds(sakana(m2),rema)" not in atoms_rema


# ----------------------------------------------------------------------------
# Chagav + chalav — parallel to dag (Mishna Chullin 103b)
# ----------------------------------------------------------------------------


def test_chagav_chalav_holds_heter(engine):
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m6). is_mixture(m6). contains(m6,locust). contains(m6,cow_milk).",
        "mechaber",
    )
    assert _holds_in(atoms, "mechaber")
    # Helper predicate fires
    assert "is_chagav_chalav_mixture(m6)" in atoms
    # Semantic result via holds/2
    assert "holds(heter(bishul,m6),mechaber)" in atoms
    assert "holds(heter(achiila,m6),mechaber)" in atoms


# ----------------------------------------------------------------------------
# Tamei-tahor cross mixture: heter bishul/hanaah, no BB d'rabbanan layer
# ----------------------------------------------------------------------------


def test_tamei_tahor_cross_detected(engine):
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m3). is_mixture(m3). contains(m3,beef). contains(m3,camel_milk).",
        "mechaber",
    )
    assert "is_tamei_tahor_cross_mixture(m3)" in atoms


def test_tamei_tahor_holds_heter_in_mechaber(engine):
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m3). is_mixture(m3). contains(m3,beef). contains(m3,camel_milk).",
        "mechaber",
    )
    assert _holds_in(atoms, "mechaber")
    assert "holds(heter(bishul,m3),mechaber)" in atoms
    assert "holds(heter(hanaah,m3),mechaber)" in atoms


def test_tamei_tahor_no_drabbanan_bb_in_mechaber(engine):
    """Regression: Shach 87:3:1 rejects Bach's d'rabbanan BB claim.

    Positive control: confirm issur/3 holds for OTHER mixtures in mechaber
    (e.g. beheima+chalav scenario in a separate mixture), so we know the
    signature is emitted.
    """
    scenario = (
        TAXONOMY
        + "mixture(m3). is_mixture(m3). contains(m3,beef). contains(m3,camel_milk). "
        + "mixture(m_ctrl). is_mixture(m_ctrl). contains(m_ctrl,beef). contains(m_ctrl,cow_milk)."
    )
    atoms = _atoms(engine, scenario, "mechaber")
    # POSITIVE CONTROL: issur(_, m_ctrl, _) must hold (m_ctrl is beheima+chalav → d'oraita)
    assert "holds(issur(achiila,m_ctrl,d_oraita),mechaber)" in atoms, (
        "issur/3 not emitted for control mixture -- negative check cannot discriminate"
    )
    # ACTUAL NEGATIVE: no d_rabbanan BB issur for tamei+tahor cross mixture
    assert "holds(issur(achiila,m3,d_rabanan),mechaber)" not in atoms


def test_tamei_tahor_bach_world_holds_drabbanan_bb(engine):
    """Bach world DOES add d'rabbanan BB layer for tamei+tahor."""
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m3). is_mixture(m3). contains(m3,beef). contains(m3,camel_milk).",
        "bach",
    )
    assert _holds_in(atoms, "bach")
    assert "holds(issur(achiila,m3,d_rabanan),bach)" in atoms


# ----------------------------------------------------------------------------
# Bach world: world nature + inheritance + opt-in semantics
# ----------------------------------------------------------------------------


def test_bach_world_declared(engine):
    worlds = engine.query("world(W)")
    world_names = {str(w["W"]) for w in worlds}
    assert "bach" in world_names


def test_bach_inherits_beheima_doraita_from_mechaber(engine):
    """Bach world inherits mechaber's beheima+chalav d'oraita (via Kripke accessibility)."""
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m1). is_mixture(m1). contains(m1,beef). contains(m1,cow_milk).",
        "bach",
    )
    assert _holds_in(atoms, "bach")
    assert "holds(issur(achiila,m1,d_oraita),bach)" in atoms


# ----------------------------------------------------------------------------
# Rema almond-milk rules (maras-ayin as warning atom)
# ----------------------------------------------------------------------------


def test_rema_beheima_almond_holds_heter(engine):
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m4). is_mixture(m4). contains(m4,beef). contains(m4,almond_milk).",
        "rema",
    )
    assert "is_beheima_substitute_mixture(m4)" in atoms
    assert _holds_in(atoms, "rema")
    assert "holds(heter(bishul,m4),rema)" in atoms
    assert "holds(heter(hanaah,m4),rema)" in atoms


def test_rema_beheima_almond_requires_maras_ayin_marker(engine):
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m4). is_mixture(m4). contains(m4,beef). contains(m4,almond_milk).",
        "rema",
    )
    # Warning atom emitted via asserts (warning-atom semantics, not constraint)
    assert "holds(requires_maras_ayin_marker(m4,beheima),rema)" in atoms


def test_rema_of_almond_holds_heter_no_marker(engine):
    """Positive control: confirm maras_ayin_marker signature is active for
    world=rema (for m4 beheima case). Then verify it is NOT emitted for m5 (of)."""
    scenario = (
        TAXONOMY
        + "mixture(m4). is_mixture(m4). contains(m4,beef). contains(m4,almond_milk). "
        + "mixture(m5). is_mixture(m5). contains(m5,chicken). contains(m5,almond_milk)."
    )
    atoms = _atoms(engine, scenario, "rema")
    # POSITIVE CONTROL: maras_ayin_marker signature must be active (via m4 beheima)
    assert "holds(requires_maras_ayin_marker(m4,beheima),rema)" in atoms, (
        "requires_maras_ayin_marker/2 not emitted at all -- negative check cannot discriminate"
    )
    # Positive: of + almond → heter
    assert "is_of_substitute_mixture(m5)" in atoms
    assert "holds(heter(bishul,m5),rema)" in atoms
    # ACTUAL NEGATIVE: no maras_ayin marker for m5 (poultry case)
    assert not any("holds(requires_maras_ayin_marker(m5" in a for a in atoms)


# ----------------------------------------------------------------------------
# Minhag world: chumra semantics and canonical isolation
# ----------------------------------------------------------------------------


def test_minhag_world_declared(engine):
    worlds = engine.query("world(W)")
    world_names = {str(w["W"]) for w in worlds}
    assert "minhag_ashk_fish_dairy" in world_names


def test_minhag_world_holds_chumra_for_fish_dairy(engine):
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m8). is_mixture(m8). contains(m8,salmon). contains(m8,cow_milk).",
        "minhag_ashk_fish_dairy",
    )
    assert _holds_in(atoms, "minhag_ashk_fish_dairy")
    assert "holds(chumra(achiila,m8,minhag_maris),minhag_ashk_fish_dairy)" in atoms
    assert "holds(chumra(bishul,m8,minhag_maris),minhag_ashk_fish_dairy)" in atoms


def test_minhag_chumra_not_visible_in_mechaber(engine):
    """Regression: minhag chumra MUST NOT leak into canonical mechaber via holds/2.

    Positive control: confirm some holds/2 IS produced in mechaber world,
    so the absence-check is meaningful.
    """
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m8). is_mixture(m8). contains(m8,salmon). contains(m8,cow_milk).",
        "mechaber",
    )
    # POSITIVE CONTROL: holds/2 signature must be active in mechaber for this scenario
    assert any(a.startswith("holds(heter(") and a.endswith(",mechaber)") for a in atoms), (
        "holds(heter, mechaber) not emitted for fish+dairy scenario -- isolation test cannot discriminate"
    )
    # ACTUAL NEGATIVE: no chumra/3 in mechaber for m8
    assert not any("holds(chumra(" in a and ",m8," in a and ",mechaber)" in a for a in atoms), (
        "minhag chumra leaked into canonical mechaber world"
    )


def test_minhag_chumra_not_visible_in_rema(engine):
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m8). is_mixture(m8). contains(m8,salmon). contains(m8,cow_milk).",
        "rema",
    )
    assert any(a.startswith("holds(heter(") and a.endswith(",rema)") for a in atoms), (
        "holds(heter, rema) not emitted -- isolation test cannot discriminate"
    )
    assert not any("holds(chumra(" in a and ",m8," in a and ",rema)" in a for a in atoms)


def test_minhag_inherits_mechaber_beheima_doraita(engine):
    """Minhag world inherits d'oraita ruling for beheima+chalav from mechaber."""
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m1). is_mixture(m1). contains(m1,beef). contains(m1,cow_milk).",
        "minhag_ashk_fish_dairy",
    )
    assert _holds_in(atoms, "minhag_ashk_fish_dairy")
    assert "holds(issur(achiila,m1,d_oraita),minhag_ashk_fish_dairy)" in atoms


def test_minhag_epistemic_provenance_historical_basis(engine):
    """Meta-facts: historical_basis entries present for fish_dairy_avoidance topic."""
    rows = engine.query("historical_basis(minhag_ashk_fish_dairy, T, S)")
    assert len(rows) >= 3, f"Expected >= 3 historical_basis entries, got {len(rows)}"
    topics = {str(r["T"]) for r in rows}
    assert "fish_dairy_avoidance" in topics
    sources = {str(r["S"]) for r in rows}
    assert any("beit_yosef" in s for s in sources)
    assert any("chochmas_adam" in s for s in sources)
    assert any("kaf_hachayim" in s for s in sources)


def test_minhag_epistemic_provenance_disputed_basis(engine):
    """Meta-facts: disputed_basis entries record Taz's scribal_error thesis."""
    rows = engine.query("disputed_basis(fish_dairy_avoidance, S, R)")
    assert len(rows) >= 2
    # Taz must appear as disputer with scribal_error reason
    match = [(str(r["S"]), str(r["R"])) for r in rows]
    assert any("taz" in s and r == "scribal_error" for s, r in match), (
        f"Expected Taz disputing fish_dairy_avoidance as scribal_error: {match}"
    )


# ----------------------------------------------------------------------------
# Chaya + chalav — pre-existing but exercised by 87:3 (d'rabbanan)
# ----------------------------------------------------------------------------


def test_chaya_chalav_holds_drabbanan_in_mechaber(engine):
    atoms = _atoms(
        engine,
        TAXONOMY + "mixture(m9). is_mixture(m9). contains(m9,venison). contains(m9,cow_milk).",
        "mechaber",
    )
    assert "holds(issur(achiila,m9,d_rabanan),mechaber)" in atoms
    assert "holds(heter(bishul,m9),mechaber)" in atoms


# ----------------------------------------------------------------------------
# Base world discipline — should NOT host normative asserts for YD 87:3
# ----------------------------------------------------------------------------


def test_base_world_no_normative_asserts_for_fish_dairy(engine):
    """Base world hosts only shared structural facts; normative asserts for
    fish+dairy heter live in mechaber.hll and rema.hll (not seif_3.hll).

    Positive control: mechaber does emit asserts(mechaber, heter, ...).
    """
    scenario = TAXONOMY + "mixture(m2). is_mixture(m2). contains(m2,salmon). contains(m2,cow_milk)."
    atoms_m = _atoms(engine, scenario, "mechaber")
    # POSITIVE CONTROL: mechaber has the asserts
    assert any("asserts(mechaber,heter(" in a and "m2" in a for a in atoms_m), (
        "asserts/2 not emitted for mechaber -- base check cannot discriminate"
    )
    # ACTUAL ASSERTION: no asserts(base, heter(...)) for fish+dairy mixture
    assert not any("asserts(base,heter(" in a and "m2" in a for a in atoms_m), (
        "base world should NOT host normative heter asserts for fish+dairy; those belong in mechaber/rema"
    )


# ----------------------------------------------------------------------------
# Derivation trace via explain()
# ----------------------------------------------------------------------------


def test_explain_derivation_beheima_doraita(engine):
    result = engine.explain(
        "holds(issur(achiila,m1,d_oraita),mechaber)",
        world="mechaber",
        additional_facts=TAXONOMY
        + "mixture(m1). is_mixture(m1). contains(m1,beef). contains(m1,cow_milk).",
    )
    assert result.get("atom") == "holds(issur(achiila,m1,d_oraita),mechaber)"
    assert "raw_output" in result or "derivation" in result or "tree" in result
