"""Merge ledger YAML + Lean audit summary JSON + snapshot JSON into
the durable audit reports at `lean/audit/report.{md,json}`.

Consistency checks this generator performs (each raises a clear error
rather than silently proceeding):

  * Every ledger entry with a non-empty `formal_target` MUST correspond
    to a row in the Lean audit summary (and vice-versa).
  * For every entry whose status is `proved`, the Lean side MUST report
    `sorry_reached: false`. If not, exit nonzero and refuse to emit the
    report — the spec's "proved-means-proved" invariant is enforced
    here.
  * Every `source_form` / `source_ref` pair is present.
  * `unsupported` count on the snapshot is either zero or there is at
    least one `artifact-mismatch` ledger entry that cites it.

Emit order:
  1. `lean/audit/report.json` — machine-readable, canonical JSON.
  2. `lean/audit/report.md`   — human-readable, grouped by status.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError:
    sys.stderr.write(
        "PyYAML required: pip install pyyaml (or install the project's [dev] extras)\n"
    )
    raise SystemExit(1)

REPO_ROOT = Path(__file__).resolve().parents[2]
LEDGER_PATH = REPO_ROOT / "lean" / "claims" / "ledger.yaml"
SNAPSHOT_PATH = REPO_ROOT / "lean" / "snapshot" / "snapshot.json"
LEAN_SUMMARY_PATH = REPO_ROOT / "lean" / "audit" / "lean_summary.json"
REPORT_JSON_PATH = REPO_ROOT / "lean" / "audit" / "report.json"
REPORT_MD_PATH = REPO_ROOT / "lean" / "audit" / "report.md"

STATUS_KEYS = [
    "proved",
    "refuted",
    "underspecified",
    "artifact-mismatch",
    "blocked-by-bridge",
    "deferred",
]


def _commit_sha() -> str:
    try:
        r = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"],
            check=True,
            capture_output=True,
            text=True,
            timeout=5,
        )
        return r.stdout.strip()
    except Exception:
        return "unknown"


def _load_ledger() -> list[dict[str, Any]]:
    with LEDGER_PATH.open("r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}
    entries = raw.get("entries") or []
    for e in entries:
        for k in ("id", "source_form", "source_ref", "status"):
            if k not in e or e[k] is None:
                raise SystemExit(
                    f"ledger entry {e.get('id', '<missing-id>')}: missing required field '{k}'"
                )
        if e["status"] not in STATUS_KEYS:
            raise SystemExit(
                f"ledger entry {e['id']}: unknown status '{e['status']}' "
                f"(must be one of {STATUS_KEYS})"
            )
        e.setdefault("formal_target", "")
        e.setdefault("classes", [])
        e.setdefault("repair_note", "")
    return entries


def _load_lean_summary() -> list[dict[str, Any]]:
    if not LEAN_SUMMARY_PATH.exists():
        raise SystemExit(
            f"{LEAN_SUMMARY_PATH.relative_to(REPO_ROOT)} not found — "
            f"run `lake exe MistaberAudit` first"
        )
    rows: list[dict[str, Any]] = json.loads(LEAN_SUMMARY_PATH.read_text(encoding="utf-8"))["rows"]
    return rows


def _load_snapshot() -> dict[str, Any] | None:
    if not SNAPSHOT_PATH.exists():
        return None
    snap: dict[str, Any] = json.loads(SNAPSHOT_PATH.read_text(encoding="utf-8"))
    return snap


def _check_catalog_nonvacuity(snapshot: dict[str, Any]) -> list[str]:
    """Milestone 5 Phase 4: the pinned catalog must emit >=1 safek
    and >=1 derives atom across all scenarios. Guards against silent
    catalog regression that would revert the bridge theorems to
    vacuous-by-empty-set landing.
    """
    errs: list[str] = []
    scenarios = snapshot.get("scenarios") or []
    safek_total = sum(
        int(sc.get("normalization_counts", {}).get("safek", {}).get("raw", 0)) for sc in scenarios
    )
    derives_total = sum(
        int(sc.get("normalization_counts", {}).get("derives", {}).get("raw", 0)) for sc in scenarios
    )
    if safek_total == 0:
        errs.append(
            "catalog non-vacuity regression: total safek raw atoms = 0 across "
            "all scenarios. Milestone 5 requires >=1. Missing scenario: "
            "yd-87-4-pos-safek-mechaber (or equivalent)."
        )
    if derives_total == 0:
        errs.append(
            "catalog non-vacuity regression: total derives raw atoms = 0 across "
            "all scenarios. Milestone 5 requires >=1 (chained from safek via "
            "safek.lp:23)."
        )
    return errs


def _check_supported_fragment_activation(snapshot: dict[str, Any]) -> list[str]:
    """Milestone 6 Task 11 (closeout follow-up): strict gate for the
    supported-fragment derives row.

    `paper.sec5.soundness.derives_has_active_rule_supported_fragment`
    is proved at `Mistaber.Bridge.support_composition` under an
    explicit `activeInWorldReflected s ⟨d.witnessRule⟩ ⟨d.world⟩`
    precondition. The Lean theorem cannot know whether that
    precondition fires on the concrete snapshot; the strict gate must
    check that every accepted derives row with a supported body
    witness (`.safekDoraitaChumra`, at Python level `kind ==
    "safek_doraita_chumra"`) has the required grounded activation
    support:

      (1) `(witness_rule, world)` is present in `snapshot.grounded.active_in_world`
      (2) no grounded override silences `(witness_rule, world)` in the same world

    This mirrors `activeInWorldReflected` in
    `lean/Mistaber/Bridge/Grounded.lean`.
    """
    errs: list[str] = []
    grounded = snapshot.get("grounded") or {}
    g_atoms = grounded.get("atoms") or {}
    active_rows = g_atoms.get("active_in_world") or []
    override_rows = g_atoms.get("override") or []
    # The grounded atoms use ASP-style capital field names (R, W, etc.).
    active_set = {(str(a.get("R", "")), str(a.get("W", ""))) for a in active_rows}
    override_set = {(str(o.get("Loser", "")), str(o.get("W", ""))) for o in override_rows}
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "")
        for d in sc.get("derives_typed") or []:
            bw = d.get("body_witness") or {}
            if bw.get("kind") != "safek_doraita_chumra":
                continue  # non-supported rows are not bound by the theorem
            wr = str(d.get("witness_rule", ""))
            w = str(d.get("world", ""))
            if (wr, w) not in active_set:
                errs.append(
                    f"supported-fragment activation missing on scenario "
                    f"'{sid}': derives row with witness_rule={wr!r} "
                    f"world={w!r} has no matching "
                    f"grounded.active_in_world entry. The Lean theorem "
                    f"`paper.sec5.soundness.derives_has_active_rule_supported_fragment` "
                    f"requires `activeInWorldReflected` on every "
                    f"supported row."
                )
            if (wr, w) in override_set:
                errs.append(
                    f"supported-fragment activation overridden on scenario "
                    f"'{sid}': derives row with witness_rule={wr!r} "
                    f"world={w!r} is silenced by a grounded override. "
                    f"`activeInWorldReflected` requires no-override-at-world."
                )
    return errs


def _check_derives_witness_honest(snapshot: dict[str, Any]) -> list[str]:
    """M7 Phase 7A Task 7A.5: strict-gate mirror for
    `Snapshot.derivesHonestAll` + the per-atom
    `activeInWorldReflected` hypothesis on the universal arm.

    `paper.sec5.soundness.derives_has_active_rule` is proved at
    `Mistaber.Bridge.paper_derives_has_active_rule` under two
    decidable hypotheses. This gate enforces them on the live
    snapshot so the Lean theorem's extensional content cannot
    silently regress.

    Checks (mirrors `RDerivesAtom.witnessHonest` two-arm enumeration):
      (1) every derives row's `body_witness.kind` is one of
          `"safek_doraita_chumra"` or `"active_rule_conditions"`
          — the M6 `"absent"` placeholder is REJECTED post-M7.
      (2) `"safek_doraita_chumra"` arm: `predicate = "forbidden"`
          (same content as the M6 `_check_safek_doraita_forbidden`
          gate; this gate re-states it in the universal-honesty
          vocabulary for cross-reference).
      (3) `"active_rule_conditions"` arm: `conditions_met_flag = True`
          AND `(rule, world)` membership in
          `grounded.atoms.active_in_world` AND no grounded override
          silences `(rule, world)`. The `activeInWorldReflected`
          definition at `lean/Mistaber/Bridge/Grounded.lean:214`
          is `membership ∧ ¬ override`; mirroring BOTH halves is
          load-bearing — a future catalog row could satisfy the
          membership check while failing the Lean hypothesis via
          an override silencer.

    Vacuity on today's catalog: safek arm fires on the one pinned
    `yd-87-4-pos-safek-mechaber` scenario; the active-rule arm has
    no live extensional content because `rule_conditions_met/1` is
    consumer-only in the current ontology. The gate does NOT
    require a ≥1 non-vacuity clause on the active-rule arm —
    adding one would force synthetic corpus extensions outside M7
    Phase 7A scope. The gate FIRES if any future catalog emits a
    row that violates the shape invariant.
    """
    errs: list[str] = []
    grounded = snapshot.get("grounded") or {}
    g_atoms = grounded.get("atoms") or {}
    active_rows = g_atoms.get("active_in_world") or []
    override_rows = g_atoms.get("override") or []
    active_set = {(str(a.get("R", "")), str(a.get("W", ""))) for a in active_rows}
    override_set = {(str(o.get("Loser", "")), str(o.get("W", ""))) for o in override_rows}
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "")
        for d in sc.get("derives_typed") or []:
            bw = d.get("body_witness") or {}
            kind = bw.get("kind", "")
            if kind == "safek_doraita_chumra":
                pred = str(d.get("predicate", ""))
                if pred != "forbidden":
                    errs.append(
                        f"derives witness-honesty violation (safek arm) "
                        f"on scenario '{sid}': body_witness.kind = "
                        f"'safek_doraita_chumra' has predicate={pred!r}, "
                        f"expected 'forbidden'. The Lean theorem "
                        f"`paper.sec5.soundness.derives_has_active_rule` "
                        f"requires `Snapshot.derivesHonestAll`."
                    )
            elif kind == "active_rule_conditions":
                flag = bw.get("conditions_met_flag")
                if flag is not True:
                    errs.append(
                        f"derives witness-honesty violation "
                        f"(conditions-met flag violation) on scenario "
                        f"'{sid}': body_witness.kind = "
                        f"'active_rule_conditions' has "
                        f"conditions_met_flag={flag!r}, expected True. "
                        f"The extractor must never emit this arm with "
                        f"a false flag — route to "
                        f"`no-active-rule-witness` unsupported instead."
                    )
                    continue
                wr = str(bw.get("rule", ""))
                w = str(bw.get("world", ""))
                if (wr, w) not in active_set:
                    errs.append(
                        f"derives witness-honesty violation "
                        f"(missing active_in_world membership) on scenario "
                        f"'{sid}': body_witness rule={wr!r} world={w!r} "
                        f"is not in `grounded.atoms.active_in_world`. "
                        f"The Lean theorem's `activeInWorldReflected` "
                        f"hypothesis is unsatisfiable for this row."
                    )
                if (wr, w) in override_set:
                    errs.append(
                        f"derives witness-honesty violation "
                        f"(active_in_world overridden) on scenario "
                        f"'{sid}': body_witness rule={wr!r} world={w!r} "
                        f"is silenced by a grounded override. The Lean "
                        f"theorem's `activeInWorldReflected` hypothesis "
                        f"requires no-override-at-world; a future "
                        f"catalog with this row would pass the membership "
                        f"check but fail the Lean hypothesis."
                    )
            else:
                errs.append(
                    f"derives witness-honesty violation (unknown kind) "
                    f"on scenario '{sid}': body_witness.kind={kind!r} "
                    f"is not one of "
                    f"{{'safek_doraita_chumra', 'active_rule_conditions'}}. "
                    f"The M6 '.absent' placeholder is retired in M7 "
                    f"Phase 7A."
                )
    return errs


def _check_no_permission_under_unresolved(snapshot: dict[str, Any]) -> list[str]:
    """M7 Phase 7B Task 7B.2: strict-gate mirror for
    `Snapshot.noPermittedUnderUnresolvedAll`.

    The Lean bridge theorem `safek_no_permission_under_unresolved`
    (at `lean/Mistaber/Bridge/Safek.lean`) consumes the decidable
    hypothesis

        ∀ sc ∈ s.scenarios, ∀ d ∈ sc.derives,
          d.term.predicate = "permitted" →
          ∀ act subj ctx, d.term.args = [act, subj, ctx] →
          (d.world, act, subj, ctx) ∉ sc.unresolvedSafek

    — i.e. no derives row with predicate `"permitted"` may share a
    `(world, action, subject, context)` tuple with any unresolved
    safek entry on the same scenario. This is the reflected analogue
    of the ASP integrity constraint at
    `mistaber/ontology/engine/safek.lp:48`:

        :- derives(W, permitted(Act, F, Ctx)),
           safek(forbidden, W, Act, F, Ctx),
           not safek_resolved(W, Act, F, Ctx).

    This gate enforces the hypothesis on the live snapshot so the
    Lean theorem's extensional content cannot silently regress — a
    future catalog that emits a permitted derives row while an
    unresolved safek covers the same tuple trips the gate explicitly.

    Vacuity on today's pinned catalog: the sole scenario with an
    unresolved safek entry is `yd-87-4-pos-safek-mechaber`, which
    emits zero derives rows with `predicate = "permitted"` (its one
    derives atom concludes `"forbidden"` via the safek chumra
    producer). The gate is extensionally vacuous today — the
    hypothesis ranges universally and fires structurally in Lean
    either way. No non-vacuity clause here: forcing a `.permitted`
    probe row on the pinned catalog would force synthetic ASP
    content outside M7 Phase 7B scope.
    """
    errs: list[str] = []
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "")
        unresolved_rows = sc.get("unresolved_safek_typed") or []
        if not unresolved_rows:
            continue
        # Index the tuples once per scenario.
        unresolved_set: set[tuple[str, str, str, str]] = {
            (
                str(u.get("world", "")),
                str(u.get("action", "")),
                str(u.get("subject", "")),
                str(u.get("context", "")),
            )
            for u in unresolved_rows
        }
        for d in sc.get("derives_typed") or []:
            pred = str(d.get("predicate", ""))
            if pred != "permitted":
                continue
            args = d.get("args") or []
            if len(args) != 3:
                # Shape drift: a permitted(Act, F, Ctx) row must
                # carry exactly three args (the reflected head of
                # `engine/safek.lp`'s integrity constraint). Anything
                # else is a new head shape and must be surfaced.
                errs.append(
                    f"no-permission-under-unresolved violation "
                    f"(shape drift) on scenario '{sid}': permitted "
                    f"derives row has {len(args)} args (expected 3). "
                    f"The Lean theorem "
                    f"`safek_no_permission_under_unresolved` requires "
                    f"`args = [act, subj, ctx]`."
                )
                continue
            world = str(d.get("world", ""))
            key = (world, str(args[0]), str(args[1]), str(args[2]))
            if key in unresolved_set:
                errs.append(
                    f"no-permission-under-unresolved violation on "
                    f"scenario '{sid}': permitted derives row at "
                    f"(world={world}, act={args[0]}, subj={args[1]}, "
                    f"ctx={args[2]}) shares a tuple with an "
                    f"`unresolved_safek` entry. The ASP integrity "
                    f"constraint at `engine/safek.lp:48` forbids this "
                    f"combination; the Lean theorem "
                    f"`safek_no_permission_under_unresolved` mirrors "
                    f"the constraint under "
                    f"`Snapshot.noPermittedUnderUnresolvedAll`."
                )
    return errs


def _check_safek_doraita_forbidden(snapshot: dict[str, Any]) -> list[str]:
    """Milestone 6 Task 11 (closeout follow-up): strict gate for the
    safek honesty invariant.

    `bridge.safek.doraita_body_witness_concludes_forbidden` is proved
    under the decidable `Snapshot.safekHonestAll` hypothesis on the
    Lean side. This gate makes the hypothesis empirically true on
    the current snapshot AND non-vacuous (≥1 `.safekDoraitaChumra`
    row on the pinned catalog), so the theorem's extensional witness
    surface can't silently regress either way.

    Two checks:
      (a) for every derives row whose body_witness.kind is
          "safek_doraita_chumra", the row's predicate must be
          "forbidden";
      (b) across the catalog, at least one such row must exist
          (otherwise the theorem is vacuous by construction and the
          safek-honesty claim has no extensional witness).
    """
    errs: list[str] = []
    total_doraita = 0
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "")
        for d in sc.get("derives_typed") or []:
            bw = d.get("body_witness") or {}
            if bw.get("kind") != "safek_doraita_chumra":
                continue
            total_doraita += 1
            pred = str(d.get("predicate", ""))
            if pred != "forbidden":
                errs.append(
                    f"safek honesty violation on scenario '{sid}': "
                    f"derives row with body_witness.kind = "
                    f"'safek_doraita_chumra' has predicate={pred!r}, "
                    f"expected 'forbidden'. The Lean theorem "
                    f"`bridge.safek.doraita_body_witness_concludes_forbidden` "
                    f"requires this invariant."
                )
    if total_doraita == 0:
        errs.append(
            "safek honesty non-vacuity regression: catalog carries 0 "
            "derives rows with body_witness.kind = 'safek_doraita_chumra'. "
            "Milestone 6 Task 10 requires ≥1 (yd-87-4-pos-safek-mechaber "
            "is the pinned source)."
        )
    return errs


def _check_derives_witness_rules_in_rules(snapshot: dict[str, Any]) -> list[str]:
    """M7 Phase 7C Task 7C.4: strict-gate mirror for
    `Snapshot.derivesWitnessRulesInRules`.

    The Lean bridge theorem `derivation_preserves_source` (at
    `lean/Mistaber/Bridge/Provenance.lean`) consumes the decidable
    hypothesis

        ∀ sc ∈ s.scenarios, ∀ d ∈ sc.derives,
          ∃ r ∈ s.rules, r.id = d.witnessRule

    — every accepted derives atom's witness rule is present in the
    snapshot's rules list. This gate enforces the hypothesis on the
    live snapshot so the Lean theorem's extensional content cannot
    silently regress: a future catalog emitting a derives atom whose
    witness rule is missing from `snapshot.rules` trips here BEFORE
    the snapshot is accepted.

    Interaction with M7 Phase 7A `_check_derives_witness_honest`: the
    7A gate already requires witness-rule presence for its two typed
    arms (`safek_doraita_chumra` requires `predicate = "forbidden"`;
    `active_rule_conditions` requires grounded active_in_world
    membership). This 7C gate is broader — it fires on ANY accepted
    derives row, including ones whose body_witness kind is novel.
    The two gates are complementary: 7A enforces body-witness
    shape + grounded consistency; 7C enforces the *id-level* rule
    table invariant that backs `derivation_preserves_source`.

    Non-vacuity on today's catalog: the sole derives atom's
    witness rule is `r_safek_doraita_chumra_derives`, which IS in
    `snapshot.rules` (and carries source_chain =
    `{makor: [gemara("beitza:3b")], madrega: "d_oraita"}`). The
    gate is extensionally live today.
    """
    errs: list[str] = []
    rule_ids = {str(r.get("id", "")) for r in snapshot.get("rules") or []}
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "")
        for d in sc.get("derives_typed") or []:
            wr = str(d.get("witness_rule", ""))
            if not wr:
                # A missing witness_rule is already caught by the
                # milestone-5 witness-rule-present gate; defensive.
                continue
            if wr not in rule_ids:
                errs.append(
                    f"derivation-preserves-source violation on "
                    f"scenario '{sid}': derives row names "
                    f"witness_rule={wr!r}, not present in "
                    f"`snapshot.rules`. The Lean theorem "
                    f"`derivation_preserves_source` requires "
                    f"`Snapshot.derivesWitnessRulesInRules s`."
                )
    return errs


def _check_grounded_accessible_agrees_with_edges(snapshot: dict[str, Any]) -> list[str]:
    """M7 Phase 7D.1: strict-gate mirror for
    `bridge.grounded.accessible_agrees_with_edges`.

    The Lean theorem
    `Mistaber.Bridge.grounded_accessible_agrees_with_edges` consumes a
    decidable bi-inclusion hypothesis
    `Mistaber.Bridge.groundedEdgesAgree s`:

      * every grounded `accessible/2` row has a matching `s.edges` row,
        and
      * every `s.edges` row has a matching grounded `accessible/2` row,

    both on (child, parent) equality. This gate is the Python-side
    mirror of that hypothesis — the sibling of
    `tools/lean_audit/tests/test_extract_snapshot.py:
     test_grounded_accessible_matches_flat_fact_edges` but wired into
    the audit's strict-cross-reference path so the Lean row's
    extensional content cannot silently regress.

    Non-vacuity on today's catalog: 9 grounded accessible rows ≡ 9
    edges rows; the gate fires extensionally on every pair. When the
    grounded layer is `available = false` (no CLI), the grounded
    accessible list is empty — the forward direction is vacuous; the
    reverse direction fails if any `edges` row exists (which it should,
    unless the repo has no world graph at all). That outcome is the
    honest result: a snapshot with an unavailable grounding cannot
    discharge the bi-inclusion, and the gate reports the mismatch.
    """
    errs: list[str] = []
    edges = snapshot.get("edges") or []
    grounded = snapshot.get("grounded") or {}
    g_atoms = grounded.get("atoms") or {}
    g_accessible = g_atoms.get("accessible") or []
    edge_pairs = {(str(e.get("child", "")), str(e.get("parent", ""))) for e in edges}
    # Grounded atoms use ASP-style capital field names (C, P).
    grounded_pairs = {(str(a.get("C", "")), str(a.get("P", ""))) for a in g_accessible}
    only_grounded = grounded_pairs - edge_pairs
    only_edges = edge_pairs - grounded_pairs
    if only_grounded:
        errs.append(
            f"grounded-vs-edges bi-inclusion violation: "
            f"{len(only_grounded)} grounded `accessible/2` row(s) have "
            f"no matching `s.edges` row: {sorted(only_grounded)[:5]}"
            f"{' (truncated)' if len(only_grounded) > 5 else ''}. "
            f"The Lean theorem "
            f"`bridge.grounded.accessible_agrees_with_edges` requires "
            f"`groundedAccessibleCoveredByEdges s`."
        )
    if only_edges:
        errs.append(
            f"grounded-vs-edges bi-inclusion violation: "
            f"{len(only_edges)} `s.edges` row(s) have no matching "
            f"grounded `accessible/2` row: {sorted(only_edges)[:5]}"
            f"{' (truncated)' if len(only_edges) > 5 else ''}. "
            f"The Lean theorem "
            f"`bridge.grounded.accessible_agrees_with_edges` requires "
            f"`edgesCoveredByGroundedAccessible s`."
        )
    return errs


def _check_runtime_activation_complete_pinned(snapshot: dict[str, Any]) -> list[str]:
    """M9 Phase 9A.5: strict-gate mirror for
    `Mistaber.Bridge.runtimeActivationCompletePinned s`.

    `bridge.rules.activation_reachable_universal_converse` is proved at
    `Mistaber.Bridge.activation_reachable_universal_converse` under the
    decidable hypothesis `runtimeActivationCompletePinned s`. This gate
    enforces the hypothesis on the live snapshot so the Lean theorem's
    extensional content cannot silently regress.

    Contract (mirrors the Lean definition at
    `lean/Mistaber/Bridge/Grounded.lean` M9 Phase 9A block):

        ∀ a ∈ s.grounded.activeInWorld,
          ∀ e ∈ s.edges,
            e.parent = a.world →
            ∃ a' ∈ s.grounded.activeInWorld,
              a'.rule = a.rule ∧ a'.world = e.child

    Plain-English: for every grounded `active_in_world(r, parent)` atom
    and every flat-fact edge `(child, parent)`, there must be a
    grounded `active_in_world(r, child)` atom. Captures "the clingo
    grounder has materialized the one-hop closure of scope inheritance
    along the accessibility edges". Multi-hop closure is discharged in
    the Lean helper `runtime_pinned_activeInWorld_to_pointwise` via
    induction on `reachable`.

    Snapshot schema: grounded active_in_world rows use ASP-style
    capital field names `R`/`W` under `grounded.atoms.active_in_world`
    (same shape as `_check_supported_fragment_activation`). Edges use
    `child`/`parent` keys at the top level.

    Vacuity posture: the contract fires on every (active_in_world
    atom, edge) pair where edge.parent = atom.world. On today's
    catalog this is a non-trivial finite check over 266 grounded
    `active_in_world` atoms and 9 edges.
    """
    errs: list[str] = []
    grounded = snapshot.get("grounded") or {}
    g_atoms = grounded.get("atoms") or {}
    active_rows = g_atoms.get("active_in_world") or []
    edges = snapshot.get("edges") or []

    # Build a set for efficient (rule, world) membership check.
    # Grounded atoms use ASP-style capital field names R/W.
    active_set: set[tuple[str, str]] = set()
    for a in active_rows:
        r = a.get("R")
        w = a.get("W")
        if r is not None and w is not None:
            active_set.add((str(r), str(w)))

    for a in active_rows:
        a_rule = a.get("R")
        a_world = a.get("W")
        if a_rule is None or a_world is None:
            continue
        a_rule_s = str(a_rule)
        a_world_s = str(a_world)
        for e in edges:
            e_parent = e.get("parent")
            e_child = e.get("child")
            if e_parent is None or e_child is None:
                continue
            if str(e_parent) != a_world_s:
                continue
            if (a_rule_s, str(e_child)) not in active_set:
                errs.append(
                    f"runtimeActivationCompletePinned violation: grounded "
                    f"active_in_world atom (R={a_rule_s!r}, W={a_world_s!r}) "
                    f"has an inbound edge (child={str(e_child)!r}, "
                    f"parent={a_world_s!r}) but no grounded active_in_world "
                    f"atom (R={a_rule_s!r}, W={str(e_child)!r}) exists. The "
                    f"clingo-completeness contract requires scope "
                    f"propagation to be materialized in the grounded layer."
                )
    return errs


def _check_no_duplicate_reflected_holds(snapshot: dict[str, Any]) -> list[str]:
    """M10 Phase 10A.0: strict-gate mirror for
    `paper.sec5.confluence.no_duplicate_reflected_holds`.

    The Lean theorem
    `Mistaber.Bridge.paper_sec5_confluence_no_duplicate_reflected_holds`
    consumes a decidable hypothesis
    `Mistaber.Bridge.noDuplicateReflectedHolds s`:

      ∀ sc ∈ s.scenarios,
        (sc.holds.map (fun h => (h.world, h.term.predicate, h.term.args))).Nodup

    — every scenario's reflected `holds` list is duplicate-free modulo
    the `(world, predicate, args)` projection. This is sub-claim (ii)
    of the retired `paper.sec5.confluence` composite: the reflected
    `holds` atom set is unambiguous modulo list order, capturing the
    idempotence half of the paper's confluence claim at the bridge
    layer.

    Snapshot schema: each scenario's `holds_typed` is a list of rows
    with keys `world`, `predicate`, `args`. The gate projects each row
    to a canonical tuple and flags any scenario whose projected list
    has duplicates.

    Non-vacuity on today's catalog: 565 `holds_typed` atoms across 6
    non-empty scenarios; every projected list is Nodup at load time
    (pre-audit extraction).
    """
    errs: list[str] = []
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "")
        holds_rows = sc.get("holds_typed") or []
        seen: set[tuple[str, str, tuple[str, ...]]] = set()
        for h in holds_rows:
            key = (
                str(h.get("world", "")),
                str(h.get("predicate", "")),
                tuple(str(a) for a in (h.get("args") or [])),
            )
            if key in seen:
                errs.append(
                    f"noDuplicateReflectedHolds violation on scenario '{sid}': "
                    f"duplicate `holds_typed` atom {key} (projection on "
                    f"world + predicate + args). The Lean theorem "
                    f"`paper.sec5.confluence.no_duplicate_reflected_holds` "
                    f"requires `noDuplicateReflectedHolds s`."
                )
            else:
                seen.add(key)
    return errs


def _check_world_local_consistency(snapshot: dict[str, Any]) -> list[str]:
    """M10 Phase 10A.1: strict-gate mirror for
    `paper.sec5.confluence.world_local_consistency`.

    The Lean theorem
    `Mistaber.Bridge.paper_sec5_confluence_world_local_consistency`
    consumes a decidable hypothesis
    `Mistaber.Bridge.worldLocalIssurHeterDisjoint s`:

      ∀ sc ∈ s.scenarios,
        ∀ d₁ ∈ sc.derives, ∀ d₂ ∈ sc.derives,
          d₁.term.args = d₂.term.args →
          ¬ (d₁.term.predicate = "forbidden" ∧
             d₂.term.predicate = "heter")

    — no scenario carries both a `"forbidden"` and a `"heter"`
    derives row at the same subject (same `args` tuple). Sub-claim
    (iii) of the retired `paper.sec5.confluence` composite: captures
    the world-local-consistency half of the paper's confluence claim
    at the bridge layer under the M6 `safekHonestAll` surface.

    Snapshot schema: `derives_typed` rows are flat — `{predicate, args,
    world, witness_rule, body_witness}`.

    Non-vacuity: on today's catalog the single derives row is a safek
    `forbidden`; no scenario carries a `heter` derives row, so the
    disjointness holds vacuously on the `heter` side. The gate fires
    the full quadratic scan regardless — any future catalog that adds
    a `heter` producer will be checked structurally.
    """
    errs: list[str] = []
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "")
        derives_rows = sc.get("derives_typed") or []
        # Partition into forbidden / heter buckets by args-tuple for an
        # O(n) scan with set membership (the Lean predicate is universal
        # over both d1 and d2, but structurally it only fires on the
        # forbidden × heter cross-product at matching args).
        forbidden_args: set[tuple[str, ...]] = set()
        heter_args: set[tuple[str, ...]] = set()
        for d in derives_rows:
            pred = str(d.get("predicate", ""))
            key = tuple(str(a) for a in (d.get("args") or []))
            if pred == "forbidden":
                forbidden_args.add(key)
            elif pred == "heter":
                heter_args.add(key)
        collisions = forbidden_args & heter_args
        for args_key in sorted(collisions):
            errs.append(
                f"worldLocalIssurHeterDisjoint violation on scenario "
                f"'{sid}': both `forbidden` and `heter` derives_typed "
                f"rows present at same subject args {args_key}. The "
                f"Lean theorem "
                f"`paper.sec5.confluence.world_local_consistency` "
                f"requires `worldLocalIssurHeterDisjoint s`."
            )
    return errs


def _check_path_insensitive_inheritance(snapshot: dict[str, Any]) -> list[str]:
    """M10 Phase 10A.2: strict-gate mirror for
    `paper.sec5.confluence.path_insensitive_inheritance`.

    The Lean theorem
    `Mistaber.Bridge.paper_sec5_confluence_path_insensitive_inheritance`
    concludes that every reflected `holds` atom on a pinned scenario
    has a matching `holds_via` cover whose origin is exhaustively one
    of `asserted` / `endorsed` / `inherited src`. This is sub-claim
    (i) of the retired `paper.sec5.confluence` composite: the final
    atom set is structurally determined by the reflected origin-chain,
    not by the clingo evaluator's solve order.

    Contract:
      (a) every `holds_typed` row has a matching `holds_via_typed` cover
          on `(world, predicate, args)` (same as
          `_check_holds_covered_by_holds_via`, re-checked here so this
          gate is self-standing); and
      (b) the matched cover row's `origin.kind` is one of the three
          exhaustive values `asserted`, `endorsed`, or `inherited`
          (snapshot JSON encoding — the Python extractor emits exactly
          these three kinds; any other value is a catalog regression).

    Non-vacuity on today's catalog: 565 `holds_typed` atoms across 6
    non-empty scenarios; every cover atom's origin is one of the three
    structural kinds.
    """
    errs: list[str] = []
    valid_kinds = {"asserted", "endorsed", "inherited"}
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "")
        holds_rows = sc.get("holds_typed") or []
        hv_rows = sc.get("holds_via_typed") or []
        # Index cover rows by (world, predicate, args) for quick lookup.
        cover_by_key: dict[tuple[str, str, tuple[str, ...]], list[dict]] = {}
        for hv in hv_rows:
            key = (
                str(hv.get("world", "")),
                str(hv.get("predicate", "")),
                tuple(str(a) for a in (hv.get("args") or [])),
            )
            cover_by_key.setdefault(key, []).append(hv)
        for h in holds_rows:
            key = (
                str(h.get("world", "")),
                str(h.get("predicate", "")),
                tuple(str(a) for a in (h.get("args") or [])),
            )
            matches = cover_by_key.get(key) or []
            if not matches:
                errs.append(
                    f"pathInsensitiveInheritance violation on scenario "
                    f"'{sid}': `holds_typed` atom {key} has no matching "
                    f"`holds_via_typed` cover (same world + predicate + "
                    f"args). The Lean theorem "
                    f"`paper.sec5.confluence.path_insensitive_inheritance` "
                    f"requires every holds atom to be covered."
                )
                continue
            # At least one cover exists; every cover's origin.kind must
            # be one of the three exhaustive structural values.
            for hv in matches:
                origin = hv.get("origin") or {}
                kind = str(origin.get("kind", ""))
                if kind not in valid_kinds:
                    errs.append(
                        f"pathInsensitiveInheritance violation on "
                        f"scenario '{sid}': cover atom for {key} has "
                        f"non-exhaustive origin.kind {kind!r} (must be "
                        f"one of 'asserted', 'endorsed', or "
                        f"'inherited'). The structural case-split in "
                        f"the Lean theorem requires exactly these three "
                        f"RHoldsOrigin constructors."
                    )
    return errs


def _check_holds_covered_by_holds_via(snapshot: dict[str, Any]) -> list[str]:
    """M7 Phase 7D.3: strict-gate mirror for
    `paper.sec5.completeness_reflected_scenarios`.

    The Lean theorem
    `Mistaber.Bridge.reflected_scenarios_completeness` consumes a
    decidable hypothesis `Mistaber.Bridge.holdsCoveredByHoldsVia sc`:

      ∀ h ∈ sc.holds, ∃ hv ∈ sc.holdsVia,
        hv.world = h.world ∧ hv.term.predicate = h.term.predicate ∧
        hv.term.args = h.term.args

    — every typed `holds` atom on a pinned scenario has a matching
    `holds_via` cover atom with the same (world, predicate, args).
    This is what lets the theorem dispatch on the cover atom's origin
    into either the direct-origin bridge
    (`reflected_implies_abstract`) or the inherited bridge
    (`reflected_implies_abstract_inherited`).

    Without this cover, the Lean theorem cannot close without
    introducing an existential that the Python extractor does not
    license. A snapshot emitting a `holds` atom without a
    `holds_via` cover would be a catalog regression.

    Hard-boundary reminder: this gate discharges the
    REFLECTED→ABSTRACT direction only. The universal paper
    completeness (`paper.sec5.completeness`, abstract→reflected)
    stays blocked as M8-reserved.

    Non-vacuity on today's catalog: 565 `holds_typed` atoms
    distributed across 6 non-empty scenarios; every atom has a
    matching cover atom at load time (pre-audit extraction).
    """
    errs: list[str] = []
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "")
        holds_rows = sc.get("holds_typed") or []
        hv_rows = sc.get("holds_via_typed") or []
        cover_set = {
            (
                str(hv.get("world", "")),
                str(hv.get("predicate", "")),
                tuple(str(a) for a in (hv.get("args") or [])),
            )
            for hv in hv_rows
        }
        for h in holds_rows:
            key = (
                str(h.get("world", "")),
                str(h.get("predicate", "")),
                tuple(str(a) for a in (h.get("args") or [])),
            )
            if key not in cover_set:
                errs.append(
                    f"holds-cover violation on scenario '{sid}': "
                    f"`holds_typed` atom {key} has no matching "
                    f"`holds_via_typed` cover row (same world + "
                    f"predicate + args). The Lean theorem "
                    f"`paper.sec5.completeness_reflected_scenarios` "
                    f"requires `holdsCoveredByHoldsVia sc`."
                )
    return errs


def _check_inherited_holds_via_parent_support(snapshot: dict[str, Any]) -> list[str]:
    """Milestone 6 Phase A + M13 transitive extension: strict gate for
    inherited `holds_via` support.

    The Lean `KripkeLayer.holds.inherited` constructor requires two
    witnesses per hop to license an inherited `holds` at a child world:
    (1) a previous `holds` at the source world for the same proposition,
    and (2) an accessibility edge `(source → child)` in the world graph.

    For TRANSITIVE inheritance chains (e.g.,
    `mechaber → rema → levush → ashk_ah` after the levush world was
    introduced for YD 87:4 bitul machloket), the immediate parent at
    `origin.world` may itself have an `inherited` origin. The chain is
    valid iff it bottoms out at a direct (`asserted` / `endorsed`)
    ancestor with valid edges along every hop.

    The Lean mirror is `hasDirectAncestor s sc prop w fuel = true` where
    `fuel = sc.holdsVia.length`; this Python walker is its operational
    twin. The fuel bound prevents infinite loops on (illegal) cyclic
    chains — a chain longer than the scenario's row count must revisit.

    Per-hop checks:

      * parent row exists at `(origin.world, predicate, args)`
      * accessibility edge `(child, origin.world)` is in `snapshot.edges`

    Chain terminates with `passed=true` on direct ancestor; with
    `passed=false` on missing parent / missing edge / fuel exhaustion
    (cycle). The Lean theorems `reflected_implies_abstract_inherited`
    and `abstract_implies_reflected_ancestor` discharge the chain via
    induction on fuel + iterated `holds.inherited` constructor
    applications — see `lean/Mistaber/Bridge/Kripke.lean`.
    """
    errs: list[str] = []
    edges = snapshot.get("edges") or []
    edge_set = {(str(e.get("child", "")), str(e.get("parent", ""))) for e in edges}
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "")
        rows = sc.get("holds_via_typed") or []
        index: dict[tuple[Any, Any, tuple[Any, ...]], dict[str, Any]] = {
            (r.get("world"), r.get("predicate"), tuple(r.get("args") or [])): r for r in rows
        }
        max_depth = len(rows)
        for r in rows:
            origin = r.get("origin") or {}
            if origin.get("kind") != "inherited":
                continue
            err = _walk_inherited_chain(r, sid, index, edge_set, max_depth)
            if err is not None:
                errs.append(err)
    return errs


def _walk_inherited_chain(
    leaf: dict[str, Any],
    sid: str,
    index: dict[tuple[Any, Any, tuple[Any, ...]], dict[str, Any]],
    edge_set: set[tuple[str, str]],
    max_depth: int,
) -> str | None:
    """Walk the parent chain from `leaf` until a direct-origin atom is
    reached or a per-hop check fails.

    Returns None on success, an error message on failure. Visits each
    `(world, predicate, args)` key at most once; revisiting signals a
    cycle (fuel exhausted), which fails honestly rather than looping.
    """
    visited: set[tuple[Any, Any, tuple[Any, ...]]] = set()
    current = leaf
    for _ in range(max_depth + 1):
        origin = current.get("origin") or {}
        kind = origin.get("kind")
        if kind in ("asserted", "endorsed"):
            return None
        if kind != "inherited":
            return (
                f"inherited holds_via support violation on scenario '{sid}': "
                f"chain step {current!r} has unexpected origin.kind={kind!r}; "
                f"expected one of {{'asserted', 'endorsed', 'inherited'}}."
            )
        src = origin.get("world")
        child = current.get("world")
        if (child, src) not in edge_set:
            return (
                f"inherited holds_via support violation on scenario '{sid}': "
                f"chain step {current!r} (rooted at leaf {leaf!r}) has no "
                f"edge (child={child!r}, parent={src!r}) in snapshot.edges; "
                f"the Lean `holds.inherited` constructor requires an "
                f"accessibility edge per hop."
            )
        parent_key = (src, current.get("predicate"), tuple(current.get("args") or []))
        parent_row = index.get(parent_key)
        if parent_row is None:
            return (
                f"inherited holds_via support violation on scenario '{sid}': "
                f"chain step {current!r} (rooted at leaf {leaf!r}) has no "
                f"parent support row {parent_key!r}"
            )
        cur_key = (current.get("world"), current.get("predicate"),
                   tuple(current.get("args") or []))
        if cur_key in visited:
            return (
                f"inherited holds_via support violation on scenario '{sid}': "
                f"chain rooted at leaf {leaf!r} revisits {cur_key!r} — cyclic "
                f"chain detected; the Lean fuel-bounded walker rejects this."
            )
        visited.add(cur_key)
        current = parent_row
    # Fuel exhausted without finding a direct ancestor — fail-safe path.
    return (
        f"inherited holds_via support violation on scenario '{sid}': "
        f"chain rooted at leaf {leaf!r} exceeded depth {max_depth} without "
        f"reaching a direct (`asserted`/`endorsed`) ancestor; cycle or "
        f"corrupted chain."
    )


def _check_typed_atoms_roundtrip_faithful(snapshot: dict[str, Any]) -> list[str]:
    """M11 Phase 11A.0: strict-gate mirror for
    `bridge.scenarios.typed_atoms_roundtrip_faithful`.

    Verifies per-scenario typed-atom normalization on the live
    snapshot: for each scenario, for each predicate class
    {holds, holds_via, derives, safek}, the `normalization_counts`
    must report `raw == typed` (no silent atom loss) AND
    `unsupported == 0` (no rejected atoms in the bucket).

    The row's content lives at the Python grammar boundary per
    spec §4.3 + M5 decision — raw atom strings stay out of the
    Lean snapshot schema. This gate enforces the extractor-contract
    on every audit run.
    """
    errs: list[str] = []
    scenarios = snapshot.get("scenarios") or []
    for sc in scenarios:
        sid = sc.get("id", "<unknown>")
        nc = sc.get("normalization_counts") or {}
        for pred_class, breakdown in nc.items():
            if not isinstance(breakdown, dict):
                continue
            raw = int(breakdown.get("raw", 0))
            typed = int(breakdown.get("typed", 0))
            unsupported = int(breakdown.get("unsupported", 0))
            if raw != typed:
                errs.append(
                    f"typed_atoms_roundtrip_faithful violation in "
                    f"scenario {sid!r}: predicate class "
                    f"{pred_class!r} has raw={raw} != typed={typed}. "
                    f"Silent atom loss between raw parsing and typed "
                    f"normalization."
                )
            if unsupported > 0:
                errs.append(
                    f"typed_atoms_roundtrip_faithful violation in "
                    f"scenario {sid!r}: predicate class "
                    f"{pred_class!r} has unsupported={unsupported}. "
                    f"The typed-atom grammar should accept every raw "
                    f"atom on the pinned catalog; non-empty bucket "
                    f"signals grammar gap or unsupported raw atom."
                )
    return errs


def _check_priorities_grounded_output_reflected(snapshot: dict[str, Any]) -> list[str]:
    """M11 Phase 11A.1: grounded-output reflection contract for
    `mistaber/ontology/engine/priorities.lp`.

    `priorities.lp` defines `active_in_world/2`, `override/3`, and
    scope/override resolution via ASP rules. Per spec §4.4, the
    source file stays rule-shaped; the audit surface is the
    evaluated output reflected into `snapshot.grounded.atoms`.

    This gate verifies the snapshot carries each expected grounded
    channel as a non-None list. Emptiness is not an error;
    missing-key is — it signals the extractor never ran grounded
    reflection for this family.
    """
    errs: list[str] = []
    grounded = (snapshot.get("grounded") or {}).get("atoms") or {}
    required_channels = ("active_in_world", "override", "overridden", "scope")
    for channel in required_channels:
        if channel not in grounded:
            errs.append(
                f"priorities_grounded_output_reflected violation: "
                f"`snapshot.grounded.atoms` lacks the {channel!r} "
                f"channel. The extractor must reflect the evaluated "
                f"output of `priorities.lp` into this channel."
            )
    return errs


def _check_kripke_rules_grounded_output_reflected(snapshot: dict[str, Any]) -> list[str]:
    """M11 Phase 11A.2: grounded-output reflection contract for
    `mistaber/ontology/worlds/kripke_rules.lp`.

    `kripke_rules.lp` emits `holds/2`, `holds_via/3`,
    `holding_strength/3`, `inheritance_source/3`, `overridden/2`
    via ASP rules. Per spec §4.4, the source file stays rule-shaped;
    the audit surface is the evaluated output reflected into
    scenario-typed lists at `scenarios[*].holds_typed` and
    `scenarios[*].holds_via_typed`.

    This gate verifies every scenario carries the scenario-typed
    holds/holds_via channels. Emptiness allowed (error scenarios);
    missing-key is the violation.
    """
    errs: list[str] = []
    scenarios = snapshot.get("scenarios") or []
    required_keys = ("holds_typed", "holds_via_typed")
    for sc in scenarios:
        sid = sc.get("id", "<unknown>")
        for key in required_keys:
            if key not in sc:
                errs.append(
                    f"kripke_rules_grounded_output_reflected violation: "
                    f"scenario {sid!r} lacks the {key!r} field. The "
                    f"extractor must reflect the evaluated output of "
                    f"`kripke_rules.lp` into this scenario-typed channel."
                )
    return errs


def _check_safek_grounded_output_reflected(snapshot: dict[str, Any]) -> list[str]:
    """M11 Phase 11A.3: grounded-output reflection contract for
    `mistaber/ontology/engine/safek.lp`.

    `safek.lp` defines safek propagation and sfek_sfeika rules.
    Per spec §4.4, the source file stays rule-shaped; the audit
    surface is the evaluated output reflected into scenario-typed
    lists: `safek_typed`, `unresolved_safek_typed`,
    `madrega_of_safek`, `rule_conditions_met`.

    This gate verifies every scenario carries the scenario-typed
    safek-family channels. Emptiness allowed; missing-key is the
    violation.
    """
    errs: list[str] = []
    scenarios = snapshot.get("scenarios") or []
    required_keys = (
        "safek_typed",
        "unresolved_safek_typed",
        "madrega_of_safek",
        "rule_conditions_met",
    )
    for sc in scenarios:
        sid = sc.get("id", "<unknown>")
        for key in required_keys:
            if key not in sc:
                errs.append(
                    f"safek_grounded_output_reflected violation: "
                    f"scenario {sid!r} lacks the {key!r} field. The "
                    f"extractor must reflect the evaluated output of "
                    f"`safek.lp` into this scenario-typed channel."
                )
    return errs


def _check_derivation_source_chain_complete(snapshot: dict[str, Any]) -> list[str]:
    """M11 Phase 11B.0: strict-gate mirror for
    `Mistaber.Bridge.paper_sec5_provenance_derivation_source_chain_complete`.

    Enforces the two-conjunct decidable hypothesis
    `sourceChainComplete s`:
      (a) every rule has at least one `makor` citation;
      (b) every rule whose head predicate is in
          {"issur", "chumra", "forbidden"} has a non-empty
          `madrega` level.

    Permission rules (heter, no_sakana, etc.) are not required to
    have madrega — madrega classifies prohibition severity, which
    is semantically inapplicable to permission rules. This is a
    domain fact per spec §4.5 + M11 Task 0 Decision 2.
    """
    errs: list[str] = []
    severity_preds = {"issur", "chumra", "forbidden"}
    for r in snapshot.get("rules") or []:
        rid = r.get("id", "<unknown>")
        sc = r.get("source_chain") or {}
        makor = sc.get("makor") or []
        madrega = sc.get("madrega") or ""
        head = r.get("head") or {}
        pred = head.get("predicate") or ""
        if not makor:
            errs.append(
                f"derivation_source_chain_complete violation: "
                f"rule {rid!r} has empty `makor` list. Every rule "
                f"must cite at least one source."
            )
        if pred in severity_preds and not madrega:
            errs.append(
                f"derivation_source_chain_complete violation: "
                f"rule {rid!r} is a prohibition-severity rule "
                f"(head={pred!r}) but has empty `madrega` level. "
                f"Every issur/chumra/forbidden rule must classify "
                f"severity (d_oraita / d_rabanan)."
            )
    return errs


def _check_inheritance_rule_attribution(snapshot: dict[str, Any]) -> list[str]:
    """M12 Phase 12C.0: strict-gate mirror for
    `Mistaber.Bridge.inheritanceRuleAttributionConsistent`.

    Enforces full origin-aware consistency per spec §3.6:
      (a) every holds_via_typed atom has non-empty `immediate_rule`
          and `source_rule` fields;
      (b) both referenced rules exist in `s.rules` (or immediate_rule
          is the allowlisted symbolic constant `r_kripke_inherit`);
      (c) both referenced rules satisfy M11 `sourceChainComplete`
          (non-empty makor; non-empty madrega if head.predicate in
          {issur, chumra, forbidden});
      (d) asserted / endorsed atoms satisfy `immediate_rule = source_rule`;
      (e) inherited atoms satisfy: parent atom exists at origin's
          source_world with matching (predicate, args); child
          `source_rule` equals parent's `source_rule`.

    Python equivalent of the Lean decidable hypothesis
    `inheritanceRuleAttributionConsistent s` consumed by the two
    successor theorems.
    """
    errs: list[str] = []
    severity_preds = {"issur", "chumra", "forbidden"}
    inherit_constants = {"r_kripke_inherit"}
    rules_by_id: dict[str, dict] = {}
    for r in snapshot.get("rules") or []:
        rid = r.get("id")
        if rid:
            rules_by_id[rid] = r

    def _rule_source_chain_complete(rule: dict) -> bool:
        sc = rule.get("source_chain") or {}
        makor = sc.get("makor") or []
        madrega = sc.get("madrega") or ""
        head = rule.get("head") or {}
        pred = head.get("predicate") or ""
        if not makor:
            return False
        if pred in severity_preds and not madrega:
            return False
        return True

    for sc_obj in snapshot.get("scenarios") or []:
        sid = sc_obj.get("id", "<unknown>")
        hv_list = sc_obj.get("holds_via_typed") or []
        # Index for parent lookup (inherited case).
        by_pred_args_world: dict[tuple, dict] = {}
        for hv in hv_list:
            key = (
                hv.get("predicate") or "",
                tuple(hv.get("args") or []),
                hv.get("world") or "",
            )
            by_pred_args_world[key] = hv

        for hv in hv_list:
            origin = hv.get("origin") or {}
            kind = origin.get("kind") or ""
            immediate = hv.get("immediate_rule") or ""
            source = hv.get("source_rule") or ""
            pred = hv.get("predicate") or ""
            args = tuple(hv.get("args") or [])
            world = hv.get("world") or ""

            # (a) non-empty fields.
            if not immediate:
                errs.append(
                    f"inheritance_rule_attribution violation in scenario "
                    f"{sid!r}: holds_via atom (kind={kind!r}, "
                    f"predicate={pred!r}, world={world!r}) has empty immediate_rule."
                )
                continue
            if not source:
                errs.append(
                    f"inheritance_rule_attribution violation in scenario "
                    f"{sid!r}: holds_via atom (kind={kind!r}, "
                    f"predicate={pred!r}, world={world!r}) has empty source_rule."
                )
                continue

            # (b) rule membership (with inherit_constants allowlist for immediate).
            immediate_rule = rules_by_id.get(immediate)
            source_rule = rules_by_id.get(source)
            if not immediate_rule and immediate not in inherit_constants:
                errs.append(
                    f"inheritance_rule_attribution violation in scenario "
                    f"{sid!r}: immediate_rule {immediate!r} on holds_via "
                    f"atom (kind={kind!r}) is not present in s.rules."
                )
                continue
            if not source_rule:
                errs.append(
                    f"inheritance_rule_attribution violation in scenario "
                    f"{sid!r}: source_rule {source!r} on holds_via "
                    f"atom (kind={kind!r}) is not present in s.rules."
                )
                continue

            # (c) source-chain completeness on both referenced rules.
            if immediate_rule and not _rule_source_chain_complete(immediate_rule):
                errs.append(
                    f"inheritance_rule_attribution violation in scenario "
                    f"{sid!r}: immediate_rule {immediate!r} fails M11 "
                    f"sourceChainComplete (empty makor or severity-predicate "
                    f"without madrega)."
                )
            if not _rule_source_chain_complete(source_rule):
                errs.append(
                    f"inheritance_rule_attribution violation in scenario "
                    f"{sid!r}: source_rule {source!r} fails M11 "
                    f"sourceChainComplete."
                )

            # (d) asserted/endorsed: immediate == source.
            if kind in ("asserted", "endorsed"):
                if immediate != source:
                    errs.append(
                        f"inheritance_rule_attribution violation in scenario "
                        f"{sid!r}: {kind!r} atom (predicate={pred!r}) has "
                        f"immediate_rule {immediate!r} != source_rule {source!r}; "
                        f"first-hop atoms require equality."
                    )

            # (e) inherited: parent atom exists + source_rule propagated.
            if kind == "inherited":
                # Snapshot key for the parent world is `world` within
                # the origin object (see extractor). Keep a fallback to
                # `source_world` for forward-compat.
                parent_world = origin.get("world") or origin.get("source_world") or ""
                parent_key = (pred, args, parent_world)
                parent_hv = by_pred_args_world.get(parent_key)
                if not parent_hv:
                    errs.append(
                        f"inheritance_rule_attribution violation in scenario "
                        f"{sid!r}: inherited atom (predicate={pred!r}, "
                        f"world={world!r}, source_world={parent_world!r}) has "
                        f"no parent holds_via atom at source world."
                    )
                    continue
                parent_source = parent_hv.get("source_rule") or ""
                if source != parent_source:
                    errs.append(
                        f"inheritance_rule_attribution violation in scenario "
                        f"{sid!r}: inherited atom source_rule {source!r} does "
                        f"not match parent source_rule {parent_source!r} "
                        f"(predicate={pred!r}, world={world!r})."
                    )
    return errs


def _check_counts_balanced_total(snapshot: dict[str, Any]) -> list[str]:
    """M13 Phase 13C: strict-gate mirror for the Lean decidable
    predicate `Mistaber.Reflected.Snapshot.countsBalanced`.

    Per-scenario, per-class: `typed + unsupported = raw`. This is
    the first conjunct of `Snapshot.supportedFragment` and is the
    structural-honesty invariant on `normalization_counts`.

    NOTE: this helper does NOT enforce `unsupported == 0` — that
    is the separate normalization-spill gate enforced inline at
    the strict-dispatch site (convergence of the pinned catalog).
    """
    errs: list[str] = []
    classes = ("holds", "holds_via", "derives", "safek")
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "<unknown>")
        counts = sc.get("normalization_counts") or {}
        for pc in classes:
            cc = counts.get(pc) or {}
            raw = int(cc.get("raw", -1))
            typed = int(cc.get("typed", -1))
            unsup = int(cc.get("unsupported", -1))
            if raw < 0 or typed < 0 or unsup < 0:
                errs.append(
                    f"countsBalanced violation on scenario '{sid}' "
                    f"class '{pc}': missing/invalid counts {cc}"
                )
                continue
            if typed + unsup != raw:
                errs.append(
                    f"countsBalanced violation on scenario '{sid}' "
                    f"class '{pc}': typed={typed} + unsupported={unsup} "
                    f"!= raw={raw}"
                )
    return errs


def _check_supported_fragment(snapshot: dict[str, Any]) -> list[str]:
    """M13 Phase 13C: strict-gate mirror for the Lean decidable
    hypothesis `Mistaber.Bridge.Snapshot.supportedFragment`.

    Named conjunction of ten existing live-passing bridge/reflected
    gates carrying the cumulative M7/M9/M10/M11/M12 contract. The
    three Lean theorems `paper_sec5_termination`,
    `paper_sec5_decidability`, and
    `paper_sec5_decidability_polynomial_ground_fragment` consume
    this composite as their decidable hypothesis.

    Does NOT require `unsupported == 0` (the separate normalization-
    spill gate handles that convergence contract; the steady-state
    `unsupported: 66` at snapshot-level is engine-definition lines
    acknowledged via the existing cross-reference rule).

    Does NOT enforce a predicate-vocabulary whitelist on
    `atom.predicate` (the reflection-layer classification is
    implicit in which typed-atom bucket the atom lives in, and the
    extractor schema already guarantees that).

    The 10 conjuncts (matching the Lean definition in
    `lean/Mistaber/Bridge/StratifiedFragment.lean`):
      1. countsBalanced                     — typed + unsup = raw
      2. groundedEdgesAgree                 — grounded <-> edges
      3. runtimeActivationCompletePinned    — pinned activation
      4. noDuplicateReflectedHolds          — no dup (world,pred,args)
      5. derivesWitnessRulesInRules         — witness_rule in s.rules
      6. sourceChainComplete                — makor + severity madrega
      7. inheritanceRuleAttributionConsistent — §3.6 six-condition
      8. derivesHonestAll                   — two-arm content honest
      9. safekHonestAll                     — safek arm -> forbidden
     10. noPermittedUnderUnresolvedAll      — no heter under unresolved
    """
    errs: list[str] = []
    # (1) countsBalanced.
    errs.extend(_check_counts_balanced_total(snapshot))
    # (2) groundedEdgesAgree.
    errs.extend(_check_grounded_accessible_agrees_with_edges(snapshot))
    # (3) runtimeActivationCompletePinned.
    errs.extend(_check_runtime_activation_complete_pinned(snapshot))
    # (4) noDuplicateReflectedHolds.
    errs.extend(_check_no_duplicate_reflected_holds(snapshot))
    # (5) derivesWitnessRulesInRules.
    errs.extend(_check_derives_witness_rules_in_rules(snapshot))
    # (6) sourceChainComplete.
    errs.extend(_check_derivation_source_chain_complete(snapshot))
    # (7) inheritanceRuleAttributionConsistent.
    errs.extend(_check_inheritance_rule_attribution(snapshot))
    # (8) derivesHonestAll.
    errs.extend(_check_derives_witness_honest(snapshot))
    # (9) safekHonestAll.
    errs.extend(_check_safek_doraita_forbidden(snapshot))
    # (10) noPermittedUnderUnresolvedAll.
    errs.extend(_check_no_permission_under_unresolved(snapshot))

    # Deduplicate while preserving order (sub-gates may overlap on
    # a single violation, e.g. a rule missing both makor and
    # madrega; surface the same message once).
    seen: set[str] = set()
    out: list[str] = []
    for e in errs:
        if e not in seen:
            seen.add(e)
            out.append(e)
    return out


def _check_cross_reference(
    ledger: list[dict[str, Any]],
    lean_rows: list[dict[str, Any]],
    snapshot: dict[str, Any] | None,
) -> list[str]:
    """Return a list of consistency errors (empty if all checks pass).

    Checks:
      1. Every ledger entry with a non-empty `formal_target` has a
         matching row in the Lean audit summary, and vice-versa.
      2. Every Lean row's `claim_id` appears in the ledger.
      3. Every `proved` ledger entry has `sorry_reached=false` on the
         Lean side.
      4. Ledger status agrees with the Lean-side row status.
      5. If the snapshot has non-empty `unsupported` entries, the
         ledger must carry at least one `artifact-mismatch` row — the
         "unsupported is a signal, not a silent drop" contract.
    """
    errs: list[str] = []

    ledger_targets = {e["formal_target"]: e for e in ledger if e["formal_target"]}
    lean_by_target = {r["formal_target"]: r for r in lean_rows if r["formal_target"]}

    # (1) Every ledger entry with a target must appear on the Lean side.
    for t, e in ledger_targets.items():
        if t not in lean_by_target:
            errs.append(f"ledger→lean mismatch: target '{t}' (id={e['id']}) has no Lean row")

    # (1 reverse) Every Lean row with a non-empty target must map back to the ledger.
    for t, r in lean_by_target.items():
        if t not in ledger_targets:
            errs.append(
                f"lean→ledger mismatch: Lean row for '{t}' (claim={r['claim_id']}) has no ledger entry"
            )

    # (2) Every Lean row's claim_id must appear in the ledger.
    ledger_ids = {e["id"] for e in ledger}
    for r in lean_rows:
        if r["claim_id"] not in ledger_ids:
            errs.append(
                f"lean→ledger mismatch: Lean claim_id '{r['claim_id']}' has no ledger entry"
            )

    # (2b) Exact (claim_id, formal_target) pairing.
    #
    # Review 2026-04-21 step 4 follow-up: it is not enough for the
    # target and the claim_id to each exist SOMEWHERE in the ledger —
    # they must be attached to each other. A Lean row that emits
    # (claim_id=A, formal_target=T) when the ledger has id=A with
    # formal_target=T' is a silent rename that count-only checks miss.
    # We reproduced the exact drift shape for the retired
    # `paper.sec5.provenance` row; this check is the regression guard.
    ledger_by_id = {e["id"]: e for e in ledger}
    for r in lean_rows:
        cid = r["claim_id"]
        rtarget = r.get("formal_target") or ""
        entry = ledger_by_id.get(cid)
        if entry is None:
            continue  # caught by (2) above
        ltarget = entry.get("formal_target") or ""
        if rtarget != ltarget:
            errs.append(
                f"seed/ledger target drift on '{cid}': Lean row emits "
                f"formal_target={rtarget!r} but ledger entry declares "
                f"formal_target={ltarget!r}. Either update the Audit.lean "
                f"seed or the ledger entry so they name the same target."
            )
        # Lean-side status must also match the ledger for exact pairing:
        # if the ledger row was marked `refuted` with empty target but
        # a stale seed still emits `underspecified` for the same
        # claim_id, that is the same drift class.
        if r.get("status") and r["status"] != entry.get("status"):
            errs.append(
                f"seed/ledger status drift on '{cid}': Lean row emits "
                f"status={r['status']!r} but ledger declares "
                f"status={entry.get('status')!r}."
            )

    # (3a) proved → sorry_reached must be false.
    # (3b) proved → axioms_used must be empty (zero-axiom contract,
    # review 2026-04-21). The Lean side now emits real axiom lists via
    # `Lean.collectAxioms`; any `proved` row carrying a non-empty
    # list means the theorem uses propext / Quot.sound / something
    # else that has not been allowlisted. Allowlist is empty today.
    for e in ledger:
        if e["status"] == "proved" and e["formal_target"]:
            lr = lean_by_target.get(e["formal_target"])
            if lr is None:
                continue  # caught above
            if lr.get("sorry_reached", False):
                errs.append(
                    f"invariant violation: ledger marks '{e['id']}' as PROVED but "
                    f"Lean row for {e['formal_target']} reports sorry_reached=true"
                )
            axioms_used = lr.get("axioms_used") or []
            if axioms_used:
                errs.append(
                    f"zero-axiom contract violation: ledger marks '{e['id']}' as PROVED "
                    f"but Lean row for {e['formal_target']} reports axioms "
                    f"{axioms_used}. Either rewrite the proof axiom-free or downgrade "
                    f"the ledger status."
                )

    # (4) Ledger status matches Lean row status.
    for e in ledger:
        if not e["formal_target"]:
            continue
        lr = lean_by_target.get(e["formal_target"])
        if lr is None:
            continue
        if lr["status"] != e["status"]:
            errs.append(
                f"status disagreement on '{e['id']}': ledger says {e['status']!r}, "
                f"Lean summary says {lr['status']!r}"
            )

    # (4c) Milestone 4 count-preservation + witness-rule gate.
    #
    # The `typed + unsupported = raw` per-class check AND the missing/
    # invalid counts check are BOTH handled by the M13-Phase-13C
    # supported-fragment composite gate at (4s) below, which calls
    # `_check_counts_balanced_total` as its `countsBalanced` conjunct.
    # Deliberately NOT duplicated here to keep a single emission per
    # imbalanced-counts violation (one `"countsBalanced violation..."`
    # string per scenario/class).
    #
    # Kept INLINE here (NOT in the `countsBalanced` helper, NOT part of
    # the supported-fragment composite):
    #   • the normalization-spill convergence gate (`unsupported == 0`
    #     on every class — the pinned catalog convergence contract);
    #   • the Milestone 4 F3 witness-rule gate (every typed `derives`
    #     row must carry a non-empty `witness_rule`; a derives atom
    #     with no rule/scope witness must route to
    #     `normalization_unsupported`).
    if snapshot is not None:
        scenarios = snapshot.get("scenarios") or []
        m4_classes = ("holds", "holds_via", "derives", "safek")
        for sc in scenarios:
            counts = sc.get("normalization_counts") or {}
            sid = sc.get("id", "")
            for pc in m4_classes:
                cc = counts.get(pc) or {}
                raw = int(cc.get("raw", -1))
                typed = int(cc.get("typed", -1))
                unsup = int(cc.get("unsupported", -1))
                if raw < 0 or typed < 0 or unsup < 0:
                    # Invalid/missing counts already reported by
                    # `_check_counts_balanced_total`; skip spill check.
                    continue
                if unsup != 0:
                    errs.append(
                        f"normalization spill on scenario '{sid}' "
                        f"class '{pc}': {unsup} raw atom(s) failed typed "
                        f"normalization. The pinned catalog must converge "
                        f"to zero unsupported atoms."
                    )
            # Milestone 4 F3: every typed `derives` row has a witness_rule.
            for drow in sc.get("derives_typed") or []:
                wr = drow.get("witness_rule", "")
                if not wr:
                    errs.append(
                        f"derives witness-rule violation on scenario "
                        f"'{sid}': typed derives row has empty "
                        f"`witness_rule`. All accepted derives rows must "
                        f"name a reflected rule id. Row: {drow}"
                    )

        # (4d) Milestone 5 Phase 4: catalog non-vacuity gate.
        # The pinned catalog must emit >=1 safek and >=1 derives atom
        # across all scenarios so the reflected bridge theorems have
        # non-zero extensional witnesses.
        errs.extend(_check_catalog_nonvacuity(snapshot))

        # (4e) Milestone 6 Phase A: inherited holds_via must carry both
        # parent-row support AND the accessibility edge the Lean
        # `holds.inherited` constructor needs. See helper docstring for
        # the full contract; violation means the Lean inherited-soundness
        # theorem can't close without introducing an existential.
        errs.extend(_check_inherited_holds_via_parent_support(snapshot))

        # (4f) Milestone 6 Task 11 closeout: supported-fragment
        # derives rows must satisfy the `activeInWorldReflected`
        # precondition the Lean support_composition theorem consumes.
        # The Python check mirrors the Lean `activeInWorldReflected`
        # definition: grounded active_in_world membership + no
        # grounded override at the same (rule, world).
        errs.extend(_check_supported_fragment_activation(snapshot))

        # (4g) Milestone 6 Task 11 closeout: safek honesty invariant.
        # Every derives row with body_witness.kind ==
        # "safek_doraita_chumra" must conclude "forbidden" (never
        # "heter"), AND the catalog must carry ≥1 such row so the
        # extensional theorem has a non-vacuous witness.
        errs.extend(_check_safek_doraita_forbidden(snapshot))

        # (4h) M7 Phase 7A Task 7A.5: universal derives-honesty gate.
        # Mirrors `Snapshot.derivesHonestAll` + the per-atom
        # `activeInWorldReflected` hypothesis on
        # `paper.sec5.soundness.derives_has_active_rule`. Two-arm
        # enumeration on body_witness.kind, matching the Lean
        # `RDerivesAtom.witnessHonest` predicate exactly.
        errs.extend(_check_derives_witness_honest(snapshot))

        # (4i) M7 Phase 7B Task 7B.2: universal safek-integrity gate.
        # Mirrors `Snapshot.noPermittedUnderUnresolvedAll` — no
        # derives row with predicate `"permitted"` may share a
        # `(world, action, subject, context)` tuple with an
        # unresolved_safek entry. This is the reflected analogue of
        # the ASP integrity constraint at `engine/safek.lp:48` and
        # is the decidable hypothesis the Lean theorem
        # `safek_no_permission_under_unresolved` consumes.
        errs.extend(_check_no_permission_under_unresolved(snapshot))

        # (4j) M7 Phase 7C Task 7C.4: derivation-preserves-source
        # gate. Mirrors `Snapshot.derivesWitnessRulesInRules` — every
        # accepted derives row names a rule present in
        # `snapshot.rules`. The Lean theorem
        # `derivation_preserves_source` consumes this as a decidable
        # hypothesis.
        errs.extend(_check_derives_witness_rules_in_rules(snapshot))

        # (4k) M7 Phase 7D.1: grounded-vs-edges bi-inclusion gate.
        # Mirrors `Mistaber.Bridge.groundedEdgesAgree`. The Lean
        # theorem `grounded_accessible_agrees_with_edges` consumes
        # this as a decidable hypothesis; without the gate a future
        # snapshot with drift between the two channels would silently
        # satisfy the Lean row's type without matching the claim.
        errs.extend(_check_grounded_accessible_agrees_with_edges(snapshot))

        # (4k2) M9 Phase 9A.5: runtime activation completeness gate.
        # Mirrors `Mistaber.Bridge.runtimeActivationCompletePinned`.
        # The Lean theorem `activation_reachable_universal_converse`
        # consumes this as a decidable hypothesis capturing the
        # clingo-completeness contract (one-hop closure of scope
        # inheritance materialized in the grounded layer). Multi-hop
        # closure is discharged inside the helper
        # `runtime_pinned_activeInWorld_to_pointwise`.
        errs.extend(_check_runtime_activation_complete_pinned(snapshot))

        # (4k3) M10 Phase 10A.0: no-duplicate-reflected-holds gate.
        # Mirrors `Mistaber.Bridge.noDuplicateReflectedHolds`. The
        # Lean theorem
        # `paper_sec5_confluence_no_duplicate_reflected_holds`
        # consumes this as a decidable hypothesis — sub-claim (ii) of
        # the retired `paper.sec5.confluence` composite (bridge-layer
        # idempotence: reflected `holds` atom set is Nodup modulo the
        # `(world, predicate, args)` projection).
        errs.extend(_check_no_duplicate_reflected_holds(snapshot))

        # (4k4) M10 Phase 10A.1: world-local-consistency gate.
        # Mirrors `Mistaber.Bridge.worldLocalIssurHeterDisjoint`. The
        # Lean theorem `paper_sec5_confluence_world_local_consistency`
        # consumes this as a decidable hypothesis — sub-claim (iii) of
        # the retired `paper.sec5.confluence` composite (no scenario
        # carries `forbidden` and `heter` derives rows at same args
        # modulo safek resolution).
        errs.extend(_check_world_local_consistency(snapshot))

        # (4k5) M10 Phase 10A.2: path-insensitive-inheritance gate.
        # Mirrors the cover + origin-exhaustiveness invariant consumed
        # by `paper_sec5_confluence_path_insensitive_inheritance` — sub-
        # claim (i) of the retired `paper.sec5.confluence` composite.
        # Every `holds_typed` atom has a cover whose origin.kind is one
        # of the three structural RHoldsOrigin constructors.
        errs.extend(_check_path_insensitive_inheritance(snapshot))

        # (4l) M7 Phase 7D.3: holds-covered-by-holds_via gate.
        # Mirrors `Mistaber.Bridge.holdsCoveredByHoldsVia`. Every
        # typed `holds` atom must have a matching `holds_via` cover
        # with the same (world, predicate, args). Consumed by the
        # Lean theorem
        # `paper.sec5.completeness_reflected_scenarios` (scenario-
        # level REFLECTED→ABSTRACT; the abstract→reflected universal
        # direction stays blocked under `paper.sec5.completeness`).
        errs.extend(_check_holds_covered_by_holds_via(snapshot))

        # (4m) M11 Phase 11A.0: typed-atoms-roundtrip-faithful gate.
        # Mirrors the extractor-contract row
        # `bridge.scenarios.typed_atoms_roundtrip_faithful`. Per
        # spec §4.3 + M5 decision, raw atom strings stay out of
        # Lean; the invariant is enforced at the Python grammar
        # boundary via per-scenario `normalization_counts`.
        errs.extend(_check_typed_atoms_roundtrip_faithful(snapshot))

        # (4n) M11 Phase 11A.1: priorities grounded-output
        # reflection gate. Mirrors the row
        # `artifact.priorities.scope_override_not_ground`. Per spec
        # §4.4, `priorities.lp` stays rule-shaped; the audit
        # surface is `snapshot.grounded.atoms` channels
        # {active_in_world, override, overridden, scope}.
        errs.extend(_check_priorities_grounded_output_reflected(snapshot))

        # (4o) M11 Phase 11A.2: kripke_rules grounded-output
        # reflection gate. Mirrors the row
        # `artifact.kripke_rules.rule_shape_not_fact`. Per spec
        # §4.4, `kripke_rules.lp` stays rule-shaped; the audit
        # surface is scenario-typed `holds_typed` +
        # `holds_via_typed`.
        errs.extend(_check_kripke_rules_grounded_output_reflected(snapshot))

        # (4p) M11 Phase 11A.3: safek grounded-output reflection
        # gate. Mirrors the row
        # `artifact.safek.rule_shape_not_fact`. Per spec §4.4,
        # `safek.lp` stays rule-shaped; the audit surface is
        # scenario-typed `safek_typed` + `unresolved_safek_typed`
        # and plain lists `madrega_of_safek` + `rule_conditions_met`.
        errs.extend(_check_safek_grounded_output_reflected(snapshot))

        # (4q) M11 Phase 11B.0: derivation source-chain completeness
        # gate. Mirrors the row
        # `paper.sec5.provenance.derivation_source_chain_complete`
        # and the Lean theorem
        # `Mistaber.Bridge.paper_sec5_provenance_derivation_source_chain_complete`.
        # Enforces the two-conjunct decidable hypothesis
        # `sourceChainComplete s`: every rule has non-empty makor,
        # every prohibition-severity rule has non-empty madrega.
        errs.extend(_check_derivation_source_chain_complete(snapshot))

        # (4r) M12 Phase 12C.0: inheritance-rule-attribution gate.
        # Mirrors the row
        # `paper.sec5.provenance.inheritance_immediate_rule_sound`
        # + `paper.sec5.provenance.inheritance_source_rule_preserved`
        # and the shared Lean decidable hypothesis
        # `Mistaber.Bridge.inheritanceRuleAttributionConsistent`.
        # Enforces spec §3.6 six-condition origin-aware consistency:
        # non-empty immediate/source rules, membership in s.rules,
        # M11 sourceChainComplete on both, asserted/endorsed equality,
        # inherited parent existence + source_rule propagation.
        errs.extend(_check_inheritance_rule_attribution(snapshot))

        # (4s) M13 Phase 13C.0: supported-fragment gate.
        # Mirrors `Mistaber.Bridge.Snapshot.supportedFragment`. The Lean
        # theorems `paper_sec5_termination`, `paper_sec5_decidability`,
        # and `paper_sec5_decidability_polynomial_ground_fragment` consume
        # this as the decidable hypothesis carrying the cumulative
        # M7/M9/M10/M11/M12 contract family. 10-conjunct composition;
        # violations dedup across sub-gate overlap.
        errs.extend(_check_supported_fragment(snapshot))

    # (4b) Snapshot-side bridge-theorem hypothesis check: `descentHolds`.
    #
    # Review 2026-04-21 step 4 follow-up (Finding 1): the Lean theorem
    # `bridge.worldgraph.acyclic_at_snapshot` is CONDITIONAL —
    #     descentHolds s = true → isAcyclic (ofSnapshot s)
    # Marking it `proved` in the audit report without verifying the
    # hypothesis on the concrete snapshot would let a snapshot with
    # level-violating edges silently satisfy the acyclicity claim.
    #
    # For every edge `(child → parent)`, the Python extractor's
    # `level_assignment` must satisfy `level parent < level child`.
    # The Lean bridge re-proves this decidably in `descentHolds_imp`;
    # the audit re-runs the same check here so the strict gate cannot
    # emit the theorem row as usable without the hypothesis.
    if snapshot is not None:
        level_rows = snapshot.get("level_assignment") or []
        edges = snapshot.get("edges") or []
        level_of = {row.get("world", ""): int(row.get("level", 0)) for row in level_rows}
        worlds_in_edges = {str(e.get("child", "")) for e in edges} | {
            str(e.get("parent", "")) for e in edges
        }
        missing_level = sorted(w for w in worlds_in_edges if w and w not in level_of)
        if missing_level:
            errs.append(
                f"snapshot descent: {len(missing_level)} world(s) in edges have no "
                f"`level_assignment` entry: {missing_level}. The bridge theorem "
                f"`snapshot_yields_acyclic_graph` requires a level for every "
                f"endpoint of every edge."
            )
        violations = []
        for ed in edges:
            child = str(ed.get("child", ""))
            parent = str(ed.get("parent", ""))
            if child not in level_of or parent not in level_of:
                continue  # already flagged above
            if not (level_of[parent] < level_of[child]):
                violations.append(
                    f"edge child={child} parent={parent} "
                    f"child_level={level_of[child]} parent_level={level_of[parent]}"
                )
        if violations:
            capped = violations[:10]
            more = f" (and {len(violations) - 10} more)" if len(violations) > 10 else ""
            errs.append(
                "snapshot descent: {n} edge(s) violate `level parent < level child`; "
                "the Lean theorem `bridge.worldgraph.acyclic_at_snapshot` has hypothesis "
                "`descentHolds s = true` which FAILS on this snapshot, so marking the "
                "row as usable would be a silent lie. Violations:\n  {rows}{more}".format(
                    n=len(violations),
                    rows="\n  ".join(capped),
                    more=more,
                )
            )

    # (5) Unsupported snapshot entries must be acknowledged by the ledger.
    if snapshot is not None:
        unsupported = snapshot.get("unsupported") or []
        if unsupported:
            has_unsupported_ack = any(
                e["status"] == "artifact-mismatch"
                or "implementation-constraint" in (e.get("classes") or [])
                for e in ledger
            )
            if not has_unsupported_ack:
                errs.append(
                    f"contract violation: snapshot has {len(unsupported)} `unsupported` "
                    "entries but ledger has no `artifact-mismatch` or "
                    "`implementation-constraint` row acknowledging them. Silent drops of "
                    "unrecognised ontology lines are forbidden — add an `artifact-mismatch` "
                    "or `implementation-constraint` ledger entry (or two) that cites the "
                    "unsupported-bucket shape."
                )
    else:
        errs.append(
            "snapshot not found — `--strict` cannot verify the `unsupported` contract. "
            "Run `python tools/lean_audit/extract_snapshot.py` first."
        )

    # (6) Pinned-catalog completeness + per-scenario success.
    #
    # The pinned catalog in `scenario_catalog.CATALOG` is a trust
    # boundary (review 2026-04-21 H1): proofs that depend on
    # scenario-grounded reflection cannot be claimed on a partial
    # catalog. Snapshot's `scenarios` section must:
    #
    #   (a) carry exactly one row per pinned catalog id (no missing
    #       IDs, no duplicate IDs, no unknown IDs),
    #   (b) match the catalog's pinned `world` and `path` for each
    #       row (stable metadata — IDs alone are not enough),
    #   (c) have status = "ok" for every row.
    #
    # Failures under (a)/(b) are NOT routed to `unsupported` — they
    # are catalog-integrity violations, a distinct category from
    # reflection shape mismatch.
    if snapshot is not None:
        try:
            from tools.lean_audit.scenario_catalog import CATALOG
        except Exception as e:
            errs.append(
                f"scenario catalog load error: cannot cross-check snapshot "
                f"against pinned catalog ({e}). Abort strict gate."
            )
        else:
            scenarios = snapshot.get("scenarios") or []
            snap_ids = [s.get("id", "") for s in scenarios]
            snap_id_set = set(snap_ids)
            catalog_by_id = {c.id: c for c in CATALOG}
            catalog_ids_set = set(catalog_by_id.keys())

            # (a.1) Duplicate IDs in the snapshot.
            if len(snap_ids) != len(snap_id_set):
                from collections import Counter

                dupes = [i for i, n in Counter(snap_ids).items() if n > 1]
                errs.append(
                    f"catalog integrity: snapshot has {len(dupes)} duplicate "
                    f"scenario id(s): {sorted(dupes)}"
                )

            # (a.2) Missing pinned catalog IDs.
            missing = sorted(catalog_ids_set - snap_id_set)
            if missing:
                errs.append(
                    f"catalog integrity: snapshot missing {len(missing)} pinned "
                    f"catalog scenario(s): {missing}"
                )

            # (a.3) Unknown IDs in the snapshot (not in the pinned catalog).
            unknown = sorted(snap_id_set - catalog_ids_set)
            if unknown:
                errs.append(
                    f"catalog integrity: snapshot carries {len(unknown)} "
                    f"scenario id(s) not in the pinned catalog: {unknown}"
                )

            # (b) World / path mismatch per row.
            for row in scenarios:
                rid = row.get("id", "")
                if rid not in catalog_by_id:
                    continue  # flagged under (a.3); skip per-row checks
                expected = catalog_by_id[rid]
                if row.get("world", "") != expected.world:
                    errs.append(
                        f"catalog integrity: scenario '{rid}' world mismatch — "
                        f"snapshot={row.get('world', '')!r} "
                        f"catalog={expected.world!r}"
                    )
                if row.get("path", "") != expected.path:
                    errs.append(
                        f"catalog integrity: scenario '{rid}' path mismatch — "
                        f"snapshot={row.get('path', '')!r} "
                        f"catalog={expected.path!r}"
                    )

            # (c) Per-row status check. Runs last so catalog-integrity
            # errors land in the log first.
            failed = [s for s in scenarios if s.get("status") != "ok"]
            if failed:
                errs.append(
                    "scenario catalog failure: {} catalog scenario(s) did not "
                    "ground successfully. The pinned catalog is a trust boundary "
                    "— proofs that depend on scenario-grounded reflection cannot "
                    "be claimed on a partial catalog. Failures:".format(len(failed))
                )
                for f in failed:
                    errs.append(
                        f"  - {f.get('id', '<no-id>')} (world={f.get('world', '?')}): "
                        f"{f.get('error_kind', '?')} — "
                        f"{f.get('error_message', '')[:240]}"
                    )

    return errs


def _group_by_status(ledger: list[dict[str, Any]]) -> dict[str, list[dict[str, Any]]]:
    out: dict[str, list[dict[str, Any]]] = {k: [] for k in STATUS_KEYS}
    for e in ledger:
        out[e["status"]].append(e)
    return out


def _render_markdown(
    *,
    ledger: list[dict[str, Any]],
    grouped: dict[str, list[dict[str, Any]]],
    snapshot: dict[str, Any] | None,
    commit_sha: str,
    errors: list[str],
) -> str:
    lines: list[str] = []
    lines.append("# Mistaber Lean Audit Report")
    lines.append("")
    lines.append(f"**Commit:** `{commit_sha}`")
    if snapshot:
        lines.append(f"**Snapshot hash:** `{snapshot.get('snapshot_hash', 'unknown')}`")
        lines.append(
            f"**Snapshot counts:** "
            f"worlds={len(snapshot.get('worlds', []))}, "
            f"edges={len(snapshot.get('edges', []))}, "
            f"rules={len(snapshot.get('rules', []))}, "
            f"scopes={len(snapshot.get('scopes', []))}, "
            f"overrides={len(snapshot.get('overrides', []))}, "
            f"makor={len(snapshot.get('makor', []))}, "
            f"madrega={len(snapshot.get('madrega', []))}, "
            f"safek={len(snapshot.get('safek_cases', []))}, "
            f"unsupported={len(snapshot.get('unsupported', []))}"
        )
    else:
        lines.append(
            "**Snapshot:** not present — run `python tools/lean_audit/extract_snapshot.py`"
        )
    lines.append("")

    lines.append("## Status tally")
    lines.append("")
    lines.append("| Status | Count |")
    lines.append("|---|---|")
    for s in STATUS_KEYS:
        lines.append(f"| `{s}` | {len(grouped[s])} |")
    lines.append(f"| **Total** | **{len(ledger)}** |")
    lines.append("")

    if errors:
        lines.append("## ⚠ Consistency errors")
        lines.append("")
        for err in errors:
            lines.append(f"- {err}")
        lines.append("")

    for s in STATUS_KEYS:
        entries = grouped[s]
        if not entries:
            continue
        lines.append(f"## {s} ({len(entries)})")
        lines.append("")
        for e in entries:
            lines.append(f"### `{e['id']}`")
            lines.append("")
            lines.append(f"- **Source:** `{e['source_ref']}`")
            if e["formal_target"]:
                lines.append(f"- **Lean target:** `{e['formal_target']}`")
            else:
                lines.append("- **Lean target:** *(none — not yet formalised)*")
            if e["classes"]:
                lines.append(f"- **Classes:** {', '.join(e['classes'])}")
            lines.append("")
            lines.append("**Source form:**")
            lines.append("")
            lines.append(f"> {e['source_form'].strip()}")
            if e.get("repair_note", "").strip():
                lines.append("")
                lines.append("**Repair note:**")
                lines.append("")
                for line in e["repair_note"].strip().splitlines():
                    lines.append(f"> {line}")
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _canonical_json(payload: dict[str, Any]) -> str:
    return json.dumps(payload, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--strict", action="store_true", help="Exit nonzero if any consistency check fails"
    )
    ns = ap.parse_args(argv)

    ledger = _load_ledger()
    lean_rows = _load_lean_summary()
    snapshot = _load_snapshot()
    errors = _check_cross_reference(ledger, lean_rows, snapshot)
    grouped = _group_by_status(ledger)
    commit = _commit_sha()

    report = {
        "commit_sha": commit,
        "snapshot_hash": (snapshot or {}).get("snapshot_hash", ""),
        "status_tally": {s: len(grouped[s]) for s in STATUS_KEYS},
        "entries": ledger,
        "consistency_errors": errors,
    }

    REPORT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_JSON_PATH.write_text(_canonical_json(report), encoding="utf-8")
    REPORT_MD_PATH.write_text(
        _render_markdown(
            ledger=ledger,
            grouped=grouped,
            snapshot=snapshot,
            commit_sha=commit,
            errors=errors,
        ),
        encoding="utf-8",
    )

    print(f"wrote {REPORT_JSON_PATH.relative_to(REPO_ROOT)}")
    print(f"wrote {REPORT_MD_PATH.relative_to(REPO_ROOT)}")
    print("status tally:")
    for s in STATUS_KEYS:
        print(f"  {s:22s} {len(grouped[s]):3d}")
    if errors:
        print(f"\n{len(errors)} consistency error(s):")
        for e in errors:
            print(f"  - {e}")
        if ns.strict:
            return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
