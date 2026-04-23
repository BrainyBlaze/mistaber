# Milestone 7: Universal Semantics, Provenance, and First Runtime-Completeness Layer

**Status:** Landed on `main` (2026-04-23). All 17 acceptance criteria met; zero-axiom contract preserved; four close-review reconciliations landed inline without silent weakening. Evidence: [2026-04-23-milestone-7-evidence.md](./2026-04-23-milestone-7-evidence.md). Implementation plan: [docs/superpowers/plans/2026-04-23-milestone-7-universal-semantics-provenance-and-first-runtime-completeness-layer.md](../plans/2026-04-23-milestone-7-universal-semantics-provenance-and-first-runtime-completeness-layer.md).

**Depends on:** milestone 6 closeout on `main`
- Evidence: [2026-04-23-milestone-6-evidence.md](./2026-04-23-milestone-6-evidence.md)
- Prior bridge spec: [2026-04-23-milestone-6-kripke-closure-and-reflected-derivation-bridge.md](./2026-04-23-milestone-6-kripke-closure-and-reflected-derivation-bridge.md)

**Purpose:** advance the post-milestone-6 audit from a supported reflected
fragment to a broader universal semantic/runtime bridge without admitting
kernel axioms and without silently narrowing paper-level claims.

This is one umbrella milestone with four hard-gated subphases:

- **7A** universal derivation semantics
- **7B** universal safek closure
- **7C** provenance bridge
- **7D** first runtime-completeness layer

The broad scope is intentional, but each subphase is a separate honesty
gate. A later subphase may not promote a paper-level row whose lower
bridge/runtime obligations are still only partially discharged.

---

## 1. Problem

### 1.1 Post-milestone-6, the supported fragment is real but not universal

Milestone 6 proved the reflected supported fragment honestly:

- inherited-origin Kripke soundness (single-hop)
- a weaker ancestor-form converse for `holds`
- derivation support rows on the supported fragment
- `paper.sec5.soundness.derives_has_active_rule_supported_fragment`
- an extensional safek successor row

But the universal rows remain blocked:

- `paper.sec5.soundness.derives_has_active_rule`
- `bridge.safek.no_permission_under_unresolved_reflected`
- `model.safek.integrity.no_permission_under_unresolved`
- `paper.sec5.provenance.inheritance_preserves_source`
- `paper.sec5.provenance.derivation_preserves_source`
- `bridge.rules.activation_reachable_completeness`
- `paper.sec5.completeness_reflected_scenarios`
- `bridge.grounded.accessible_agrees_with_edges`

So milestone 6 was not the final semantics milestone. It was the point
where the remaining universal/runtime obligations became explicit and
well-scoped.

### 1.2 Universal derivation semantics is the first real blocker

The main paper row still blocked after milestone 6 is:

- `paper.sec5.soundness.derives_has_active_rule`

The blocker is not head-match anymore. It is witness coverage.

Today the reflected `RDerivesAtom.bodyWitness` surface still allows
non-safek producers to land with:

- `body_witness = {"kind": "absent", ...}`

That was the honest milestone-6 compromise: enough to prove the
supported fragment, not enough to promote the universal paper row.

Milestone 7A must remove this ambiguity. Every accepted derives row in
the in-scope universal fragment must carry a semantically meaningful
typed witness, not a placeholder.

### 1.3 Universal safek closure depends on universal derivation semantics

Milestone 6 proved only the extensional successor:

- `bridge.safek.doraita_body_witness_concludes_forbidden`

The universal rows remain blocked because they need:

1. a reflected derivation evaluator / witness layer for all relevant
   producers,
2. a reflected notion of the prohibited permitted-side conclusion,
3. a theorem that is not just "today's one scenario happens not to emit a
   bad atom."

That means 7B cannot run ahead of 7A. If universal derivation semantics
does not land honestly, universal safek promotion is forbidden.

### 1.4 Provenance is split correctly, but still unbridged

The old composite provenance claim is already retired as refuted. That is
correct and must not be reversed.

The surviving open provenance claims are now the real targets:

- `paper.sec5.provenance.inheritance_preserves_source`
- `paper.sec5.provenance.derivation_preserves_source`

Milestone 7C therefore does not "restore" the old theorem. It builds the
bridge for the repaired theorem family.

### 1.5 Runtime completeness must advance, but only one layer

The user explicitly wants milestone 7 to include the first runtime /
solver completeness layer. That means the milestone must address:

- `bridge.grounded.accessible_agrees_with_edges`
- `bridge.rules.activation_reachable_completeness`
- `paper.sec5.completeness_reflected_scenarios`

What it must **not** do is silently claim full paper completeness or
confluence from this first layer alone. Full paper completeness and full
solver-order claims remain later-milestone work unless this milestone
genuinely closes them.

---

## 2. Goals and non-goals

### Goals

1. Eliminate the universal derivation witness gap by replacing
   placeholder `absent` body witnesses with semantically meaningful
   typed coverage for every accepted derives producer in the in-scope
   fragment.
2. Promote `paper.sec5.soundness.derives_has_active_rule` honestly.
3. Promote the universal safek rows honestly.
4. Prove the two surviving provenance bridge rows.
5. Land the first runtime-completeness layer:
   - grounded accessibility agreement
   - reachable activation completeness
   - reflected-scenario completeness
6. Preserve `trustedKernelAxioms := []`.
7. Mirror every new theorem hypothesis with a strict-gate or
   extractor-side contract where appropriate.

### Non-goals

- No abstract Kripke model repair for the exact-world converse:
  - `bridge.kripke.holds.abstract_implies_reflected` remains out of
    scope for this milestone.
- No full paper completeness:
  - `paper.sec5.completeness` is out of scope unless every intermediate
    runtime-completeness dependency genuinely lands.
- No confluence closure:
  - `paper.sec5.confluence` stays out of scope.
- No termination/decidability work:
  - `paper.sec5.termination`
  - `paper.sec5.decidability`
- No admission of `propext`, `Classical.choice`, or `Quot.sound`.
- No unrelated application/session/frontend/backend changes.

---

## 3. Baseline on `main`

Current audited state after milestone 6:

- status tally: `proved 33 / refuted 7 / blocked-by-bridge 11 /
  artifact-mismatch 4 / deferred 2 / underspecified 0`
- Lean-seeded proved rows: `32`
- proved rows with non-empty `axiomsUsed`: `0`

Rows directly in milestone-7 scope:

- `paper.sec5.soundness.derives_has_active_rule`
- `bridge.safek.no_permission_under_unresolved_reflected`
- `model.safek.integrity.no_permission_under_unresolved`
- `paper.sec5.provenance.inheritance_preserves_source`
- `paper.sec5.provenance.derivation_preserves_source`
- `bridge.rules.activation_reachable_completeness`
- `paper.sec5.completeness_reflected_scenarios`
- `bridge.grounded.accessible_agrees_with_edges`

Rows deliberately out of scope for milestone 7:

- `bridge.kripke.holds.abstract_implies_reflected`
- `paper.sec5.completeness`
- `paper.sec5.confluence`
- `paper.sec5.termination`
- `paper.sec5.decidability`

Load-bearing proved rows that milestone 7 builds on:

- `bridge.derives.witness_rule_head_matches_snapshot`
- `bridge.derives.witness_rule_body_satisfied_supported`
- `bridge.derives.witness_rule_active_in_world`
- `bridge.derives.support_composition`
- `paper.sec5.soundness.derives_has_active_rule_supported_fragment`
- `bridge.safek.doraita_body_witness_concludes_forbidden`
- `bridge.grounded.active_in_world_iff_preimage`
- `bridge.kripke.holds.reflected_implies_abstract`
- `bridge.kripke.holds.reflected_implies_abstract_inherited`

---

## 4. Phase 7A — Universal Derivation Semantics

### 4.1 Scope

Phase 7A promotes the universal paper derives-soundness row:

- `paper.sec5.soundness.derives_has_active_rule`

To do that honestly, it must close the remaining witness gap:

- no accepted in-scope derives row may depend on a placeholder
  `.absent` body witness

### 4.2 Required witness-boundary change

Milestone 6 allowed:

- supported-shape rows with concrete body witnesses
- all other accepted rows with `.absent`

Milestone 7A must choose one honest route:

1. **Exhaustive witness route** (recommended)
   - extend the reflected witness algebra so every accepted derives
     producer has a typed semantic witness constructor
   - strict gate rejects any accepted derives row whose producer lacks a
     covered constructor

2. **Fragment-tightening route**
   - explicitly shrink the accepted universal fragment so that rows
     lacking semantic witnesses route to `unsupported`
   - only then promote the universal row over the now-exhaustive
     accepted fragment

What is forbidden:

- keeping `.absent` on accepted rows while promoting the universal paper
  row
- treating "no current catalog row exercises this producer" as proof of
  universality

### 4.3 Theorem target

Primary target:

- `paper.sec5.soundness.derives_has_active_rule` → `proved`

Support rows may be added if needed, for example:

- a row asserting that every accepted derives producer is covered by a
  typed semantic witness family
- a row lifting universal typed body witnesses into abstract
  `BodySatisfied`

But the milestone must not hide behind support rows forever. The paper
row itself is in scope and is expected to move if 7A succeeds.

### 4.4 Acceptance gate for 7A

7A is complete only if:

1. every accepted derives row in the in-scope fragment has a semantic
   typed witness
2. strict mode rejects any row that would otherwise rely on `.absent`
3. `paper.sec5.soundness.derives_has_active_rule` is proved axiom-free

---

## 5. Phase 7B — Universal Safek Closure

### 5.1 Scope

Phase 7B promotes:

- `bridge.safek.no_permission_under_unresolved_reflected`
- `model.safek.integrity.no_permission_under_unresolved`

The milestone-6 extensional successor remains useful as a support row but
does not satisfy the universal claim.

### 5.2 Required witness surface

The universal safek rows require all of the following on the reflected
boundary:

1. a universal reflected derivation witness surface from 7A
2. a typed representation of the prohibited permitted-side outcome
3. a typed unresolved-safek witness at the same semantic locus
4. a bridge from those reflected witnesses into the abstract
   `SafekLayer` statement

If any one of these is absent, the universal safek rows stay blocked.

### 5.3 Honest promotion rule

7B may promote the universal safek rows only if it proves a theorem
stronger than "the current catalog has no bad pair."

The theorem must quantify over the accepted universal fragment and
explain why unresolved safek prevents the prohibited conclusion shape.

### 5.4 Acceptance gate for 7B

7B is complete only if both universal safek rows move to `proved`
axiom-free. Otherwise they remain blocked and the milestone is only
partially complete.

---

## 6. Phase 7C — Provenance Bridge

### 6.1 Scope

Phase 7C targets the surviving provenance rows:

- `paper.sec5.provenance.inheritance_preserves_source`
- `paper.sec5.provenance.derivation_preserves_source`

The retired composite provenance row stays retired.

### 6.2 Expected reflected boundary

This phase likely requires explicit reflected source-chain structure,
derived from:

- `makor`
- `madrega`
- rule witness IDs already reflected elsewhere
- inherited support structure for `holds_via`

The key design rule is the same as earlier milestones:

- if the provenance relation is nontrivial, model it explicitly at the
  reflected type boundary
- do not try to "recover" source-chain structure from ad hoc string
  matching inside theorem statements

### 6.3 Honest content

The phase must prove the repaired split theorem family, not reintroduce
the old composite:

- inheritance extends or preserves source structure in the reflected /
  abstract inheritance bridge
- derivation exposes a source-chain witness via the reflected rule /
  makor / madrega boundary

### 6.4 Acceptance gate for 7C

7C is complete only if both surviving provenance rows move to `proved`
axiom-free and the old composite provenance row remains retired.

---

## 7. Phase 7D — First Runtime-Completeness Layer

### 7.1 Scope

Phase 7D advances the runtime/solver side just one layer. It does **not**
promise full paper completeness.

Target rows:

- `bridge.grounded.accessible_agrees_with_edges`
- `bridge.rules.activation_reachable_completeness`
- `paper.sec5.completeness_reflected_scenarios`

### 7.2 Required content

This phase must do real correspondence work between:

- grounded accessibility output
- flat extracted worldgraph edges
- grounded `active_in_world`
- abstract reachable activation
- reflected scenario `holds` output
- abstract Kripke semantics on those scenarios

### 7.3 Honesty boundary

The phase may promote `paper.sec5.completeness_reflected_scenarios`
without promoting full `paper.sec5.completeness`.

That is the intended stopping point:

- scenario-level completeness first
- universal paper completeness later

What is forbidden:

- promoting `paper.sec5.completeness` from a scenario-only theorem
- conflating runtime-completeness with solver-order independence

### 7.4 Acceptance gate for 7D

7D is complete only if all three target rows move to `proved`
axiom-free. `paper.sec5.completeness` remains blocked unless this
milestone truly closes the remaining gap beyond the scoped target.

---

## 8. Ledger Delta Expected

### 8.1 Rows expected to move to `proved`

Required:

1. `paper.sec5.soundness.derives_has_active_rule`
2. `bridge.safek.no_permission_under_unresolved_reflected`
3. `model.safek.integrity.no_permission_under_unresolved`
4. `paper.sec5.provenance.inheritance_preserves_source`
5. `paper.sec5.provenance.derivation_preserves_source`
6. `bridge.grounded.accessible_agrees_with_edges`
7. `bridge.rules.activation_reachable_completeness`
8. `paper.sec5.completeness_reflected_scenarios`

Likely new support rows:

- universal derives-witness coverage over accepted producers
- provenance-support rows over reflected source chains
- runtime correspondence support rows between grounded and flat channels

### 8.2 Rows expected to remain blocked after milestone 7

- `bridge.kripke.holds.abstract_implies_reflected`
- `paper.sec5.completeness`
- `paper.sec5.confluence`

### 8.3 Rows expected to remain deferred after milestone 7

- `paper.sec5.termination`
- `paper.sec5.decidability`

### 8.4 Rows that must not be resurrected

These remain retired / refuted and must not come back as-is:

- `paper.sec5.soundness`
- `paper.sec5.provenance`
- `bridge.kripke.evaluator_agrees`
- `bridge.rules.activation_decidable`
- `model.provenance.three_layers_separation`

---

## 9. Zero-Axiom Contract and Proof Discipline

Milestone 7 reaffirms:

> `trustedKernelAxioms := []`

Every newly proved row must satisfy:

- `#print axioms <decl>` reports no axioms
- `lake exe MistaberAudit` reports zero proved rows with non-empty
  `axiomsUsed`

Proof-discipline rules carried forward:

1. no `simp_all` on structure equalities
2. no `.mk.injEq`
3. no wildcard arms on payload-carrying inductives
4. prefer direct `cases` / `rfl` / `subst` / structural induction
5. no raw-string semantic shortcuts when a reflected typed relation is
   required

Milestone-7-specific rule:

6. every theorem that depends on a runtime-side hypothesis must either:
   - prove that hypothesis in Lean from earlier bridge rows, or
   - name a Python strict-gate contract that enforces it on every
     accepted snapshot

No theorem may quietly depend on a live snapshot accident.

---

## 10. Acceptance Criteria

Milestone 7 is accepted only if all of the following hold:

1. Universal derivation witness coverage is honest:
   - no accepted in-scope derives row relies on placeholder `.absent`
2. `paper.sec5.soundness.derives_has_active_rule` is `proved`
3. `bridge.safek.no_permission_under_unresolved_reflected` is `proved`
4. `model.safek.integrity.no_permission_under_unresolved` is `proved`
5. `paper.sec5.provenance.inheritance_preserves_source` is `proved`
6. `paper.sec5.provenance.derivation_preserves_source` is `proved`
7. `bridge.grounded.accessible_agrees_with_edges` is `proved`
8. `bridge.rules.activation_reachable_completeness` is `proved`
9. `paper.sec5.completeness_reflected_scenarios` is `proved`
10. `paper.sec5.completeness` is **not** promoted unless its remaining
    gap is genuinely closed during this milestone
11. `paper.sec5.confluence` is not promoted on runtime-completeness
    work alone
12. every newly proved row is axiom-free
13. every new theorem hypothesis is mirrored by a strict-gate or
    extractor contract where needed
14. `lake build` is clean
15. `lake exe MistaberAudit` is clean and reports zero non-empty
    `axiomsUsed`
16. `python3 -m tools.lean_audit.generate_report --strict` is clean
17. `python3 -m pytest tools/lean_audit/tests -q` is green

---

## 11. Risks and Open Questions

### 11.1 Derives producer discovery may widen the work

The current catalog is still narrow compared with the full ontology. A
universal derivation milestone may discover producer families not yet
represented in the current typed witness algebra.

### 11.2 Provenance shape may need a new reflected schema

If the repo's source-chain information is not already captured in a
stable normalized form, milestone 7C may need a new reflected schema
layer rather than a small theorem patch.

### 11.3 Runtime completeness may require a correspondence corpus

Some completeness rows may be easier to justify via a well-specified
reference corpus than via a full Lean model of clingo's stratified
fixpoint. If that route is taken, the scope note must be explicit.

### 11.4 Milestone 7 must not smuggle in the Kripke model repair

If work on runtime completeness starts depending on the exact-world
Kripke converse, that is a signal to stop and defer that dependency to
milestone 8 rather than quietly mutating scope.

---

## 12. Downstream Milestones

If milestone 7 lands as specified, the remaining roadmap becomes much
cleaner:

- **Milestone 8** — abstract Kripke model repair and exact-world converse
- **Milestone 9** — remaining runtime completeness / solver correspondence
- **Milestone 10** — confluence and whole-paper theorem rewrite
- **Milestone 11** — reflection fidelity / artifact-mismatch elimination
- **Milestone 12** — complexity metatheory
- **Milestone 13** — final paper/codebase reconciliation and audit freeze
