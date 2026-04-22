# Milestone 5: Zero-Axiom Kripke Bridge Closure and Non-Vacuous Reflected Semantics

**Status:** Landed on `main` (2026-04-22). All 13 acceptance criteria met; zero-axiom contract preserved. Evidence: [2026-04-22-milestone-5-evidence.md](./2026-04-22-milestone-5-evidence.md). Implementation plan: [docs/superpowers/plans/2026-04-22-milestone-5-zero-axiom-bridge-closure.md](../plans/2026-04-22-milestone-5-zero-axiom-bridge-closure.md).

**Scope:** Resolve the main blocker left by milestone 4 without relaxing the current zero-axiom audit contract.
Milestone 5 replaces the abstract `PropTerm` string wrapper with a structured term shape, promotes the direct
Kripke reflected bridge to `proved`, discharges `paper.sec5.soundness_reflected_scenarios`, extends the reflected
rule layer with rule heads, and expands the pinned scenario catalog so `derives` and `safek` are no longer empty
extensional sets.

This milestone is intentionally **not** “prove every remaining blocked row”. It is the first post-milestone-4
bridge-closure step: remove the `PropTerm`/`String`/`propext` blocker, make the scenario catalog non-vacuous for
the remaining semantic layers, and set up the stronger derives/safek bridge work for the following milestone.

---

## 1. Problem

### 1.1 Milestone 4 ended with one load-bearing blocker

Milestone 4 proved the typed scenario boundary, repaired the abstract Kripke model for direct `endorsed`
support, and kept the direct-origin Kripke bridge honest.

The main remaining blocker is now explicit in the ledger:

- `bridge.kripke.holds.reflected_implies_abstract`
- `bridge.kripke.holds.abstract_implies_reflected`
- `paper.sec5.soundness_reflected_scenarios`

The direct-origin theorem exists in Lean, but it is not a `proved` row because the current theorem surface
transits through:

- `RPropTerm.canonicalRepr`
- Lean core `String` operations
- `propext`

Under the repo’s present audit contract, `proved` still means `axioms_used == []`.

Milestone 5 therefore starts from a design decision, not a proof tactic:

> **Do not relax the zero-axiom contract. Remove the `String` dependency from the theorem surface instead.**

### 1.2 The current `derives`/`safek` bridge work is still extensionality-poor

Milestone 4 proved the narrow support row:

- `bridge.derives.witness_rule_scoped_in_snapshot`

But the pinned catalog still emits:

- `derives = 0`
- `safek = 0`

That means the typed schema and strict gate are working, but the remaining bridge rows are not yet exercised by
real scenarios. We need at least one pinned scenario that emits each predicate class we care about before the next
bridge theorems carry meaningful extensional weight.

### 1.3 Rule heads are not yet reflected

The repo already contains real generated artifacts from which rule heads can be recovered, but the reflected
snapshot does not ingest them yet.

Today the fact-bearing/generated sources are:

- `mistaber/ontology/worlds/*.lp`
- `mistaber/ontology/corpus/**/*.lp`

These generated modules already carry:

- `rule(r_id).`
- `scope(r_id, world).`
- the corresponding generated `asserts(world, proposition) :- ...` rule
- and, in many files, `%!trace_rule {"r_id: ..."}`

The reflected snapshot currently does **not** carry that rule-head information. It therefore cannot relate a
`derives` witness rule to the conclusion it is supposed to justify.

Without reflected rule heads, milestone 4 could prove only the scope-lift half of the derives theorem.
Milestone 5 must add head reflection so the next theorem can talk about rule witnesses and conclusions in the same
typed term language.

### 1.4 This is still not the solver-correctness milestone

Completeness, confluence, and provenance bridge rows remain real work, but they are not the next thing to do.
Trying to prove them before the zero-axiom Kripke bridge and non-vacuous scenario corpus land would spread the
work across too many fronts at once.

Milestone 5 is therefore intentionally narrower than “finish the whole audit”.

---

## 2. Goals and non-goals

### Goals

1. Preserve the current hard zero-axiom contract. Do **not** add `propext` to `trustedKernelAxioms`.
2. Replace the abstract `PropTerm` string wrapper with a structured term representation aligned to the reflected
   typed scenario atoms.
3. Reprove the impacted abstract/bridge theorems axiom-free under the new `PropTerm`.
4. Promote `bridge.kripke.holds.reflected_implies_abstract` from `blocked-by-bridge` to `proved`.
5. Promote `paper.sec5.soundness_reflected_scenarios` from `blocked-by-bridge` to `proved`.
6. Reflect rule heads from the generated rule-bearing artifacts into the snapshot as a typed rule-head layer.
7. Extend the pinned scenario catalog so at least one scenario emits `derives` and at least one emits `safek`.
8. Convert the two milestone-4 deferred normalization-support rows into explicit proved/deferred decisions:
   - `bridge.scenarios.typed_atom_count_preserved`
   - `bridge.scenarios.typed_atoms_roundtrip_faithful`

### Non-goals

- No admission of `propext` into the trusted kernel set.
- No full solver-correctness theorem for completeness.
- No confluence proof.
- No provenance bridge closure.
- No full Prop-level abstract `Derives` evaluator unless it turns out to be strictly necessary for the narrowed
  milestone-5 targets.
- No broad new parser for arbitrary ASP syntax inside Lean.
- No session/auth/frontend work unrelated to the Lean audit spine.

---

## 3. Design Decisions

### 3.1 Zero-axiom remains hard

Milestone 5 makes one explicit governance decision:

> **Keep `trustedKernelAxioms := []`.**

Rationale:

- the repo already advertises this as a hard audit invariant,
- the milestone-4 rebaseline documented the `propext` issue as open rather than silently changing policy,
- and the next honest step is to remove the blocker from the theorem surface, not relax the contract that exposed it.

### 3.2 Abstract `PropTerm` becomes structured

Replace:

```lean
structure PropTerm where
  repr : String
```

with a structured abstract term aligned to the reflected term shape:

```lean
structure PropTerm where
  predicate : String
  args      : List String
```

`String` remains as data inside identifiers, but no theorem surface depends on a serializer like
`String.intercalate`.

The canonical string serializer may still exist, but only as an executable helper for debugging / reporting /
roundtrip checks. It must not be required in the statement of any row we intend to mark `proved`.

### 3.3 `propTermOf` becomes structural

After the `PropTerm` redesign:

```lean
def propTermOf (t : RPropTerm) : PropTerm :=
  { predicate := t.predicate, args := t.args }
```

This should let the direct Kripke bridge speak over typed terms without the `canonicalRepr` / `String` /
`propext` path that blocked milestone 4.

### 3.4 Rule heads enter the reflected layer as typed terms

Extend reflected rules from:

- `RRule { id, prov }`

to:

- `RRule { id, head : RPropTerm, prov }`

with the source of truth taken from real repo artifacts, not paper prose.

Preferred source order:

1. generated world/corpus `.lp` modules, using the existing `rule(r_id).` / `scope(r_id, w)` declarations and
   the corresponding generated `asserts(...) :- ...` clause as the head-bearing source
2. generated HLL source when the `.lp` pairing is ambiguous but the HLL still gives a one-to-one
   `@rule(r_id)` to `asserts(...)` association

Explicit non-goal:

- do **not** invent a dependency on a hypothetical static `rule_concludes/2` fact layer unless the build starts
  emitting those facts first

### 3.5 Non-vacuous scenario corpus is part of the milestone

Milestone 5 requires at least one pinned scenario with:

- `derives.raw > 0`
- `safek.raw > 0`

The purpose is not benchmarking. The purpose is to stop proving bridge support rows over an empty extensional set.

The new scenarios must live in the same pinned-catalog workflow as milestone 4.
No ad hoc one-off fixtures outside the catalog.

---

## 4. Scope In Detail

### 4.1 In scope

1. `PropTerm` redesign off `String`
2. abstract theorem migration required by that redesign
3. direct Kripke bridge promotion:
   - `bridge.kripke.holds.reflected_implies_abstract`
4. reflected scenario soundness promotion:
   - `paper.sec5.soundness_reflected_scenarios`
5. reflected rule-head extraction from generated rule-bearing artifacts
6. pinned scenario expansion to non-zero `derives` and `safek`
7. closure of milestone-4 deferred normalization-support rows
8. strict-gate extensions needed to keep the new reflected rows honest

### 4.2 Out of scope

1. `bridge.kripke.holds.abstract_implies_reflected`
   This remains the completeness-direction mate and should stay blocked.
2. `paper.sec5.completeness`
3. `paper.sec5.completeness_reflected_scenarios`
4. `paper.sec5.confluence`
5. provenance bridge rows
6. full `safek` closure if it needs a reflected derivation semantics
7. any policy change that allowlists kernel axioms

---

## 5. Architecture

### 5.1 Abstract term layer

Update the abstract modules so they all speak the structured `PropTerm`:

- `Mistaber.Model.Kripke`
- `Mistaber.Model.Derivation`
- any helper modules or bridge modules that currently assume `PropTerm.repr : String`

Migration rule:

- the abstract theory should compare terms structurally
- canonical string rendering, if preserved at all, is presentation-only

### 5.2 Reflected rule-head layer

Add typed rule-head reflection:

- extractor recovers `(rule_id, head_term)` from generated world/corpus rule-bearing artifacts
- snapshot JSON stores the recovered head as structured typed term
- Lean loader decodes it into the reflected rule structure

Because the current snapshot on `main` still reports `rules = 0` and `scopes = 0`, milestone 5 must also widen the
flat-fact extraction surface from the current narrow scan to the real `rule/1` and `scope/2` facts already present
in the generated world/corpus modules. Head reflection and rule/scope reflection should move together so the
reflected rule layer stops being artificially empty.

### 5.3 Scenario-support evidence

Extend the scenario extraction path so the audit can speak about non-vacuous derives/safek evidence on the pinned
catalog. At minimum:

- existing typed `derives_typed`
- existing typed `safek_typed`
- reflected rule heads for witness rules

Optional but recommended if available without widening the milestone too far:

- reflected `active_in_world/2` scenario evidence
- reflected `rule_conditions_met/1` scenario evidence

Those optional supports would improve the shape of the post-milestone-5 derives theorem, but they are not
required if the head-lift milestone already yields a clean, bounded result.

---

## 6. Rows This Milestone Targets

### 6.1 Rows expected to move to `proved`

Required:

1. `bridge.kripke.holds.reflected_implies_abstract`
2. `paper.sec5.soundness_reflected_scenarios`
3. `bridge.scenarios.typed_atom_count_preserved`
4. `bridge.scenarios.typed_atoms_roundtrip_faithful`

Expected support rows:

5. `bridge.rules.head_lifted_from_snapshot`
6. `bridge.derives.witness_rule_head_matches_snapshot`

The exact names of 5 and 6 can adjust during implementation, but they should be separate named rows, not hidden
inside extractor prose.

### 6.2 Rows explicitly not promised to move

- `paper.sec5.soundness.derives_has_active_rule`
- `bridge.safek.no_permission_under_unresolved_reflected`
- `model.safek.integrity.no_permission_under_unresolved`
- `bridge.kripke.holds.abstract_implies_reflected`
- `paper.sec5.completeness`
- `paper.sec5.completeness_reflected_scenarios`
- `paper.sec5.confluence`
- provenance bridge rows

Milestone 5 should leave these blocked unless they fall essentially for free once the scoped work lands.

### 6.3 Paper-level consequence

If milestone 5 lands as scoped, the paper-level situation becomes:

- the corrected `holds` soundness story is fully proved at both the abstract layer and the reflected-scenario
  fragment
- the derives paper claim is still only partially discharged
- completeness / confluence remain explicitly future work rather than implicit promises

That is a meaningful “paper repair completed for the Kripke half” milestone.

---

## 7. Concrete Deliverables

### 7.1 `PropTerm` redesign

Files likely touched:

- `lean/Mistaber/Model/Kripke.lean`
- `lean/Mistaber/Model/Derivation.lean`
- `lean/Mistaber/Reflected/Atom.lean`
- `lean/Mistaber/Bridge/Kripke.lean`
- any theorem or helper currently using `PropTerm.repr`

Expected consequence:

- the reference-only Kripke theorem becomes a real audit target again
- `#print axioms` on the promoted theorem returns no axioms

### 7.2 Reflected rule-head extraction

Files likely touched:

- `tools/lean_audit/extract_snapshot.py`
- `lean/Mistaber/Reflected/Snapshot.lean`
- `lean/Mistaber/Reflected/Loader.lean`
- `lean/Mistaber/Bridge/Rules.lean`

The reflected rule-head row must be deterministic and provenance-carrying like the rest of the snapshot.
It must be sourced from generated rule-bearing artifacts that exist today, not from a hypothetical
`rule_concludes/2` fact layer.

### 7.3 Scenario catalog expansion

Add at least:

- one derives-positive pinned scenario
- one safek-positive pinned scenario

The strict gate must fail if the catalog silently regresses back to zero emitted atoms for the classes the
milestone depends on.

### 7.4 Normalization-support row closure

The two milestone-4 deferred rows must stop floating:

- if they are really executable-check rows, either prove them honestly via the audit surface or reclassify them
  consistently
- do **not** leave them deferred after milestone 5 unless there is a fresh blocker

---

## 8. Acceptance Criteria

Milestone 5 is complete only if all of the following hold:

1. `trustedKernelAxioms` remains empty.
2. No newly proved row reports non-empty `axioms_used`.
3. `bridge.kripke.holds.reflected_implies_abstract` is promoted to `proved`.
4. `paper.sec5.soundness_reflected_scenarios` is promoted to `proved`.
5. The abstract `PropTerm` theorem surface no longer depends on a canonical string serializer.
6. The snapshot reflects typed rule heads from real repo artifacts.
7. The pinned scenario catalog contains at least one `derives` atom and at least one `safek` atom.
8. `bridge.scenarios.typed_atom_count_preserved` is no longer `deferred`.
9. `bridge.scenarios.typed_atoms_roundtrip_faithful` is no longer `deferred`.
10. `lake build` is clean.
11. `lake exe MistaberAudit` is clean.
12. `python3 -m tools.lean_audit.generate_report --strict` is clean.
13. `python3 -m pytest tools/lean_audit/tests -q` is green.

---

## 9. Risks and Open Questions

### 9.1 `PropTerm` migration surface

Changing the abstract term representation touches already-proved modules.
That is acceptable only if:

- all affected rows are rechecked axiom-free,
- no existing row is silently weakened,
- and any theorem that genuinely changes meaning is split or retired in the ledger.

### 9.2 Rule-head extraction source

The preferred source is the generated world/corpus rule-bearing `.lp` modules, because they already exist today and
carry real rule ids, scopes, and the corresponding generated `asserts(...)` clauses.
If pairing those artifacts is ambiguous in edge cases, the fallback is the generated HLL artifacts, not paper prose
and not hand-maintained side tables.

### 9.3 Scenario design risk

Adding derives-positive and safek-positive scenarios is easy to fake and hard to do honestly.
The new scenarios must:

- live in the same official pinned catalog as the existing scenarios,
- run through the same extraction pipeline,
- and be simple enough that their emitted atoms are inspectable in review.

### 9.4 Deferred-row closure risk

The two milestone-4 deferred normalization-support rows may expose a design mismatch:

- if they are really Lean theorem rows, they should become `proved`
- if they are really executable-check rows, the ledger vocabulary may need a more explicit “audit-checked” class

Milestone 5 should resolve the inconsistency, not carry it forward.

---

## 10. Recommended Implementation Shape

1. Refactor abstract `PropTerm` to a structured datatype and reprove affected abstract lemmas first.
2. Re-enable the Phase D Kripke bridge theorem against the structured term surface and re-run the axiom audit.
3. Promote `paper.sec5.soundness_reflected_scenarios`.
4. Add reflected rule-head extraction from the generated rule-bearing artifacts already present in the repo.
5. Add at least one derives-positive and one safek-positive scenario to the pinned catalog.
6. Close the two deferred normalization-support rows.
7. Re-run the full audit and only then decide whether the narrowed derives row can be strengthened further inside
   this milestone without scope creep.

This sequencing keeps the milestone bounded:

- first remove the zero-axiom blocker,
- then promote the stuck Kripke rows,
- then make the catalog non-vacuous,
- then clean up the remaining milestone-4 deferred support rows.

Anything that still needs solver-correctness, provenance closure, or a full reflected derivation semantics becomes
milestone 6 input.
