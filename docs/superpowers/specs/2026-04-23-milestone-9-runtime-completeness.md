# Milestone 9: Runtime Completeness and Solver Correspondence

**Status:** Draft for review

**Depends on:** milestone 8 closeout on `main`
- Evidence: [2026-04-23-milestone-8-evidence.md](./2026-04-23-milestone-8-evidence.md)
- Prior umbrella spec: [2026-04-23-milestone-8-kripke-model-repair-and-exact-converse.md](./2026-04-23-milestone-8-kripke-model-repair-and-exact-converse.md)

**Purpose:** prove the runtime/grounded layer is complete enough to close the
remaining completeness-side blocker after milestone 8, with the real
`mistaber analyze` / `MistaberEngine.analyze` / `clingo` execution path as the
theorem subject rather than a hand-picked extensional shadow.

This milestone follows the roadmap in [lean/README.md](../../../lean/README.md):

- milestone 9 owns runtime completeness and solver correspondence
- milestone 10 keeps `paper.sec5.confluence`
- milestone 11 keeps reflection-fidelity / artifact-mismatch elimination
- milestone 12 keeps `termination` / `decidability`

M9 may touch adjacent runtime code, ontology, extractor, or paper wording if a
real mismatch is found, but it does not absorb M10/M11 as a grab-bag umbrella.

---

## 1. Problem

### 1.1 Post-milestone-8, the main semantic blocker is no longer the Kripke model

Milestone 8 repaired the abstract Kripke defect by strengthening
`KripkeLayer.holds.inherited` with endorsement membership and then promoted:

- `bridge.kripke.holds.abstract_implies_reflected`
- `paper.sec5.completeness_reflected_scenarios.abstract_implies_reflected`

So the older model-side reason for blocking completeness is gone.

### 1.2 The remaining gap is runtime completeness / solver correspondence

The still-blocked paper row:

- `paper.sec5.completeness`

now names a runtime-side blocker in the ledger:

- `bridge.rules.activation_reachable_universal_converse`

That row is the missing converse to the already-proved extensional direction:

- `bridge.rules.activation_reachable_completeness`

Today the audit proves:

- grounded `active_in_world` atoms imply abstract reachable activation

What it does **not** yet prove is:

- every abstract reachable-activation witness is realized by the emitted
  runtime/grounded layer

That is the exact completeness-side gap left after M8.

### 1.3 M9 must target the real runtime path, not a synthetic surrogate

The relevant execution boundary is the project’s actual analysis path:

- CLI: `mistaber analyze`
- engine: `MistaberEngine.analyze(...)`
- runtime solver path in [mistaber/engine/engine.py](/home/dev/projects/mistaber/mistaber/engine/engine.py)
- grounded extraction in
  [tools/lean_audit/clingo_ground.py](/home/dev/projects/mistaber/tools/lean_audit/clingo_ground.py),
  [tools/lean_audit/scenario_ground.py](/home/dev/projects/mistaber/tools/lean_audit/scenario_ground.py),
  and
  [tools/lean_audit/extract_snapshot.py](/home/dev/projects/mistaber/tools/lean_audit/extract_snapshot.py)

M9 is therefore not just "prove an ASP-style abstract model." It must justify
the current runtime pipeline strongly enough that the universal converse row and
the paper completeness row can move honestly.

### 1.4 M9 is not the milestone for confluence or artifact-mismatch cleanup

The remaining non-runtime blocked/artifact rows stay assigned where the roadmap
puts them:

- `paper.sec5.confluence` → milestone 10
- `paper.sec5.provenance.inheritance_preserves_rule_source_chain` → milestone 11
- `paper.sec5.provenance.derivation_source_chain_complete` → milestone 11
- `bridge.scenarios.typed_atoms_roundtrip_faithful` → milestone 11
- `artifact.kripke_rules.rule_shape_not_fact` → milestone 11
- `artifact.priorities.scope_override_not_ground` → milestone 11
- `artifact.safek.rule_shape_not_fact` → milestone 11

M9 may touch one of these only if it turns out to be a strict prerequisite for
runtime completeness. If that happens, the spec/ledger must call it out
explicitly as an exception, not silently absorb milestone 10 or 11.

---

## 2. Goals and non-goals

### Goals

1. Pin the exact runtime/solver contract that M9 is proving:
   - `clingo` version/config
   - engine path
   - analyzed file set
   - compatibility shims that matter semantically
2. Prove `bridge.rules.activation_reachable_universal_converse` honestly.
3. Promote `paper.sec5.completeness` honestly.
4. Surface and fix any real runtime/ontology/extractor/paper mismatch that
   blocks those promotions.
5. Preserve `trustedKernelAxioms := []`.

### Non-goals

- No promotion of `paper.sec5.confluence`
- No provenance/source-chain completeness closure
- No broad artifact-mismatch elimination
- No `termination` / `decidability`
- No silent theorem weakening from universal to scenario-only or extensional

---

## 3. Baseline on `main`

Current audited state after milestone 8:

- status tally: `proved 43 / refuted 7 / blocked-by-bridge 5 / artifact-mismatch 4 / deferred 2 / underspecified 0`
- Lean-seeded proved rows: `42`
- proved rows with non-empty `axiomsUsed`: `0`

Rows directly in M9 scope:

- `bridge.rules.activation_reachable_universal_converse`
- `paper.sec5.completeness`

Rows that M9 builds on directly:

- `bridge.rules.activation_reachable_completeness`
- `bridge.grounded.active_in_world_iff_preimage`
- `bridge.grounded.accessible_agrees_with_edges`
- `paper.sec5.completeness_reflected_scenarios`
- `paper.sec5.completeness_reflected_scenarios.abstract_implies_reflected`
- `bridge.kripke.holds.reflected_implies_abstract`
- `bridge.kripke.holds.abstract_implies_reflected`

Rows explicitly out of scope except as prerequisite exceptions:

- `paper.sec5.confluence`
- `paper.sec5.provenance.inheritance_preserves_rule_source_chain`
- `paper.sec5.provenance.derivation_source_chain_complete`
- `bridge.scenarios.typed_atoms_roundtrip_faithful`
- `artifact.kripke_rules.rule_shape_not_fact`
- `artifact.priorities.scope_override_not_ground`
- `artifact.safek.rule_shape_not_fact`
- `paper.sec5.termination`
- `paper.sec5.decidability`

---

## 4. Design decisions

### 4.1 Use program-semantics + runtime correspondence, not black-box execution

M9 rejects a purely black-box posture where current `clingo` output is treated
as authoritative and Lean merely mirrors it. The milestone will:

1. define the intended runtime semantics of the current program on `main`
2. prove correspondence from the actual runtime pipeline to that semantics
3. use that to close the universal converse and paper completeness

This keeps the milestone capable of exposing bugs instead of just blessing the
current behavior.

### 4.2 Pin the real runtime contract

The theorem target is the actual analysis pipeline on `main`, not an abstract
"some ASP solver" interface.

The pinned runtime contract includes:

- `mistaber analyze`
- `MistaberEngine.analyze`
- the exact `clingo` invocation/config used by the engine path
- the engine/compiler/runtime modules loaded into the control
- any compatibility shims that can affect emitted atoms

Executable drift checks across nearby versions are allowed, but the proof target
is the pinned runtime first.

### 4.3 Runtime bugs are in scope

If runtime completeness fails because current solver/extraction/ontology
behavior is wrong, M9 is allowed to change:

- runtime engine code
- ontology/rule code
- extractor/normalizer/audit code
- paper wording, if the paper is the stale layer

What M9 may **not** do is "solve" the issue by shrinking to a new supported
fragment or by moving the remaining runtime blocker into M10/M11.

### 4.4 No new strict gate unless there is a genuinely new runtime hypothesis

M9 follows the same rule as milestones 7 and 8:

- if a theorem depends on a runtime hypothesis that is not constructor-level or
  definitional in Lean, strict mode must mirror it
- if a fact is already structural in the rebuilt layer, do not invent a Python
  gate just to look thorough

### 4.5 M9 does not rewrite the roadmap

This spec intentionally keeps the post-M8 roadmap structure:

- M9 closes runtime completeness
- M10 handles confluence and whole-paper theorem repair
- M11 handles reflection fidelity and artifact-mismatch elimination

If a prerequisite exception forces one M10/M11 row to move during M9, the spec,
ledger, and closeout evidence must say so explicitly.

---

## 5. Phase structure

### 5A. Runtime inventory and solver semantics boundary

Purpose:

- freeze the exact runtime path M9 is proving
- identify the completeness-critical predicate/kernel
- find any existing mismatch before theorem promotion starts

Required outputs:

- inventory of the real execution surface in the engine/CLI/audit pipeline
- pinned `clingo` version/config and relevant compatibility shims
- exact list of completeness-critical predicate channels
- one explicit runtime-semantics statement for the current program on `main`

Hard rule:

- if 5A finds a real mismatch between intended semantics and current runtime
  behavior, M9 fixes it in-scope
- 5A may not answer by carving out a smaller fragment

### 5B. Universal converse and solver correspondence

Purpose:

- close the universal runtime converse honestly
- prove the runtime layer is complete, not just extensional

Required theorem outcome:

- `bridge.rules.activation_reachable_universal_converse` → `proved`

Allowed support rows:

- yes, if genuinely needed to bridge runtime-emitted atoms to the abstract
  `RuleLayer.activeInWorld` / `KripkeLayer.holds` side at whole-snapshot scope
- no, if they merely restate an already-proved extensional/scenario theorem

Not allowed:

- replacing the universal converse with a new extensional row
- downgrading to scenario-level closure
- proving a theorem about a hand-picked subprogram without an explicit
  milestone rescope

### 5C. Paper completeness promotion and closeout

Purpose:

- compose the runtime converse/correspondence work into the paper row
- leave the repo in a state where runtime completeness is no longer the blocker

Required outcome:

- `paper.sec5.completeness` → `proved`

Required hygiene:

- `paper.sec5.completeness.repair_note` must be rewritten to remove stale
  runtime-gap language
- if M9 uncovers that full paper completeness still depends on a narrower,
  already-roadmapped theorem-family outside runtime completeness, the milestone
  must stop and say so explicitly rather than silently promoting a weaker row

---

## 6. Expected ledger delta

Starting state:

- `43 proved / 7 refuted / 5 blocked / 4 artifact / 2 deferred`

Expected minimum honest M9 close:

- `45 proved / 7 refuted / 3 blocked / 4 artifact / 2 deferred`

Rows expected to move:

- `bridge.rules.activation_reachable_universal_converse` → `proved`
- `paper.sec5.completeness` → `proved`

Rows expected to remain blocked after M9:

- `paper.sec5.confluence`
- `paper.sec5.provenance.inheritance_preserves_rule_source_chain`
- `paper.sec5.provenance.derivation_source_chain_complete`

Rows expected to remain artifact-mismatch after M9:

- `bridge.scenarios.typed_atoms_roundtrip_faithful`
- `artifact.kripke_rules.rule_shape_not_fact`
- `artifact.priorities.scope_override_not_ground`
- `artifact.safek.rule_shape_not_fact`

Any change to those blocked/artifact expectations must be treated as an
explicit prerequisite exception, not milestone drift.

---

## 7. Zero-axiom contract and proof discipline

M9 preserves the current policy unchanged:

- `trustedKernelAxioms := []`
- every newly proved row must have empty `axiomsUsed`

Carry-forward proof discipline:

- avoid `simp_all` and structure-injectivity paths that pull `propext`
- avoid `.mk.injEq`
- prefer direct `cases`, `rfl`, `subst`, explicit helper lemmas, and
  list-induction / explicit-arm proofs where needed

Additional M9 rule:

- executable checks may witness or pin runtime behavior, but they may not become
  the theorem itself

---

## 8. Acceptance criteria

M9 is complete only if all of these are true:

1. `bridge.rules.activation_reachable_universal_converse` is `proved`
2. `paper.sec5.completeness` is `proved`
3. no newly proved row has non-empty `axiomsUsed`
4. the runtime subject is explicitly pinned:
   - `clingo` version/config
   - analyzed file set / engine path
   - compatibility shims if semantically relevant
5. if M9 finds a runtime/ontology mismatch, it is fixed in-code or repaired
   explicitly in the paper/ledger
6. no theorem is silently weakened from universal to scenario/extensional form
7. no M10/M11 work is absorbed without being explicitly declared as a
   prerequisite exception
8. `lake build` passes
9. `lake exe MistaberAudit` passes
10. `python3 -m tools.lean_audit.generate_report --strict` passes
11. `pytest tools/lean_audit/tests -q` passes

---

## 9. Risks and open questions

### 9.1 The main risk is a real runtime/semantics mismatch

M9 may discover that current `clingo` emission, extraction, or ontology layering
does not actually realize the repaired semantics at universal scope.

That is not a reason to weaken the milestone. It is the thing the milestone is
supposed to detect.

### 9.2 The strongest remaining ambiguity is the exact solver-correctness layer

The open converse row already names "clingo completeness" as the missing gap.
M9 will need to decide how much of that correspondence lives as:

- Lean-level semantic/correspondence theorems
- runtime-side executable checks/regressions
- pinned-engine assumptions recorded as part of the trusted runtime boundary

The milestone may use executable evidence, but the promoted rows still need real
semantic theorem targets.

### 9.3 If a prerequisite exception appears, it must be explicit

The most likely exception class is an M11-owned artifact/fidelity issue that
turns out to be load-bearing for the runtime converse.

If that happens, M9 may touch it, but the spec/plan/evidence must call it out
as:

- prerequisite exception
- exact row(s) touched
- why the roadmap boundary was insufficient in practice

No silent spillover.
