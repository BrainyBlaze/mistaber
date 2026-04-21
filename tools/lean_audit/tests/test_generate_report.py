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
    snapshot = {"unsupported": []}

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
    snapshot = {"unsupported": []}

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
    snapshot = {"unsupported": []}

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
            }
        ],
    }
    errs = _check_cross_reference(ledger, lean_rows, snapshot)
    scenario_errs = [e for e in errs if "scenario catalog failure" in e]
    assert not scenario_errs, f"ok scenario should not trigger gate; got: {scenario_errs}"


# --- Catalog-integrity gate (review 2026-04-21 H1) --------------------------


def _mk_ledger(statuses: list[str] = ("deferred",)) -> list[dict]:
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
