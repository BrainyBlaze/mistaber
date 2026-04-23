# Milestone 6 Evidence

**Completed:** 2026-04-23
**Kickoff on `main`:** `cbcca2c` (`finalize M5 evidence and draft M6 spec`)
**Plan:** `a8a9308`
**Execution on `main`:** 13 M6 execution commits after the kickoff pair (`377855b..2579ae8`), 15 total including kickoff + plan.
**Spec:** [2026-04-23-milestone-6-kripke-closure-and-reflected-derivation-bridge.md](./2026-04-23-milestone-6-kripke-closure-and-reflected-derivation-bridge.md)
**Plan:** [docs/superpowers/plans/2026-04-23-milestone-6-kripke-closure-and-reflected-derivation-bridge.md](../plans/2026-04-23-milestone-6-kripke-closure-and-reflected-derivation-bridge.md)

Milestone 6 closed the post-M5 Kripke asymmetry (Phase A), repaired the abstract derivation model for variable-headed rules (Phase B), built a typed reflected body-witness surface, composed three-conjunct support rows, and resolved the paper composite + the activation placeholder + the safek obligation via honest ledger splits — all while preserving the hard zero-axiom contract.

Three close-review reconciliations landed inline rather than being carried forward:
1. Phase A Task 4: the plan's exact-world Kripke converse is unprovable under the current `holds.inherited` model — landed the honest weaker ancestor variant instead; the strong form stays blocked under a refined diagnosis. Spec/plan reconciled before Phase B.
2. Task 9: the paper composite `paper.sec5.soundness.derives_has_active_rule` was NOT promoted in place; a new supported-fragment successor row carries the Phase B content honestly; the composite stays blocked on the universal form.
3. Task 10: no universal safek promotion; an extensional-pinned-catalog successor row is the honest landing; the two universal safek rows stay blocked pending milestone-7+ reflected-derivation completeness.

## Gate Evidence (run from repo root, post-`2579ae8`)

```
$ cd lean && lake build
Build completed successfully (23 jobs).

$ cd lean && lake exe MistaberAudit
wrote audit/lean_summary.json with 38 rows
proved rows: 32, with non-empty axiomsUsed: 0

$ python3 -m tools.lean_audit.generate_report --strict
status tally:
  proved                  33
  refuted                  7
  underspecified           0
  artifact-mismatch        4
  blocked-by-bridge       11
  deferred                 2

$ python3 -m pytest tools/lean_audit/tests/ -q
98 passed
```

## Final Ledger Tally

| Status | Count | Delta vs M5 close |
|---|---|---|
| proved | 33 | +7 |
| refuted | 7 | +1 |
| blocked-by-bridge | 11 | −1 |
| artifact-mismatch | 4 | 0 |
| deferred | 2 | 0 |
| underspecified | 0 | 0 |

Total rows: 57 (was 50 at M5 close; +7 new rows: `reflected_implies_abstract_inherited`, `abstract_implies_reflected_ancestor`, `body_satisfied_supported`, `active_in_world`, `support_composition`, `derives_has_active_rule_supported_fragment`, `doraita_body_witness_concludes_forbidden`).

## What Moved to `proved` (7 rows)

1. **`bridge.kripke.holds.reflected_implies_abstract_inherited`** (`4fa4bf4`) — Inherited-origin soundness, single-hop form. Python gate enforces that every inherited `holds_via` atom has a direct-origin parent + matching edge. Transitive chains are rejected by the gate and deferred to future work.
2. **`bridge.kripke.holds.abstract_implies_reflected_ancestor`** (`394649c`) — Weakened honest converse: reachable-ancestor existential with direct-origin witness, threaded under `inheritedParentSupport`. The exact-world form stays blocked; see reconciliation below.
3. **`bridge.derives.witness_rule_body_satisfied_supported`** (`c532a81`) — Per-atom body-satisfied structural lift from Python witnesses to the abstract `DerivLayer.body` list.
4. **`bridge.derives.witness_rule_active_in_world`** (`c532a81`) — Composition on `rulesOfGrounded s` of the milestone-4 grounded-pointwise bridges + M6's activeInWorldReflected.
5. **`bridge.derives.support_composition`** (`c532a81`) — The three-conjunct composite (head instance + active-in-world + body satisfied) delivering an abstract `DerivLayer.derives` witness under the `activeInWorldReflected` hypothesis.
6. **`paper.sec5.soundness.derives_has_active_rule_supported_fragment`** (`6bb8751`) — Supported-fragment successor to the still-blocked paper composite. Universal over `RDerivesAtom`, restricted to supported-shape body witnesses. Targets `Mistaber.Bridge.support_composition`.
7. **`bridge.safek.doraita_body_witness_concludes_forbidden`** (`2579ae8`) — Extensional safek successor: every `.safekDoraitaChumra` body-witness atom concludes "forbidden" (never "heter") under the decidable `Snapshot.safekHonestAll` hypothesis.

## What Was Retired (1 row, +1 refuted)

- **`bridge.rules.activation_decidable`** (`6bb8751`): was a legacy M3 placeholder pointing at a `True` target (`activation_decidable_on_reflected : True := trivial`). Decidability of activation is not substantive content — the real paper claim is fully delivered by 5 successor rows (`activation_pointwise_implies_reflected`, `activation_reflected_implies_pointwise`, `pointwise_implies_reachable_activation`, `activation_reachable_completeness`, and M6's `witness_rule_active_in_world`). Carrying a True-target row as `blocked-by-bridge` on the assumption of future substantive work is the exact shape the ledger contract forbids. Retired as `refuted` (case-b composite retirement); repair_note names all 5 successor rows.

## What Remains Blocked (milestone-scope rows that did NOT promote)

Honest non-promotions per the three close-review reconciliations:

- **`bridge.kripke.holds.abstract_implies_reflected`** — Exact-world converse stays blocked. Root cause at `lean/Mistaber/Model/Kripke.lean:82-88`: `KripkeLayer.holds.inherited` takes a free-floating endorsement record without `end_ ∈ layer.endorsements`, so inverting an inherited abstract witness to a reflected atom at the exact witness world is structurally impossible. Strengthening the constructor is a cascading model change (touches every `holds` consumer) and is the trigger for a dedicated future milestone on the abstract Kripke model. The honest weaker variant `_ancestor` row landed proved (above).

- **`paper.sec5.soundness.derives_has_active_rule`** — Universal paper composite stays blocked. The Python extractor accepts non-safek producers with `body_witness = {"kind": "absent"}`, so the body-satisfaction shape is NOT a universal semantic-body proof for every accepted derives class. Full universal coverage requires a reflected derivation evaluator that handles every producer semantically — milestone-7+ input. The supported-fragment successor landed proved (above).

- **`bridge.safek.no_permission_under_unresolved_reflected`** and **`model.safek.integrity.no_permission_under_unresolved`** — Universal safek claims stay blocked. Clingo-completeness territory; the extensional successor row landed proved instead.

## Design Decisions Held

- **`trustedKernelAxioms := []`** unchanged. Zero-axiom preserved throughout. All 7 new proved rows + the 1 repaired model theorem (`derives_codomain_differs`) report "does not depend on any axioms".
- **F3 universal-quantification** preserved on new rows where applicable — `support_composition`, `derives_has_active_rule_supported_fragment`, and `doraita_body_witness_concludes_forbidden` all range universally over `RDerivesAtom`.
- **§5.1 no-dual-Lean-truth** preserved. Lean restates Python-extractor-enforced invariants; Python remains the source of truth for raw atom counts, witness attachment, and strict-gate enforcement.
- **No `holds.inherited` model change.** Per the user-approved Option 3 direction after Phase A close review — abstract-model cascade is explicitly out of milestone-6 scope; tracked for a dedicated future milestone.

## Reconciliations (3 close-review findings addressed inline)

### Phase A Task 4: exact-world converse unprovable

The plan's original Task 4 target `(kripkeOfScenario s sc).holds p w → ∃ hv ∈ sc.holdsVia, propTermOf hv.term = p ∧ ⟨hv.world⟩ = w` is not provable under the current abstract model. Root cause: `holds.inherited` takes a free-floating endorsement record. Landed an honest row split — the strong form stays blocked under a refined diagnosis; the weaker ancestor variant landed proved. Spec §4.1 / §6.1 / §4.2B / §8 and plan Task 4 all reconciled in `dbe0a8c` before Phase B dispatched, so Phase B was judged against aligned criteria.

### Task 9: no in-place promotion of the paper composite

User found that the extractor accepts non-safek producers with `body_witness = {"kind": "absent"}`, so the body-satisfaction shape does not cover every accepted derives class. Promoting the universal paper composite on partial coverage would silently weaken the paper claim. Honest landing: composite stays blocked-by-bridge with an extended repair_note documenting the narrowing; a new supported-fragment successor row landed proved.

### Task 9b: `bridge.rules.activation_decidable` retired, not replaced

User flagged that the row was still seeded in `Audit.lean` pointing at a `True` placeholder and needed resolution before milestone closeout per spec §8.7. Retired as `refuted` rather than replaced — the activation content is fully discharged by 5 existing successor rows; no new placeholder was needed.

### Task 10: no universal safek promotion

User forbade promotion from extensional absence alone. Extensional-pinned-catalog successor row landed instead, with explicit narrowing in the repair_note. Both universal safek rows stay blocked pending reflected-derivation completeness.

## Commit Sequence

Chronological (oldest → newest), milestone-6 only:

| SHA | Subject |
|---|---|
| `cbcca2c` | docs(lean-audit): finalize M5 evidence and draft M6 spec |
| `a8a9308` | docs(lean-audit): draft milestone 6 implementation plan |
| `377855b` | test(lean-audit): gate inherited holds_via parent + edge support |
| `0620797` | feat(lean-audit): lift inherited holds_via endorsements |
| `d9b2642` | test(lean-audit): narrow Phase A inherited gate to single-hop |
| `4fa4bf4` | feat(lean-audit): prove inherited Kripke reflected soundness |
| `394649c` | feat(lean-audit): prove Kripke abstract-to-reflected ancestor converse |
| `de766a8` | docs(lean-audit): cross-reference Python gate in ancestor row note |
| `dbe0a8c` | docs(lean-audit): reconcile M6 spec+plan to Phase A ancestor split |
| `b7ee567` | feat(lean-audit): repair derivation head model for ground conclusions |
| `ee90c19` | feat(lean-audit): reflect derives body witnesses |
| `46b3b9a` | feat(lean-audit): decode reflected derives body witnesses |
| `c532a81` | feat(lean-audit): prove reflected derivation support rows |
| `6bb8751` | feat(lean-audit): M6 Task 9 — derives soundness split + activation_decidable retired |
| `2579ae8` | feat(lean-audit): M6 Task 10 — extensional safek successor row |

Plus this evidence doc and the milestone-6 spec status flip.

## Acceptance Criteria Checklist (per spec §8, reconciled)

| # | Criterion | Status |
|---|---|---|
| 1 | `bridge.kripke.holds.reflected_implies_abstract_inherited` exists and is `proved`. | ✓ |
| 2 | Kripke converse landed honestly (exact-world or ancestor successor). | ✓ (outcome (b): `abstract_implies_reflected_ancestor` proved; exact-world stays blocked) |
| 3 | Inherited-support invariant for scenario rows enforced by strict gate. | ✓ (Python gate rejects rows without parent+edge support) |
| 4 | `bridge.derives.witness_rule_active_in_world` exists and is `proved`. | ✓ |
| 5 | `bridge.derives.witness_rule_body_satisfied_supported` exists and is `proved`. | ✓ |
| 6 | Derives soundness claim resolved honestly. | ✓ (split route: `_supported_fragment` successor proved; composite stays blocked) |
| 7 | `bridge.rules.activation_decidable` retired or replaced. | ✓ (retired as refuted; 5 successor rows cited) |
| 8 | Every newly proved row is axiom-free. | ✓ (verified via `#print axioms` on all 7) |
| 9 | `lake build` is clean. | ✓ |
| 10 | `lake exe MistaberAudit` is clean and reports zero non-empty `axiomsUsed`. | ✓ |
| 11 | `python3 -m tools.lean_audit.generate_report --strict` is clean. | ✓ |
| 12 | pytest green. | ✓ (98/98) |
