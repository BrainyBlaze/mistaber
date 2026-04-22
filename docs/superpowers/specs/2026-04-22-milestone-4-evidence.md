# Milestone 4 Evidence: Typed Reflected Semantics Bridge

**Status:** Recorded on `main` at commit `34f56b1` (2026-04-22).

**Purpose:** Freeze the evidence for milestone 4 as actually landed, separate from the milestone-4 design
spec. This document answers four questions:

1. what shipped,
2. what the audit says is now proved / refuted / blocked,
3. which claims were repaired rather than silently weakened,
4. and what concrete blockers remain for milestone 5.

This is an evidence document, not a new design.

---

## 1. Scope Landed

Milestone 4 delivered four sequential phases:

1. **Phase A** — typed scenario atom normalization on the Python side, with
   count-preservation metadata and witness-rule joining for `derives`
2. **Phase B** — typed reflected Lean schema and loader wiring
3. **Phase C** — abstract Kripke repair for direct `endorsed` support plus
   soundness-row split
4. **Phases D/E/F** — honest Kripke rebaseline under the zero-axiom policy,
   `derives` witness-rule scope theorem, and final ledger sweep

The landed commit sequence on `main` is:

- `a06d1fe` — milestone 4 phase A
- `53c0da7` — milestone 4 phase B
- `07a2281` — milestone 4 phase C
- `34f56b1` — milestone 4 phases D/E/F

---

## 2. Gate Evidence

The milestone-4 landing was accepted with all project gates green:

- `cd lean && lake build`
- `cd lean && lake exe MistaberAudit`
- `python3 -m tools.lean_audit.generate_report --strict`
- `python3 -m pytest tools/lean_audit/tests -q`

Recorded outcomes at the landing point:

- Lean build: `22` jobs green
- Lean audit: `30` rows, `21` Lean-seeded proved rows, `0` proved rows with non-empty `axioms_used`
- Strict consolidator tally:
  - `22` proved
  - `6` refuted
  - `14` blocked-by-bridge
  - `3` artifact-mismatch
  - `4` deferred
  - `0` underspecified
- Python regression suite: `67/67` passing

The corresponding audit report on disk is [lean/audit/report.md](/home/dev/projects/mistaber/lean/audit/report.md).

---

## 3. Snapshot Evidence

The milestone-4 snapshot confirms that the typed normalization boundary is working on the pinned catalog
rather than on hand-built examples.

Top-level snapshot counts:

- `worlds = 9`
- `edges = 9`
- `rules = 0`
- `scopes = 0`
- `overrides = 0`
- `makor = 154`
- `madrega = 31`
- `safek_cases = 0`
- `unsupported = 60`
- `scenarios = 7`
- `level_assignment = 9`

Scenario normalization aggregate:

- `holds`: `raw=565`, `typed=565`, `unsupported=0`
- `holds_via`: `raw=613`, `typed=613`, `unsupported=0`
- `derives`: `raw=0`, `typed=0`, `unsupported=0`
- `safek`: `raw=0`, `typed=0`, `unsupported=0`

What this means:

- the typed scenario normalizer is exact on the current pinned catalog for `holds` and `holds_via`
- no scenario atom was silently lost
- the current catalog still does **not** exercise `derives` or `safek` extensionally

That last point is a real milestone-5 input, not a failure of milestone 4.

---

## 4. What Moved

### 4.1 New or upgraded `proved` rows attributable to milestone 4

- `paper.sec5.soundness.holds_traces_to_assertion_or_endorsement`
- `bridge.derives.witness_rule_scoped_in_snapshot`

Both rows are axiom-free.

### 4.2 Rows retired or refuted during milestone 4

- `bridge.kripke.evaluator_agrees`
- `paper.sec5.soundness.holds_traces_to_assertion`

These were not "failed proofs". They were retired because their statements were no longer the honest shape after
the milestone-4 repairs:

- the Kripke bridge had to be split into directional rows
- the old assertion-only soundness theorem became too narrow once `endorsed` was made explicit in the abstract
  `holds` judgment

### 4.3 Rows that remained blocked honestly

The highest-value blocked rows after milestone 4 are:

- `bridge.kripke.holds.reflected_implies_abstract`
- `bridge.kripke.holds.abstract_implies_reflected`
- `paper.sec5.soundness_reflected_scenarios`
- `paper.sec5.soundness.derives_has_active_rule`
- `bridge.safek.no_permission_under_unresolved_reflected`
- `paper.sec5.completeness`
- `paper.sec5.completeness_reflected_scenarios`
- `paper.sec5.confluence`
- provenance bridge rows

These are blocked for principled reasons, not because the audit plumbing is incomplete.

---

## 5. Main Technical Findings

### 5.1 `endorsed` was a real semantic gap

Milestone 4 established that `holds_via(endorsed, ...)` is not a cosmetic runtime tag.
In the ontology it is a direct local support, not an inherited case.

That forced an abstract-theory repair:

- `Mistaber.Model.KripkeLayer.holds` needed an `endorsed` constructor
- the old `holds_traces_to_assertion` statement was no longer honest
- the proved replacement became
  `paper.sec5.soundness.holds_traces_to_assertion_or_endorsement`

This is a genuine paper-level correction.

### 5.2 The typed scenario boundary works

Milestone 4 closed the "raw strings only" gap for scenario atoms:

- Python now emits typed `holds`, `holds_via`, `derives`, and `safek` rows
- Lean now decodes the typed scenario arrays directly
- the strict gate enforces `typed + unsupported = raw` per scenario and per predicate class
- accepted `derives` rows must carry `witness_rule`

This means the reflected scenario surface is no longer narrative. It is audited data.

### 5.3 The Kripke bridge blocker is structural, not rhetorical

The direct-origin Kripke bridge theorem was implemented in Lean and compiles, but remains
`blocked-by-bridge` under the current rules because `#print axioms` reports `[propext]`.

The blocker is structural:

- `propTermOf` depends on `RPropTerm.canonicalRepr`
- `canonicalRepr` uses Lean core `String` operations
- that transitively pulls `propext`
- the theorem statement itself mentions `propTermOf`

So milestone 4 did **not** fail to prove the row because of a bad proof.
It proved that the current abstract `PropTerm` representation is incompatible with the repo's hard zero-axiom
contract for this bridge.

### 5.4 The `derives` theorem only partially moved

Milestone 4 proved the narrow support row:

- `bridge.derives.witness_rule_scoped_in_snapshot`

It did **not** prove the composite paper row:

- `paper.sec5.soundness.derives_has_active_rule`

The landing was intentionally narrower because:

- rule heads are not yet reflected in the snapshot
- body-satisfaction evidence is not yet reflected either
- the current catalog emits zero `derives` atoms

This is honest progress, not overclaiming.

---

## 6. Final Status Tally

Final milestone-4 tally from the audit report:

- `proved = 22`
- `refuted = 6`
- `underspecified = 0`
- `artifact-mismatch = 3`
- `blocked-by-bridge = 14`
- `deferred = 4`
- `total = 49`

The `proved` rows are:

- `model.worldGraph.reachable.transitive`
- `model.worldGraph.acyclic_for_supported_fragment`
- `model.worldGraph.acyclic_of_level_witness`
- `model.worldGraph.reachable_level_monotone`
- `model.kripke.holds.reflexivity_at_asserting_world`
- `model.kripke.holds.inheritance_monotone`
- `model.rules.activation.disjoint_from_holds`
- `model.derives.distinct_from_holds`
- `paper.sec5.soundness.holds_traces_to_assertion_or_endorsement`
- `bridge.derives.witness_rule_scoped_in_snapshot`
- `model.provenance.rule_source_completeness_decidable`
- `bridge.worldgraph.acyclic_at_snapshot`
- `bridge.worldgraph.descent_holds_imp`
- `bridge.worldgraph.bounded_by_snapshot`
- `model.rules.pointwise_implies_reachable_activation`
- `bridge.rules.activation_pointwise_implies_reflected`
- `bridge.rules.activation_reflected_implies_pointwise`
- `bridge.scenarios.every_ok_scenario_status_ok`
- `bridge.grounded.accessible_lift_definitional`
- `bridge.grounded.active_in_world_iff_preimage`
- `bridge.grounded.unavailable_acknowledged`
- `artifact.worlds.madrega_facts_extracted`

The most important non-proved rows for future work are listed in §4.3.

---

## 7. Residual Open Questions

Milestone 4 left one governance question open on purpose:

1. **Do we preserve the hard zero-axiom contract and redesign `PropTerm` off `String`?**
2. **Or do we admit `propext` into the trusted kernel set for proved rows?**

Milestone 4 did **not** answer that question implicitly. It documented it in both the ledger and the spec and kept
the Kripke bridge blocked.

There is also one small audit-hygiene inconsistency carried forward from before milestone 4:

- `artifact.worlds.madrega_facts_extracted` is `proved` with empty `formal_target`

That row behaves more like an executable-check row than a Lean theorem row. It does not invalidate the audit,
but it should eventually be aligned with the newer deferred executable-check vocabulary.

---

## 8. Conclusion

Milestone 4 succeeded.

It did **not** fully prove the paper or the codebase end-to-end. What it did do is more important:

- it made the scenario reflection layer typed and audited,
- repaired the abstract Kripke model where the repo semantics required it,
- exposed the `PropTerm`/`String`/`propext` blocker honestly,
- and left the remaining blocked rows concentrated in a small, well-defined bridge frontier.

That frontier is the input to milestone 5.
