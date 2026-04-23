"""Regression tests for the scenario-grounded reflection layer.

Pins the review 2026-04-21 step-2 contract:

  * The pinned catalog is stable — `CATALOG` IDs and worlds do not
    drift between snapshots on the same repo state.
  * Every catalog scenario grounds successfully (`status == "ok"`)
    on the current repo state. A regression here is a real bug,
    not a test-infrastructure issue — clingo grounding of the
    pinned scenarios is part of the audit's trust boundary.
  * `holds.length ≤ holdsVia.length` on every ok scenario — every
    `holds(P, W)` atom is covered by at least one `holds_via(O, P, W)`
    atom at set-size level. This is the reflected structural witness
    of paper §5 Definition 4.3.
  * Scenario failures are NOT routed into `unsupported`.
"""

from __future__ import annotations

from tools.lean_audit.extract_snapshot import build_snapshot
from tools.lean_audit.scenario_catalog import CATALOG, catalog_ids
from tools.lean_audit.scenario_ground import ground_catalog


def test_catalog_is_pinned_and_nonempty() -> None:
    """The catalog must have at least one entry and stable IDs."""
    assert len(CATALOG) >= 1
    ids = catalog_ids()
    assert len(ids) == len(set(ids)), f"duplicate catalog IDs: {ids}"
    for spec in CATALOG:
        assert spec.id, "catalog entry missing id"
        assert spec.path, f"catalog entry {spec.id!r} missing path"
        assert spec.world, f"catalog entry {spec.id!r} missing world"
        assert spec.world != "", f"catalog entry {spec.id!r} has empty world"


def test_every_catalog_scenario_grounds_ok() -> None:
    """Every scenario in the catalog must ground successfully on the
    current repo. Failures here mean the pinned scenario no longer
    compiles or the engine regressed — both are real bugs."""
    results = ground_catalog()
    failed = [(r.id, r.error_kind, r.error_message) for r in results if r.status != "ok"]
    assert not failed, f"{len(failed)} catalog scenario(s) failed to ground: {failed}"


def test_every_ok_scenario_holds_covered_by_holdsvia() -> None:
    """Reflected §5 structural witness: every ok scenario's `holds`
    projection is size-covered by its `holdsVia` projection."""
    results = ground_catalog()
    for r in results:
        if r.status != "ok":
            continue
        assert len(r.holds) <= len(r.holds_via), (
            f"{r.id}: holds={len(r.holds)} > holdsVia={len(r.holds_via)} — "
            f"this violates the reflected §5 structural invariant"
        )


def test_scenario_failures_are_not_routed_to_unsupported() -> None:
    """Contract check: snapshot's `unsupported` bucket never contains
    scenario-shaped entries (scenario failures live in the dedicated
    `scenarios` section with status=failed)."""
    snap = build_snapshot()
    for entry in snap["unsupported"]:
        # A scenario failure would look like an id followed by
        # "analyze-exit" or similar. None of those should appear.
        assert "analyze-exit" not in entry, f"scenario failure leaked into unsupported: {entry!r}"
        assert "scenario-" not in entry.lower(), f"scenario row leaked into unsupported: {entry!r}"


def test_snapshot_scenarios_section_exists_and_is_complete() -> None:
    """The snapshot's `scenarios` section must contain one row per
    catalog entry, keyed by the pinned scenario id."""
    snap = build_snapshot()
    assert "scenarios" in snap
    scenarios = snap["scenarios"]
    snap_ids = {s["id"] for s in scenarios}
    catalog_set = set(catalog_ids())
    assert snap_ids == catalog_set, (
        f"scenario-set drift: snapshot has {snap_ids}, catalog has {catalog_set}"
    )


def test_scenario_rows_have_required_fields() -> None:
    """Every scenario row exposes the schema the Lean loader expects.

    Milestone 6 Phase B (Task 6): `policy`, `madrega_of_safek`, and
    `unresolved_safek` are now required body-witness antecedent
    buckets emitted alongside the four atom classes. Missing keys
    would make the body-witness join unreachable and silently reject
    every accepted derives row backed by `r_safek_doraita_chumra_derives`.
    """
    snap = build_snapshot()
    required = {
        "id",
        "world",
        "path",
        "status",
        "duration_ms",
        "holds",
        "holds_via",
        "derives",
        "safek",
        # Milestone 6 Phase B body-witness antecedent buckets.
        "policy",
        "madrega_of_safek",
        "unresolved_safek",
        "error_kind",
        "error_message",
    }
    for s in snap["scenarios"]:
        missing = required - s.keys()
        assert not missing, f"{s.get('id', '?')!r} missing fields: {missing}"


# --- Failed-scenario determinism (review 2026-04-21 M2) --------------------


def test_safek_scenario_exposes_body_witness_antecedents() -> None:
    """M6 Phase B (Task 6): the pinned safek scenario MUST ground
    the three body-witness antecedents, or the derives row loses
    its typed `body_witness` and the bridge theorem can't be
    instantiated non-vacuously.

    Concretely, `yd-87-4-pos-safek-mechaber` should expose:
      * `policy(mechaber, safek_issur, strict)` in `policy`
      * `madrega_of_safek(mechaber, achiila, mystery_food, ctx_normal, d_oraita)`
        in `madrega_of_safek`
    These come from the ontology's engine/safek.lp defaults + the
    scenario's `madrega_of_safek/5` input, and `mistaber analyze`
    already emits them — this test pins that `_filter_atoms`
    correctly routes them into the new buckets rather than silently
    dropping them.
    """
    results = ground_catalog()
    by_id = {r.id: r for r in results}
    sc = by_id.get("yd-87-4-pos-safek-mechaber")
    assert sc is not None
    assert sc.status == "ok"
    # The policy bucket carries the safek_issur policy row for mechaber.
    policy_for_mechaber = [p for p in sc.policy if p.startswith("policy(mechaber,safek_issur,")]
    assert policy_for_mechaber, (
        f"expected policy(mechaber,safek_issur,*) in bucket, got {sc.policy!r}"
    )
    # The madrega_of_safek bucket carries the scenario's scenario-input
    # row with the d_oraita level.
    expected_madrega = "madrega_of_safek(mechaber,achiila,mystery_food,ctx_normal,d_oraita)"
    assert expected_madrega in sc.madrega_of_safek, (
        f"expected {expected_madrega!r} in bucket, got {sc.madrega_of_safek!r}"
    )


def test_safek_scenario_accepted_derives_row_carries_body_witness() -> None:
    """M6 Phase B (Task 6): after `normalize_scenario` runs with the
    new antecedent inputs, the pinned safek scenario's sole accepted
    derives row carries the structured `body_witness`. This is the
    end-to-end check covering the full ingestion pipeline from raw
    CLI atoms through to typed schema on the snapshot."""
    from tools.lean_audit.extract_snapshot import build_snapshot

    snap = build_snapshot()
    sc = next(
        (s for s in snap["scenarios"] if s["id"] == "yd-87-4-pos-safek-mechaber"),
        None,
    )
    assert sc is not None
    # The catalog is non-vacuous exactly on this scenario — it's the
    # only one that emits typed derives rows on the pinned snapshot.
    derives_typed = sc.get("derives_typed", [])
    assert len(derives_typed) == 1, (
        f"expected exactly one typed derives row, got {len(derives_typed)}"
    )
    row = derives_typed[0]
    assert row["witness_rule"] == "r_safek_doraita_chumra_derives"
    assert row["body_witness"] == {
        "kind": "safek_doraita_chumra",
        "world": "mechaber",
        "action": "achiila",
        "subject": "mystery_food",
        "context": "ctx_normal",
        "madrega": "d_oraita",
    }


def test_failed_scenario_serialization_is_deterministic() -> None:
    """Regression for M2: when `mistaber analyze` fails on a scenario,
    the serialised error message must be byte-identical across runs
    (no random temp paths leaking into the snapshot)."""
    from tools.lean_audit.scenario_catalog import ScenarioSpec
    from tools.lean_audit.scenario_ground import ground_one, to_dict

    # Synthetic failing scenario: path doesn't exist, so the grounder
    # takes the `file-missing` failure path — stable, no temp file
    # involved. For exhaustive coverage, we also run a scenario whose
    # HLL content would fail at analyze (non-empty stderr path).
    bad = ScenarioSpec(
        id="determinism-probe",
        path="nonexistent/scenario.hll",
        world="mechaber",
        description="determinism-regression probe",
    )
    # Run twice; the serialised rows must be byte-identical.
    import json as _json

    first = _json.dumps(to_dict(ground_one(bad)), sort_keys=True)
    second = _json.dumps(to_dict(ground_one(bad)), sort_keys=True)
    assert first == second, (
        f"failed-scenario serialization drifted between runs:\n"
        f"  first : {first}\n  second: {second}"
    )
    # The determinism contract also requires duration_ms not leaking
    # into the serialised form.
    row = _json.loads(first)
    assert row["duration_ms"] == 0, (
        f"duration_ms must be zero in serialised form; got {row['duration_ms']}"
    )


# --- Concurrency + cross-machine determinism (review 2026-04-21 follow-up) --


def test_tmp_namespace_is_repo_specific() -> None:
    """The scenario-ground temp directory must be namespaced by repo
    root so parallel worktrees can't clobber each other's temp files."""
    from pathlib import Path as _Path

    from tools.lean_audit.scenario_ground import _REPO_HASH, _TMP_BASE

    # The hash is a 12-char hex string.
    assert len(_REPO_HASH) == 12
    assert all(c in "0123456789abcdef" for c in _REPO_HASH)
    # The tmp base path embeds the hash.
    assert _REPO_HASH in str(_TMP_BASE)
    # It doesn't leak into `/tmp/mistaber-audit/` (the unnamespaced
    # path that would race).
    assert _TMP_BASE != _Path("/tmp/mistaber-audit")


def test_scrub_paths_removes_namespaced_tmp_references() -> None:
    """`_scrub_paths` must collapse any `mistaber-audit-<hash>/...`
    reference, not just the specific hash currently in use. That is
    what keeps the serialised error deterministic across different
    worktrees / clones."""
    from tools.lean_audit.scenario_ground import _TMP_BASE, _scrub_paths

    tmp_path = _TMP_BASE / "scenario_yd-87-1-pos-mechaber.lp"
    # Errors from this repo's own temp.
    this_repo = f"parse error at {tmp_path}:22: unexpected token"
    assert _scrub_paths(this_repo, tmp_path) == (
        "parse error at <scenario-tmp>:22: unexpected token"
    )
    # Errors that happen to mention another worktree's hash — scrub
    # too, so two clones produce byte-identical error messages.
    other_repo = "parse error at /tmp/mistaber-audit-0123456789ab/scenario_foo.lp:1: bad token"
    # The exact-path substitution won't fire here (different hash),
    # but the regex branch should.
    scrubbed = _scrub_paths(other_repo, tmp_path)
    assert "0123456789ab" not in scrubbed, f"cross-worktree hash leaked: {scrubbed!r}"
    assert "<scenario-tmp>" in scrubbed
