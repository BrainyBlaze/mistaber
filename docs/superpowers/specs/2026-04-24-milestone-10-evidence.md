# Milestone 10 Evidence

**Completed:** 2026-04-24
**Plan:** `b15eef4`
**Spec:** `8ecbedd`
**Execution on `main`:** 6 implementation commits (Phase 10A: `e53b38d`, `9e3f8d7`, `a4aa09c`; Phase 10B: `8496a0e`, `4c96939`, `e68c7ab`) plus plan + 3 spec commits + this closeout.
**Spec:** [2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md](./2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md)
**Plan:** [docs/superpowers/plans/2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md](../plans/2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md)

Milestone 10 retired the composite `paper.sec5.confluence` row (wrong theorem shape — ASP-solver-evaluation-order claim, not snapshot-semantic) and promoted three bridge-layer successor rows that capture the formalization's honest confluence-adjacent content. Phase 10A landed all three successors in risk-tail order: sub-claim (ii) no-duplication (Pure-Decidable warm-up), sub-claim (iii) world-local consistency (Hypothesis-bearing via M6 safek), sub-claim (i) path-insensitive inheritance (Hypothesis-bearing, §9.3 M11-prerequisite-risk did not trigger). Phase 10B retired the composite, refreshed one `paper.sec5.soundness` narrative overstatement flagged during Sweep-2 (1-row Sweep-2 within spec's ≤2-row budget), and updated the README.

**Spec §6 full-close landed (3/3 successors proved).** Zero §9.2 fallback events, zero §9.3 prerequisite-exceptions. No M11/M12/M13-owned rows touched; no `paper/sections/05-formal-properties.tex` edits.

**Strict-gate mirror pattern extended consistently (M7/M9/M10):** three new Python strict gates (`_check_no_duplicate_reflected_holds`, `_check_world_local_consistency`, `_check_path_insensitive_inheritance`) enforce the hypothesis on live snapshots; 10 new pytest regressions (148 → 158 passing).

---

## Gate Evidence (run from repo root, post-`4c96939`)

```
$ cd lean && lake build
Build completed successfully (24 jobs).

$ cd lean && lake exe MistaberAudit
wrote audit/lean_summary.json with 48 rows
proved rows: 47, with non-empty axiomsUsed: 0

$ python3 -m tools.lean_audit.generate_report --strict
status tally:
  proved                  48
  refuted                  8
  underspecified           0
  artifact-mismatch        4
  blocked-by-bridge        2
  deferred                 2

$ python3 -m pytest tools/lean_audit/tests/ -q
158 passed
```

## Final Ledger Tally

| Status | Count | Delta vs M9 close |
|---|---|---|
| proved | 48 | +3 |
| refuted | 8 | +1 |
| blocked-by-bridge | 2 | −1 |
| artifact-mismatch | 4 | 0 |
| deferred | 2 | 0 |
| underspecified | 0 | 0 |

Total rows: 64 (61 post-M9 + 3 new successor rows).

## What Moved to `proved` (3 rows)

1. **`paper.sec5.confluence.no_duplicate_reflected_holds`** (10A.0 `e53b38d`) — Sub-claim (ii) of the retired composite. Pure-Decidable snapshot invariant: no scenario's reflected `holds` list contains duplicate atoms (projected to `(world, term.predicate, term.args)`).
   - Lean target: `Mistaber.Bridge.paper_sec5_confluence_no_duplicate_reflected_holds` at `lean/Mistaber/Bridge/Scenarios.lean:363`.
   - Decidable via `List.Nodup` on the projected tuple list — stdlib `Prod.decEq` / `String.decEq` / `List.decEq String`. NO deriving extensions added to `RHoldsAtom` / `RPropTerm` (Task 0 Option (c) refinement).
   - Python strict gate: `_check_no_duplicate_reflected_holds` at `tools/lean_audit/generate_report.py:638`.
   - Axiom-free; ≥3 pytest regressions.

2. **`paper.sec5.confluence.world_local_consistency`** (10A.1 `9e3f8d7`) — Sub-claim (iii) of the retired composite. Hypothesis-bearing: under `Snapshot.safekHonestAll s` (M6 safek surface) + new decidable `worldLocalIssurHeterDisjoint s`, no scenario carries both `"forbidden"` and `"heter"` derives rows at the same subject.
   - Lean target: `Mistaber.Bridge.paper_sec5_confluence_world_local_consistency` at `lean/Mistaber/Bridge/Derivation.lean:476`.
   - Decidable via `inferInstance` — `List.decidableBAll` chains closed automatically (no explicit breakdown needed, no `Classical`).
   - Python strict gate: `_check_world_local_consistency` at `tools/lean_audit/generate_report.py:690`.
   - Axiom-free; ≥3 pytest regressions.

3. **`paper.sec5.confluence.path_insensitive_inheritance`** (10A.2 `a4aa09c`) — Sub-claim (i) of the retired composite. Hypothesis-bearing: under `holdsCoveredByHoldsVia sc` (M7 Phase 7D.3) + `inheritedParentSupport s sc` (M6 Phase A), every reflected `holds` atom has a cover witness with exhaustive origin tag (`asserted` / `endorsed` / `inherited src`).
   - Lean target: `Mistaber.Bridge.paper_sec5_confluence_path_insensitive_inheritance` at `lean/Mistaber/Bridge/Scenarios.lean:399`.
   - Proof: structural case analysis on `RHoldsOrigin`'s three constructors via `generalize + cases` pattern (subagent's Karpathy refinement — the plan's `match horigin : hv.origin with` shape failed under equation-binding semantics).
   - §9.3 M11-prerequisite-exception not triggered — no dependency on `bridge.scenarios.typed_atoms_roundtrip_faithful` or any artifact-mismatch row.
   - Python strict gate: `_check_path_insensitive_inheritance` at `tools/lean_audit/generate_report.py:750`.
   - Axiom-free; 4 pytest regressions (bonus origin-kind exhaustiveness test).

## What Was Retired (1 row)

**`paper.sec5.confluence`** (10B.1 `8496a0e`) — composite with the wrong theorem shape (ASP-solver-evaluation-order claim). Status flipped `blocked-by-bridge → refuted`. Repair_note rewritten per spec §4.1 with explicit solver-vs-semantic distinction and full listing of the three proved successors. The Audit.lean seed did not exist for this row (composite never had a Lean target), so ledger-only edit sufficed — pre-existing audit-architecture fact correctly diagnosed by 10B subagent.

## Sweep-2 Edits (1 row)

**`paper.sec5.soundness`** (10B.2 `4c96939`) — narrative refresh. The 2026-04-21 retirement repair_note listed successors (b) `paper.sec5.soundness.derives_has_active_rule` and (c) `paper.sec5.soundness_reflected_scenarios` as "blocked-by-bridge" / "tracked separately as blocked-by-bridge", but both had since been promoted to `proved` (M7 Phase 7A for (b); earlier milestone for (c)). Narrative updated to reflect current status. No status change on `paper.sec5.soundness` itself (still `refuted`, as the retirement decision remains correct).

Sweep-2 count: 1 (within spec §4.5 ≤2-row budget). Identified by Phase 10B subagent during 10B.2 verification — a genuine overstatement that Task 0's inventory-pass missed because the narrative read as "precise retirement" without cross-checking cited successor statuses against current ledger state. Karpathy discipline caught it at implementation time.

## Design Decisions Held

- **`trustedKernelAxioms := []`** unchanged. 14-theorem regression sweep (11 M5-M9 representatives + 3 new M10 theorems) all report `... does not depend on any axioms`.
- **No new `axiom` declarations.** All three new Decidable instances constructed via `List.decidableBAll` / `inferInstance` / stdlib `Prod.decEq` + `String.decEq` — no `Classical.dec*`.
- **Posture A — natural theorem shape per successor** (spec §4.3):
  - (ii) Pure-Decidable snapshot invariant via projection-to-Tuple shape (Task 0 Option (c) refinement, avoiding structure-level `DecidableEq` extensions).
  - (iii) Hypothesis-bearing via existing M6 `Snapshot.safekHonestAll`.
  - (i) Hypothesis-bearing via existing M7 `holdsCoveredByHoldsVia` + M6 `inheritedParentSupport`.
- **Strict-gate mirror mandatory for every successor row** per spec §8.5 (no conditional override). Three gates landed, each with ≥3 pytest regressions (4 for (i) — bonus coverage).
- **Composite retirement over force-fit conjunction** per spec §4.1. Matches `paper.sec5.provenance` retirement precedent (2026-04-21 step 4).
- **Canonical row IDs + Lean symbols pinned exactly** per spec §4.2. No M9-style seed/theorem reconciliation needed.
- **Bounded Sweep-2** per spec §4.5. 1 row touched (narrative refresh); all other 16 `paper.sec5.*` rows left alone.
- **No paper source-file edits** per spec §2 Non-goals. `paper/sections/05-formal-properties.tex` untouched — reserved for M13.
- **Closure-work posture** per spec §4.8. No speculative pre-staging for M11/M12/M13. Helper lemmas (new decidable predicates) serve only the three in-scope successors.
- **Honesty bar (user-reiterated):** composite retirement was unconditional; acceptance floor of ≥1 successor proved was met with full 3/3.

## Reconciliations

Three Karpathy mismatches surfaced during execution, all resolved without silent adaptation:

1. **10A.0 Task-0 predicate-shape refinement (pre-dispatch).** Plan originally offered three options for sub-claim (ii) decidability including modifying `RHoldsAtom` to derive `DecidableEq`. Task 0 Step 0.4 refined to Option (c) projection-to-Tuple shape, avoiding any modifications to `Reflected/Atom.lean`. Cleaner, zero cascade.

2. **10A.2 proof-shape fix.** Plan's `match horigin : hv.origin with | .asserted => exact Or.inl horigin` failed because `match`-with-equation-binding rewrites `hv.origin` in the goal to the concrete constructor, so `horigin : hv.origin = .asserted` doesn't fit the rewritten goal. Subagent adapted to `generalize hv.origin = o` + `cases o` pattern — same axiom-free structural case-split, just with explicit variable generalization first. Documented in commit + ledger repair_note.

3. **10B.1 Audit.lean seed non-existence.** Plan instructed to find and flip a composite `paper.sec5.confluence` seed. Subagent grepped and found no such seed — the composite never had a Lean target (`formal_target: ""` on ledger), so no `Audit.lean` entry existed. Correctly interpreted as ledger-only edit for 10B.1; gate tallies confirmed the interpretation.

4. **10B.2 Sweep-2 finding.** Task 0's inventory-pass judged `paper.sec5.soundness` "precise retirement narrative" without cross-checking cited successor statuses. 10B subagent caught the drift during 10B.2 verification (items (b) and (c) listed as blocked but both proved) and surfaced it explicitly per Karpathy discipline without silently editing. Inline fix applied after close-review decision.

No §9.2 or §9.3 fallbacks triggered — all three successors closed on first attempt.

## Commit Sequence

Chronological (oldest → newest), milestone-10 only:

| SHA | Subject |
|---|---|
| `eba176a` | docs(lean-audit): draft milestone 10 confluence successors + bounded paper-claim cleanup spec |
| `3648eb3` | docs(lean-audit): milestone 10 spec review fixes (successor-acceptance floor, task-0 grep, strict-gate for all successors) |
| `8ecbedd` | docs(lean-audit): milestone 10 spec nits (Snapshot.safekHonestAll grep, §9.4 cross-ref) |
| `b15eef4` | docs(lean-audit): milestone 10 implementation plan |
| `e53b38d` | feat(lean-audit): M10 Phase 10A.0 — paper_sec5_confluence_no_duplicate_reflected_holds |
| `9e3f8d7` | feat(lean-audit): M10 Phase 10A.1 — paper_sec5_confluence_world_local_consistency |
| `a4aa09c` | feat(lean-audit): M10 Phase 10A.2 — paper_sec5_confluence_path_insensitive_inheritance |
| `8496a0e` | feat(lean-audit): M10 Phase 10B.1 — retire paper.sec5.confluence composite |
| `e68c7ab` | docs(lean-audit): M10 Phase 10B.3 — README current-state + roadmap update |
| `4c96939` | docs(lean-audit): M10 Phase 10B.2 — Sweep-2 refresh paper.sec5.soundness successor statuses |

Plus this evidence doc + spec status flip (final closeout commit).

## Acceptance Criteria Checklist (per spec §8)

| # | Criterion | Status |
|---|---|---|
| 1 | `paper.sec5.confluence` is `refuted` (composite retired) with repair_note naming successors + solver-vs-semantic distinction | ✓ (10B.1) |
| 2 | At least one successor row in `{path_insensitive_inheritance, no_duplicate_reflected_holds, world_local_consistency}` is `proved` | ✓ (all 3 proved) |
| 3 | Every newly proved successor row has empty `axiomsUsed` | ✓ (14-theorem sweep in 10A.3 clean) |
| 4 | Each successor that is `proved` has a Lean theorem at the exact symbol name listed in §4.2 | ✓ |
| 5 | Every successor row (proved OR blocked) has a Python strict-gate mirror at the exact name listed in §4.2, wired into `generate_report.py --strict` | ✓ (3 gates wired at `:638`, `:690`, `:750`; dispatch at `:1219-1236`) |
| 6 | Every strict gate has ≥3 pytest regressions | ✓ (3+3+4 = 10 new tests; 148 → 158 passed) |
| 7 | No theorem silently weakened from universal to scenario/extensional form | ✓ |
| 8 | No M11 / M12 work absorbed without explicit §9.3 declaration + user authorization | ✓ (§9.3 not triggered) |
| 9 | No edits to `paper/sections/05-formal-properties.tex` | ✓ |
| 10 | `lake build` passes (24 jobs) | ✓ |
| 11 | `lake exe MistaberAudit` passes with non-empty axiomsUsed = 0 | ✓ (`proved rows: 47, with non-empty axiomsUsed: 0`) |
| 12 | `python3 -m tools.lean_audit.generate_report --strict` passes | ✓ |
| 13 | `pytest tools/lean_audit/tests -q` passes (148 baseline + ≥9 new cases) | ✓ (158 passed — +10) |
| 14 | Sweep-2 narrative edits (if any) are reviewed at 10B close-review and judged non-drift | ✓ (1 row edited in `4c96939`, judged non-drift at inline close-review) |
| 15 | `lean/README.md` `Current state` and `Milestone 10` blocks updated to post-M10 state | ✓ (10B.3 `e68c7ab`) |

All 15 acceptance criteria met.

## Post-M10 Exit State

✓ `paper.sec5.confluence` composite retired; three bridge-layer successors proved.
✓ Last pure-semantic blocked row closed for confluence.
✓ Zero-axiom contract preserved (`trustedKernelAxioms := []`, no new `axiom` declarations).
✓ Hypothesis-bearing theorem pattern extended to three more rows with mandatory strict-gate mirrors.
✓ Bounded Sweep-2 completed (1 narrow row refresh).
✓ Remaining blocked-by-bridge rows (2): both M11-reserved.

## Post-M10 Roadmap

The remaining blocked / artifact-mismatch / deferred surface after M10:

- **M11** — reflection fidelity / artifact-mismatch elimination: 2 provenance rows (`paper.sec5.provenance.inheritance_preserves_rule_source_chain`, `paper.sec5.provenance.derivation_source_chain_complete`) + 4 artifact-mismatch rows (`bridge.scenarios.typed_atoms_roundtrip_faithful`, `artifact.kripke_rules.rule_shape_not_fact`, `artifact.priorities.scope_override_not_ground`, `artifact.safek.rule_shape_not_fact`).
- **M12** — complexity metatheory: `paper.sec5.termination` + `paper.sec5.decidability`.
- **M13** — final paper/codebase reconciliation: paper source-file prose rewrite, final theorem naming alignment, audit freeze.

Two milestones remain to whole-audit closure; one more for the final paper/codebase reconciliation and freeze.
