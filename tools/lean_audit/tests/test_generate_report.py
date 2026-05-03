"""Regression tests for the audit report generator's consistency checker.

Pins review 2026-04-21 finding 1: the generator's `--strict` mode must
fail when the snapshot carries `unsupported` entries but the ledger
has no `artifact-mismatch` row acknowledging them.
"""

from __future__ import annotations

from tools.lean_audit.generate_report import _check_cross_reference


def _make_ledger(statuses: list[str]) -> list[dict]:
    """Build a minimal ledger with one entry per status."""
    return [
        {
            "id": f"test.{i}",
            "source_form": "test",
            "source_ref": "test",
            "formal_target": "",
            "classes": [],
            "status": s,
            "repair_note": "",
        }
        for i, s in enumerate(statuses)
    ]


def test_unsupported_without_mismatch_entry_is_reported() -> None:
    """If snapshot.unsupported is non-empty but no ledger entry has
    status=artifact-mismatch, that is a contract violation and must
    appear in the errors list."""
    ledger = _make_ledger(["proved", "underspecified"])
    lean_rows: list[dict] = []
    snapshot = {"unsupported": ["some_line.lp:42:mystery(foo)."]}

    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    contract_errs = [e for e in errs if "contract violation" in e]
    assert contract_errs, (
        f"expected a contract-violation error when unsupported is non-empty "
        f"and no artifact-mismatch row exists; got: {errs}"
    )


def test_unsupported_with_mismatch_entry_is_accepted() -> None:
    """If at least one ledger entry is artifact-mismatch, an unsupported
    snapshot is acknowledged — no contract violation."""
    ledger = _make_ledger(["proved", "artifact-mismatch"])
    lean_rows: list[dict] = []
    snapshot = {"unsupported": ["some_line.lp:42:mystery(foo)."]}

    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    contract_errs = [e for e in errs if "contract violation" in e]
    assert not contract_errs, f"expected NO contract-violation error; got: {contract_errs}"


def test_empty_unsupported_needs_no_mismatch_entry() -> None:
    """When the snapshot carries zero unsupported entries, the absence
    of an artifact-mismatch ledger row is fine."""
    ledger = _make_ledger(["proved", "underspecified"])
    lean_rows: list[dict] = []
    snapshot: dict = {"unsupported": []}

    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    contract_errs = [e for e in errs if "contract violation" in e]
    assert not contract_errs, (
        f"empty unsupported list must not trigger contract violation; got: {contract_errs}"
    )


def test_missing_snapshot_is_flagged_in_strict() -> None:
    """If the snapshot isn't present, --strict cannot enforce the
    unsupported contract; the check function must surface this."""
    ledger = _make_ledger(["proved"])
    lean_rows: list[dict] = []

    errs = _check_cross_reference(ledger, lean_rows, snapshot=None)
    missing_errs = [e for e in errs if "snapshot not found" in e]
    assert missing_errs, f"expected a 'snapshot not found' error when snapshot is None; got: {errs}"


def test_proved_with_axioms_is_reported() -> None:
    """Zero-axiom contract (review 2026-04-21): a ledger row marked
    `proved` whose Lean-side row reports a non-empty `axioms_used`
    must surface as a consistency error."""
    ledger = [
        {
            "id": "test.proved_with_axioms",
            "source_form": "test",
            "source_ref": "test",
            "formal_target": "Mistaber.Fake.thm",
            "classes": [],
            "status": "proved",
            "repair_note": "",
        }
    ]
    lean_rows = [
        {
            "claim_id": "test.proved_with_axioms",
            "formal_target": "Mistaber.Fake.thm",
            "status": "proved",
            "axioms_used": ["propext", "Quot.sound"],
            "sorry_reached": False,
        }
    ]
    snapshot: dict = {"unsupported": []}

    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    axiom_errs = [e for e in errs if "zero-axiom contract violation" in e]
    assert axiom_errs, (
        f"expected a zero-axiom-contract error when proved row has axioms; got: {errs}"
    )


def test_proved_with_no_axioms_is_accepted() -> None:
    """Mirror of the above — a clean `proved` row with empty
    `axioms_used` must not trigger the new check."""
    ledger = [
        {
            "id": "test.proved_clean",
            "source_form": "test",
            "source_ref": "test",
            "formal_target": "Mistaber.Real.thm",
            "classes": [],
            "status": "proved",
            "repair_note": "",
        }
    ]
    lean_rows = [
        {
            "claim_id": "test.proved_clean",
            "formal_target": "Mistaber.Real.thm",
            "status": "proved",
            "axioms_used": [],
            "sorry_reached": False,
        }
    ]
    snapshot: dict = {"unsupported": []}

    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    axiom_errs = [e for e in errs if "zero-axiom contract violation" in e]
    assert not axiom_errs, f"clean proved row must not trigger axiom error; got: {axiom_errs}"


def test_failed_scenario_triggers_strict_gate() -> None:
    """Review 2026-04-21 step 2 contract: when any catalog scenario
    has status != "ok", `--strict` must fail. Failure is NOT routed
    through `unsupported`."""
    ledger = [
        {
            "id": "dummy",
            "source_form": "x",
            "source_ref": "x",
            "formal_target": "",
            "classes": [],
            "status": "deferred",
            "repair_note": "",
        }
    ]
    lean_rows: list[dict] = []
    snapshot = {
        "unsupported": [],
        "scenarios": [
            {
                "id": "yd-87-1-pos-mechaber",
                "world": "mechaber",
                "path": "tests/scenario_pos.hll",
                "status": "failed",
                "duration_ms": 42,
                "holds": [],
                "holds_via": [],
                "derives": [],
                "safek": [],
                "error_kind": "analyze-exit",
                "error_message": "simulated failure for test",
                "holds_typed": [],
                "holds_via_typed": [],
                "derives_typed": [],
                "safek_typed": [],
                "normalization_counts": {
                    "holds": {"raw": 0, "typed": 0, "unsupported": 0},
                    "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
                    "derives": {"raw": 0, "typed": 0, "unsupported": 0},
                    "safek": {"raw": 0, "typed": 0, "unsupported": 0},
                },
                "normalization_unsupported": [],
            }
        ],
    }
    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    scenario_errs = [e for e in errs if "scenario catalog failure" in e]
    assert scenario_errs, f"expected scenario-catalog-failure error; got: {errs}"
    assert any("yd-87-1-pos-mechaber" in e for e in errs), (
        f"error should cite the offending id; got: {errs}"
    )


def test_all_ok_scenarios_pass_strict_gate() -> None:
    ledger = [
        {
            "id": "dummy",
            "source_form": "x",
            "source_ref": "x",
            "formal_target": "",
            "classes": [],
            "status": "deferred",
            "repair_note": "",
        }
    ]
    lean_rows: list[dict] = []
    snapshot = {
        "unsupported": [],
        "scenarios": [
            {
                "id": "yd-87-1-pos-mechaber",
                "world": "mechaber",
                "path": "tests/scenario_pos.hll",
                "status": "ok",
                "duration_ms": 42,
                "holds": ["holds(issur(achiila, m1, d_oraita), mechaber)"],
                "holds_via": ["holds_via(asserted, issur(achiila, m1, d_oraita), mechaber)"],
                "derives": [],
                "safek": [],
                "error_kind": "",
                "error_message": "",
                # Milestone 4 shape — the `holds` raw atoms here have
                # whitespace, so the normalizer would route them to
                # unsupported. But this test predates m4 and only
                # checks the `scenario catalog failure` gate, so carry
                # balanced 1-typed-1-raw-0-unsupported counts.
                "holds_typed": [],
                "holds_via_typed": [],
                "derives_typed": [],
                "safek_typed": [],
                "normalization_counts": {
                    "holds": {"raw": 1, "typed": 1, "unsupported": 0},
                    "holds_via": {"raw": 1, "typed": 1, "unsupported": 0},
                    "derives": {"raw": 0, "typed": 0, "unsupported": 0},
                    "safek": {"raw": 0, "typed": 0, "unsupported": 0},
                },
                "normalization_unsupported": [],
            }
        ],
    }
    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    scenario_errs = [e for e in errs if "scenario catalog failure" in e]
    assert not scenario_errs, f"ok scenario should not trigger gate; got: {scenario_errs}"


# --- Catalog-integrity gate (review 2026-04-21 H1) --------------------------


def _mk_ledger(statuses: tuple[str, ...] = ("deferred",)) -> list[dict]:
    return [
        {
            "id": f"test.{i}",
            "source_form": "x",
            "source_ref": "x",
            "formal_target": "",
            "classes": [],
            "status": s,
            "repair_note": "",
        }
        for i, s in enumerate(statuses)
    ]


def _mk_ok_row(spec) -> dict:
    return {
        "id": spec.id,
        "world": spec.world,
        "path": spec.path,
        "status": "ok",
        "duration_ms": 0,
        "holds": [],
        "holds_via": [],
        "derives": [],
        "safek": [],
        "error_kind": "",
        "error_message": "",
        # Milestone 4: the audit's m4 gate requires these fields on
        # every scenario row. All-zero counts + empty typed lists is
        # the canonical "clean empty" shape.
        "holds_typed": [],
        "holds_via_typed": [],
        "derives_typed": [],
        "safek_typed": [],
        "normalization_counts": {
            "holds": {"raw": 0, "typed": 0, "unsupported": 0},
            "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
            "derives": {"raw": 0, "typed": 0, "unsupported": 0},
            "safek": {"raw": 0, "typed": 0, "unsupported": 0},
        },
        "normalization_unsupported": [],
    }


def test_missing_pinned_scenario_trips_strict_gate() -> None:
    """H1 regression: dropping even one pinned catalog scenario must
    trigger a `catalog integrity: snapshot missing` error."""
    from tools.lean_audit.scenario_catalog import CATALOG

    # Send only the first scenario of the catalog — the rest are missing.
    snapshot = {
        "unsupported": [],
        "scenarios": [_mk_ok_row(CATALOG[0])],
    }
    errs = _check_cross_reference(_mk_ledger(), [], snapshot)
    missing_errs = [e for e in errs if "missing" in e and "pinned" in e]
    assert missing_errs, f"expected 'snapshot missing pinned scenario' error; got: {errs}"


def test_duplicate_scenario_id_trips_strict_gate() -> None:
    from tools.lean_audit.scenario_catalog import CATALOG

    # Put every catalog entry in, then duplicate the first one.
    rows = [_mk_ok_row(s) for s in CATALOG]
    rows.append(_mk_ok_row(CATALOG[0]))
    snapshot = {"unsupported": [], "scenarios": rows}
    errs = _check_cross_reference(_mk_ledger(), [], snapshot)
    dupe_errs = [e for e in errs if "duplicate" in e]
    assert dupe_errs, f"expected duplicate-id error; got: {errs}"


def test_unknown_scenario_id_trips_strict_gate() -> None:
    from tools.lean_audit.scenario_catalog import CATALOG

    rows = [_mk_ok_row(s) for s in CATALOG]
    rows.append(
        {
            "id": "not-in-catalog",
            "world": "mechaber",
            "path": "tests/bogus.hll",
            "status": "ok",
            "duration_ms": 0,
            "holds": [],
            "holds_via": [],
            "derives": [],
            "safek": [],
            "error_kind": "",
            "error_message": "",
        }
    )
    snapshot = {"unsupported": [], "scenarios": rows}
    errs = _check_cross_reference(_mk_ledger(), [], snapshot)
    unknown_errs = [e for e in errs if "not in the pinned catalog" in e]
    assert unknown_errs, f"expected unknown-id error; got: {errs}"


def test_world_mismatch_trips_strict_gate() -> None:
    from tools.lean_audit.scenario_catalog import CATALOG

    rows = [_mk_ok_row(s) for s in CATALOG]
    # Rewrite the first row's world to something the catalog doesn't pin.
    rows[0]["world"] = "wrong-world"
    snapshot = {"unsupported": [], "scenarios": rows}
    errs = _check_cross_reference(_mk_ledger(), [], snapshot)
    world_errs = [e for e in errs if "world mismatch" in e]
    assert world_errs, f"expected world-mismatch error; got: {errs}"


def test_path_mismatch_trips_strict_gate() -> None:
    from tools.lean_audit.scenario_catalog import CATALOG

    rows = [_mk_ok_row(s) for s in CATALOG]
    rows[0]["path"] = "tests/wrong_path.hll"
    snapshot = {"unsupported": [], "scenarios": rows}
    errs = _check_cross_reference(_mk_ledger(), [], snapshot)
    path_errs = [e for e in errs if "path mismatch" in e]
    assert path_errs, f"expected path-mismatch error; got: {errs}"


def test_intact_catalog_passes_all_integrity_checks() -> None:
    """Mirror: a snapshot with every catalog row intact + ok triggers
    none of the integrity errors."""
    from tools.lean_audit.scenario_catalog import CATALOG

    rows = [_mk_ok_row(s) for s in CATALOG]
    snapshot = {"unsupported": [], "scenarios": rows}
    errs = _check_cross_reference(_mk_ledger(), [], snapshot)
    integrity_errs = [e for e in errs if "catalog integrity" in e or "catalog failure" in e]
    assert not integrity_errs, (
        f"intact catalog should not trigger integrity errors; got: {integrity_errs}"
    )


# --- Seed/ledger (claim_id, formal_target) drift gate (review 2026-04-21
# step 4 follow-up Finding 2) --------------------------------------------


def _mk_ok_level_snapshot() -> dict:
    """Minimal snapshot with a level_assignment + edges that satisfy
    descent. Used by the seed/ledger drift tests so the descent-check
    (Finding 1 gate) doesn't fire and mask the drift error."""
    return {
        "unsupported": [],
        "level_assignment": [],
        "edges": [],
    }


def test_seed_ledger_target_drift_trips_strict_gate() -> None:
    """Regression for the exact drift shape that slipped through step 4:
    Lean seed emits (claim_id=X, formal_target=T_lean) but the ledger
    entry for id=X has formal_target=T_ledger with T_lean != T_ledger.
    Count-only checks miss this; the pairing check must catch it."""
    ledger = [
        {
            "id": "paper.sec5.provenance",
            "source_form": "x",
            "source_ref": "x",
            "formal_target": "",
            "classes": [],
            "status": "refuted",
            "repair_note": "",
        }
    ]
    lean_rows = [
        {
            "claim_id": "paper.sec5.provenance",
            "formal_target": "Mistaber.Model.ProvLayer.provenance_three_layers",
            "status": "underspecified",
            "axioms_used": [],
            "sorry_reached": False,
        }
    ]
    errs = _check_cross_reference(ledger, lean_rows, _mk_ok_level_snapshot())
    drift_errs = [e for e in errs if "seed/ledger target drift" in e]
    assert drift_errs, (
        f"expected a seed/ledger target drift error for the post-split "
        f"provenance shape; got: {errs}"
    )
    assert any("paper.sec5.provenance" in e for e in drift_errs), (
        f"drift error should cite the drifting claim id; got: {drift_errs}"
    )


def test_seed_ledger_status_drift_trips_strict_gate() -> None:
    """The seed's status must also agree with the ledger for the same
    claim_id. A stale `underspecified` seed emitted against a refuted
    ledger row is the same drift class."""
    ledger = [
        {
            "id": "claim.x",
            "source_form": "x",
            "source_ref": "x",
            "formal_target": "Mistaber.Fake.thm",
            "classes": [],
            "status": "refuted",
            "repair_note": "",
        }
    ]
    lean_rows = [
        {
            "claim_id": "claim.x",
            "formal_target": "Mistaber.Fake.thm",
            "status": "underspecified",
            "axioms_used": [],
            "sorry_reached": False,
        }
    ]
    errs = _check_cross_reference(ledger, lean_rows, _mk_ok_level_snapshot())
    drift_errs = [e for e in errs if "seed/ledger status drift" in e]
    assert drift_errs, f"expected a seed/ledger status drift error; got: {errs}"


def test_seed_ledger_exact_pairing_passes_when_consistent() -> None:
    """Mirror: when (claim_id, formal_target, status) agree on both
    sides, the pairing check must not fire."""
    ledger = [
        {
            "id": "claim.x",
            "source_form": "x",
            "source_ref": "x",
            "formal_target": "Mistaber.Fake.thm",
            "classes": [],
            "status": "proved",
            "repair_note": "",
        }
    ]
    lean_rows = [
        {
            "claim_id": "claim.x",
            "formal_target": "Mistaber.Fake.thm",
            "status": "proved",
            "axioms_used": [],
            "sorry_reached": False,
        }
    ]
    errs = _check_cross_reference(ledger, lean_rows, _mk_ok_level_snapshot())
    drift_errs = [e for e in errs if "seed/ledger" in e and "drift" in e]
    assert not drift_errs, f"consistent pairing must not trigger drift error; got: {drift_errs}"


# --- Snapshot-descent gate (review 2026-04-21 step 4 follow-up Finding 1) ---


def test_snapshot_descent_violation_trips_strict_gate() -> None:
    """Regression for Finding 1: the Lean bridge theorem
    `snapshot_yields_acyclic_graph` is CONDITIONAL on
    `descentHolds s = true`. If the snapshot's level_assignment has
    any `level parent >= level child` edge, the hypothesis fails and
    the strict gate must refuse to certify the bridge claim as usable."""
    ledger: list[dict] = []
    lean_rows: list[dict] = []
    snapshot = {
        "unsupported": [],
        "level_assignment": [
            {"world": "base", "level": 0},
            {"world": "mechaber", "level": 0},
        ],
        "edges": [
            {"child": "mechaber", "parent": "base"},
        ],
    }
    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    descent_errs = [e for e in errs if "snapshot descent" in e]
    assert descent_errs, (
        f"expected a snapshot-descent error when an edge violates "
        f"`level parent < level child`; got: {errs}"
    )


def test_snapshot_descent_missing_level_trips_strict_gate() -> None:
    """A world appearing on an edge but absent from `level_assignment`
    means `levelOf` defaults to 0 in the Lean bridge, which can silently
    satisfy descent against another world whose level is 0. Audit must
    surface the missing-level case explicitly."""
    ledger: list[dict] = []
    lean_rows: list[dict] = []
    snapshot = {
        "unsupported": [],
        "level_assignment": [
            {"world": "base", "level": 0},
        ],
        "edges": [
            {"child": "mechaber", "parent": "base"},
        ],
    }
    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    missing_errs = [e for e in errs if "snapshot descent" in e and "no `level_assignment`" in e]
    assert missing_errs, f"expected missing-level error; got: {errs}"


# --- Milestone 4: normalization-count + derives-witness strict gates --------


def _mk_m4_snapshot(
    *,
    scenarios: list[dict] | None = None,
    extra: dict | None = None,
) -> dict:
    """Minimal snapshot for milestone-4 strict-gate tests. Defaults keep
    unrelated strict checks (descent, unsupported, catalog integrity)
    dormant so the test targets only the m4 gates under scrutiny."""
    base: dict = {
        "unsupported": [],
        "level_assignment": [],
        "edges": [],
        "scenarios": scenarios or [],
    }
    if extra:
        base.update(extra)
    return base


def _m4_scenario_template(**overrides) -> dict:
    """Minimal m4 scenario row: zero-raw-atoms, zero-unsupported,
    count-balanced. Tests override specific fields to induce failure
    modes."""
    row: dict = {
        "id": "test",
        "world": "mechaber",
        "path": "tests/x.hll",
        "status": "ok",
        "duration_ms": 0,
        "holds": [],
        "holds_via": [],
        "derives": [],
        "safek": [],
        "error_kind": "",
        "error_message": "",
        "holds_typed": [],
        "holds_via_typed": [],
        "derives_typed": [],
        "safek_typed": [],
        "normalization_counts": {
            "holds": {"raw": 0, "typed": 0, "unsupported": 0},
            "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
            "derives": {"raw": 0, "typed": 0, "unsupported": 0},
            "safek": {"raw": 0, "typed": 0, "unsupported": 0},
        },
        "normalization_unsupported": [],
    }
    row.update(overrides)
    return row


def test_m4_count_imbalance_trips_strict_gate() -> None:
    """Spec invariant §4.5: `typed + unsupported = raw` must hold for
    every predicate class on every scenario row. A sum mismatch
    means the normalizer lost atoms silently; strict must catch it."""
    bad_scenario = _m4_scenario_template(
        id="yd-87-3-pos-mechaber",
        normalization_counts={
            "holds": {"raw": 10, "typed": 8, "unsupported": 1},  # 8+1 != 10
            "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
            "derives": {"raw": 0, "typed": 0, "unsupported": 0},
            "safek": {"raw": 0, "typed": 0, "unsupported": 0},
        },
    )
    snapshot = _mk_m4_snapshot(scenarios=[bad_scenario])
    errs = _check_cross_reference([], [], snapshot)
    # M13 Phase 13C review follow-up: the inline (4c) block now delegates
    # the typed+unsupported==raw check to `_check_counts_balanced_total`
    # (the same helper the supported-fragment composite consumes as its
    # `countsBalanced` conjunct); wording became "countsBalanced
    # violation" in place of the old "normalization count violation".
    count_errs = [e for e in errs if "countsBalanced violation" in e]
    assert count_errs, f"expected count-imbalance strict error; got: {errs}"
    assert any("yd-87-3-pos-mechaber" in e for e in count_errs)
    assert any("holds" in e for e in count_errs)


def test_m4_unsupported_spill_trips_strict_gate() -> None:
    """The pinned catalog must converge to zero unsupported atoms per
    class. Any scenario row with `unsupported > 0` trips strict even
    when the sum invariant holds."""
    bad_scenario = _m4_scenario_template(
        id="yd-87-1-pos-mechaber",
        normalization_counts={
            "holds": {"raw": 5, "typed": 4, "unsupported": 1},  # sum OK but spill
            "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
            "derives": {"raw": 0, "typed": 0, "unsupported": 0},
            "safek": {"raw": 0, "typed": 0, "unsupported": 0},
        },
    )
    snapshot = _mk_m4_snapshot(scenarios=[bad_scenario])
    errs = _check_cross_reference([], [], snapshot)
    spill_errs = [e for e in errs if "normalization spill" in e]
    assert spill_errs, f"expected unsupported-spill strict error; got: {errs}"


def test_m4_missing_normalization_counts_trips_strict_gate() -> None:
    """Scenarios missing the `normalization_counts` block entirely (a
    pre-milestone-4 snapshot, or an extractor regression) must not
    pass strict. The gate reports the missing class, not silently
    skip it."""
    bad_scenario = _m4_scenario_template()
    del bad_scenario["normalization_counts"]
    snapshot = _mk_m4_snapshot(scenarios=[bad_scenario])
    errs = _check_cross_reference([], [], snapshot)
    # M13 Phase 13C review follow-up: the inline (4c) block now delegates
    # the missing/invalid counts check to `_check_counts_balanced_total`,
    # which reports "countsBalanced violation ... missing/invalid counts".
    missing_errs = [
        e for e in errs if "countsBalanced violation" in e and "missing/invalid counts" in e
    ]
    assert missing_errs, f"expected missing-counts strict error; got: {errs}"


def test_m4_derives_row_without_witness_rule_trips_strict_gate() -> None:
    """F3 contract: every accepted typed derives row carries
    `witness_rule`. A drift where the typed row lands but the field
    is empty is the exact silent-lie shape this gate pins."""
    bad_scenario = _m4_scenario_template(
        id="yd-87-3-pos-mechaber",
        normalization_counts={
            "holds": {"raw": 0, "typed": 0, "unsupported": 0},
            "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
            "derives": {"raw": 1, "typed": 1, "unsupported": 0},
            "safek": {"raw": 0, "typed": 0, "unsupported": 0},
        },
        derives_typed=[
            {
                "world": "mechaber",
                "predicate": "forbidden",
                "args": ["a", "b", "c"],
                "witness_rule": "",  # violation
            }
        ],
    )
    snapshot = _mk_m4_snapshot(scenarios=[bad_scenario])
    errs = _check_cross_reference([], [], snapshot)
    wr_errs = [e for e in errs if "derives witness-rule violation" in e]
    assert wr_errs, f"expected witness-rule violation strict error; got: {errs}"


def test_m4_clean_scenario_passes_strict_gate() -> None:
    """Mirror: a count-balanced, zero-spill, witness-ruled scenario
    row must pass all new m4 gates."""
    good_scenario = _m4_scenario_template(
        id="yd-87-3-pos-mechaber",
        normalization_counts={
            "holds": {"raw": 10, "typed": 10, "unsupported": 0},
            "holds_via": {"raw": 12, "typed": 12, "unsupported": 0},
            "derives": {"raw": 1, "typed": 1, "unsupported": 0},
            "safek": {"raw": 0, "typed": 0, "unsupported": 0},
        },
        derives_typed=[
            {
                "world": "mechaber",
                "predicate": "forbidden",
                "args": ["a", "b", "c"],
                "witness_rule": "r_nontrivial",
            }
        ],
    )
    snapshot = _mk_m4_snapshot(scenarios=[good_scenario])
    errs = _check_cross_reference([], [], snapshot)
    m4_errs = [
        e
        for e in errs
        if "normalization count violation" in e
        or "normalization spill" in e
        or "derives witness-rule violation" in e
        or "normalization counts missing" in e
    ]
    assert not m4_errs, f"clean m4 scenario must not trip any m4 gate; got: {m4_errs}"


def test_snapshot_descent_valid_passes() -> None:
    """Mirror: a snapshot whose level_assignment satisfies descent on
    every edge must not trigger the descent check."""
    ledger: list[dict] = []
    lean_rows: list[dict] = []
    snapshot = {
        "unsupported": [],
        "level_assignment": [
            {"world": "base", "level": 0},
            {"world": "mechaber", "level": 1},
            {"world": "rema", "level": 2},
        ],
        "edges": [
            {"child": "mechaber", "parent": "base"},
            {"child": "rema", "parent": "mechaber"},
            {"child": "rema", "parent": "base"},
        ],
    }
    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    descent_errs = [e for e in errs if "snapshot descent" in e]
    assert not descent_errs, f"valid descent must not trigger; got: {descent_errs}"


def test_strict_gate_flags_zero_safek_zero_derives_catalog_regression() -> None:
    """Milestone 5 Phase 4: the catalog must carry >=1 safek and >=1 derives.

    If a future refactor silently drops the safek-positive scenario
    (yd-87-4-pos-safek-mechaber), the strict gate should fail.
    """
    from tools.lean_audit.generate_report import _check_catalog_nonvacuity

    snapshot = {
        "scenarios": [
            {
                "id": f"scenario-{i}",
                "normalization_counts": {
                    "holds": {"raw": 1, "typed": 1, "unsupported": 0},
                    "holds_via": {"raw": 1, "typed": 1, "unsupported": 0},
                    "derives": {"raw": 0, "typed": 0, "unsupported": 0},
                    "safek": {"raw": 0, "typed": 0, "unsupported": 0},
                },
            }
            for i in range(8)
        ]
    }
    errs = _check_catalog_nonvacuity(snapshot)
    assert any("safek" in e for e in errs), f"expected safek error, got: {errs}"
    assert any("derives" in e for e in errs), f"expected derives error, got: {errs}"


def test_strict_gate_accepts_catalog_with_safek_and_derives() -> None:
    from tools.lean_audit.generate_report import _check_catalog_nonvacuity

    snapshot = {
        "scenarios": [
            {
                "id": "yd-87-4-pos-safek-mechaber",
                "normalization_counts": {
                    "holds": {"raw": 0, "typed": 0, "unsupported": 0},
                    "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
                    "derives": {"raw": 1, "typed": 1, "unsupported": 0},
                    "safek": {"raw": 1, "typed": 1, "unsupported": 0},
                },
            }
        ]
    }
    errs = _check_catalog_nonvacuity(snapshot)
    assert errs == []


# --- Milestone 6 Phase A: inherited `holds_via` parent + edge support -------


def test_m6_inherited_holds_via_missing_parent_trips_strict_gate() -> None:
    """Phase A gate (plan Task 1): a typed `holds_via` row with
    `origin.kind = "inherited"` must have a parent support row at the
    source world carrying the same predicate/args. This mirrors what
    the Lean `holds.inherited` constructor requires (a previous `holds`
    judgment at the source world) and lets the Lean inherited-soundness
    theorem discharge its obligation without an existential."""
    from tools.lean_audit.generate_report import (
        _check_inherited_holds_via_parent_support,
    )

    snapshot = {
        "edges": [{"child": "rema", "parent": "mechaber"}],
        "scenarios": [
            {
                "id": "test-inherited-no-parent",
                "holds_via_typed": [
                    {
                        "origin": {"kind": "inherited", "world": "mechaber"},
                        "predicate": "issur",
                        "args": ["achiila", "m1", "d_oraita"],
                        "world": "rema",
                    }
                ],
            }
        ],
    }
    errs = _check_inherited_holds_via_parent_support(snapshot)
    assert errs, f"expected a parent-support violation; got: {errs}"
    assert any("test-inherited-no-parent" in e for e in errs)
    assert any("no parent support row" in e for e in errs)


def test_m6_inherited_holds_via_with_parent_and_edge_passes() -> None:
    """Mirror: a scenario where every inherited row has a parent row
    AND the (source_world, child_world) edge is in `snapshot.edges`
    passes the Phase A gate."""
    from tools.lean_audit.generate_report import (
        _check_inherited_holds_via_parent_support,
    )

    snapshot = {
        "edges": [{"child": "rema", "parent": "mechaber"}],
        "scenarios": [
            {
                "id": "test-inherited-clean",
                "holds_via_typed": [
                    {
                        "origin": {"kind": "asserted"},
                        "predicate": "issur",
                        "args": ["achiila"],
                        "world": "mechaber",
                    },
                    {
                        "origin": {"kind": "inherited", "world": "mechaber"},
                        "predicate": "issur",
                        "args": ["achiila"],
                        "world": "rema",
                    },
                ],
            }
        ],
    }
    errs = _check_inherited_holds_via_parent_support(snapshot)
    assert errs == [], f"clean parent+edge scenario must pass; got: {errs}"


def test_m6_inherited_holds_via_missing_edge_trips_strict_gate() -> None:
    """Plan deviation (surfaced to caller): even when a parent row
    exists, the inherited row is insufficient support for the Lean
    `holds.inherited` constructor unless the `(source → child)` edge
    is present in the snapshot's edge set. Phase A strengthens the
    gate to require edge presence too; the Lean `inheritedParentSupport`
    relation (Task 3) mirrors this by demanding an `AccEdge` in
    `(ofSnapshot s).edges`."""
    from tools.lean_audit.generate_report import (
        _check_inherited_holds_via_parent_support,
    )

    snapshot = {
        "edges": [{"child": "rema", "parent": "base"}],  # wrong parent edge
        "scenarios": [
            {
                "id": "test-inherited-no-edge",
                "holds_via_typed": [
                    {
                        "origin": {"kind": "asserted"},
                        "predicate": "issur",
                        "args": ["achiila"],
                        "world": "mechaber",
                    },
                    {
                        "origin": {"kind": "inherited", "world": "mechaber"},
                        "predicate": "issur",
                        "args": ["achiila"],
                        "world": "rema",
                    },
                ],
            }
        ],
    }
    errs = _check_inherited_holds_via_parent_support(snapshot)
    assert errs, f"expected an edge-support violation; got: {errs}"
    assert any("no edge" in e for e in errs)


def test_transitive_inherited_chain_passes_when_bottoms_out() -> None:
    """M13 transitive extension: a multi-hop inherited chain
    (`inherited → inherited → ... → asserted/endorsed`) passes the
    strict gate iff every hop has a valid parent row + edge AND the
    chain bottoms out at a direct-origin ancestor.

    This was deliberately rejected pre-M13 (single-hop only). The
    levush world (`ashk_ah → levush → rema → mechaber`) introduced for
    YD 87:4 made this case empirically unavoidable, motivating the
    extension."""
    from tools.lean_audit.generate_report import (
        _check_inherited_holds_via_parent_support,
    )

    snapshot = {
        "edges": [
            {"child": "rema", "parent": "mechaber"},
            {"child": "levush", "parent": "rema"},
            {"child": "ashk_ah", "parent": "levush"},
        ],
        "scenarios": [
            {
                "id": "test-transitive-bottoms-out",
                "holds_via_typed": [
                    # root: direct at mechaber
                    {
                        "origin": {"kind": "asserted"},
                        "predicate": "bedieved_heter",
                        "args": ["wash_vessel"],
                        "world": "mechaber",
                    },
                    # hop 1: inherited from mechaber at rema
                    {
                        "origin": {"kind": "inherited", "world": "mechaber"},
                        "predicate": "bedieved_heter",
                        "args": ["wash_vessel"],
                        "world": "rema",
                    },
                    # hop 2: inherited from rema at levush
                    {
                        "origin": {"kind": "inherited", "world": "rema"},
                        "predicate": "bedieved_heter",
                        "args": ["wash_vessel"],
                        "world": "levush",
                    },
                    # hop 3 (leaf): inherited from levush at ashk_ah
                    {
                        "origin": {"kind": "inherited", "world": "levush"},
                        "predicate": "bedieved_heter",
                        "args": ["wash_vessel"],
                        "world": "ashk_ah",
                    },
                ],
            }
        ],
    }
    errs = _check_inherited_holds_via_parent_support(snapshot)
    assert errs == [], (
        f"transitive chain bottoming out at direct ancestor must pass; got: {errs}"
    )


def test_transitive_chain_fails_on_broken_intermediate_parent() -> None:
    """If a chain has a missing parent row at an intermediate hop, the
    walker must fail at that hop with a specific error citing the
    missing key."""
    from tools.lean_audit.generate_report import (
        _check_inherited_holds_via_parent_support,
    )

    snapshot = {
        "edges": [
            {"child": "rema", "parent": "mechaber"},
            {"child": "levush", "parent": "rema"},
            {"child": "ashk_ah", "parent": "levush"},
        ],
        "scenarios": [
            {
                "id": "test-broken-mid-chain",
                "holds_via_typed": [
                    # root: direct at mechaber
                    {
                        "origin": {"kind": "asserted"},
                        "predicate": "issur",
                        "args": ["a"],
                        "world": "mechaber",
                    },
                    # hop 1: MISSING — rema row deliberately omitted
                    # hop 2: inherited from rema at levush
                    {
                        "origin": {"kind": "inherited", "world": "rema"},
                        "predicate": "issur",
                        "args": ["a"],
                        "world": "levush",
                    },
                    # hop 3 (leaf): inherited from levush at ashk_ah
                    {
                        "origin": {"kind": "inherited", "world": "levush"},
                        "predicate": "issur",
                        "args": ["a"],
                        "world": "ashk_ah",
                    },
                ],
            }
        ],
    }
    errs = _check_inherited_holds_via_parent_support(snapshot)
    assert errs, f"expected missing-parent failure; got: {errs}"
    assert any("no parent support row" in e for e in errs)
    assert any("'rema'" in e for e in errs), (
        f"error should cite the missing intermediate world 'rema'; got: {errs}"
    )


def test_transitive_chain_fails_on_missing_intermediate_edge() -> None:
    """If a chain hop is missing its accessibility edge in
    `snapshot.edges`, the walker must reject at that hop."""
    from tools.lean_audit.generate_report import (
        _check_inherited_holds_via_parent_support,
    )

    snapshot = {
        "edges": [
            {"child": "rema", "parent": "mechaber"},
            # MISSING edge: levush ← rema
            {"child": "ashk_ah", "parent": "levush"},
        ],
        "scenarios": [
            {
                "id": "test-missing-mid-edge",
                "holds_via_typed": [
                    {
                        "origin": {"kind": "asserted"},
                        "predicate": "issur",
                        "args": ["a"],
                        "world": "mechaber",
                    },
                    {
                        "origin": {"kind": "inherited", "world": "mechaber"},
                        "predicate": "issur",
                        "args": ["a"],
                        "world": "rema",
                    },
                    {
                        "origin": {"kind": "inherited", "world": "rema"},
                        "predicate": "issur",
                        "args": ["a"],
                        "world": "levush",
                    },
                    {
                        "origin": {"kind": "inherited", "world": "levush"},
                        "predicate": "issur",
                        "args": ["a"],
                        "world": "ashk_ah",
                    },
                ],
            }
        ],
    }
    errs = _check_inherited_holds_via_parent_support(snapshot)
    assert errs, f"expected missing-edge failure; got: {errs}"
    assert any("no edge" in e for e in errs)


def test_transitive_chain_fails_on_cycle() -> None:
    """A cyclic chain (e.g., `levush ← rema ← levush ← ...`) must be
    rejected by either the explicit cycle check or fuel exhaustion.
    Without this guard the walker would loop forever."""
    from tools.lean_audit.generate_report import (
        _check_inherited_holds_via_parent_support,
    )

    snapshot = {
        "edges": [
            # Pathological mutual edges
            {"child": "levush", "parent": "rema"},
            {"child": "rema", "parent": "levush"},
        ],
        "scenarios": [
            {
                "id": "test-cyclic-chain",
                "holds_via_typed": [
                    {
                        "origin": {"kind": "inherited", "world": "rema"},
                        "predicate": "issur",
                        "args": ["a"],
                        "world": "levush",
                    },
                    {
                        "origin": {"kind": "inherited", "world": "levush"},
                        "predicate": "issur",
                        "args": ["a"],
                        "world": "rema",
                    },
                ],
            }
        ],
    }
    errs = _check_inherited_holds_via_parent_support(snapshot)
    assert errs, f"expected cycle rejection; got: {errs}"
    assert any("cyclic" in e or "exceeded depth" in e for e in errs), (
        f"error should cite cyclic / fuel-exhaustion; got: {errs}"
    )


def test_m6_inherited_gate_is_wired_into_cross_reference() -> None:
    """The inherited-support helper must be invoked by
    `_check_cross_reference` so strict mode catches the violation."""
    snapshot = {
        "unsupported": [],
        "level_assignment": [],
        "edges": [],
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-1-pos-mechaber",
                normalization_counts={
                    "holds": {"raw": 0, "typed": 0, "unsupported": 0},
                    "holds_via": {"raw": 1, "typed": 1, "unsupported": 0},
                    "derives": {"raw": 0, "typed": 0, "unsupported": 0},
                    "safek": {"raw": 0, "typed": 0, "unsupported": 0},
                },
                holds_via_typed=[
                    {
                        "origin": {"kind": "inherited", "world": "gra"},
                        "predicate": "issur",
                        "args": ["achiila"],
                        "world": "ashk_ah",
                    }
                ],
            )
        ],
    }
    errs = _check_cross_reference([], [], snapshot)
    violations = [e for e in errs if "inherited holds_via support violation" in e]
    assert violations, f"expected wired-in inherited-support violation; got: {errs}"


# --- M6 Task 11 closeout: supported-fragment activation gate -----------------


def _m6_safek_row(world: str = "mechaber", predicate: str = "forbidden") -> dict:
    """A minimal supported-fragment derives row — body_witness.kind =
    safek_doraita_chumra — for exercising the M6 Task 11 gates."""
    return {
        "world": world,
        "predicate": predicate,
        "args": ["achiila", "mystery_food", "ctx_normal"],
        "witness_rule": "r_safek_doraita_chumra_derives",
        "body_witness": {
            "kind": "safek_doraita_chumra",
            "world": world,
            "action": "achiila",
            "subject": "mystery_food",
            "context": "ctx_normal",
            "madrega": "d_oraita",
        },
    }


def _m6_grounded(
    active: list[tuple[str, str]] | None = None, override_: list[tuple[str, str, str]] | None = None
) -> dict:
    """Minimal grounded snapshot fragment: active_in_world + override atoms.

    Mirrors the real snapshot shape: `grounded.atoms.active_in_world`
    with ASP-style capitalized field names (`R`, `W`, `Loser`).
    """
    return {
        "atoms": {
            "active_in_world": [{"R": r, "W": w} for r, w in (active or [])],
            "override": [
                {"Loser": loser, "Winner": winner, "W": world}
                for loser, winner, world in (override_ or [])
            ],
        }
    }


def test_m6_supported_fragment_missing_grounded_active_is_flagged() -> None:
    """A supported-fragment derives row without a matching
    grounded.active_in_world entry must trigger the strict gate."""
    from tools.lean_audit.generate_report import _check_supported_fragment_activation

    snapshot = {
        "grounded": _m6_grounded(active=[]),  # no active_in_world rows
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                derives_typed=[_m6_safek_row()],
            )
        ],
    }
    errs = _check_supported_fragment_activation(snapshot)
    assert any("activation missing" in e for e in errs), (
        f"expected missing-activation error; got: {errs}"
    )


def test_m6_supported_fragment_with_override_is_flagged() -> None:
    """Supported-fragment row whose (rule, world) IS in active_in_world
    but ALSO has a grounded override silencing it must still be flagged."""
    from tools.lean_audit.generate_report import _check_supported_fragment_activation

    snapshot = {
        "grounded": _m6_grounded(
            active=[("r_safek_doraita_chumra_derives", "mechaber")],
            override_=[("r_safek_doraita_chumra_derives", "r_other", "mechaber")],
        ),
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                derives_typed=[_m6_safek_row()],
            )
        ],
    }
    errs = _check_supported_fragment_activation(snapshot)
    assert any("overridden" in e for e in errs), f"expected override-silencing error; got: {errs}"


def test_m6_supported_fragment_with_active_no_override_passes() -> None:
    """Clean supported-fragment row with grounded active support and no
    override passes the gate."""
    from tools.lean_audit.generate_report import _check_supported_fragment_activation

    snapshot = {
        "grounded": _m6_grounded(
            active=[("r_safek_doraita_chumra_derives", "mechaber")],
            override_=[],
        ),
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                derives_typed=[_m6_safek_row()],
            )
        ],
    }
    errs = _check_supported_fragment_activation(snapshot)
    assert errs == [], f"clean supported row must not trigger; got: {errs}"


def test_m6_non_supported_derives_rows_ignored_by_activation_gate() -> None:
    """Derives rows whose body_witness is NOT `.safekDoraitaChumra`
    are not bound by the M6 supported-fragment activation gate — that
    gate narrows to the safek arm by kind. M7 Phase 7A's
    `.activeRuleConditions` arm is handled by the separate
    `_check_derives_witness_honest` gate (below)."""
    from tools.lean_audit.generate_report import _check_supported_fragment_activation

    # M7 Phase 7A: non-safek rows now carry `.activeRuleConditions`
    # (no `.absent` placeholder). The M6 supported-fragment gate
    # checks kind == 'safek_doraita_chumra' and returns early for
    # anything else.
    non_supported = {
        "world": "mechaber",
        "predicate": "forbidden",
        "args": ["achiila", "beef", "ctx_normal"],
        "witness_rule": "r_bb_beheima_achiila",
        "body_witness": {
            "kind": "active_rule_conditions",
            "rule": "r_bb_beheima_achiila",
            "world": "mechaber",
            "conditions_met_flag": True,
        },
    }
    snapshot = {
        "grounded": _m6_grounded(active=[]),  # no active rows at all
        "scenarios": [
            _m4_scenario_template(
                id="probe",
                derives_typed=[non_supported],
            )
        ],
    }
    errs = _check_supported_fragment_activation(snapshot)
    assert errs == [], f"non-supported rows must not trigger the activation gate; got: {errs}"


# --- M6 Task 11 closeout: safek honesty gate ---------------------------------


def test_m6_safek_doraita_heter_conclusion_is_flagged() -> None:
    """Safek honesty regression: if a .safekDoraitaChumra row concludes
    'heter' instead of 'forbidden', the gate must fire."""
    from tools.lean_audit.generate_report import _check_safek_doraita_forbidden

    row = _m6_safek_row(predicate="heter")
    snapshot = {
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                derives_typed=[row],
            )
        ],
    }
    errs = _check_safek_doraita_forbidden(snapshot)
    assert any("safek honesty violation" in e for e in errs), (
        f"expected safek honesty violation; got: {errs}"
    )


def test_m6_safek_non_vacuity_fires_on_empty_catalog() -> None:
    """Catalog with zero .safekDoraitaChumra rows must trigger the
    non-vacuity guard — the Lean theorem would be extensionally
    vacuous otherwise."""
    from tools.lean_audit.generate_report import _check_safek_doraita_forbidden

    snapshot = {
        "scenarios": [
            _m4_scenario_template(id="probe-1"),
            _m4_scenario_template(id="probe-2"),
        ],
    }
    errs = _check_safek_doraita_forbidden(snapshot)
    assert any("non-vacuity regression" in e for e in errs), (
        f"expected non-vacuity error on empty catalog; got: {errs}"
    )


def test_m6_safek_clean_supported_row_passes() -> None:
    """Clean supported row — body_witness kind safek_doraita_chumra,
    predicate forbidden — passes the safek honesty gate."""
    from tools.lean_audit.generate_report import _check_safek_doraita_forbidden

    snapshot = {
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                derives_typed=[_m6_safek_row()],
            )
        ],
    }
    errs = _check_safek_doraita_forbidden(snapshot)
    assert errs == [], f"clean safek row must not trigger; got: {errs}"


def test_m6_gates_are_wired_into_cross_reference() -> None:
    """Both new gates must be invoked by `_check_cross_reference` so
    strict mode catches the violations end-to-end."""
    # Supported row with no grounded activation; also no safek-doraita
    # row → both gates fire.
    snapshot = {
        "unsupported": [],
        "level_assignment": [],
        "edges": [],
        "grounded": _m6_grounded(active=[]),
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                derives_typed=[_m6_safek_row(predicate="heter")],
            )
        ],
    }
    errs = _check_cross_reference([], [], snapshot)
    assert any("activation missing" in e for e in errs), (
        f"expected wired activation violation; got: {errs}"
    )
    assert any("safek honesty violation" in e for e in errs), (
        f"expected wired safek honesty violation; got: {errs}"
    )


# --- M7 Phase 7A Task 7A.5: universal derives-honesty gate -------------------


def _m7_active_rule_row(
    *,
    rule: str = "r_bb_beheima_achiila",
    world: str = "mechaber",
    conditions_met_flag: bool = True,
    predicate: str = "forbidden",
) -> dict:
    """Fixture: a derives_typed row carrying the M7 Phase 7A
    `.activeRuleConditions` body witness. Matches the shape emitted by
    `atom_normalize.py::_normalize_derives` on the universal arm."""
    return {
        "world": world,
        "predicate": predicate,
        "args": ["achiila", "beef", "ctx_normal"],
        "witness_rule": rule,
        "body_witness": {
            "kind": "active_rule_conditions",
            "rule": rule,
            "world": world,
            "conditions_met_flag": conditions_met_flag,
        },
    }


def test_m7_derives_witness_honest_safek_forbidden_passes() -> None:
    """Safek arm: body_witness.kind = 'safek_doraita_chumra' + predicate
    = 'forbidden' → the universal-honesty gate passes cleanly."""
    from tools.lean_audit.generate_report import _check_derives_witness_honest

    snapshot = {
        "grounded": _m6_grounded(active=[("r_safek_doraita_chumra_derives", "mechaber")]),
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                derives_typed=[_m6_safek_row()],
            )
        ],
    }
    errs = _check_derives_witness_honest(snapshot)
    assert errs == [], f"clean safek row must not trigger universal-honesty gate; got: {errs}"


def test_m7_derives_witness_honest_safek_heter_fails() -> None:
    """Safek arm: kind = 'safek_doraita_chumra' + predicate = 'heter'
    → the universal-honesty gate fires with a safek-arm violation."""
    from tools.lean_audit.generate_report import _check_derives_witness_honest

    snapshot = {
        "grounded": _m6_grounded(active=[("r_safek_doraita_chumra_derives", "mechaber")]),
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                derives_typed=[_m6_safek_row(predicate="heter")],
            )
        ],
    }
    errs = _check_derives_witness_honest(snapshot)
    assert any("safek arm" in e for e in errs), (
        f"expected safek-arm violation on heter conclusion; got: {errs}"
    )


def test_m7_derives_witness_honest_active_rule_conditions_met_passes() -> None:
    """Active-rule arm: kind = 'active_rule_conditions' +
    conditions_met_flag = True + (rule, world) in grounded.active_in_world
    → the universal-honesty gate passes cleanly."""
    from tools.lean_audit.generate_report import _check_derives_witness_honest

    snapshot = {
        "grounded": _m6_grounded(active=[("r_bb_beheima_achiila", "mechaber")]),
        "scenarios": [
            _m4_scenario_template(
                id="probe",
                derives_typed=[_m7_active_rule_row()],
            )
        ],
    }
    errs = _check_derives_witness_honest(snapshot)
    assert errs == [], f"clean active-rule row must not trigger; got: {errs}"


def test_m7_derives_witness_honest_active_rule_false_flag_fails() -> None:
    """Active-rule arm: conditions_met_flag = False must never reach
    the gate — the extractor is supposed to route the row to
    `no-active-rule-witness` unsupported instead. If a row DOES slip
    through with flag = False, the universal-honesty gate fires."""
    from tools.lean_audit.generate_report import _check_derives_witness_honest

    snapshot = {
        "grounded": _m6_grounded(active=[("r_bb_beheima_achiila", "mechaber")]),
        "scenarios": [
            _m4_scenario_template(
                id="probe",
                derives_typed=[_m7_active_rule_row(conditions_met_flag=False)],
            )
        ],
    }
    errs = _check_derives_witness_honest(snapshot)
    assert any("conditions-met flag violation" in e for e in errs), (
        f"expected conditions-met flag violation; got: {errs}"
    )


def test_m7_derives_witness_honest_active_rule_overridden_fails() -> None:
    """M7 Phase 7A closeout follow-up: active-rule arm's
    `activeInWorldReflected` hypothesis is `membership ∧ ¬ override`
    (see lean/Mistaber/Bridge/Grounded.lean). The universal-honesty
    gate must mirror BOTH halves. A row with `(rule, world)` in
    `grounded.active_in_world` AND simultaneously silenced by a
    grounded override fails the Lean hypothesis, so the strict gate
    must flag it explicitly — otherwise a future catalog would pass
    the membership check while breaking the Lean theorem silently."""
    from tools.lean_audit.generate_report import _check_derives_witness_honest

    snapshot = {
        "grounded": _m6_grounded(
            active=[("r_bb_beheima_achiila", "mechaber")],
            override_=[("r_bb_beheima_achiila", "r_other", "mechaber")],
        ),
        "scenarios": [
            _m4_scenario_template(
                id="probe",
                derives_typed=[_m7_active_rule_row()],
            )
        ],
    }
    errs = _check_derives_witness_honest(snapshot)
    assert any("active_in_world overridden" in e for e in errs), (
        f"expected active_in_world override violation; got: {errs}"
    )


def test_m7_derives_witness_honest_unknown_kind_fails() -> None:
    """Regression guard: any `body_witness.kind` that is not one of
    the two M7 arms (including the retired `.absent` placeholder)
    must trip the universal-honesty gate."""
    from tools.lean_audit.generate_report import _check_derives_witness_honest

    legacy_absent = {
        "world": "mechaber",
        "predicate": "forbidden",
        "args": ["achiila", "beef", "ctx_normal"],
        "witness_rule": "r_bb_beheima_achiila",
        "body_witness": {"kind": "absent", "rule": "r_bb_beheima_achiila"},
    }
    snapshot = {
        "grounded": _m6_grounded(active=[]),
        "scenarios": [
            _m4_scenario_template(id="probe", derives_typed=[legacy_absent]),
        ],
    }
    errs = _check_derives_witness_honest(snapshot)
    assert any("unknown kind" in e for e in errs), (
        f"expected unknown-kind violation on legacy .absent payload; got: {errs}"
    )


def test_m7_derives_witness_honest_active_rule_missing_grounded_fails() -> None:
    """Active-rule arm: conditions_met_flag = True but (rule, world)
    NOT in grounded.active_in_world → the `activeInWorldReflected`
    hypothesis on the Lean paper theorem is unsatisfiable, and the
    gate must fire."""
    from tools.lean_audit.generate_report import _check_derives_witness_honest

    snapshot = {
        "grounded": _m6_grounded(active=[]),  # no grounded activation
        "scenarios": [
            _m4_scenario_template(
                id="probe",
                derives_typed=[_m7_active_rule_row()],
            )
        ],
    }
    errs = _check_derives_witness_honest(snapshot)
    assert any("missing active_in_world membership" in e for e in errs), (
        f"expected missing-active_in_world violation; got: {errs}"
    )


def test_m7_derives_witness_honest_gate_is_wired_into_cross_reference() -> None:
    """Cross-reference integration: a heter-safek row makes the
    universal-honesty gate fire through `_check_cross_reference`."""
    snapshot = {
        "unsupported": [],
        "level_assignment": [],
        "edges": [],
        "grounded": _m6_grounded(active=[("r_safek_doraita_chumra_derives", "mechaber")]),
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                derives_typed=[_m6_safek_row(predicate="heter")],
            )
        ],
    }
    errs = _check_cross_reference([], [], snapshot)
    assert any("derives witness-honesty violation (safek arm)" in e for e in errs), (
        f"expected wired universal-honesty violation; got: {errs}"
    )


# --- M7 Phase 7B Task 7B.2: universal safek-integrity gate ------------------


def _m7b_unresolved_tuple(
    *,
    world: str = "mechaber",
    action: str = "achiila",
    subject: str = "mystery_food",
    context: str = "ctx_normal",
) -> dict:
    """Fixture: a `unresolved_safek_typed` row matching the Python
    emitter shape (`tools/lean_audit/atom_normalize.py` M7 Phase 7B)."""
    return {"world": world, "action": action, "subject": subject, "context": context}


def _m7b_permitted_derives_row(
    *,
    world: str = "mechaber",
    action: str = "achiila",
    subject: str = "mystery_food",
    context: str = "ctx_normal",
    rule: str = "r_bb_beheima_achiila",
) -> dict:
    """Fixture: a hypothetical permitted derives row matching the
    `(Act, F, Ctx)` head shape at `engine/safek.lp:48`. Today's
    pinned catalog does NOT emit any such row — this fixture exists
    so the gate has a failure-mode regression test."""
    return {
        "world": world,
        "predicate": "permitted",
        "args": [action, subject, context],
        "witness_rule": rule,
        "body_witness": {
            "kind": "active_rule_conditions",
            "rule": rule,
            "world": world,
            "conditions_met_flag": True,
        },
    }


def test_m7b_no_permission_under_unresolved_clean_passes() -> None:
    """Scenario with an unresolved safek + a forbidden-predicate
    derives row at the same tuple passes the universal safek-integrity
    gate — this mirrors today's pinned catalog shape
    (yd-87-4-pos-safek-mechaber)."""
    from tools.lean_audit.generate_report import _check_no_permission_under_unresolved

    snapshot = {
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                unresolved_safek_typed=[_m7b_unresolved_tuple()],
                derives_typed=[_m6_safek_row()],  # predicate = "forbidden"
            )
        ],
    }
    errs = _check_no_permission_under_unresolved(snapshot)
    assert errs == [], f"clean safek+forbidden row must not trigger; got: {errs}"


def test_m7b_no_permission_under_unresolved_permitted_same_tuple_fails() -> None:
    """Regression guard: a permitted derives row at the SAME tuple as
    an unresolved safek violates the ASP integrity constraint
    (`engine/safek.lp:48`) and the Lean theorem's hypothesis. The
    gate must flag this explicitly."""
    from tools.lean_audit.generate_report import _check_no_permission_under_unresolved

    snapshot = {
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                unresolved_safek_typed=[_m7b_unresolved_tuple()],
                derives_typed=[_m7b_permitted_derives_row()],
            )
        ],
    }
    errs = _check_no_permission_under_unresolved(snapshot)
    assert any("no-permission-under-unresolved violation" in e for e in errs), (
        f"expected no-permission-under-unresolved violation; got: {errs}"
    )


def test_m7b_no_permission_under_unresolved_no_unresolved_is_trivial() -> None:
    """A scenario with zero unresolved safek entries cannot violate
    the constraint — the gate is trivially satisfied regardless of
    what derives rows the scenario carries (including permitted
    ones)."""
    from tools.lean_audit.generate_report import _check_no_permission_under_unresolved

    snapshot = {
        "scenarios": [
            _m4_scenario_template(
                id="probe-no-unresolved",
                unresolved_safek_typed=[],  # explicit empty
                derives_typed=[_m7b_permitted_derives_row()],
            )
        ],
    }
    errs = _check_no_permission_under_unresolved(snapshot)
    assert errs == [], f"no unresolved safek → gate trivially satisfied; got: {errs}"


def test_m7b_no_permission_under_unresolved_different_tuple_passes() -> None:
    """A permitted derives row with a DIFFERENT (world, act, subj, ctx)
    tuple than the unresolved safek does not violate the constraint."""
    from tools.lean_audit.generate_report import _check_no_permission_under_unresolved

    snapshot = {
        "scenarios": [
            _m4_scenario_template(
                id="probe-distinct-tuples",
                unresolved_safek_typed=[_m7b_unresolved_tuple(subject="mystery_food")],
                derives_typed=[_m7b_permitted_derives_row(subject="other_food")],
            )
        ],
    }
    errs = _check_no_permission_under_unresolved(snapshot)
    assert errs == [], f"distinct tuples must not trigger; got: {errs}"


def test_m7b_no_permission_under_unresolved_gate_is_wired_into_cross_reference() -> None:
    """Cross-reference integration: a permitted derives row at the
    same tuple as an unresolved safek fires through
    `_check_cross_reference`."""
    snapshot = {
        "unsupported": [],
        "level_assignment": [],
        "edges": [],
        "grounded": _m6_grounded(active=[("r_bb_beheima_achiila", "mechaber")]),
        "scenarios": [
            _m4_scenario_template(
                id="yd-87-4-pos-safek-mechaber",
                unresolved_safek_typed=[_m7b_unresolved_tuple()],
                derives_typed=[_m7b_permitted_derives_row()],
            )
        ],
    }
    errs = _check_cross_reference([], [], snapshot)
    assert any("no-permission-under-unresolved violation" in e for e in errs), (
        f"expected wired safek-integrity violation; got: {errs}"
    )


# --- M7 Phase 7C: derivation-preserves-source gate (Task 7C.4 strict mirror) --


def _m7c_derives_row(
    *,
    witness_rule: str = "r_safek_doraita_chumra_derives",
    predicate: str = "forbidden",
) -> dict:
    """Minimal derives row for 7C gate tests. Keeps body_witness
    shape compatible with M7 Phase 7A gates so wiring tests don't
    regress other gates."""
    return {
        "world": "mechaber",
        "predicate": predicate,
        "args": ["achiila", "mystery_food", "ctx_normal"],
        "witness_rule": witness_rule,
        "body_witness": {
            "kind": "safek_doraita_chumra",
            "world": "mechaber",
            "action": "achiila",
            "subject": "mystery_food",
            "context": "ctx_normal",
            "madrega": "d_oraita",
        },
    }


def test_m7c_derives_witness_rule_in_rules_passes() -> None:
    """Clean case: witness_rule is present in snapshot.rules."""
    from tools.lean_audit.generate_report import _check_derives_witness_rules_in_rules

    snapshot = {
        "rules": [{"id": "r_safek_doraita_chumra_derives"}],
        "scenarios": [
            _m4_scenario_template(
                id="good",
                derives_typed=[_m7c_derives_row()],
            )
        ],
    }
    errs = _check_derives_witness_rules_in_rules(snapshot)
    assert errs == [], f"clean witness_rule → no errors; got: {errs}"


def test_m7c_derives_witness_rule_missing_from_rules_fails() -> None:
    """Witness rule NOT in snapshot.rules → strict gate fires with a
    named violation message, pointing at the Lean theorem it backs."""
    from tools.lean_audit.generate_report import _check_derives_witness_rules_in_rules

    snapshot = {
        "rules": [{"id": "some_other_rule"}],
        "scenarios": [
            _m4_scenario_template(
                id="bad",
                derives_typed=[_m7c_derives_row(witness_rule="nonexistent_rule")],
            )
        ],
    }
    errs = _check_derives_witness_rules_in_rules(snapshot)
    assert errs, "expected a violation for missing witness rule"
    assert any("derivation-preserves-source violation" in e for e in errs), (
        f"violation message missing named tag: {errs}"
    )
    assert any("nonexistent_rule" in e for e in errs), (
        f"violation message must name the missing rule: {errs}"
    )


def test_m7c_derives_empty_witness_rule_skipped() -> None:
    """An empty `witness_rule` field is already caught by an earlier
    witness-rule-present gate (milestone 5). The 7C gate skips it
    rather than duplicating the error so error messages don't
    double up."""
    from tools.lean_audit.generate_report import _check_derives_witness_rules_in_rules

    snapshot = {
        "rules": [],
        "scenarios": [
            _m4_scenario_template(
                id="empty-witness",
                derives_typed=[_m7c_derives_row(witness_rule="")],
            )
        ],
    }
    errs = _check_derives_witness_rules_in_rules(snapshot)
    assert errs == [], f"empty witness_rule should be skipped here; got: {errs}"


def test_m7c_derives_witness_rules_gate_is_wired_into_cross_reference() -> None:
    """Cross-reference integration: a missing witness rule propagates
    up through `_check_cross_reference` so `--strict` surfaces it."""
    snapshot = {
        "unsupported": [],
        "level_assignment": [],
        "edges": [],
        "rules": [{"id": "some_other_rule"}],
        "grounded": _m6_grounded(active=[("r_bb_beheima_achiila", "mechaber")]),
        "scenarios": [
            _m4_scenario_template(
                id="wired-probe",
                derives_typed=[_m7c_derives_row(witness_rule="nonexistent_rule")],
            )
        ],
    }
    errs = _check_cross_reference([], [], snapshot)
    assert any("derivation-preserves-source violation" in e for e in errs), (
        f"expected wired derivation-preserves-source violation; got: {errs}"
    )


# --- M7 Phase 7D.1: grounded-vs-edges bi-inclusion gate ---------------------


def _m7d_grounded_with_accessible(
    accessible: list[tuple[str, str]],
) -> dict:
    """Grounded fragment carrying an `accessible/2` list. Uses ASP-style
    capital field names `C`/`P` mirroring the real extractor output."""
    return {
        "atoms": {
            "accessible": [{"C": c, "P": p} for c, p in accessible],
            "active_in_world": [],
            "override": [],
        }
    }


def test_m7d_grounded_accessible_agrees_with_edges_clean_passes() -> None:
    """When grounded `accessible/2` and `s.edges` agree on (child, parent)
    pairs, the bi-inclusion gate accepts."""
    from tools.lean_audit.generate_report import _check_grounded_accessible_agrees_with_edges

    snapshot = {
        "edges": [
            {"child": "ashk_ah", "parent": "gra"},
            {"child": "rema", "parent": "mechaber"},
        ],
        "grounded": _m7d_grounded_with_accessible([("ashk_ah", "gra"), ("rema", "mechaber")]),
    }
    errs = _check_grounded_accessible_agrees_with_edges(snapshot)
    assert errs == [], f"matching channels must pass the gate; got: {errs}"


def test_m7d_grounded_only_row_trips_gate() -> None:
    """A grounded `accessible/2` row with no matching `s.edges` row
    violates `groundedAccessibleCoveredByEdges`."""
    from tools.lean_audit.generate_report import _check_grounded_accessible_agrees_with_edges

    snapshot = {
        "edges": [],
        "grounded": _m7d_grounded_with_accessible([("ashk_ah", "gra")]),
    }
    errs = _check_grounded_accessible_agrees_with_edges(snapshot)
    assert any("groundedAccessibleCoveredByEdges" in e for e in errs), (
        f"expected grounded-only violation; got: {errs}"
    )


def test_m7d_edges_only_row_trips_gate() -> None:
    """An `s.edges` row with no matching grounded `accessible/2` row
    violates `edgesCoveredByGroundedAccessible`."""
    from tools.lean_audit.generate_report import _check_grounded_accessible_agrees_with_edges

    snapshot = {
        "edges": [{"child": "rema", "parent": "mechaber"}],
        "grounded": _m7d_grounded_with_accessible([]),
    }
    errs = _check_grounded_accessible_agrees_with_edges(snapshot)
    assert any("edgesCoveredByGroundedAccessible" in e for e in errs), (
        f"expected edges-only violation; got: {errs}"
    )


def test_m7d_grounded_accessible_gate_is_wired_into_cross_reference() -> None:
    """End-to-end wiring: the gate fires through `_check_cross_reference`
    so `--strict` surfaces bi-inclusion drift."""
    snapshot = {
        "unsupported": [],
        "level_assignment": [
            {"world": "ashk_ah", "level": 2},
            {"world": "gra", "level": 1},
        ],
        "edges": [{"child": "ashk_ah", "parent": "gra"}],
        "grounded": _m7d_grounded_with_accessible(
            []  # grounding disagrees with flat-fact edges
        ),
        "scenarios": [],
        "rules": [],
    }
    errs = _check_cross_reference([], [], snapshot)
    assert any("edgesCoveredByGroundedAccessible" in e for e in errs), (
        f"expected wired grounded-vs-edges violation; got: {errs}"
    )


# --- M9 Phase 9A.6: runtime_activation_complete_pinned gate ------------------


def _m9_grounded_with_active_in_world(
    active: list[tuple[str, str]],
) -> dict:
    """Grounded fragment carrying an `active_in_world/2` list. Uses
    ASP-style capital field names `R`/`W` mirroring the real extractor
    output (same pattern as `_m7d_grounded_with_accessible`)."""
    return {
        "atoms": {
            "accessible": [],
            "active_in_world": [{"R": r, "W": w} for r, w in active],
            "override": [],
        }
    }


def test_m9_runtime_activation_complete_pinned_happy_path_on_live_snapshot() -> None:
    """On the live repo snapshot, the clingo grounder has materialized
    the one-hop closure of scope inheritance. The gate must return an
    empty error list."""
    import json
    from pathlib import Path

    from tools.lean_audit.generate_report import (
        _check_runtime_activation_complete_pinned,
    )

    snapshot_path = Path(__file__).resolve().parents[3] / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_runtime_activation_complete_pinned(snapshot)
    assert errs == [], (
        f"live snapshot must satisfy runtimeActivationCompletePinned "
        f"(266 active_in_world atoms x 9 edges); got {len(errs)} "
        f"violation(s): first = {errs[:1]}"
    )


def test_m9_runtime_activation_missing_propagation_trips_gate() -> None:
    """Synthetic violation: grounded atom (r1, wParent) plus an edge
    (wChild <- wParent) but no grounded atom (r1, wChild). The gate
    must flag the missing one-hop propagation."""
    from tools.lean_audit.generate_report import (
        _check_runtime_activation_complete_pinned,
    )

    snapshot = {
        "grounded": _m9_grounded_with_active_in_world([("r1", "wParent")]),
        "edges": [{"child": "wChild", "parent": "wParent"}],
    }
    errs = _check_runtime_activation_complete_pinned(snapshot)
    assert len(errs) == 1, f"expected exactly one violation; got: {errs}"
    assert "runtimeActivationCompletePinned violation" in errs[0]
    assert "'r1'" in errs[0]
    assert "'wChild'" in errs[0]
    assert "'wParent'" in errs[0]


def test_m9_runtime_activation_vacuous_when_no_matching_edges() -> None:
    """When no edge has `parent` matching any grounded atom's `W`, the
    hypothesis is vacuously satisfied. The gate must return empty."""
    from tools.lean_audit.generate_report import (
        _check_runtime_activation_complete_pinned,
    )

    snapshot = {
        "grounded": _m9_grounded_with_active_in_world([("r1", "wA")]),
        "edges": [{"child": "wB", "parent": "wC"}],
    }
    errs = _check_runtime_activation_complete_pinned(snapshot)
    assert errs == [], f"vacuous case must pass; got: {errs}"


def test_m9_runtime_activation_propagation_present_passes() -> None:
    """Grounded (r1, wParent) + edge (wChild <- wParent) + grounded
    (r1, wChild) — the propagation is materialized, so the gate
    accepts."""
    from tools.lean_audit.generate_report import (
        _check_runtime_activation_complete_pinned,
    )

    snapshot = {
        "grounded": _m9_grounded_with_active_in_world([("r1", "wParent"), ("r1", "wChild")]),
        "edges": [{"child": "wChild", "parent": "wParent"}],
    }
    errs = _check_runtime_activation_complete_pinned(snapshot)
    assert errs == [], f"materialized propagation must pass; got: {errs}"


def test_m9_runtime_activation_gate_is_wired_into_cross_reference() -> None:
    """End-to-end wiring: the gate fires through `_check_cross_reference`
    so `--strict` surfaces clingo-propagation drift."""
    snapshot = {
        "unsupported": [],
        "level_assignment": [
            {"world": "wChild", "level": 2},
            {"world": "wParent", "level": 1},
        ],
        "edges": [{"child": "wChild", "parent": "wParent"}],
        "grounded": _m9_grounded_with_active_in_world(
            [("r1", "wParent")]  # missing (r1, wChild) propagation
        ),
        "scenarios": [],
        "rules": [],
    }
    errs = _check_cross_reference([], [], snapshot)
    assert any("runtimeActivationCompletePinned violation" in e for e in errs), (
        f"expected wired runtime-activation violation; got: {errs}"
    )


# --- M7 Phase 7D.3: holds-covered-by-holds_via gate --------------------------


def _m7d_holds_typed_row(
    world: str = "mechaber",
    predicate: str = "issur",
    args: list[str] | None = None,
) -> dict:
    return {"world": world, "predicate": predicate, "args": args or ["achiila", "m1", "d_oraita"]}


def _m7d_holds_via_typed_row(
    world: str = "mechaber",
    predicate: str = "issur",
    args: list[str] | None = None,
    origin_kind: str = "asserted",
    source_world: str | None = None,
) -> dict:
    origin: dict = {"kind": origin_kind}
    if origin_kind == "inherited" and source_world is not None:
        origin["source_world"] = source_world
    return {
        "world": world,
        "predicate": predicate,
        "args": args or ["achiila", "m1", "d_oraita"],
        "origin": origin,
    }


def test_m7d_holds_covered_clean_scenario_passes() -> None:
    """Every typed `holds` atom has a matching `holds_via` cover —
    gate accepts."""
    from tools.lean_audit.generate_report import _check_holds_covered_by_holds_via

    scenario = _m4_scenario_template(
        id="covered-probe",
        holds_typed=[_m7d_holds_typed_row()],
        holds_via_typed=[_m7d_holds_via_typed_row()],
    )
    errs = _check_holds_covered_by_holds_via({"scenarios": [scenario]})
    assert errs == [], f"covered holds must pass; got: {errs}"


def test_m7d_holds_not_covered_trips_gate() -> None:
    """A typed `holds` atom with no matching `holds_via` cover
    violates `holdsCoveredByHoldsVia`."""
    from tools.lean_audit.generate_report import _check_holds_covered_by_holds_via

    scenario = _m4_scenario_template(
        id="uncovered-probe",
        holds_typed=[_m7d_holds_typed_row(args=["achiila", "orphan_food", "d_oraita"])],
        # Cover atom has different args — match fails.
        holds_via_typed=[_m7d_holds_via_typed_row(args=["achiila", "m1", "d_oraita"])],
    )
    errs = _check_holds_covered_by_holds_via({"scenarios": [scenario]})
    assert any("holds-cover violation" in e for e in errs), (
        f"expected holds-cover violation; got: {errs}"
    )
    assert any("uncovered-probe" in e for e in errs)


def test_m7d_holds_world_mismatch_trips_gate() -> None:
    """A `holds` atom and candidate `holds_via` atom with mismatched
    worlds do not count as a cover."""
    from tools.lean_audit.generate_report import _check_holds_covered_by_holds_via

    scenario = _m4_scenario_template(
        id="world-mismatch",
        holds_typed=[_m7d_holds_typed_row(world="mechaber")],
        holds_via_typed=[_m7d_holds_via_typed_row(world="rema")],
    )
    errs = _check_holds_covered_by_holds_via({"scenarios": [scenario]})
    assert any("holds-cover violation" in e for e in errs), (
        f"expected world-mismatch cover violation; got: {errs}"
    )


def test_m7d_holds_cover_with_inherited_origin_is_accepted() -> None:
    """An inherited-origin `holds_via` cover atom counts — the matching
    is on (world, predicate, args); the theorem dispatches on origin
    downstream via `reflected_implies_abstract_inherited`."""
    from tools.lean_audit.generate_report import _check_holds_covered_by_holds_via

    scenario = _m4_scenario_template(
        id="inherited-cover",
        holds_typed=[_m7d_holds_typed_row()],
        holds_via_typed=[
            _m7d_holds_via_typed_row(origin_kind="inherited", source_world="mechaber"),
        ],
    )
    errs = _check_holds_covered_by_holds_via({"scenarios": [scenario]})
    assert errs == [], f"inherited cover must count; got: {errs}"


def test_m7d_holds_cover_gate_is_wired_into_cross_reference() -> None:
    """End-to-end wiring: the gate fires through `_check_cross_reference`
    so `--strict` surfaces catalog drift."""
    scenario = _m4_scenario_template(
        id="wired-cover-probe",
        holds_typed=[_m7d_holds_typed_row(args=["achiila", "orphan_food", "d_oraita"])],
        holds_via_typed=[_m7d_holds_via_typed_row(args=["achiila", "m1", "d_oraita"])],
    )
    snapshot = {
        "unsupported": [],
        "level_assignment": [],
        "edges": [],
        "rules": [],
        "grounded": {"atoms": {"accessible": [], "active_in_world": [], "override": []}},
        "scenarios": [scenario],
    }
    errs = _check_cross_reference([], [], snapshot)
    assert any("holds-cover violation" in e for e in errs), (
        f"expected wired holds-cover violation; got: {errs}"
    )


# --- M10 Phase 10A.0: no-duplicate-reflected-holds gate -----------------------


def test_m10a0_no_duplicate_reflected_holds_happy_path_on_live_snapshot() -> None:
    """On the live repo snapshot, every scenario's `holds_typed` list is
    Nodup on the `(world, predicate, args)` projection. The gate must
    return an empty error list."""
    import json
    from pathlib import Path

    from tools.lean_audit.generate_report import _check_no_duplicate_reflected_holds

    snapshot_path = Path(__file__).resolve().parents[3] / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_no_duplicate_reflected_holds(snapshot)
    assert errs == [], (
        f"live snapshot must satisfy noDuplicateReflectedHolds "
        f"(every holds_typed projection is Nodup); got {len(errs)} "
        f"violation(s): first = {errs[:1]}"
    )


def test_m10a0_no_duplicate_reflected_holds_detects_duplicate() -> None:
    """Synthetic violation: a scenario with two identical `holds_typed`
    rows must trip the gate."""
    from tools.lean_audit.generate_report import _check_no_duplicate_reflected_holds

    dup_row = {"world": "mechaber", "predicate": "issur", "args": ["achiila", "m1", "d_oraita"]}
    scenario = _m4_scenario_template(
        id="dup-probe",
        holds_typed=[dup_row, dup_row],
    )
    errs = _check_no_duplicate_reflected_holds({"scenarios": [scenario]})
    assert any("noDuplicateReflectedHolds violation" in e for e in errs), (
        f"expected noDuplicateReflectedHolds violation; got: {errs}"
    )
    assert any("dup-probe" in e for e in errs)


def test_m10a0_no_duplicate_reflected_holds_vacuous_empty_scenarios() -> None:
    """Empty or absent scenarios are vacuously Nodup — gate accepts."""
    from tools.lean_audit.generate_report import _check_no_duplicate_reflected_holds

    assert _check_no_duplicate_reflected_holds({"scenarios": []}) == []
    assert _check_no_duplicate_reflected_holds({}) == []
    # Also accept scenarios whose holds_typed is empty.
    scenario = _m4_scenario_template(id="empty-holds", holds_typed=[])
    assert _check_no_duplicate_reflected_holds({"scenarios": [scenario]}) == []


# --- M10 Phase 10A.1: world-local-consistency gate ----------------------------


def _m10a1_derives_typed_row(
    predicate: str = "forbidden",
    args: list[str] | None = None,
    world: str = "mechaber",
) -> dict:
    return {
        "world": world,
        "predicate": predicate,
        "args": args or ["achiila", "m1", "ctx_normal"],
        "witness_rule": "r_safek_doraita_chumra_derives",
        "body_witness": {
            "kind": "safek_doraita_chumra",
            "world": world,
            "action": "achiila",
            "subject": args[1] if args and len(args) > 1 else "m1",
            "context": args[2] if args and len(args) > 2 else "ctx_normal",
            "madrega": "d_oraita",
        },
    }


def test_m10a1_world_local_consistency_happy_path_on_live_snapshot() -> None:
    """On the live repo snapshot, no scenario carries both `forbidden`
    and `heter` derives at the same subject. The gate must return an
    empty error list."""
    import json
    from pathlib import Path

    from tools.lean_audit.generate_report import _check_world_local_consistency

    snapshot_path = Path(__file__).resolve().parents[3] / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_world_local_consistency(snapshot)
    assert errs == [], (
        f"live snapshot must satisfy worldLocalIssurHeterDisjoint "
        f"(no scenario carries forbidden + heter at same args); got "
        f"{len(errs)} violation(s): first = {errs[:1]}"
    )


def test_m10a1_world_local_consistency_detects_conflict() -> None:
    """Synthetic violation: a scenario with both a `forbidden` and a
    `heter` derives row at the same args tuple must trip the gate."""
    from tools.lean_audit.generate_report import _check_world_local_consistency

    args = ["achiila", "m1", "ctx_normal"]
    scenario = _m4_scenario_template(
        id="conflict-probe",
        derives_typed=[
            _m10a1_derives_typed_row(predicate="forbidden", args=args),
            _m10a1_derives_typed_row(predicate="heter", args=args),
        ],
    )
    errs = _check_world_local_consistency({"scenarios": [scenario]})
    assert any("worldLocalIssurHeterDisjoint violation" in e for e in errs), (
        f"expected worldLocalIssurHeterDisjoint violation; got: {errs}"
    )
    assert any("conflict-probe" in e for e in errs)


def test_m10a1_world_local_consistency_vacuous_different_subjects() -> None:
    """Two derives rows at different args tuples — one forbidden, one
    heter — do not trip the gate (the disjointness is per-subject)."""
    from tools.lean_audit.generate_report import _check_world_local_consistency

    scenario = _m4_scenario_template(
        id="different-subjects",
        derives_typed=[
            _m10a1_derives_typed_row(predicate="forbidden", args=["achiila", "m1", "ctx_normal"]),
            _m10a1_derives_typed_row(predicate="heter", args=["achiila", "m2", "ctx_normal"]),
        ],
    )
    errs = _check_world_local_consistency({"scenarios": [scenario]})
    assert errs == [], f"different-subject forbidden/heter must pass; got: {errs}"
    # Also: empty-scenarios vacuous path.
    assert _check_world_local_consistency({"scenarios": []}) == []
    assert _check_world_local_consistency({}) == []


# --- M10 Phase 10A.2: path-insensitive-inheritance gate -----------------------


def test_m10a2_path_insensitive_inheritance_happy_path_on_live_snapshot() -> None:
    """On the live repo snapshot, every `holds_typed` atom has a cover
    with one of the three structural origin kinds. The gate must
    return an empty error list."""
    import json
    from pathlib import Path

    from tools.lean_audit.generate_report import _check_path_insensitive_inheritance

    snapshot_path = Path(__file__).resolve().parents[3] / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_path_insensitive_inheritance(snapshot)
    assert errs == [], (
        f"live snapshot must satisfy pathInsensitiveInheritance "
        f"(every holds_typed atom has a cover with a structural origin "
        f"kind); got {len(errs)} violation(s): first = {errs[:1]}"
    )


def test_m10a2_path_insensitive_inheritance_missing_cover_trips_gate() -> None:
    """Synthetic violation: a holds atom with no matching cover must
    trip the gate."""
    from tools.lean_audit.generate_report import _check_path_insensitive_inheritance

    scenario = _m4_scenario_template(
        id="missing-cover-probe",
        holds_typed=[_m7d_holds_typed_row(args=["achiila", "orphan_food", "d_oraita"])],
        holds_via_typed=[_m7d_holds_via_typed_row(args=["achiila", "m1", "d_oraita"])],
    )
    errs = _check_path_insensitive_inheritance({"scenarios": [scenario]})
    assert any("pathInsensitiveInheritance violation" in e for e in errs), (
        f"expected pathInsensitiveInheritance violation; got: {errs}"
    )
    assert any("missing-cover-probe" in e for e in errs)
    assert any("no matching" in e for e in errs)


def test_m10a2_path_insensitive_inheritance_non_exhaustive_origin_trips_gate() -> None:
    """Synthetic violation: a cover atom with an origin.kind outside
    {asserted, endorsed, inherited} must trip the gate — the Lean
    case-split is exhaustive over the three RHoldsOrigin constructors."""
    from tools.lean_audit.generate_report import _check_path_insensitive_inheritance

    bad_cover = {
        "world": "mechaber",
        "predicate": "issur",
        "args": ["achiila", "m1", "d_oraita"],
        "origin": {"kind": "unknown-kind"},
    }
    scenario = _m4_scenario_template(
        id="bad-origin-probe",
        holds_typed=[_m7d_holds_typed_row()],
        holds_via_typed=[bad_cover],
    )
    errs = _check_path_insensitive_inheritance({"scenarios": [scenario]})
    assert any("non-exhaustive origin.kind" in e for e in errs), (
        f"expected non-exhaustive origin.kind violation; got: {errs}"
    )
    assert any("bad-origin-probe" in e for e in errs)


def test_m10a2_path_insensitive_inheritance_vacuous_empty_scenarios() -> None:
    """Empty scenarios are vacuously fine — no holds atoms to cover."""
    from tools.lean_audit.generate_report import _check_path_insensitive_inheritance

    assert _check_path_insensitive_inheritance({"scenarios": []}) == []
    assert _check_path_insensitive_inheritance({}) == []
    scenario = _m4_scenario_template(id="empty-scenario", holds_typed=[], holds_via_typed=[])
    assert _check_path_insensitive_inheritance({"scenarios": [scenario]}) == []


# --- M11 Phase 11A.0: typed-atoms-roundtrip-faithful gate ---------------------


def test_m11a0_typed_atoms_roundtrip_faithful_happy_path_on_live_snapshot() -> None:
    """On the live repo snapshot, every scenario's `normalization_counts`
    satisfies `raw == typed` AND `unsupported == 0` per predicate class.
    The gate must return an empty error list."""
    import json
    from pathlib import Path

    from tools.lean_audit.generate_report import _check_typed_atoms_roundtrip_faithful

    snapshot_path = Path(__file__).resolve().parents[3] / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_typed_atoms_roundtrip_faithful(snapshot)
    assert errs == [], f"expected empty but got: {errs}"


def test_m11a0_typed_atoms_roundtrip_faithful_detects_raw_typed_mismatch() -> None:
    """A scenario whose `normalization_counts` has raw != typed must
    trip the gate with a message naming the scenario id and predicate
    class — silent atom loss between raw parsing and typed
    normalization."""
    from tools.lean_audit.generate_report import _check_typed_atoms_roundtrip_faithful

    snapshot = {
        "scenarios": [
            {
                "id": "sc_bad",
                "normalization_counts": {
                    "holds": {"raw": 10, "typed": 8, "unsupported": 0},
                },
            },
        ],
    }
    errs = _check_typed_atoms_roundtrip_faithful(snapshot)
    assert len(errs) == 1, f"expected 1 error, got {len(errs)}: {errs}"
    assert "sc_bad" in errs[0]
    assert "holds" in errs[0]


def test_m11a0_typed_atoms_roundtrip_faithful_detects_unsupported_nonzero() -> None:
    """A non-empty `unsupported` bucket must trip the gate — the typed
    grammar should accept every raw atom on the pinned catalog."""
    from tools.lean_audit.generate_report import _check_typed_atoms_roundtrip_faithful

    snapshot = {
        "scenarios": [
            {
                "id": "sc_unsupp",
                "normalization_counts": {
                    "safek": {"raw": 5, "typed": 5, "unsupported": 2},
                },
            },
        ],
    }
    errs = _check_typed_atoms_roundtrip_faithful(snapshot)
    assert len(errs) == 1, f"expected 1 error, got {len(errs)}: {errs}"
    assert "sc_unsupp" in errs[0]
    assert "safek" in errs[0]


# --- M11 Phase 11A.1: priorities grounded-output reflection gate --------------


def test_m11a1_priorities_grounded_output_reflected_happy_path_on_live_snapshot() -> None:
    """On the live repo snapshot, `snapshot.grounded.atoms` carries
    all four channels {active_in_world, override, overridden, scope}
    produced by `priorities.lp`. Emptiness of any channel is OK;
    presence as a key is required."""
    import json
    from pathlib import Path

    from tools.lean_audit.generate_report import (
        _check_priorities_grounded_output_reflected,
    )

    snapshot_path = Path(__file__).resolve().parents[3] / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_priorities_grounded_output_reflected(snapshot)
    assert errs == [], f"expected empty but got: {errs}"


def test_m11a1_priorities_grounded_output_reflected_detects_missing_channel() -> None:
    """A synthetic snapshot lacking the `active_in_world` channel must
    trip the gate with a message naming the missing channel."""
    from tools.lean_audit.generate_report import (
        _check_priorities_grounded_output_reflected,
    )

    snapshot = {
        "grounded": {
            "atoms": {
                # Deliberately omit "active_in_world".
                "override": [],
                "overridden": [],
                "scope": [],
            },
        },
    }
    errs = _check_priorities_grounded_output_reflected(snapshot)
    assert len(errs) == 1, f"expected 1 error, got {len(errs)}: {errs}"
    assert "active_in_world" in errs[0]


def test_m11a1_priorities_grounded_output_reflected_vacuous_empty_grounded() -> None:
    """A snapshot with an empty `grounded.atoms` (or missing entirely)
    trips the gate once per required channel — the gate treats absent
    keys as violations of the reflection contract."""
    from tools.lean_audit.generate_report import (
        _check_priorities_grounded_output_reflected,
    )

    errs = _check_priorities_grounded_output_reflected({})
    assert len(errs) == 4, f"expected 4 errors (one per required channel), got {len(errs)}: {errs}"
    # Confirm each required channel surfaces exactly once.
    for channel in ("active_in_world", "override", "overridden", "scope"):
        assert any(channel in e for e in errs), f"missing error for {channel!r}: {errs}"


# --- M11 Phase 11A.2: kripke_rules grounded-output reflection gate ------------


def test_m11a2_kripke_rules_grounded_output_reflected_happy_path_on_live_snapshot() -> None:
    """On the live repo snapshot, every scenario carries both
    `holds_typed` and `holds_via_typed` keys — the scenario-typed
    surface into which `kripke_rules.lp` output is reflected."""
    import json
    from pathlib import Path

    from tools.lean_audit.generate_report import (
        _check_kripke_rules_grounded_output_reflected,
    )

    snapshot_path = Path(__file__).resolve().parents[3] / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_kripke_rules_grounded_output_reflected(snapshot)
    assert errs == [], f"expected empty but got: {errs}"


def test_m11a2_kripke_rules_grounded_output_reflected_detects_missing_holds_typed() -> None:
    """A scenario lacking `holds_typed` must trip the gate with a
    message naming the scenario id and the missing field."""
    from tools.lean_audit.generate_report import (
        _check_kripke_rules_grounded_output_reflected,
    )

    snapshot = {
        "scenarios": [
            {
                "id": "sc_missing_holds_typed",
                # Deliberately omit "holds_typed".
                "holds_via_typed": [],
            },
        ],
    }
    errs = _check_kripke_rules_grounded_output_reflected(snapshot)
    assert len(errs) == 1, f"expected 1 error, got {len(errs)}: {errs}"
    assert "sc_missing_holds_typed" in errs[0]
    assert "holds_typed" in errs[0]


def test_m11a2_kripke_rules_grounded_output_reflected_vacuous_empty_scenarios() -> None:
    """Empty scenarios are vacuously fine — no scenarios to check for
    typed-key presence."""
    from tools.lean_audit.generate_report import (
        _check_kripke_rules_grounded_output_reflected,
    )

    assert _check_kripke_rules_grounded_output_reflected({"scenarios": []}) == []
    assert _check_kripke_rules_grounded_output_reflected({}) == []
    # A scenario with both typed keys present (even as empty lists) is
    # accepted; emptiness is not a violation.
    scenario = {"id": "empty-but-ok", "holds_typed": [], "holds_via_typed": []}
    assert _check_kripke_rules_grounded_output_reflected({"scenarios": [scenario]}) == []


def test_check_safek_grounded_output_reflected_happy_path() -> None:
    """On the live repo snapshot, every scenario carries the four
    scenario-typed safek channels — the surface into which `safek.lp`
    output is reflected."""
    import json
    from pathlib import Path

    from tools.lean_audit.generate_report import (
        _check_safek_grounded_output_reflected,
    )

    snapshot_path = Path(__file__).resolve().parents[3] / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_safek_grounded_output_reflected(snapshot)
    assert errs == [], f"expected empty but got: {errs}"


def test_check_safek_grounded_output_reflected_detects_missing_safek_typed() -> None:
    """A scenario lacking `safek_typed` must trip the gate with a
    message naming the scenario id and the missing field."""
    from tools.lean_audit.generate_report import (
        _check_safek_grounded_output_reflected,
    )

    snapshot = {
        "scenarios": [
            {
                "id": "sc_missing_safek",
                # Deliberately omit "safek_typed".
                "unresolved_safek_typed": [],
                "madrega_of_safek": [],
                "rule_conditions_met": [],
            },
        ],
    }
    errs = _check_safek_grounded_output_reflected(snapshot)
    assert len(errs) == 1, f"expected 1 error, got {len(errs)}: {errs}"
    assert "sc_missing_safek" in errs[0]
    assert "safek_typed" in errs[0]


def test_check_safek_grounded_output_reflected_vacuous_empty_scenarios() -> None:
    """Empty scenarios are vacuously fine — no scenarios to check for
    typed-key presence."""
    from tools.lean_audit.generate_report import (
        _check_safek_grounded_output_reflected,
    )

    assert _check_safek_grounded_output_reflected({"scenarios": []}) == []


def test_check_derivation_source_chain_complete_happy_path() -> None:
    """M11 Phase 11B.0: on the live repo snapshot, every rule has
    non-empty makor and every severity rule has non-empty madrega."""
    import json
    from pathlib import Path

    from tools.lean_audit.generate_report import (
        _check_derivation_source_chain_complete,
    )

    snapshot_path = Path(__file__).resolve().parents[3] / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_derivation_source_chain_complete(snapshot)
    assert errs == [], f"expected empty but got: {errs}"


def test_check_derivation_source_chain_complete_detects_empty_makor() -> None:
    """A rule with empty makor must trip the gate with a message
    naming the rule id and citing `makor`."""
    from tools.lean_audit.generate_report import (
        _check_derivation_source_chain_complete,
    )

    snapshot = {
        "rules": [
            {
                "id": "r_bad_nomakor",
                "head": {"predicate": "heter", "args": []},
                "source_chain": {"makor": [], "madrega": ""},
            },
        ],
    }
    errs = _check_derivation_source_chain_complete(snapshot)
    assert len(errs) == 1, f"expected 1 error, got {len(errs)}: {errs}"
    assert "r_bad_nomakor" in errs[0]
    assert "makor" in errs[0]


def test_check_derivation_source_chain_complete_detects_missing_severity_madrega() -> None:
    """A prohibition-severity rule (head predicate in issur/chumra/forbidden)
    with empty madrega must trip the gate with a message naming the
    rule id, the severity head predicate, and citing `madrega`."""
    from tools.lean_audit.generate_report import (
        _check_derivation_source_chain_complete,
    )

    snapshot = {
        "rules": [
            {
                "id": "r_bad_issur_no_mad",
                "head": {"predicate": "issur", "args": []},
                "source_chain": {"makor": ["torah('shemot:23:19')"], "madrega": ""},
            },
        ],
    }
    errs = _check_derivation_source_chain_complete(snapshot)
    assert len(errs) == 1, f"expected 1 error, got {len(errs)}: {errs}"
    assert "r_bad_issur_no_mad" in errs[0]
    assert "madrega" in errs[0]
    assert "issur" in errs[0]


def test_check_inheritance_rule_attribution_happy_path() -> None:
    """M12 Phase 12C.1: on the live repo snapshot, every holds_via
    atom has populated immediate/source rules with correct origin-
    aware attribution (asserted/endorsed equality, inherited parent
    propagation)."""
    import json
    from pathlib import Path

    from tools.lean_audit.generate_report import (
        _check_inheritance_rule_attribution,
    )

    snapshot_path = Path(__file__).resolve().parents[3] / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_inheritance_rule_attribution(snapshot)
    assert errs == [], f"expected empty but got: {errs}"


def test_check_inheritance_rule_attribution_detects_missing_immediate_rule() -> None:
    """An atom with empty immediate_rule must trip the gate with a
    message citing the scenario id and the `immediate_rule` field."""
    from tools.lean_audit.generate_report import (
        _check_inheritance_rule_attribution,
    )

    snapshot = {
        "rules": [
            {
                "id": "r_a",
                "head": {"predicate": "issur", "args": []},
                "source_chain": {
                    "makor": ["torah('shemot:23:19')"],
                    "madrega": "d_oraita",
                },
            }
        ],
        "scenarios": [
            {
                "id": "sc_bad",
                "holds_via_typed": [
                    {
                        "origin": {"kind": "asserted"},
                        "predicate": "issur",
                        "args": [],
                        "world": "mechaber",
                        "immediate_rule": "",
                        "source_rule": "r_a",
                    }
                ],
            }
        ],
    }
    errs = _check_inheritance_rule_attribution(snapshot)
    assert len(errs) >= 1
    assert "immediate_rule" in errs[0] and "sc_bad" in errs[0]


def test_check_inheritance_rule_attribution_detects_asserted_mismatch() -> None:
    """An asserted atom whose immediate_rule differs from source_rule
    must trip the gate (first-hop atoms require equality)."""
    from tools.lean_audit.generate_report import (
        _check_inheritance_rule_attribution,
    )

    snapshot = {
        "rules": [
            {
                "id": "r_a",
                "head": {"predicate": "issur", "args": []},
                "source_chain": {
                    "makor": ["torah('shemot:23:19')"],
                    "madrega": "d_oraita",
                },
            },
            {
                "id": "r_b",
                "head": {"predicate": "issur", "args": []},
                "source_chain": {
                    "makor": ["sa('yd:87:1')"],
                    "madrega": "d_oraita",
                },
            },
        ],
        "scenarios": [
            {
                "id": "sc_mismatch",
                "holds_via_typed": [
                    {
                        "origin": {"kind": "asserted"},
                        "predicate": "issur",
                        "args": [],
                        "world": "mechaber",
                        "immediate_rule": "r_a",
                        "source_rule": "r_b",
                    }
                ],
            }
        ],
    }
    errs = _check_inheritance_rule_attribution(snapshot)
    assert any("asserted" in e and "r_a" in e and "r_b" in e for e in errs)


def test_check_inheritance_rule_attribution_detects_inherited_parent_missing() -> None:
    """An inherited atom with no parent atom at source_world must
    trip the gate with a message citing the parent absence."""
    from tools.lean_audit.generate_report import (
        _check_inheritance_rule_attribution,
    )

    snapshot = {
        "rules": [
            {
                "id": "r_a",
                "head": {"predicate": "issur", "args": []},
                "source_chain": {
                    "makor": ["torah('shemot:23:19')"],
                    "madrega": "d_oraita",
                },
            }
        ],
        "scenarios": [
            {
                "id": "sc_orphan",
                "holds_via_typed": [
                    {
                        "origin": {"kind": "inherited", "world": "mechaber"},
                        "predicate": "issur",
                        "args": [],
                        "world": "rema",
                        "immediate_rule": "r_kripke_inherit",
                        "source_rule": "r_a",
                    }
                ],
            }
        ],
    }
    errs = _check_inheritance_rule_attribution(snapshot)
    assert any("parent" in e or "no parent" in e for e in errs)


def test_check_inheritance_rule_attribution_detects_inherited_source_mismatch() -> None:
    """An inherited atom whose source_rule does not match its parent's
    source_rule must trip the gate (provenance-preservation break)."""
    from tools.lean_audit.generate_report import (
        _check_inheritance_rule_attribution,
    )

    snapshot = {
        "rules": [
            {
                "id": "r_a",
                "head": {"predicate": "issur", "args": []},
                "source_chain": {
                    "makor": ["torah('shemot:23:19')"],
                    "madrega": "d_oraita",
                },
            },
            {
                "id": "r_b",
                "head": {"predicate": "issur", "args": []},
                "source_chain": {
                    "makor": ["sa('yd:87:1')"],
                    "madrega": "d_oraita",
                },
            },
        ],
        "scenarios": [
            {
                "id": "sc_propagation_broken",
                "holds_via_typed": [
                    {
                        "origin": {"kind": "asserted"},
                        "predicate": "issur",
                        "args": [],
                        "world": "mechaber",
                        "immediate_rule": "r_a",
                        "source_rule": "r_a",
                    },
                    {
                        "origin": {"kind": "inherited", "world": "mechaber"},
                        "predicate": "issur",
                        "args": [],
                        "world": "rema",
                        "immediate_rule": "r_kripke_inherit",
                        "source_rule": "r_b",
                    },
                ],
            }
        ],
    }
    errs = _check_inheritance_rule_attribution(snapshot)
    assert any("inherited" in e and "r_a" in e and "r_b" in e for e in errs)


def test_check_supported_fragment_happy_path_on_live_snapshot() -> None:
    """M13 Phase 13C: on the live repo snapshot, the 10-conjunct
    supported-fragment composite must hold (this is the gate that
    the three Lean bridge theorems `paper_sec5_termination`,
    `paper_sec5_decidability`, and
    `paper_sec5_decidability_polynomial_ground_fragment` consume)."""
    import json
    from pathlib import Path

    from tools.lean_audit.generate_report import _check_supported_fragment

    snapshot_path = Path(__file__).resolve().parents[3] / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_supported_fragment(snapshot)
    assert errs == [], f"expected empty but got: {errs}"


def test_check_supported_fragment_rejects_missing_immediate_rule() -> None:
    """A snapshot that violates the `inheritanceRuleAttributionConsistent`
    conjunct (holds_via atom with empty immediate_rule) must be
    flagged by the supported-fragment composite."""
    from tools.lean_audit.generate_report import _check_supported_fragment

    snapshot = {
        "rules": [
            {
                "id": "r_a",
                "head": {"predicate": "issur", "args": []},
                "source_chain": {
                    "makor": ["torah('shemot:23:19')"],
                    "madrega": "d_oraita",
                },
            }
        ],
        "scenarios": [
            {
                "id": "sc_bad",
                "normalization_counts": {
                    "holds": {"raw": 0, "typed": 0, "unsupported": 0},
                    "holds_via": {"raw": 1, "typed": 1, "unsupported": 0},
                    "derives": {"raw": 0, "typed": 0, "unsupported": 0},
                    "safek": {"raw": 0, "typed": 0, "unsupported": 0},
                },
                "holds_via_typed": [
                    {
                        "origin": {"kind": "asserted"},
                        "predicate": "issur",
                        "args": [],
                        "world": "mechaber",
                        "immediate_rule": "",
                        "source_rule": "r_a",
                    }
                ],
            }
        ],
    }
    errs = _check_supported_fragment(snapshot)
    assert any("immediate_rule" in e for e in errs), (
        f"expected immediate_rule violation, got: {errs}"
    )


def test_check_supported_fragment_rejects_empty_makor_severity_rule() -> None:
    """A snapshot that violates the `sourceChainComplete` conjunct
    (severity-head rule with empty makor) must be flagged by the
    supported-fragment composite."""
    from tools.lean_audit.generate_report import _check_supported_fragment

    snapshot = {
        "rules": [
            {
                "id": "r_no_makor",
                "head": {"predicate": "issur", "args": []},
                "source_chain": {"makor": [], "madrega": "d_oraita"},
            },
        ],
        "scenarios": [],
    }
    errs = _check_supported_fragment(snapshot)
    assert any("makor" in e for e in errs), f"expected makor violation, got: {errs}"


def test_check_supported_fragment_rejects_duplicate_reflected_holds() -> None:
    """A snapshot that violates the `noDuplicateReflectedHolds`
    conjunct (two `holds_typed` atoms with the same
    (world, predicate, args) projection in one scenario) must be
    flagged by the supported-fragment composite."""
    from tools.lean_audit.generate_report import _check_supported_fragment

    snapshot = {
        "rules": [],
        "scenarios": [
            {
                "id": "sc_dup",
                "normalization_counts": {
                    "holds": {"raw": 2, "typed": 2, "unsupported": 0},
                    "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
                    "derives": {"raw": 0, "typed": 0, "unsupported": 0},
                    "safek": {"raw": 0, "typed": 0, "unsupported": 0},
                },
                "holds_typed": [
                    {
                        "predicate": "issur",
                        "args": ["fish_dairy"],
                        "world": "mechaber",
                    },
                    {
                        "predicate": "issur",
                        "args": ["fish_dairy"],
                        "world": "mechaber",
                    },
                ],
            }
        ],
    }
    errs = _check_supported_fragment(snapshot)
    assert any("duplicate" in e.lower() for e in errs), (
        f"expected duplicate-holds violation, got: {errs}"
    )


# --- M13 Phase 13C review follow-up: regression pins for the 7 -------------
# previously-untested conjuncts of `_check_supported_fragment`. Together
# with the 3 existing `test_check_supported_fragment_rejects_*` tests
# (immediate_rule, makor, duplicate_reflected_holds) these cover all 10
# conjuncts of the composite gate — a future silent removal of any
# `errs.extend(sub_gate)` call from `_check_supported_fragment` is now
# caught by at least one regression. Fixtures are minimal; cascading
# violations into other conjuncts are acceptable (the assertion checks a
# substring unique to the targeted conjunct).


def test_check_supported_fragment_rejects_counts_balanced_violation() -> None:
    """Conjunct (1) `countsBalanced`: a scenario with `typed + unsupported
    != raw` for some class must be flagged by the composite."""
    from tools.lean_audit.generate_report import _check_supported_fragment

    snapshot = {
        "rules": [],
        "scenarios": [
            {
                "id": "sc_imbalanced",
                "normalization_counts": {
                    # 2 + 0 != 3 on holds — typed + unsupported missing one row.
                    "holds": {"raw": 3, "typed": 2, "unsupported": 0},
                    "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
                    "derives": {"raw": 0, "typed": 0, "unsupported": 0},
                    "safek": {"raw": 0, "typed": 0, "unsupported": 0},
                },
            }
        ],
    }
    errs = _check_supported_fragment(snapshot)
    assert any("countsBalanced violation" in e for e in errs), (
        f"expected countsBalanced violation, got: {errs}"
    )


def test_check_supported_fragment_rejects_grounded_edges_disagreement() -> None:
    """Conjunct (2) `groundedEdgesAgree`: edges carrying a `(child, parent)`
    pair with no matching grounded `accessible/2` row (and vice-versa)
    must be flagged by the composite."""
    from tools.lean_audit.generate_report import _check_supported_fragment

    snapshot = {
        "rules": [],
        "edges": [{"child": "wChild", "parent": "wParent"}],
        "grounded": {
            "atoms": {
                "accessible": [],  # edge has no grounded counterpart
                "active_in_world": [],
                "override": [],
            }
        },
        "scenarios": [],
    }
    errs = _check_supported_fragment(snapshot)
    assert any("grounded-vs-edges bi-inclusion violation" in e for e in errs), (
        f"expected grounded-vs-edges violation, got: {errs}"
    )


def test_check_supported_fragment_rejects_runtime_activation_missing() -> None:
    """Conjunct (3) `runtimeActivationCompletePinned`: grounded
    `active_in_world(r, parent)` with an inbound edge `(child, parent)`
    but no `active_in_world(r, child)` must be flagged by the composite.

    Note: grounded.accessible is seeded to match edges so conjunct (2)
    passes; the only fired conjunct is (3)."""
    from tools.lean_audit.generate_report import _check_supported_fragment

    snapshot = {
        "rules": [],
        "edges": [{"child": "wChild", "parent": "wParent"}],
        "grounded": {
            "atoms": {
                "accessible": [{"C": "wChild", "P": "wParent"}],
                # r1 active at parent but NOT propagated to child — the
                # clingo-completeness contract violation.
                "active_in_world": [{"R": "r1", "W": "wParent"}],
                "override": [],
            }
        },
        "scenarios": [],
    }
    errs = _check_supported_fragment(snapshot)
    assert any("runtimeActivationCompletePinned violation" in e for e in errs), (
        f"expected runtimeActivationCompletePinned violation, got: {errs}"
    )


def test_check_supported_fragment_rejects_derives_witness_rule_missing() -> None:
    """Conjunct (5) `derivesWitnessRulesInRules`: a derives row naming a
    `witness_rule` that is not present in `snapshot.rules` must be
    flagged by the composite."""
    from tools.lean_audit.generate_report import _check_supported_fragment

    snapshot = {
        # Empty rules list — the witness_rule below points nowhere.
        "rules": [],
        "scenarios": [
            {
                "id": "sc_missing_wr",
                "normalization_counts": {
                    "holds": {"raw": 0, "typed": 0, "unsupported": 0},
                    "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
                    "derives": {"raw": 1, "typed": 1, "unsupported": 0},
                    "safek": {"raw": 0, "typed": 0, "unsupported": 0},
                },
                "derives_typed": [
                    {
                        "predicate": "forbidden",
                        "args": ["a", "b", "c"],
                        "world": "mechaber",
                        "witness_rule": "r_does_not_exist",
                        "body_witness": {"kind": "safek_doraita_chumra"},
                    }
                ],
            }
        ],
    }
    errs = _check_supported_fragment(snapshot)
    assert any("derivation-preserves-source violation" in e for e in errs), (
        f"expected derivation-preserves-source violation, got: {errs}"
    )


def test_check_supported_fragment_rejects_derives_honesty_violation() -> None:
    """Conjunct (8) `derivesHonestAll`: a derives row with an
    `active_rule_conditions` body_witness whose `conditions_met_flag`
    is False must be flagged by the composite (the extractor must never
    emit this arm with a false flag)."""
    from tools.lean_audit.generate_report import _check_supported_fragment

    snapshot = {
        "rules": [
            {
                "id": "r_active",
                "head": {"predicate": "heter", "args": []},
                "source_chain": {"makor": ["sa('yd:87:1')"], "madrega": ""},
            },
        ],
        "scenarios": [
            {
                "id": "sc_dishonest_active",
                "normalization_counts": {
                    "holds": {"raw": 0, "typed": 0, "unsupported": 0},
                    "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
                    "derives": {"raw": 1, "typed": 1, "unsupported": 0},
                    "safek": {"raw": 0, "typed": 0, "unsupported": 0},
                },
                "derives_typed": [
                    {
                        "predicate": "heter",
                        "args": [],
                        "world": "mechaber",
                        "witness_rule": "r_active",
                        "body_witness": {
                            "kind": "active_rule_conditions",
                            "rule": "r_active",
                            "world": "mechaber",
                            "conditions_met_flag": False,  # dishonest
                        },
                    }
                ],
            }
        ],
    }
    errs = _check_supported_fragment(snapshot)
    assert any("derives witness-honesty violation" in e for e in errs), (
        f"expected derives witness-honesty violation, got: {errs}"
    )


def test_check_supported_fragment_rejects_safek_honesty_violation() -> None:
    """Conjunct (9) `safekHonestAll`: a derives row whose
    `body_witness.kind == "safek_doraita_chumra"` but whose predicate
    is NOT `"forbidden"` must be flagged by the composite."""
    from tools.lean_audit.generate_report import _check_supported_fragment

    snapshot = {
        "rules": [
            {
                "id": "r_safek",
                "head": {"predicate": "forbidden", "args": []},
                "source_chain": {
                    "makor": ["gemara('beitza:3b')"],
                    "madrega": "d_oraita",
                },
            },
        ],
        "scenarios": [
            {
                "id": "sc_safek_dishonest",
                "normalization_counts": {
                    "holds": {"raw": 0, "typed": 0, "unsupported": 0},
                    "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
                    "derives": {"raw": 1, "typed": 1, "unsupported": 0},
                    "safek": {"raw": 0, "typed": 0, "unsupported": 0},
                },
                "derives_typed": [
                    {
                        # Safek chumra arm must conclude "forbidden" — emitting
                        # "heter" here is the dishonesty contract violation.
                        "predicate": "heter",
                        "args": ["a", "b", "c"],
                        "world": "mechaber",
                        "witness_rule": "r_safek",
                        "body_witness": {"kind": "safek_doraita_chumra"},
                    }
                ],
            }
        ],
    }
    errs = _check_supported_fragment(snapshot)
    assert any("safek honesty violation" in e for e in errs), (
        f"expected safek honesty violation, got: {errs}"
    )


def test_check_supported_fragment_rejects_permission_under_unresolved_safek() -> None:
    """Conjunct (10) `noPermittedUnderUnresolvedAll`: a derives row with
    `predicate = "permitted"` sharing a `(world, act, subj, ctx)` tuple
    with an `unresolved_safek_typed` entry on the same scenario must be
    flagged by the composite."""
    from tools.lean_audit.generate_report import _check_supported_fragment

    snapshot = {
        "rules": [
            {
                "id": "r_perm",
                "head": {"predicate": "heter", "args": []},
                "source_chain": {"makor": ["sa('yd:87:1')"], "madrega": ""},
            },
            {
                "id": "r_safek_nonvacuity",
                "head": {"predicate": "forbidden", "args": []},
                "source_chain": {
                    "makor": ["gemara('beitza:3b')"],
                    "madrega": "d_oraita",
                },
            },
        ],
        "scenarios": [
            {
                "id": "sc_perm_vs_unresolved",
                "normalization_counts": {
                    "holds": {"raw": 0, "typed": 0, "unsupported": 0},
                    "holds_via": {"raw": 0, "typed": 0, "unsupported": 0},
                    "derives": {"raw": 2, "typed": 2, "unsupported": 0},
                    "safek": {"raw": 0, "typed": 0, "unsupported": 0},
                },
                "unresolved_safek_typed": [
                    {
                        "world": "mechaber",
                        "action": "achiila",
                        "subject": "fish_dairy",
                        "context": "ctx_normal",
                    }
                ],
                "derives_typed": [
                    {
                        # Shares the (world, act, subj, ctx) tuple with the
                        # unresolved safek entry above — the ASP integrity
                        # constraint mirror trips.
                        "predicate": "permitted",
                        "args": ["achiila", "fish_dairy", "ctx_normal"],
                        "world": "mechaber",
                        "witness_rule": "r_perm",
                        "body_witness": {
                            "kind": "active_rule_conditions",
                            "rule": "r_perm",
                            "world": "mechaber",
                            "conditions_met_flag": True,
                        },
                    },
                    # Non-vacuity filler: a valid safek_doraita_chumra row so
                    # conjunct (9) `safekHonestAll` non-vacuity does not
                    # double-fire on this fixture.
                    {
                        "predicate": "forbidden",
                        "args": ["x", "y", "z"],
                        "world": "mechaber",
                        "witness_rule": "r_safek_nonvacuity",
                        "body_witness": {"kind": "safek_doraita_chumra"},
                    },
                ],
            }
        ],
    }
    errs = _check_supported_fragment(snapshot)
    assert any("no-permission-under-unresolved violation" in e for e in errs), (
        f"expected no-permission-under-unresolved violation, got: {errs}"
    )
