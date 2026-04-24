"""Regression tests for the milestone-4 atom normalizer.

Pins the contracts in `docs/superpowers/specs/2026-04-21-milestone-4-
typed-reflected-semantics-bridge.md` §4.2 (grammar), §4.4 (failure
mode), §4.5 (count preservation), and §6.3 (derives witness-rule join).
"""

from __future__ import annotations

from tools.lean_audit.atom_normalize import (
    normalize_scenario,
)


def _empty_rules_scopes() -> tuple[list[dict], list[dict]]:
    return [], []


def _call(
    *,
    scenario_id: str = "test-scenario",
    scenario_world: str = "mechaber",
    holds: list[str] | None = None,
    holds_via: list[str] | None = None,
    derives: list[str] | None = None,
    safek: list[str] | None = None,
    rules: list[dict] | None = None,
    scopes: list[dict] | None = None,
    policy: list[str] | None = None,
    madrega_of_safek: list[str] | None = None,
    unresolved_safek: list[str] | None = None,
    active_in_world: list[str] | None = None,
    rule_conditions_met: list[str] | None = None,
) -> dict:
    return normalize_scenario(
        scenario_id=scenario_id,
        scenario_world=scenario_world,
        raw_holds=holds or [],
        raw_holds_via=holds_via or [],
        raw_derives=derives or [],
        raw_safek=safek or [],
        rules=rules or [],
        scopes=scopes or [],
        raw_policy=policy or [],
        raw_madrega_of_safek=madrega_of_safek or [],
        raw_unresolved_safek=unresolved_safek or [],
        raw_active_in_world=active_in_world or [],
        raw_rule_conditions_met=rule_conditions_met or [],
    )


# --- holds/2 -----------------------------------------------------------------


def test_holds_flat_term_normalizes() -> None:
    r = _call(holds=["holds(issur(achiila,m1,d_oraita),mechaber)"])
    assert r["holds_typed"] == [
        {
            "predicate": "issur",
            "args": ["achiila", "m1", "d_oraita"],
            "world": "mechaber",
        }
    ]
    assert r["normalization_counts"]["holds"] == {"raw": 1, "typed": 1, "unsupported": 0}


def test_holds_bare_head_normalizes() -> None:
    r = _call(holds=["holds(no_sakana,gra)"])
    assert r["holds_typed"] == [{"predicate": "no_sakana", "args": [], "world": "gra"}]


def test_holds_grammar_violation_routes_to_unsupported() -> None:
    # Whitespace is not in the grammar; integers not in args; uppercase idents
    # not accepted. Each must fail normalization cleanly.
    r = _call(
        holds=[
            "holds(issur(achiila, m1, d_oraita), mechaber)",  # whitespace
            "holds(level(x, 3), mechaber)",  # integer arg
            "holds(Issur(achiila,m1,d_oraita),mechaber)",  # uppercase
        ]
    )
    assert r["holds_typed"] == []
    assert r["normalization_counts"]["holds"] == {"raw": 3, "typed": 0, "unsupported": 3}
    for u in r["normalization_unsupported"]:
        assert u["predicate_class"] == "holds"
        assert u["reason"] == "grammar"


# --- holds_via/3 -------------------------------------------------------------


def test_holds_via_asserted() -> None:
    r = _call(holds_via=["holds_via(asserted,issur(achiila,m1,d_oraita),mechaber)"])
    # M12 Phase 12B.3: holds_via_typed rows carry runtime provenance
    # attribution fields. With no `raw_holds_via_rule` companion atoms
    # fed, the two fields default to empty string (the unreachable
    # unpaired case reserved for producer failure).
    assert r["holds_via_typed"] == [
        {
            "origin": {"kind": "asserted"},
            "predicate": "issur",
            "args": ["achiila", "m1", "d_oraita"],
            "world": "mechaber",
            "immediate_rule": "",
            "source_rule": "",
        }
    ]


def test_holds_via_endorsed() -> None:
    r = _call(holds_via=["holds_via(endorsed,no_sakana,gra)"])
    assert r["holds_via_typed"] == [
        {
            "origin": {"kind": "endorsed"},
            "predicate": "no_sakana",
            "args": [],
            "world": "gra",
            "immediate_rule": "",
            "source_rule": "",
        }
    ]


def test_holds_via_inherited_carries_source_world() -> None:
    r = _call(holds_via=["holds_via(inherited(gra),issur(achiila,m1,d_oraita),ashk_ah)"])
    assert r["holds_via_typed"] == [
        {
            "origin": {"kind": "inherited", "world": "gra"},
            "predicate": "issur",
            "args": ["achiila", "m1", "d_oraita"],
            "world": "ashk_ah",
            "immediate_rule": "",
            "source_rule": "",
        }
    ]


def test_holds_via_unknown_origin_routes_to_unsupported() -> None:
    # "derived" is not one of the three grammar-allowed origins.
    r = _call(holds_via=["holds_via(derived,issur(a,b,c),mechaber)"])
    assert r["holds_via_typed"] == []
    assert r["normalization_counts"]["holds_via"]["unsupported"] == 1


# --- derives/2 + witness-rule join -------------------------------------------


def test_derives_accepted_when_rule_has_scope_and_active_rule_witness() -> None:
    """Milestone 5 Phase 5: the rule must also carry a structured head
    matching the atom's (predicate, args) under uppercase-variable
    unification. The reflected `derives(W, forbidden(Act,F,Ctx))`
    producer has head `{predicate: 'forbidden', args: [tagged Act/F/Ctx
    with is_variable=True]}` which matches any concrete
    `forbidden(*, *, *)` atom.

    Milestone 7 Phase 7A (2026-04-23): the M6 `.absent` fallback is
    retired. A non-safek producer row must supply scenario atoms
    `active_in_world(rule, world)` AND `rule_conditions_met(rule)` to
    land the `.activeRuleConditions` witness. Without both, the row
    routes to `normalization_unsupported` with reason
    `"no-active-rule-witness"`.
    """
    rules = [
        {
            "id": "r_bb_beheima_achiila",
            "head": {
                "predicate": "forbidden",
                "args": [
                    {"value": "Act", "is_variable": True},
                    {"value": "F", "is_variable": True},
                    {"value": "Ctx", "is_variable": True},
                ],
            },
        }
    ]
    scopes = [{"rule": "r_bb_beheima_achiila", "world": "mechaber"}]
    r = _call(
        derives=["derives(mechaber,forbidden(achiila,m1,bb_ctx))"],
        active_in_world=["active_in_world(r_bb_beheima_achiila,mechaber)"],
        rule_conditions_met=["rule_conditions_met(r_bb_beheima_achiila)"],
        rules=rules,
        scopes=scopes,
    )
    # M7 Phase 7A: accepted non-safek rows now carry a typed
    # `.activeRuleConditions` body-witness (replaces the retired
    # `.absent` placeholder).
    assert r["derives_typed"] == [
        {
            "world": "mechaber",
            "predicate": "forbidden",
            "args": ["achiila", "m1", "bb_ctx"],
            "witness_rule": "r_bb_beheima_achiila",
            "body_witness": {
                "kind": "active_rule_conditions",
                "rule": "r_bb_beheima_achiila",
                "world": "mechaber",
                "conditions_met_flag": True,
            },
        }
    ]
    assert r["normalization_counts"]["derives"] == {
        "raw": 1,
        "typed": 1,
        "unsupported": 0,
    }


def test_derives_rejected_when_no_scope_in_world() -> None:
    """F3 contract: if no rule in the snapshot has a scope entry for
    the derives atom's world, the atom has no reflected witness and
    must be routed to unsupported — the strict gate then rejects it.

    Milestone 5 Phase 5 (P5-A rebaseline): the error reason is now
    `"no-rule-with-head-match-in-world"` since head-match is the
    stronger precondition and no rule in `rules` has a matching head
    either way."""
    rules = [
        {
            "id": "r_example",
            "head": {
                "predicate": "forbidden",
                "args": [
                    {"value": "achiila", "is_variable": False},
                    {"value": "m1", "is_variable": False},
                    {"value": "bb_ctx", "is_variable": False},
                ],
            },
        }
    ]
    scopes = [{"rule": "r_example", "world": "rema"}]  # different world
    r = _call(
        derives=["derives(mechaber,forbidden(achiila,m1,bb_ctx))"],
        rules=rules,
        scopes=scopes,
    )
    assert r["derives_typed"] == []
    assert r["normalization_counts"]["derives"] == {
        "raw": 1,
        "typed": 0,
        "unsupported": 1,
    }
    assert r["normalization_unsupported"][0]["reason"] == "no-rule-with-head-match-in-world"


def test_derives_grammar_violation_routes_to_unsupported() -> None:
    rules = [
        {
            "id": "r_example",
            "head": {
                "predicate": "forbidden",
                "args": [
                    {"value": "A", "is_variable": True},
                    {"value": "B", "is_variable": True},
                    {"value": "C", "is_variable": True},
                ],
            },
        }
    ]
    scopes = [{"rule": "r_example", "world": "mechaber"}]
    r = _call(
        derives=["derives(mechaber forbidden(a,b,c))"],  # missing comma
        rules=rules,
        scopes=scopes,
    )
    assert r["derives_typed"] == []
    assert r["normalization_unsupported"][0]["reason"] == "grammar"


def test_derives_witness_rule_always_present_on_accepted_row() -> None:
    """The F3 contract: every accepted typed derives row has a
    non-empty `witness_rule`. This is the Lean-side precondition for
    `paper.sec5.soundness.derives_has_active_rule`.

    M7 Phase 7A: non-safek producers now require
    `active_in_world(rule, world)` + `rule_conditions_met(rule)` as
    body-witness evidence — without both, the row routes to
    unsupported with reason `no-active-rule-witness`."""
    # Milestone 5 Phase 5: both candidate rules must carry matching
    # heads for the head-match contract to accept them.
    _var_xyz = [
        {"value": "X", "is_variable": True},
        {"value": "Y", "is_variable": True},
        {"value": "Z", "is_variable": True},
    ]
    rules = [
        {"id": "r_a", "head": {"predicate": "forbidden", "args": _var_xyz}},
        {"id": "r_b", "head": {"predicate": "forbidden", "args": _var_xyz}},
    ]
    scopes = [
        {"rule": "r_a", "world": "mechaber"},
        {"rule": "r_b", "world": "mechaber"},
    ]
    # `r_a` is the deterministic lex-smallest pick — supply its
    # active-rule evidence to satisfy the new universal-producer
    # body-witness arm. Rule IDs must match the `_IDENT` grammar
    # (lowercase only) so the raw-atom regexes parse them.
    r = _call(
        derives=["derives(mechaber,forbidden(a,b,c))"],
        active_in_world=["active_in_world(r_a,mechaber)"],
        rule_conditions_met=["rule_conditions_met(r_a)"],
        rules=rules,
        scopes=scopes,
    )
    assert len(r["derives_typed"]) == 1
    for row in r["derives_typed"]:
        assert row.get("witness_rule"), (
            "F3 contract violation: accepted derives row with empty witness_rule"
        )


def test_derives_witness_rule_is_deterministic() -> None:
    """Multiple candidate rules — the normalizer must pick
    deterministically so the snapshot hash stays stable.

    M7 Phase 7A: supply active-rule witness evidence for the
    deterministic lex-smallest pick `rA` so the universal-producer
    arm accepts the row."""
    _var_xyz = [
        {"value": "X", "is_variable": True},
        {"value": "Y", "is_variable": True},
        {"value": "Z", "is_variable": True},
    ]
    rules = [
        {"id": "r_z", "head": {"predicate": "forbidden", "args": _var_xyz}},
        {"id": "r_a", "head": {"predicate": "forbidden", "args": _var_xyz}},
        {"id": "r_m", "head": {"predicate": "forbidden", "args": _var_xyz}},
    ]
    scopes = [
        {"rule": "r_z", "world": "mechaber"},
        {"rule": "r_a", "world": "mechaber"},
        {"rule": "r_m", "world": "mechaber"},
    ]
    active_kwargs = dict(
        active_in_world=["active_in_world(r_a,mechaber)"],
        rule_conditions_met=["rule_conditions_met(r_a)"],
    )
    r1 = _call(
        derives=["derives(mechaber,forbidden(a,b,c))"],
        rules=rules,
        scopes=scopes,
        **active_kwargs,
    )
    r2 = _call(
        derives=["derives(mechaber,forbidden(a,b,c))"],
        rules=rules,
        scopes=scopes,
        **active_kwargs,
    )
    assert r1["derives_typed"][0]["witness_rule"] == "r_a"
    assert r2["derives_typed"][0]["witness_rule"] == "r_a"


# --- milestone 5 phase 5 P5-A head-match regression contract ---------------


def test_derives_witness_rule_requires_head_match() -> None:
    """Milestone 5 Phase 5: reject derives normalization when no
    reflected rule has a head matching the atom's predicate/args.
    The prior lex-smallest heuristic silently picked an unrelated
    rule; the new contract forbids that.
    """
    rules = [
        {
            "id": "r_unrelated",
            "head": {
                "predicate": "issur",
                "args": [
                    {"value": "achiila", "is_variable": False},
                    {"value": "M", "is_variable": True},
                    {"value": "d_oraita", "is_variable": False},
                ],
            },
        },
    ]
    scopes = [{"rule": "r_unrelated", "world": "mechaber"}]

    r = _call(
        derives=["derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))"],
        rules=rules,
        scopes=scopes,
    )
    assert r["normalization_counts"]["derives"]["typed"] == 0
    assert r["normalization_counts"]["derives"]["unsupported"] == 1
    assert any(
        u["reason"] == "no-rule-with-head-match-in-world" for u in r["normalization_unsupported"]
    )


def test_derives_witness_rule_accepts_variable_head_match() -> None:
    """Milestone 5 Phase 5: a reflected rule with head
    `forbidden(Act, F, Ctx)` — all uppercase-variable args — matches
    a concrete derives atom `forbidden(achiila, mystery_food,
    ctx_normal)`. This is the shape of the actual
    `r_safek_doraita_chumra_derives` producer reflected from
    engine/safek.lp:23.

    Milestone 6 Phase B (Task 6): `r_safek_doraita_chumra_derives`
    now also requires the three body-witness antecedents to be
    present and agree on (world, action, subject, context). Added
    them as inputs here so the test continues to exercise the
    head-match contract (rather than flipping to a
    missing-body-witness rejection)."""
    rules, scopes = _safek_doraita_rules_scopes()

    r = _call(
        derives=["derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))"],
        safek=["safek(forbidden,mechaber,achiila,mystery_food,ctx_normal)"],
        policy=["policy(mechaber,safek_issur,strict)"],
        madrega_of_safek=["madrega_of_safek(mechaber,achiila,mystery_food,ctx_normal,d_oraita)"],
        rules=rules,
        scopes=scopes,
    )
    assert r["normalization_counts"]["derives"]["typed"] == 1
    assert r["derives_typed"][0]["witness_rule"] == "r_safek_doraita_chumra_derives"


def test_derives_witness_rule_literal_mismatch_routes_to_unsupported() -> None:
    """Milestone 5 Phase 5: a reflected rule with predicate
    `forbidden` but concrete non-matching args (e.g.
    `forbidden(achiila, beef, ctx_normal)`) does NOT match a derives
    atom `forbidden(achiila, mystery_food, ctx_normal)`. Literal
    equality is required at non-variable positions."""
    rules = [
        {
            "id": "r_specific",
            "head": {
                "predicate": "forbidden",
                "args": [
                    {"value": "achiila", "is_variable": False},
                    {"value": "beef", "is_variable": False},
                    {"value": "ctx_normal", "is_variable": False},
                ],
            },
        },
    ]
    scopes = [{"rule": "r_specific", "world": "mechaber"}]

    r = _call(
        derives=["derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))"],
        rules=rules,
        scopes=scopes,
    )
    assert r["normalization_counts"]["derives"]["unsupported"] == 1
    assert any(
        u["reason"] == "no-rule-with-head-match-in-world" for u in r["normalization_unsupported"]
    )


# --- milestone 6 Phase B body witness surface ------------------------------


def _safek_doraita_rules_scopes(world: str = "mechaber") -> tuple[list[dict], list[dict]]:
    """Fixture: the sole pinned-catalog derives producer.

    The live snapshot has exactly one rule that emits `derives/2`:
    `r_safek_doraita_chumra_derives` (reflected from
    `mistaber/ontology/engine/safek.lp:23`). Its head is
    `forbidden(Act, F, Ctx)` — all three args are variables."""
    rules = [
        {
            "id": "r_safek_doraita_chumra_derives",
            "head": {
                "predicate": "forbidden",
                "args": [
                    {"value": "Act", "is_variable": True},
                    {"value": "F", "is_variable": True},
                    {"value": "Ctx", "is_variable": True},
                ],
            },
        }
    ]
    scopes = [{"rule": "r_safek_doraita_chumra_derives", "world": world}]
    return rules, scopes


def test_derives_safek_doraita_carries_typed_body_witness() -> None:
    """M6 Phase B Task 6 Step 6.1: every accepted `derives` row backed
    by `r_safek_doraita_chumra_derives` carries a structured
    body-witness record identifying the three engine/safek.lp:23
    antecedents (safek + policy + madrega_of_safek) that fire the
    rule's body."""
    rules, scopes = _safek_doraita_rules_scopes()
    r = _call(
        derives=["derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))"],
        safek=["safek(forbidden,mechaber,achiila,mystery_food,ctx_normal)"],
        policy=["policy(mechaber,safek_issur,strict)"],
        madrega_of_safek=["madrega_of_safek(mechaber,achiila,mystery_food,ctx_normal,d_oraita)"],
        rules=rules,
        scopes=scopes,
    )
    assert len(r["derives_typed"]) == 1
    row = r["derives_typed"][0]
    assert row["witness_rule"] == "r_safek_doraita_chumra_derives"
    assert row["body_witness"] == {
        "kind": "safek_doraita_chumra",
        "world": "mechaber",
        "action": "achiila",
        "subject": "mystery_food",
        "context": "ctx_normal",
        "madrega": "d_oraita",
    }


def test_derives_safek_doraita_routes_to_unsupported_without_policy() -> None:
    """M6 Phase B Task 6 Step 6.2: removing the `policy/3` antecedent
    leaves the rule's body under-witnessed. The derives row must NOT
    be accepted with an empty or partial witness — it routes to
    `normalization_unsupported` with reason
    `missing-safek-doraita-body-witness`."""
    rules, scopes = _safek_doraita_rules_scopes()
    r = _call(
        derives=["derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))"],
        safek=["safek(forbidden,mechaber,achiila,mystery_food,ctx_normal)"],
        # policy antecedent removed
        madrega_of_safek=["madrega_of_safek(mechaber,achiila,mystery_food,ctx_normal,d_oraita)"],
        rules=rules,
        scopes=scopes,
    )
    assert r["derives_typed"] == []
    assert r["normalization_counts"]["derives"]["unsupported"] == 1
    assert any(
        u["reason"] == "missing-safek-doraita-body-witness" for u in r["normalization_unsupported"]
    )


def test_derives_safek_doraita_routes_to_unsupported_without_safek() -> None:
    """M6 Phase B Task 6 Step 6.2: same as above, but with the
    `safek/5` antecedent missing."""
    rules, scopes = _safek_doraita_rules_scopes()
    r = _call(
        derives=["derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))"],
        # safek antecedent removed
        policy=["policy(mechaber,safek_issur,strict)"],
        madrega_of_safek=["madrega_of_safek(mechaber,achiila,mystery_food,ctx_normal,d_oraita)"],
        rules=rules,
        scopes=scopes,
    )
    assert r["derives_typed"] == []
    assert any(
        u["reason"] == "missing-safek-doraita-body-witness" for u in r["normalization_unsupported"]
    )


def test_derives_safek_doraita_routes_to_unsupported_without_madrega() -> None:
    """M6 Phase B Task 6 Step 6.2: `madrega_of_safek/5` missing."""
    rules, scopes = _safek_doraita_rules_scopes()
    r = _call(
        derives=["derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))"],
        safek=["safek(forbidden,mechaber,achiila,mystery_food,ctx_normal)"],
        policy=["policy(mechaber,safek_issur,strict)"],
        # madrega_of_safek antecedent removed
        rules=rules,
        scopes=scopes,
    )
    assert r["derives_typed"] == []
    assert any(
        u["reason"] == "missing-safek-doraita-body-witness" for u in r["normalization_unsupported"]
    )


def test_universal_producer_row_gets_active_rule_witness() -> None:
    """M7 Phase 7A Task 7A.2 Step 7A.2.1: a derives atom whose producer
    is not `r_safek_doraita_chumra_derives` but IS active in the
    scenario's world (both `active_in_world(rule, world)` and
    `rule_conditions_met(rule)` present in the scenario atoms) must
    get an `.activeRuleConditions` body-witness — NOT `.absent`
    (retired in M7) and NOT routed to unsupported."""
    rules = [
        {
            "id": "r_bb_beheima_achiila",
            "head": {
                "predicate": "forbidden",
                "args": [
                    {"value": "Act", "is_variable": True},
                    {"value": "F", "is_variable": True},
                    {"value": "Ctx", "is_variable": True},
                ],
            },
        }
    ]
    scopes = [{"rule": "r_bb_beheima_achiila", "world": "mechaber"}]
    r = _call(
        derives=["derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))"],
        active_in_world=["active_in_world(r_bb_beheima_achiila,mechaber)"],
        rule_conditions_met=["rule_conditions_met(r_bb_beheima_achiila)"],
        rules=rules,
        scopes=scopes,
    )
    assert len(r["derives_typed"]) == 1
    bw = r["derives_typed"][0]["body_witness"]
    assert bw == {
        "kind": "active_rule_conditions",
        "rule": "r_bb_beheima_achiila",
        "world": "mechaber",
        "conditions_met_flag": True,
    }


def test_universal_producer_without_active_witness_routes_to_unsupported() -> None:
    """M7 Phase 7A Task 7A.2 Step 7A.2.1: a derives atom whose producer
    is not safek AND lacks either `active_in_world(rule, world)` or
    `rule_conditions_met(rule)` must NOT land with `.absent` (retired
    in M7); it routes to `normalization_unsupported` with reason
    `"no-active-rule-witness"`."""
    rules = [
        {
            "id": "r_bb_beheima_achiila",
            "head": {
                "predicate": "forbidden",
                "args": [
                    {"value": "Act", "is_variable": True},
                    {"value": "F", "is_variable": True},
                    {"value": "Ctx", "is_variable": True},
                ],
            },
        }
    ]
    scopes = [{"rule": "r_bb_beheima_achiila", "world": "mechaber"}]
    r = _call(
        derives=["derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))"],
        # Neither `active_in_world` nor `rule_conditions_met` are
        # present — the row must be rejected under the new contract.
        rules=rules,
        scopes=scopes,
    )
    assert r["derives_typed"] == []
    assert r["normalization_counts"]["derives"] == {
        "raw": 1,
        "typed": 0,
        "unsupported": 1,
    }
    assert any(u["reason"] == "no-active-rule-witness" for u in r["normalization_unsupported"])


def test_universal_producer_without_conditions_met_routes_to_unsupported() -> None:
    """M7 Phase 7A Task 7A.2 Step 7A.2.1: `active_in_world(rule, world)`
    alone is not enough — the universal producer family's body includes
    `rule_conditions_met(rule)` as an antecedent, so its absence on a
    scenario that otherwise carries `active_in_world` must still route
    to `no-active-rule-witness`."""
    rules = [
        {
            "id": "r_bb_beheima_achiila",
            "head": {
                "predicate": "forbidden",
                "args": [
                    {"value": "Act", "is_variable": True},
                    {"value": "F", "is_variable": True},
                    {"value": "Ctx", "is_variable": True},
                ],
            },
        }
    ]
    scopes = [{"rule": "r_bb_beheima_achiila", "world": "mechaber"}]
    r = _call(
        derives=["derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))"],
        active_in_world=["active_in_world(r_bb_beheima_achiila,mechaber)"],
        # rule_conditions_met deliberately absent
        rules=rules,
        scopes=scopes,
    )
    assert r["derives_typed"] == []
    assert any(u["reason"] == "no-active-rule-witness" for u in r["normalization_unsupported"])


def test_derives_safek_doraita_antecedents_must_match_atom_args() -> None:
    """M6 Phase B Task 6: the three antecedents must agree with the
    derives atom's (world, action, subject, context) tuple. If they
    are all present but for a *different* atom, the witness is not
    found and the row routes to unsupported.

    This pins the "body evidence matches this atom" contract rather
    than "any triple of antecedents in this scenario"."""
    rules, scopes = _safek_doraita_rules_scopes()
    r = _call(
        derives=["derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))"],
        # Wrong world in antecedents — the derives atom is mechaber
        # but these support it in rema.
        safek=["safek(forbidden,rema,achiila,mystery_food,ctx_normal)"],
        policy=["policy(rema,safek_issur,strict)"],
        madrega_of_safek=["madrega_of_safek(rema,achiila,mystery_food,ctx_normal,d_oraita)"],
        rules=rules,
        scopes=scopes,
    )
    assert r["derives_typed"] == []
    assert any(
        u["reason"] == "missing-safek-doraita-body-witness" for u in r["normalization_unsupported"]
    )


# --- safek/5 -----------------------------------------------------------------


def test_safek_five_args() -> None:
    r = _call(safek=["safek(forbidden,mechaber,achiila,m1,bb_ctx)"])
    assert r["safek_typed"] == [
        {
            "kind": "forbidden",
            "world": "mechaber",
            "action": "achiila",
            "subject": "m1",
            "context": "bb_ctx",
        }
    ]


def test_safek_wrong_arity_unsupported() -> None:
    # safek/3 would be the abstract shorthand; the runtime predicate is
    # safek/5. A 3-arg atom must be rejected cleanly.
    r = _call(safek=["safek(forbidden,mechaber,achiila)"])
    assert r["safek_typed"] == []
    assert r["normalization_counts"]["safek"]["unsupported"] == 1


# --- count-preservation invariant -------------------------------------------


def test_count_preservation_invariant_holds_on_mixed_inputs() -> None:
    """Spec invariant §4.5: for every predicate class,
    `typed + unsupported = raw` always."""
    r = _call(
        holds=[
            "holds(a,mechaber)",  # OK
            "holds(b(c,d),rema)",  # OK
            "holds( malformed ,x)",  # fail
        ],
        holds_via=[
            "holds_via(asserted,a,mechaber)",  # OK
            "holds_via(bogus_origin,a,mechaber)",  # fail
        ],
        derives=[
            "derives(mechaber,foo)",  # no-rule-with-scope-in-world (empty rules)
        ],
        safek=[
            "safek(k,w,a,s,c)",  # OK
            "safek(k,w,a,s)",  # fail (arity)
        ],
    )
    for pc in ("holds", "holds_via", "derives", "safek"):
        cc = r["normalization_counts"][pc]
        assert cc["typed"] + cc["unsupported"] == cc["raw"], f"count violation on {pc}: {cc}"


# --- unsupported-atom provenance --------------------------------------------


def test_unsupported_atom_carries_scenario_and_class_context() -> None:
    r = _call(
        scenario_id="yd-87-3-pos-mechaber",
        scenario_world="mechaber",
        holds=["garbled( )"],
    )
    assert len(r["normalization_unsupported"]) == 1
    u = r["normalization_unsupported"][0]
    assert u["scenario_id"] == "yd-87-3-pos-mechaber"
    assert u["world"] == "mechaber"
    assert u["predicate_class"] == "holds"
    assert u["raw"] == "garbled( )"
    assert u["reason"] == "grammar"


# --- M7 Phase 7B: unresolved_safek_typed emission ----------------------------


def test_unresolved_safek_typed_emits_4tuple() -> None:
    """M7 Phase 7B (Task 7B.0): `unresolved_safek/4` raw atoms are
    parsed into typed {world, action, subject, context} records and
    emitted on the scenario's `unresolved_safek_typed` field. The
    Lean bridge theorem `safek_no_permission_under_unresolved`
    consumes this typed list directly via `List.decidableBAll`;
    losing the emission silently would collapse the theorem's
    extensional witness surface."""
    r = _call(
        unresolved_safek=["unresolved_safek(mechaber,achiila,mystery_food,ctx_normal)"],
    )
    assert r["unresolved_safek_typed"] == [
        {
            "world": "mechaber",
            "action": "achiila",
            "subject": "mystery_food",
            "context": "ctx_normal",
        }
    ]


def test_unresolved_safek_typed_grammar_violation_routes_to_unsupported() -> None:
    """Malformed `unresolved_safek/*` atoms route to the scenario's
    unsupported bucket with predicate_class `unresolved_safek` —
    never silently dropped."""
    r = _call(
        unresolved_safek=[
            "unresolved_safek(mechaber,achiila,mystery_food)",  # arity 3
            "unresolved_safek(Mechaber,achiila,food,ctx)",  # uppercase ident
        ],
    )
    assert r["unresolved_safek_typed"] == []
    unsupported_kinds = {u["predicate_class"] for u in r["normalization_unsupported"]}
    assert "unresolved_safek" in unsupported_kinds, (
        f"expected 'unresolved_safek' to surface in unsupported; got: {unsupported_kinds}"
    )


def test_unresolved_safek_typed_empty_when_no_raw() -> None:
    """No raw unresolved_safek atoms → empty typed list. This is the
    common case for scenarios without safek uncertainty."""
    r = _call()
    assert r["unresolved_safek_typed"] == []
