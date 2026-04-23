# Milestone 9 Evidence

**Completed:** 2026-04-24
**Plan:** `dd517f5`
**Spec:** `1bcbdd2`
**Execution on `main`:** 9 implementation commits (Phase 9A: `f370599`, `644e3bf`, `f709336`, `fa8716e`, `0b58c19`, `643fc48`; Phase 9B: `ef1ef92`, `46d1623`, `485cdaa`) plus plan + spec + this closeout.
**Spec:** [2026-04-23-milestone-9-runtime-completeness.md](./2026-04-23-milestone-9-runtime-completeness.md)
**Plan:** [docs/superpowers/plans/2026-04-23-milestone-9-runtime-completeness.md](../plans/2026-04-23-milestone-9-runtime-completeness.md)

Milestone 9 closed the runtime-completeness gap that remained after M8's Kripke-model repair. Phase 9A introduced `Mistaber.Bridge.runtimeActivationCompletePinned` — a decidable runtime-boundary predicate bundling the one-hop clingo-completeness contract on `s.edges` — and promoted the universal converse `bridge.rules.activation_reachable_universal_converse` via composition of a new helper (reachable→pointwise under the pinned predicate) with the existing M4/M7 `activeInWorldPointwise_rulesOfGrounded_forward`. Phase 9B composed 9A's converse with M8's exact-world Kripke converse (`abstract_implies_reflected`) and the M7/M8 scenario-completeness bridges to promote `paper.sec5.completeness` — the paper's §5 completeness claim — to `proved`.

**Spec §6 minimum-honest case landed.** Two promotions (universal converse + paper completeness), zero §9.2 fallback events, zero §9.3 prerequisite-exceptions. No M10/M11/M12-owned rows touched.

**Runtime trust-boundary per spec §4.3:** `runtimeActivationCompletePinned` enters as a decidable Lean predicate (no new `axiom` declarations), enforced on the live snapshot by the Python strict gate `_check_runtime_activation_complete_pinned` — the established hypothesis-mirror pattern from M7 Phase 7A / M7 Phase 7D.1. The audit framework verifies theorem axiom-freeness; the gate enforces hypothesis validity on the extracted snapshot. Pinned `clingo` version: `5.8.0`; pinned invocation: `clingo.Control(["--warn=none"])` at `mistaber/engine/engine.py:67`.

---

## Gate Evidence (run from repo root, post-`485cdaa`)

```
$ cd lean && lake build
Build completed successfully (24 jobs).

$ cd lean && lake exe MistaberAudit
wrote audit/lean_summary.json with 45 rows
proved rows: 44, with non-empty axiomsUsed: 0

$ python3 -m tools.lean_audit.generate_report --strict
status tally:
  proved                  45
  refuted                  7
  underspecified           0
  artifact-mismatch        4
  blocked-by-bridge        3
  deferred                 2

$ python3 -m pytest tools/lean_audit/tests/ -q
148 passed
```

## Final Ledger Tally

| Status | Count | Delta vs M8 close |
|---|---|---|
| proved | 45 | +2 |
| refuted | 7 | 0 |
| blocked-by-bridge | 3 | −2 |
| artifact-mismatch | 4 | 0 |
| deferred | 2 | 0 |
| underspecified | 0 | 0 |

Total rows: 61 (unchanged from M8 close — no new rows added; two existing rows promoted).

## What Moved to `proved` (2 rows)

1. **`bridge.rules.activation_reachable_universal_converse`** (`fa8716e`) — The runtime-completeness universal converse that stood blocked since M7 Phase 7D.2's split. Promoted via `Mistaber.Bridge.activation_reachable_universal_converse` under the pinned-boundary hypothesis:
   ```lean
   theorem activation_reachable_universal_converse
       (s : Snapshot)
       (hRuntime : runtimeActivationCompletePinned s)
       {r : RuleId} {w : World}
       (h : RuleLayer.activeInWorld (rulesOfGrounded s) r w) :
       activeInWorldReflected s r w :=
     activeInWorldPointwise_rulesOfGrounded_forward s r w
       (runtime_pinned_activeInWorld_to_pointwise hRuntime h)
   ```
   Routing: new helper `runtime_pinned_activeInWorld_to_pointwise` (pinned → pointwise on `rulesOfGrounded s`, via induction on the `reachable` chain — `refl` uses the grounded atom as pointwise witness; `step` consumes one pinned-predicate application + IH) composed with existing M4/M7 theorem `activeInWorldPointwise_rulesOfGrounded_forward` (pointwise → reflected). Axiom-free.

2. **`paper.sec5.completeness`** (`46d1623`) — The paper's §5 completeness claim, blocked-by-bridge since the project's inception. Promoted via `Mistaber.Bridge.paper_sec5_completeness`:
   ```lean
   theorem paper_sec5_completeness
       (s : Snapshot)
       (hRuntime : runtimeActivationCompletePinned s) :
       (∀ (r : RuleId) (w : World),
           RuleLayer.activeInWorld (rulesOfGrounded s) r w →
           activeInWorldReflected s r w)
       ∧
       (∀ (sc : RScenario), sc ∈ s.scenarios →
           inheritedParentSupport s sc →
           ∀ (p : PropTerm) (w : World),
             (kripkeOfScenario s sc).holds p w →
             ∃ hv, hv ∈ sc.holdsVia ∧ propTermOf hv.term = p ∧
               hv.world = w.name) :=
     ⟨fun _ _ h => activation_reachable_universal_converse s hRuntime h,
      fun sc hsc hSupport p w h =>
        reflected_scenarios_completeness_abstract_implies_reflected
          s sc hsc hSupport p w h⟩
   ```
   Composition: anonymous-constructor pair of (rules-side) 9A.2's universal converse + (holds-side) M8 Phase 8B.2's scenario-level abstract→reflected converse (which itself routes through M8 Phase 8B.1 exact-world Kripke converse and M7 Phase 7D.3 scenario completeness). No M10 confluence-adjacent sub-claim was load-bearing; no M11 row was touched. Axiom-free.

## What Was Unblocked (net −2 blocked)

Two rows moved from `blocked-by-bridge` to `proved`. No new blocked rows added.

## What Remains Blocked (3 rows)

- `paper.sec5.confluence` — M10-reserved (whole-paper theorem repair + confluence decomposition).
- `paper.sec5.provenance.inheritance_preserves_rule_source_chain` — M11+ (reflection-fidelity / per-atom rule attribution).
- `paper.sec5.provenance.derivation_source_chain_complete` — M11+ (ontology/source-chain completeness).

## What Remains Artifact-Mismatch (4 rows)

- `bridge.scenarios.typed_atoms_roundtrip_faithful` — M11 (roundtrip fidelity).
- `artifact.kripke_rules.rule_shape_not_fact` — M11 (rule-shape reflection fidelity).
- `artifact.priorities.scope_override_not_ground` — M11 (extractor/normalizer symmetry).
- `artifact.safek.rule_shape_not_fact` — M11 (rule-shape reflection fidelity).

## What Remains Deferred (2 rows)

- `paper.sec5.termination` — M12 (complexity metatheory).
- `paper.sec5.decidability` — M12 (complexity metatheory).

## Design Decisions Held

All eight load-bearing decisions from the spec intact:

- **`trustedKernelAxioms := []`** unchanged. Every one of the 2 new proved theorems + every prior-milestone row under regression check reports "does not depend on any axioms".
- **No new `axiom` declarations** (spec §4.3 + §7). `runtimeActivationCompletePinned` is a Lean-decidable `Prop` via `List.decidableBAll` / `List.decidableBEx` / `String.decEq` — no `Classical.dec*`, no kernel axiom admission.
- **Pinned-engine trust boundary** (spec §4.3). The exact `clingo` engine/version (`5.8.0`, `--warn=none`) enters the trusted runtime boundary as a documented pinned-engine assumption; Lean proves correspondence between the repaired semantics and the pinned runtime-completeness contract, not a generic ASP-solver verification.
- **Existing theorem routing** (spec §4.5). Both promotions route through the specified identifier families: 9A.2 via `activeInWorldPointwise_rulesOfGrounded_forward` + new helper; 9B.1 via `activation_reachable_universal_converse` + `reflected_scenarios_completeness_abstract_implies_reflected`.
- **Strict-gate mirror** (spec §4.6 revised per user architectural correction). The audit framework at `lean/Audit.lean:28-34 + :208-233` records only `(claimId, formalTarget, status)` and walks axioms; it does NOT discharge live-snapshot hypotheses at seed time. Task 0 planned default "no strict gate" was overridden by user-surfaced architectural finding: for hypothesis-bearing proved rows, Python strict-gate mirror is mandatory under the current audit setup. `_check_runtime_activation_complete_pinned` + 5 pytest regressions landed at 9A.5 / 9A.6, mirroring the M7 Phase 7A `_check_derives_witness_honest` and M7 Phase 7D.1 `_check_grounded_accessible_agrees_with_edges` patterns.
- **Closure-work posture** (spec §4.8). No speculative pre-staging for M10/M11. Helper lemmas (`runtime_pinned_activeInWorld_to_pointwise`) directly serve the two in-scope rows. No generic scaffolding beyond minimum composition.
- **Honesty bar** (spec §9.2 + user-reiterated). Both 9A and 9B closed cleanly on first dispatch — no §9.2 fallback events. Spec §9.3 prerequisite-exception not triggered — no M10/M11 rows touched.
- **Seed-time discharge posture correction.** Plan Task 0 originally proposed discharge via kernel `decide` at seed time. User surfaced that the `Seed` struct and `rowOfSeed` in `Audit.lean` do not evaluate hypotheses. Correction folded in before Phase 9A dispatch: hypothesis-bearing theorems use the M7 pattern (theorem takes hypothesis parameter + Python strict-gate mirror enforces it on the live snapshot).

## Reconciliations

**Two load-bearing corrections surfaced at Task 0 close-review (user-approved before dispatch):**

1. **Predicate shape (Option B′, approved).** Plan Task 0.4 sketched three shapes (A/B/C) all quantifying over `WorldGraph.reachable` in the body. Verified: `reachable` (`Model/WorldGraph.lean:43`) is an inductive `Prop` with no existing `Decidable` instance. Adding fuel-bounded reachability deciders is moderate extra work; switched to one-hop-edge shape directly decidable via `List.decidableBAll` / `List.decidableBEx` / `String.decEq`. Multi-hop closure is discharged inside the helper lemma by induction on `reachable`.

2. **Audit.lean seed in-place edit.** Plan Task 9B.2.2 originally said "ADD a new entry" for `paper.sec5.completeness`. Task 0 inventory found the seed slot already existed at `Audit.lean:61-63` with empty `formal_target` and `.«blockedByBridge»` status. 9B.2 edited in place rather than inserting a duplicate.

3. **Strict-gate mandatory under current audit architecture.** Plan Task 0.8 proposed default "no strict gate" based on seed-time `decide` discharge. User flagged that the audit framework does not evaluate hypotheses at seed time — the established pattern is Python strict-gate mirror. 9A.5 (`_check_runtime_activation_complete_pinned` function) + 9A.6 (5 pytest regressions) added to enforce the hypothesis on the live snapshot.

**Karpathy mismatches surfaced and resolved during Phase 9A:**

1. `lemma` keyword rejected (stdlib-only Lean 4, no mathlib); changed to `theorem`.
2. `List.not_mem_nil` has type `False` not `¬e ∈ []`; replaced `absurd hxs (List.not_mem_nil _)` with `nomatch hxs`.
3. `induction hreach` rejected because `sc.world` is non-variable index; generalized the auxiliary statement over both endpoints before inducting — canonical "generalize target before induction" move.
4. Python gate snapshot schema: `snapshot["grounded"]["atoms"]["active_in_world"]` with `R`/`W` keys, not `grounded.active_in_world` with `rule`/`world` keys; verified against live snapshot before writing.

**Karpathy mismatch during Phase 9B:**

5. `#print axioms @<name>` (with `@` prefix) fails in Lean 4.30.0-rc2; use `#print axioms <name>` without `@`. Scratch-check only, no semantic change.

All reconciliations surfaced during execution per Karpathy discipline; none silently adapted.

## Commit Sequence

Chronological (oldest → newest), milestone-9 only:

| SHA | Subject |
|---|---|
| `49293dd` | docs(lean-audit): milestone 9 umbrella spec (post-review, v1) |
| `8fe3d6c` | docs(lean-audit): milestone 9 spec post-review revisions (v2) |
| `1bcbdd2` | docs(lean-audit): milestone 9 spec post-review revisions (v3, final) |
| `dd517f5` | docs(lean-audit): milestone 9 implementation plan |
| `f370599` | feat(lean-audit): M9 Phase 9A.0 — runtimeActivationCompletePinned decidable predicate |
| `644e3bf` | feat(lean-audit): M9 Phase 9A.1 — reachable-to-pointwise helper under pinned runtime predicate |
| `f709336` | feat(lean-audit): M9 Phase 9A.2 — activation_reachable_universal_converse theorem |
| `fa8716e` | feat(lean-audit): M9 Phase 9A.4 — promote activation_reachable_universal_converse to proved |
| `0b58c19` | feat(lean-audit): M9 Phase 9A.5 — strict-gate mirror _check_runtime_activation_complete_pinned |
| `643fc48` | test(lean-audit): M9 Phase 9A.6 — pytest regression for runtime_activation_complete_pinned gate |
| `ef1ef92` | feat(lean-audit): M9 Phase 9B.1 — paper_sec5_completeness theorem |
| `46d1623` | feat(lean-audit): M9 Phase 9B.2 — promote paper.sec5.completeness to proved |
| `485cdaa` | docs(lean-audit): M9 Phase 9B.3 — README current-state + roadmap update |

Plus this evidence doc + spec status flip (final closeout commit).

## Acceptance Criteria Checklist (per spec §8)

| # | Criterion | Status |
|---|---|---|
| 1 | `bridge.rules.activation_reachable_universal_converse` is `proved` | ✓ (9A.4) |
| 2 | `paper.sec5.completeness` is `proved` | ✓ (9B.2) |
| 3 | no newly proved row has non-empty `axiomsUsed` | ✓ (zero-axiom sweep across 12 theorems clean; post-9B.4 MistaberAudit reports `proved rows: 44, with non-empty axiomsUsed: 0`) |
| 4 | runtime subject explicitly pinned | ✓ (clingo `5.8.0`, `clingo.Control(["--warn=none"])`, engine/CLI path + load order documented in evidence doc + ledger repair_note) |
| 5 | if M9 finds a runtime/ontology mismatch, it is fixed or repaired explicitly | ✓ (no runtime mismatch found; live snapshot satisfies `runtimeActivationCompletePinned` with 0 violations over 266 active × 9 edges) |
| 6 | no theorem silently weakened from universal to scenario/extensional form | ✓ (9A.2 is universal; 9B.1 quantifies universally over snapshots, rules, worlds, scenarios) |
| 7 | no M10/M11 work absorbed without explicit prerequisite-exception declaration | ✓ (no prerequisite exception triggered; M10/M11 rows untouched) |
| 8 | `lake build` passes | ✓ (24 jobs) |
| 9 | `lake exe MistaberAudit` passes | ✓ (44 proved / 0 non-empty) |
| 10 | `python3 -m tools.lean_audit.generate_report --strict` passes | ✓ |
| 11 | `pytest tools/lean_audit/tests -q` passes | ✓ (148/148) |
| 12 | if M9 lands, `lean/README.md` is updated in the `Milestone Roadmap` block to reflect the post-M9 blocked set | ✓ (9B.3 — Current-state block + Milestone 9 block both rewritten) |

All 12 acceptance criteria met.

## Post-M9 Exit State (per spec §10 / §6)

✓ Runtime-completeness gap is closed under the pinned clingo boundary.
✓ `paper.sec5.completeness` is proved, routed through the full M4→M9 bridge composition.
✓ The repo remains on the zero-axiom contract (`trustedKernelAxioms := []`, no new `axiom` declarations).
✓ Hypothesis-bearing theorem pattern extended consistently (M7/M9): theorem parameter + Python strict-gate mirror.
✓ M10 can focus on confluence + whole-paper theorem rewrite; M11 can focus on reflection-fidelity / artifact-mismatch elimination.

## Post-M9 Roadmap

The remaining blocked/deferred surface after M9:

- **M10** — confluence + whole-paper theorem rewrite: `paper.sec5.confluence`.
- **M11** — reflection fidelity / artifact-mismatch elimination: `paper.sec5.provenance.inheritance_preserves_rule_source_chain` + `paper.sec5.provenance.derivation_source_chain_complete` + the four artifact-mismatch rows (`bridge.scenarios.typed_atoms_roundtrip_faithful`, `artifact.kripke_rules.rule_shape_not_fact`, `artifact.priorities.scope_override_not_ground`, `artifact.safek.rule_shape_not_fact`).
- **M12** — complexity metatheory: `paper.sec5.termination` + `paper.sec5.decidability`.
- **M13** — paper re-derivation from Lean-proved corpus.

Three milestones remain to whole-paper closure (M10 → M11 → M12); one more for the final paper/codebase reconciliation (M13).
