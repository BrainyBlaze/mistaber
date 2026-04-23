# Milestone 5 Evidence

**Completed:** 2026-04-22
**Kickoff on `main`:** `ab821bd` (`document milestone 4 evidence and draft milestone 5 spec`)
**Execution + closeout on `main`:** `6764d55..bd729d6` (17 commits after kickoff; 18 milestone-5 commits total including kickoff + closeout)
**Current `main` recheck:** `f40be70` (`ruff`/`mypy` cleanup only; audit tallies unchanged from the milestone-5 closeout)
**Spec:** [2026-04-22-milestone-5-zero-axiom-bridge-closure.md](./2026-04-22-milestone-5-zero-axiom-bridge-closure.md)
**Plan:** [docs/superpowers/plans/2026-04-22-milestone-5-zero-axiom-bridge-closure.md](../plans/2026-04-22-milestone-5-zero-axiom-bridge-closure.md)

Milestone 5 closed the zero-axiom Kripke bridge under the hard `trustedKernelAxioms := []` policy by architectural change (structured PropTerm + tagged-arg head unification), not by policy relaxation. Two close-review findings during execution (propext-via-wildcard in Phase 1, head-match semantic gap in Phase 5) were reconciled inline rather than carried forward.

The evidence below is the shipped state on `main`: closeout landed in `bd729d6`, and the post-ship cleanup commit `f40be70` was rechecked locally with identical audit tallies.

## Gate Evidence (run from repo root, re-verified on current `main` `f40be70`)

```
$ cd lean && lake build
Build completed successfully (22 jobs).

$ cd lean && lake exe MistaberAudit
wrote audit/lean_summary.json with 32 rows
proved rows: 25, with non-empty axiomsUsed: 0

$ python3 -m tools.lean_audit.generate_report --strict
status tally:
  proved                  26
  refuted                  6
  underspecified           0
  artifact-mismatch        4
  blocked-by-bridge       12
  deferred                 2

$ python3 -m pytest tools/lean_audit/tests/ -q
85 passed
```

## Final Ledger Tally

| Status | Count | Delta vs M4 close |
|---|---|---|
| proved | 26 | +4 |
| refuted | 6 | 0 |
| blocked-by-bridge | 12 | −2 |
| artifact-mismatch | 4 | +1 |
| deferred | 2 | −2 |
| underspecified | 0 | 0 |

Total rows: 50 (was 49 at M4 close; one added: `bridge.derives.witness_rule_head_matches_snapshot`).

## Snapshot Deltas on `main`

| Field | Pre-M5 | Post-M5 |
|---|---|---|
| rules | 0 | 80 |
| scopes | 0 | 89 |
| heads populated | n/a | 69 |
| scenarios | 7 | 8 |
| total safek raw atoms | 0 | 1 |
| total derives raw atoms | 0 | 1 |

The `rules`/`scopes` population jumped from zero because Phase 3 widened the extractor to scan `worlds/*.lp` + `corpus/**/*.lp` (Phase 3) and `engine/*.lp` (Phase 5 reconciliation). Head-match pairing uses `%!trace_rule` comments plus a Mode-2 fallback for generator-stripped comments.

### Per-Scenario Atom Counts (raw)

| Scenario | holds | holds_via | derives | safek |
|---|---|---|---|---|
| yd-87-1-neg-mechaber | 0 | 0 | 0 | 0 |
| yd-87-1-pos-mechaber | 24 | 27 | 0 | 0 |
| yd-87-2-neg-mechaber | 77 | 86 | 0 | 0 |
| yd-87-2-pos-mechaber | 48 | 54 | 0 | 0 |
| yd-87-3-neg-mechaber | 80 | 86 | 0 | 0 |
| yd-87-3-pos-mechaber | 168 | 180 | 0 | 0 |
| yd-87-3-pos-rema | 168 | 180 | 0 | 0 |
| yd-87-4-pos-safek-mechaber | 0 | 0 | 1 | 1 |

Catalog now carries 1 safek + 1 derives raw atom (both were 0 at M4 close). Non-vacuity invariant pinned by `_check_catalog_nonvacuity` in the strict consolidator.

## What Moved to `proved` (4 rows)

1. **`bridge.kripke.holds.reflected_implies_abstract`** (`2c53374`) — Direct Kripke bridge for direct-origin `holds_via` atoms (asserted + endorsed). Phase 1 PropTerm redesign removed the propext transit through `canonicalRepr`/`String.intercalate`; Phase 2 promoted. A second propext source (wildcard `| _ => ...` match arm over `RHoldsOrigin`) was discovered and closed in the same phase — convention note added to the module docstring.
2. **`paper.sec5.soundness_reflected_scenarios`** (`6800f76`) — Composes `reflected_implies_abstract` under the scenario-membership quantifier. Composition is identity pass-through; the underlying bridge is scenario-agnostic. Scope: direct-origin fragment; inherited-origin closure remains milestone-6 input.
3. **`bridge.derives.witness_rule_head_matches_snapshot`** (`0b8e44f`, reconciled in `64fb5ed`) — Head-match via tagged-arg unification (`RTaggedArg`, `argMatch`, `argsMatch`, `headUnifies`). Reconciled after Finding 1 showed the original version used literal `List String` equality, mismatching the Python normalizer's uppercase-variable unification. Tags are emitted at the Python boundary; Lean models them structurally to avoid `String.data`/`Char.isUpper` pulling kernel axioms.
4. **`bridge.scenarios.typed_atom_count_preserved`** (`dd2cf4d`) — Restates the `typed + unsupported = raw` balance over ingested `normalization_counts`. Repair_note is explicit: Lean restates what the Python extractor emits; Python remains the source of truth.

## What Was Reclassified (1 row)

- **`bridge.scenarios.typed_atoms_roundtrip_faithful`** (`d1ce9b7`): `deferred` → `artifact-mismatch`. Honest classification: roundtrip `encode ∘ decode = id` needs raw atom strings that spec §5.1 deliberately keeps out of Lean. Enforced executably by the Python grammar regex + test suite. The invariant is real; it just does not belong in the Lean model.

## What Remains Blocked

From milestone 5 non-goals (§4.2):

- `bridge.kripke.holds.abstract_implies_reflected` — completeness-direction mate of the now-proved soundness bridge. Repair_note rebaselined (`9850d2d`): the old propext/String cause no longer applies; the remaining blocker is the reachable-closure converse on the Kripke layer.
- `bridge.kripke.holds.reflected_implies_abstract_inherited` (implicit; row to be created by milestone 6) — the `inherited`-origin closure argument needs well-founded recursion on `holds_via`.
- `paper.sec5.completeness`, `paper.sec5.completeness_reflected_scenarios`, `paper.sec5.confluence` — solver correctness, out of scope.
- `paper.sec5.soundness.derives_has_active_rule` — composite paper claim. Milestone 4 landed scope-lift; Milestone 5 landed head-match (via the new head-unification relation). Activation (reachable-scope + no-override) and body satisfaction remain open. Repair_note corrected in `64fb5ed` to explicitly distinguish scope-lift from full activation (prior text conflated them — Finding 2 reconciliation).
- `bridge.safek.no_permission_under_unresolved_reflected`, `model.safek.integrity.no_permission_under_unresolved` — need reflected derivation evaluator.
- Provenance bridge rows — still open.

## Design Decisions Held

All three load-bearing decisions from the spec are intact:

- **`trustedKernelAxioms := []`** unchanged. `propext` was NOT admitted; the blocker was removed architecturally.
- **F3 universal-quantification** preserved on new derives rows (`witness_rule_head_matches_snapshot` ranges universally over `RDerivesAtom`; non-vacuous on the new `yd-87-4-pos-safek-mechaber` scenario).
- **§5.1 no-dual-Lean-truth** preserved. Lean does not ingest raw atom strings. The roundtrip_faithful row was reclassified rather than re-ingested.

## Two Findings Reconciled During Execution

Both were caught by the user's phase-close reviews and addressed inline rather than carried forward.

### Finding (Phase 1 close): second propext source via wildcard match arms

The Phase 1 subagent observed that `#print axioms` still reported `[propext]` after the PropTerm migration, even though `propTermOf` was axiom-free. Root cause: `match a.origin with | .asserted => ... | _ => ...` over `RHoldsOrigin` (which has the payload-carrying `.inherited (String)` constructor) pulls propext via Lean's default elaboration of the fall-through arm. Fix: explicit-arm enumeration of all three constructors. Convention added to the axiom-hygiene note.

### Finding (Phase 5 close): head-match semantic gap

The first Phase 5 landing used literal `List String` equality in the Lean head-match theorem, while the Python normalizer enforced uppercase-variable unification. The live snapshot witness (`forbidden(Act, F, Ctx)` reflected vs `forbidden(achiila, mystery_food, ctx_normal)` concrete) did NOT satisfy the Lean hypothesis — so the `proved` row overstated what Lean had shown. Reconciled in `64fb5ed`: introduced `RTaggedArg` tags emitted by the Python extractor at reflection time, plus `argMatch`/`argsMatch`/`headUnifies` relations in Lean that mirror `atom_normalize.py:_head_matches`. Zero-axiom held throughout; explicit-arm `argsMatch` avoided the wildcard-arm propext source.

### Related inline correction

Finding 2 from the same review pointed at the composite `paper.sec5.soundness.derives_has_active_rule` repair_note conflating scope-lift with activation. Corrected inline: `RuleLayer.activeInWorld` requires reachable-scope + no-override; milestone-4's `witness_rule_scoped_in_snapshot` only proves pointwise scope-lift. Repair_note now distinguishes them explicitly.

## Commit Sequence

Chronological (oldest → newest), milestone-5 only:

| SHA | Subject |
|---|---|
| `ab821bd` | docs(lean-audit): document milestone 4 evidence and draft milestone 5 spec |
| `6764d55` | docs(lean-audit): milestone 5 implementation plan |
| `ac0874b` | docs(lean-audit): milestone 5 task 0.2 — proof-discipline convention |
| `481deb1` | feat(lean-audit): milestone 5 phase 1 — structured PropTerm redesign |
| `2c53374` | feat(lean-audit): milestone 5 phase 2 — Kripke bridge promoted to proved |
| `9850d2d` | docs(lean-audit): milestone 5 phase 2 closeout — reconcile stale repair_notes |
| `c0bebe7` | feat(lean-audit): milestone 5 phase 3 part 1 — rule-head Python extractor |
| `58ec920` | feat(lean-audit): milestone 5 phase 3 part 2 — RRule gains structured head |
| `8bb0a37` | feat(lean-audit): milestone 5 phase 4 task 4.2 — safek+derives non-vacuous scenario |
| `0b9e02c` | feat(lean-audit): milestone 5 phase 4 tasks 4.3+4.4 — catalog non-vacuity strict gate |
| `4019d55` | feat(lean-audit): milestone 5 phase 5 part 1 — reflection-surface repair |
| `0b8e44f` | feat(lean-audit): milestone 5 phase 5 part 2 — head-match theorem proved |
| `19f5c3a` | docs(lean-audit): clarify M5 Phase 5 head-match repair_note |
| `64fb5ed` | feat(lean-audit): milestone 5 phase 5 reconciliation — tagged args for head unification |
| `6800f76` | feat(lean-audit): milestone 5 phase 6 — reflected scenarios soundness proved |
| `dd2cf4d` | feat(lean-audit): milestone 5 phase 7 parts 1-3 — count-preservation promoted |
| `d1ce9b7` | docs(lean-audit): milestone 5 phase 7 task 7.4 — reclassify roundtrip row |
| `bd729d6` | docs(lean-audit): milestone 5 closeout — evidence doc + spec status |

Post-ship cleanup `f40be70` is intentionally excluded from the milestone-5 sequence above. It cleaned `ruff`/`mypy` fallout after ship and did not change the audit surface or any milestone-5 tally.

## Acceptance Criteria Checklist

All 13 spec §8 criteria met:

| # | Criterion | Status |
|---|---|---|
| 1 | `trustedKernelAxioms` remains empty | ✓ |
| 2 | No newly proved row reports non-empty `axioms_used` | ✓ |
| 3 | `bridge.kripke.holds.reflected_implies_abstract` promoted to `proved` | ✓ |
| 4 | `paper.sec5.soundness_reflected_scenarios` promoted to `proved` | ✓ |
| 5 | Abstract `PropTerm` theorem surface no longer depends on canonical string serializer | ✓ |
| 6 | Snapshot reflects typed rule heads from real repo artifacts | ✓ |
| 7 | Pinned scenario catalog contains ≥1 `derives` atom and ≥1 `safek` atom | ✓ |
| 8 | `bridge.scenarios.typed_atom_count_preserved` no longer `deferred` (→ `proved`) | ✓ |
| 9 | `bridge.scenarios.typed_atoms_roundtrip_faithful` no longer `deferred` (→ `artifact-mismatch`) | ✓ |
| 10 | `lake build` clean | ✓ |
| 11 | `lake exe MistaberAudit` clean | ✓ |
| 12 | `python3 -m tools.lean_audit.generate_report --strict` clean | ✓ |
| 13 | `python3 -m pytest tools/lean_audit/tests -q` green | ✓ |
