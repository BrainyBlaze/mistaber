# Milestone 8 Evidence

**Completed:** 2026-04-23
**Plan:** `08d52e4`
**Spec:** `f9c3a24`
**Execution on `main`:** 2 implementation commits (`78949db` Phase 8A, `bf0cc5c` Phase 8B) plus plan + spec + this closeout.
**Spec:** [2026-04-23-milestone-8-kripke-model-repair-and-exact-converse.md](./2026-04-23-milestone-8-kripke-model-repair-and-exact-converse.md)
**Plan:** [docs/superpowers/plans/2026-04-23-milestone-8-kripke-model-repair-and-exact-converse.md](../plans/2026-04-23-milestone-8-kripke-model-repair-and-exact-converse.md)

Milestone 8 repaired the oldest-standing architectural debt in the audit ledger — the free-floating endorsement record in `KripkeLayer.holds.inherited` that had blocked the exact-world Kripke converse since M6 Phase A's diagnosis. Phase 8A strengthened the constructor with the endorsement-membership hypothesis and re-verified the cascade; Phase 8B used the repaired model to promote `bridge.kripke.holds.abstract_implies_reflected` (the exact converse) and added a new scenario-level abstract→reflected sibling row via pure composition. `paper.sec5.completeness` stays blocked per spec design, but its repair_note was rewritten to name the post-M8 remaining gap (M9 runtime completeness).

**Spec §6 maximum case landed.** Two promotions, one new proved sibling row, one mandatory repair_note rewrite. No honest-split events during execution — the pre-staged M4 placeholder (`holds_inherited_mono.hend`) and M6 Phase A helpers (`inherited_atom_lifts_to_endorsement_membership`, `inherit_endorsement_membership_implies_holdsVia`) were exactly sized for this landing.

---

## Gate Evidence (run from repo root, post-`bf0cc5c`)

```
$ cd lean && lake build
Build completed successfully (24 jobs).

$ cd lean && lake exe MistaberAudit
wrote audit/lean_summary.json with 45 rows
proved rows: 42, with non-empty axiomsUsed: 0

$ python3 -m tools.lean_audit.generate_report --strict
status tally:
  proved                  43
  refuted                  7
  underspecified           0
  artifact-mismatch        4
  blocked-by-bridge        5
  deferred                 2

$ python3 -m pytest tools/lean_audit/tests/ -q
143 passed
```

## Final Ledger Tally

| Status | Count | Delta vs M7 close |
|---|---|---|
| proved | 43 | +2 |
| refuted | 7 | 0 |
| blocked-by-bridge | 5 | −1 |
| artifact-mismatch | 4 | 0 |
| deferred | 2 | 0 |
| underspecified | 0 | 0 |

Total rows: 61 (was 60 at M7 close; +1 new row — `paper.sec5.completeness_reflected_scenarios.abstract_implies_reflected` scenario sibling from 8B.2).

## What Moved to `proved` (2 rows)

1. **`bridge.kripke.holds.abstract_implies_reflected`** (`bf0cc5c`) — The exact-world converse row that stood blocked since M6 Phase A's honest split. Promoted via `Mistaber.Bridge.abstract_implies_reflected` under `inheritedParentSupport s sc` hypothesis. Three-arm induction on `KripkeLayer.holds`:
   - `asserted` → `assertion_membership_implies_holdsVia` (M6 Phase A helper)
   - `endorsed` → mode-split between `"endorse_direct"` (via `direct_endorsement_membership_implies_holdsVia`) and `"endorse_inherit"` (via `inherit_endorsement_membership_implies_holdsVia`), both closing at exact-world via `end_.world = w`
   - `inherited` → uses 8A's new `hendMem : end_ ∈ layer.endorsements` directly with `inherit_endorsement_membership_implies_holdsVia` + `hew : end_.world = child` for exact-world attribution

2. **`paper.sec5.completeness_reflected_scenarios.abstract_implies_reflected`** (`bf0cc5c`, new row added) — Scenario-level sibling via pure composition from 8B.1 using `congrArg World.name` to project the `World`-structure equality to the scenario-speak `hv.world = w.name` String equality. No Lean wrapper, no snapshot invariant, no Python strict gate (spec §4.6 default branch).

## What Was Unblocked (net −1 blocked)

`bridge.kripke.holds.abstract_implies_reflected` moved from blocked-by-bridge to proved. The new scenario sibling row is additive — it added to proved without decrementing any other blocked row.

## What Remains Blocked (5 rows)

- `paper.sec5.completeness` — remains blocked; repair_note rewritten per spec §5B.5 mandate. Remaining gap: M9-reserved `bridge.rules.activation_reachable_universal_converse` + clingo stratified-fixpoint correctness. The M8 Kripke-model repair removed one contributing blocker but runtime completeness + solver correspondence remain.
- `paper.sec5.confluence` — M10-reserved.
- `paper.sec5.provenance.inheritance_preserves_rule_source_chain` — M11+ (reflection-fidelity / per-atom rule attribution).
- `paper.sec5.provenance.derivation_source_chain_complete` — M11+ (ontology/source-chain completeness).
- `bridge.rules.activation_reachable_universal_converse` — M9 (clingo grounding correctness).

## What Remains Deferred (2 rows)

- `paper.sec5.termination`
- `paper.sec5.decidability`

Both M12 (complexity metatheory) territory.

## Design Decisions Held

All five load-bearing decisions from the spec intact:

- **`trustedKernelAxioms := []`** unchanged. Every one of the 2 new proved theorems + every prior-milestone row under regression check reports "does not depend on any axioms".
- **Direct constructor repair** (spec §4.1). The free-floating endorsement was fixed at `KripkeLayer.holds.inherited` itself, not compensated in downstream wrappers.
- **Cascade treated as part of the milestone** (spec §4.2). Phase 8A repaired the 4 consumer sites across Model/Kripke + Bridge/Kripke; Bridge/Scenarios was pure pass-through and unaffected.
- **M7 Phase 7D scenario row not mutated** (spec §4.3). `paper.sec5.completeness_reflected_scenarios` remains the reflected→abstract direction; M8 added the abstract→reflected sibling as a NEW row, not a re-mutation of the M7 target.
- **M6 ancestor row preserved** (spec §4.4). `bridge.kripke.holds.abstract_implies_reflected_ancestor` stays proved alongside the now-proved exact converse. Default keep — not actively misleading, still useful as a weaker helper.

## Reconciliations

Zero close-review reconciliations needed at phase boundaries. Both phases landed cleanly on first dispatch — no honest splits, no stale-prose cleanup, no hypothesis-mirror gaps. This is the first milestone since M5 Phase 2 to land without any inline closeout commit.

Two observations from the subagents flagged but not actionable:

- **Phase 8A:** Plan's cascade-size estimate (12 consumer sites) overshot reality (4 genuine proof sites across 2 files); the overcount came from counting `RHoldsOrigin` origin-tag pattern-matches and docstring mentions. Cascade was substantially smaller than M5 Phase 1's PropTerm migration.
- **Phase 8A:** Stale docstring on `abstract_implies_reflected_ancestor` claimed the constructor does NOT require membership — now false post-8A. Subagent updated to "Historical note (M6 Phase A, superseded by M8)" framing. Pure docstring edit, no semantic change.

## Commit Sequence

Chronological (oldest → newest), milestone-8 only:

| SHA | Subject |
|---|---|
| `f9c3a24` | docs(lean-audit): milestone 8 umbrella spec (post-review revisions folded) |
| `08d52e4` | docs(lean-audit): milestone 8 implementation plan |
| `78949db` | feat(lean-audit): M8 Phase 8A — KripkeLayer.holds.inherited gains endorsement-membership |
| `bf0cc5c` | feat(lean-audit): M8 Phase 8B — exact Kripke converse + scenario sibling + paper completeness hygiene |

Plus this evidence doc + spec status flip (final two commits).

## Acceptance Criteria Checklist (per spec §8)

| # | Criterion | Status |
|---|---|---|
| 1 | Written 8A inventory identifies every direct consumer of `holds.inherited` before constructor change | ✓ (Task 0 + 8A.0 inventory, circuit-breaker passed) |
| 2 | `KripkeLayer.holds.inherited` requires `end_ ∈ layer.endorsements` | ✓ (8A.1) |
| 3 | All direct Lean consumers build after re-verification | ✓ (lake build clean post-8A) |
| 4 | `bridge.kripke.holds.abstract_implies_reflected` is `proved` OR remains blocked with a newly documented blocker more specific than free-floating-endorsement | ✓ (promoted to proved) |
| 5 | No previously proved row touched by the cascade regresses out of `proved` without explicit honest split or retirement | ✓ (all 11 regression-checked rows stayed proved + axiom-free) |
| 6 | If a new scenario-level abstract→reflected converse row is added, its theorem is axiom-free and any new runtime/extractor hypothesis has a Python strict-gate mirror | ✓ (scenario sibling added via pure composition per spec §4.6 default; no strict gate needed) |
| 7 | `paper.sec5.completeness` not promoted unless remaining blockers fully enumerated and discharged | ✓ (stays blocked; spec §5B.4 default outcome; §5B.5 repair_note rewritten) |
| 8 | `paper.sec5.confluence` remains untouched | ✓ |
| 9 | Three M7 honest-split blocked siblings remain untouched | ✓ (all three unchanged: inheritance_preserves_rule_source_chain, derivation_source_chain_complete, activation_reachable_universal_converse) |
| 10 | `lake build` passes | ✓ (24 jobs) |
| 11 | `lake exe MistaberAudit` reports `0` non-empty `axiomsUsed` on proved rows | ✓ (42 proved / 0 non-empty) |
| 12 | `python3 -m tools.lean_audit.generate_report --strict` passes | ✓ |
| 13 | `pytest tools/lean_audit/tests -q` passes | ✓ (143/143) |

All 13 acceptance criteria met.

## Post-M8 Exit State (per spec §10)

✓ The Kripke model defect is repaired.
✓ The exact converse row is proved (not blocked under refined diagnosis — the stronger outcome).
✓ Completeness-side work is blocked only on remaining runtime/correspondence obligations (M9 territory).
✓ The repo remains on the zero-axiom contract.
✓ M9 can focus on runtime completeness / clingo correspondence rather than semantic model repair.

## Post-M8 Roadmap

The remaining blocked/deferred surface after M8:

- **M9** — runtime completeness: `bridge.rules.activation_reachable_universal_converse` + clingo stratified-fixpoint correctness → would unblock `paper.sec5.completeness`.
- **M10** — confluence + whole-paper theorem rewrite: `paper.sec5.confluence`.
- **M11** — reflection fidelity / artifact-mismatch elimination: covers `paper.sec5.provenance.inheritance_preserves_rule_source_chain` + `paper.sec5.provenance.derivation_source_chain_complete` + the four artifact-mismatch rows.
- **M12** — complexity metatheory: `paper.sec5.termination` + `paper.sec5.decidability`.
- **M13** — paper re-derivation from Lean-proved corpus.

Three milestones remain on the critical path to `paper.sec5.completeness`; four to whole-paper closure.
