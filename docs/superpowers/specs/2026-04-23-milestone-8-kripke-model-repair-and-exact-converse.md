# Milestone 8: Kripke Model Repair and Exact Converse

**Status:** Landed on `main` (2026-04-23). All 13 acceptance criteria met; zero-axiom contract preserved. Evidence: [2026-04-23-milestone-8-evidence.md](./2026-04-23-milestone-8-evidence.md).

**Depends on:** milestone 7 closeout on `main`
- Evidence: [2026-04-23-milestone-7-evidence.md](./2026-04-23-milestone-7-evidence.md)
- Prior umbrella spec: [2026-04-23-milestone-7-universal-semantics-provenance-and-first-runtime-completeness-layer.md](./2026-04-23-milestone-7-universal-semantics-provenance-and-first-runtime-completeness-layer.md)

**Purpose:** repair the abstract Kripke model so inherited `holds` witnesses are tied to real
endorsement membership, then use that repaired model to promote the exact converse bridge
`bridge.kripke.holds.abstract_implies_reflected` honestly and assess what completeness-side bridge
work becomes reachable without crossing into runtime-completeness or confluence scope.

This is intentionally a narrow, deep milestone. It is not an umbrella for the remaining blocked
rows. It targets the oldest-standing architectural debt left after milestone 7 and nothing broader.

---

## 1. Problem

### 1.1 The oldest remaining semantic blocker is the free-floating endorsement in `holds.inherited`

The current blocked row
`bridge.kripke.holds.abstract_implies_reflected` has a precise diagnosis in
`lean/claims/ledger.yaml`:

- `Mistaber.Model.KripkeLayer.holds.inherited` takes `(e : AccEdge) (end_ : Endorsement)`
- it requires `e ∈ layer.graph.edges`
- it does **not** require `end_ ∈ layer.endorsements`

That means the inherited branch of an induction on abstract `holds` may carry an endorsement
record that never came from the reconstructed reflected layer. The converse bridge cannot invert
that witness back to a typed `holds_via` row at the exact world, because the endorsement is
free-floating.

This is no longer a String / `propext` problem. Milestone 5 removed that blocker. The remaining
obstruction is the abstract model itself.

### 1.2 This is the highest-leverage remaining debt because it blocks the exact converse cleanly

Milestone 6 already proved the honest weaker fallback:

- `bridge.kripke.holds.abstract_implies_reflected_ancestor`

That row shows the converse is not hopeless. It also makes the remaining gap precise:

- the model currently supports a reachable-ancestor witness,
- it does not support exact-world inversion for inherited `holds`.

Repairing the constructor membership requirement is therefore the shortest path from the current
weakened converse to the intended exact converse.

### 1.3 The same repair sits on the critical path for completeness-side work

Two paper-level rows remain blocked after milestone 7:

- `paper.sec5.completeness`
- `paper.sec5.confluence`

Milestone 7 deliberately did **not** touch them because running completeness over the weakened
Kripke model would either:

- silently weaken the claim again, or
- get stuck on the same free-floating endorsement problem.

Milestone 8 does not promise to close those paper rows. But it is the milestone that must land
before any honest exact-converse or completeness-side promotion can happen.

### 1.4 The milestone-7 honest-split siblings are not milestone-8 work

Three blocked rows added in milestone 7 stay explicitly out of scope here:

- `paper.sec5.provenance.inheritance_preserves_rule_source_chain`
- `paper.sec5.provenance.derivation_source_chain_complete`
- `bridge.rules.activation_reachable_universal_converse`

They belong to later milestones:

- reflection-fidelity / attribution work,
- ontology/source-chain completeness work,
- runtime/clingo correctness work.

Milestone 8 must not absorb them opportunistically just because they are blocked.

### 1.5 The cascade size is real and currently only partially known

`KripkeLayer.holds` is the central semantic judgment for the Kripke side of the model. Tightening
one constructor will cascade through:

- `lean/Mistaber/Model/Kripke.lean`
- `lean/Mistaber/Bridge/Kripke.lean`
- `lean/Mistaber/Bridge/Scenarios.lean`
- `lean/Audit.lean`

Those are the direct Lean consumers visible on `main` today. The spec treats inventory as phase
`8A.0`, not as incidental exploration, because a central-constructor change can easily outrun the
original estimate if hidden consumers or proof-shape assumptions appear mid-flight.

---

## 2. Goals and non-goals

### Goals

1. Strengthen `Mistaber.Model.KripkeLayer.holds.inherited` so inherited abstract `holds` witnesses
   are tied to real endorsement membership.
2. Re-verify every direct downstream consumer of the `holds` judgment under the strengthened
   constructor, preserving the zero-axiom posture.
3. Promote `bridge.kripke.holds.abstract_implies_reflected` to `proved` if the model repair is
   sufficient.
4. Assess and, if honest, promote the scenario-level abstract→reflected converse as a new sibling
   row rather than silently reusing milestone 7's reflected→abstract row.
5. Leave the repo in a state where completeness-side work is blocked only on the remaining
   runtime/correspondence obligations, not on the Kripke model defect.

### Non-goals

- No runtime completeness closure:
  - `bridge.rules.activation_reachable_universal_converse` stays out of scope.
- No provenance/attribution closure:
  - `paper.sec5.provenance.inheritance_preserves_rule_source_chain`
  - `paper.sec5.provenance.derivation_source_chain_complete`
- No confluence closure:
  - `paper.sec5.confluence` stays blocked.
- No full paper completeness promotion by default:
  - `paper.sec5.completeness` stays blocked unless every remaining blocker after the Kripke repair
    is explicitly discharged in this milestone, which is not the planned outcome.
- No kernel-policy relaxation:
  - `trustedKernelAxioms := []` remains unchanged.
- No unrelated frontend/backend/session/API work.

---

## 3. Baseline on `main`

Current audited state after milestone 7:

- status tally: `proved 41 / refuted 7 / blocked-by-bridge 6 / artifact-mismatch 4 / deferred 2 /
  underspecified 0`
- Lean-seeded proved rows: `40`
- proved rows with non-empty `axiomsUsed`: `0`

Rows directly relevant to milestone 8:

- `bridge.kripke.holds.abstract_implies_reflected` — blocked
- `bridge.kripke.holds.abstract_implies_reflected_ancestor` — proved
- `paper.sec5.completeness_reflected_scenarios` — proved, but only in the reflected→abstract
  direction after the M7 honest rewrite
- `paper.sec5.completeness` — blocked
- `paper.sec5.confluence` — blocked

Rows deliberately not touched in milestone 8:

- `paper.sec5.provenance.inheritance_preserves_rule_source_chain`
- `paper.sec5.provenance.derivation_source_chain_complete`
- `bridge.rules.activation_reachable_universal_converse`

Direct Lean files currently coupled to the Kripke `holds` constructor:

Per
`grep -rn "holds\\.inherited\\|KripkeLayer\\.holds" lean/ --include='*.lean'`
on commit `133fb42`, followed by de-dup to concrete `.lean` file paths
and exclusion of non-implementation docs/ledger files, the current
direct Lean surface is:

- `lean/Mistaber/Model/Kripke.lean`
- `lean/Mistaber/Bridge/Kripke.lean`
- `lean/Mistaber/Bridge/Scenarios.lean`
- `lean/Audit.lean`

This four-file direct surface is smaller than a repo-wide semantic migration, but large enough that
the milestone must budget the cascade explicitly.

---

## 4. Design decisions

### 4.1 Repair the model at the constructor, not in downstream wrappers

Milestone 8 chooses the direct repair:

- strengthen `KripkeLayer.holds.inherited` to require `end_ ∈ layer.endorsements`

Rejected alternatives:

1. Keep the constructor weak and compensate in converse theorems.
   - Rejected because it leaves the abstract model semantically looser than the reflected layer,
     which is the exact mismatch the ledger already diagnosed.

2. Add a parallel "tight inherited" predicate and bridge to the existing one.
   - Rejected because it would duplicate the Kripke semantics just to avoid touching the central
     inductive, increasing surface area while preserving the model defect.

The constructor must be fixed where the semantic hole actually is.

### 4.2 Treat the cascade as part of the milestone, not fallout

The strengthened constructor will invalidate some existing proofs or make previously-ignored
membership hypotheses load-bearing. That is expected.

Examples already visible on `main`:

- `holds_inherited_mono` already accepts `hend : end_ ∈ layer.endorsements`, but the proof comments
  note the membership is "currently unused"
- `reflected_implies_abstract_inherited` explicitly constructs an endorsement membership proof for
  the reflected→abstract direction
- `abstract_implies_reflected_ancestor` performs induction on `KripkeLayer.holds`

Milestone 8 therefore budgets full re-verification of downstream consumers, not only the converse
row.

### 4.3 Do not silently reuse milestone-7 completeness rows for the opposite direction

Milestone 7 already repurposed:

- `paper.sec5.completeness_reflected_scenarios`

to the reflected→abstract direction, with explicit ledger/source-form repair. Milestone 8 must not
reverse that or overload it with the opposite meaning.

If the exact converse composes at scenario level, milestone 8 will add a new sibling row, for
example:

- `paper.sec5.completeness_reflected_scenarios.abstract_implies_reflected`

rather than mutating the milestone-7 row again.

### 4.4 The ancestor-form converse stays as a proved helper unless explicitly retired

`bridge.kripke.holds.abstract_implies_reflected_ancestor` should remain proved through milestone 8
unless it becomes actively misleading after the exact converse lands.

Default policy:

- keep it as a weaker helper theorem even if the stronger converse is promoted

Reason:

- it is already proved honestly,
- it may remain useful as an induction helper or fallback statement,
- retiring it is ledger churn with no semantic gain unless it becomes duplicative enough to confuse
  future milestones.

### 4.5 Zero-axiom contract is a hard boundary, not a stretch goal

Milestone 8 carries forward the same proof discipline as milestones 5 to 7:

- no `simp_all` if it drags in structure-extensionality helpers
- no `.mk.injEq`
- no wildcard match arms on payload-carrying inductives when they trigger kernel-axiom leakage
- prefer direct `cases`, `rfl`, `subst`, explicit helper lemmas, and list-induction proofs

The central model repair is not authorization to relax the axiom policy.

### 4.6 No new runtime hypothesis is expected from the constructor repair

The strengthened membership requirement

- `end_ ∈ layer.endorsements`

is not, by itself, a new runtime/extractor hypothesis. On the reflected
lifted layer `kripkeOfScenario s sc`, the endorsements list is built
structurally from `holds_via` via `endorsementsOfHoldsVia`, so the new
membership witness should be discharged inside Lean by construction.

Default expectation for milestone 8:

- no new Python strict gate is introduced for constructor-level
  endorsement membership,
- because this is not a new snapshot invariant but a repaired abstract
  constructor contract on the Lean side.

If implementation discovers a genuinely new snapshot-side hypothesis
instead, that is a scope change and must be surfaced explicitly before
adding a new strict gate.

---

## 5. Phase structure

## 5A. Phase 8A — Model repair and cascade inventory

### 5A.1 Scope

Phase 8A repairs the abstract Kripke model and revalidates the direct consumer surface.

Deliverables:

1. an explicit inventory of every direct consumer of `KripkeLayer.holds.inherited`
2. the strengthened constructor
3. repaired downstream proofs
4. a post-repair audit showing that existing proved rows remain axiom-free

Scope guardrail during 8A:

- do **not** touch `lean/Mistaber/Bridge/Grounded.lean` runtime
  theorems,
- do **not** touch `lean/Mistaber/Bridge/Rules.lean` reachable-
  completeness work,
- do **not** touch
  `bridge.rules.activation_reachable_universal_converse`,
- do **not** touch `paper.sec5.completeness`,
- do **not** touch `paper.sec5.confluence`.

Those are milestone 9 / 10 territory. Phase 8A is model repair plus
Kripke-consumer cascade only.

### 5A.2 Task 8A.0 — Inventory before edits

Before touching the model, gather an explicit inventory of:

- theorem declarations that invoke `KripkeLayer.holds.inherited`
- inductions over `KripkeLayer.holds`
- helpers that currently rely on the constructor being free-floating
- ledger rows whose formal targets sit in files touched by the change

The inventory must be re-runnable and reviewable. Run at minimum:

```bash
grep -rn "\.inherited\b" lean/ --include='*.lean'
grep -rn "induction.*holds\|holds\.inherited" lean/ --include='*.lean'
grep -n "formal_target:" lean/claims/ledger.yaml
```

Then produce a file-by-file index of ledger rows whose `formal_target`
lands in the four direct-consumer files named in §3.

Minimum expected inventory surface on `main`:

- `lean/Mistaber/Model/Kripke.lean`
- `lean/Mistaber/Bridge/Kripke.lean`
- `lean/Mistaber/Bridge/Scenarios.lean`
- `lean/Audit.lean`

If the inventory expands materially beyond this direct surface, pause and report before proceeding
with the phase.

### 5A.3 Task 8A.1 — Strengthen the constructor

Change:

- `KripkeLayer.holds.inherited`

from the current shape:

- edge membership only

to the repaired shape:

- edge membership
- endorsement membership `end_ ∈ layer.endorsements`

The strengthened constructor should be the only semantic change. No parallel semantics layer should
be introduced in this milestone.

### 5A.4 Task 8A.2 — Re-prove direct model lemmas

At minimum, re-verify and repair as needed:

- `holds_inherited_mono`
- `holds_traces_to_assertion_or_endorsement`
- any induction principles or helper lemmas that destruct or construct inherited witnesses

Success condition:

- no theorem body or repair note may rely on the old free-floating behavior implicitly

### 5A.5 Task 8A.3 — Re-prove bridge consumers

At minimum, re-verify and repair as needed:

- `reflected_implies_abstract_inherited`
- `abstract_implies_reflected_ancestor`
- `reflected_scenarios_completeness`

The milestone is allowed to add helper lemmas if the strengthened membership proof needs to be
threaded through these bridges explicitly.

### 5A.6 Phase 8A exit criteria

Phase 8A is complete only if:

1. the constructor is strengthened,
2. every direct consumer compiles,
3. previously proved rows affected by the cascade remain proved,
4. all affected proved targets remain axiom-free.

## 5B. Phase 8B — Exact converse promotion

### 5B.1 Scope

Phase 8B uses the repaired model to close the exact converse if the strengthened constructor is
sufficient.

Primary target:

- `bridge.kripke.holds.abstract_implies_reflected`

Secondary target, only if it composes honestly:

- a new scenario-level abstract→reflected sibling row

### 5B.2 Task 8B.1 — Promote the exact converse

Target row:

- `bridge.kripke.holds.abstract_implies_reflected`

Desired theorem shape:

- every abstract `KripkeLayer.holds` judgment on the reconstructed Kripke layer of a scenario
  corresponds to a typed `holds_via` atom in that scenario at the exact witness world

This row should move only if the exact-world form truly closes under the repaired constructor.

If the model repair still leaves a narrower obstruction, the row must stay blocked and the new
obstruction must be documented explicitly. No second silent weakening is allowed.

### 5B.3 Task 8B.2 — Assess scenario-level abstract→reflected completeness

Because milestone 7 already proved the reflected→abstract scenario row, milestone 8 must not mutate
that row again. Instead:

- attempt a new sibling row for the abstract→reflected direction with
  the concrete statement shape

  `∀ p w, (kripkeOfScenario s sc).holds p w →
    ∃ hv ∈ sc.holdsVia, propTermOf hv.term = p ∧ hv.world = w.name`

- preferred closure path: pure composition from the promoted exact
  converse plus scenario membership, with no new runtime hypothesis
- if the composition cannot be stated cleanly without bundling the
  pointwise converse as a scenario-level decidable wrapper, introduce an
  explicit predicate
  `abstractHoldsCoveredByHoldsVia s sc`
  whose content is exactly the theorem shape above, packaged as a
  scenario-level converse mirror of milestone 7's
  `holdsCoveredByHoldsVia sc`
- if such a wrapper is introduced and it turns out to be a snapshot-side
  invariant rather than a pure Lean bundling device, it must get the
  usual Python strict-gate mirror before the row can be promoted
- if the exact converse does not compose to that shape honestly, leave
  the sibling row absent and say so in the closeout

Default expectation:

- `paper.sec5.completeness_reflected_scenarios` stays as the M7 reflected→abstract row
- milestone 8 may add a new converse sibling, but does not have to if it would overstate progress

### 5B.4 Task 8B.3 — Reassess `paper.sec5.completeness`

At the end of 8B, reassess whether full paper completeness is now reachable.

Expected outcome:

- `paper.sec5.completeness` remains blocked

Reason:

- milestone 8 repairs the Kripke-side model defect,
- it does not close the remaining runtime/correspondence obligations that belong to milestone 9.

If, unexpectedly, every remaining blocker after the model repair is discharged within this
milestone, that must be documented line-by-line before any promotion is allowed. The default plan is
not to promote it.

### 5B.5 Task 8B.4 — Ledger hygiene for `paper.sec5.completeness`

Regardless of whether `paper.sec5.completeness` is promoted, rewrite its
`repair_note` at milestone closeout to name the **post-M8** remaining
gap.

Expected default outcome:

- after 8A/8B, the Kripke model defect is no longer the right blocker
  text,
- the remaining gap should be stated as runtime completeness /
  correspondence work reserved to milestone 9.

This is mandatory even if the row stays `blocked-by-bridge`; otherwise
milestone 8 would ship with a stale ledger diagnosis.

---

## 6. Expected ledger delta

Numerical expectation from the milestone-7 baseline:

- minimum case: exact converse only
  - proved `41 → 42`
  - blocked `6 → 5`
- maximum case: exact converse + new scenario-level converse sibling
  - proved `41 → 43`
  - blocked `6 → 5`

The maximum case adds one new proved sibling row; it does not reduce the
blocked tally further because the sibling is new, not a promotion of an
existing blocked row.

### Expected promotion

Expected to move from blocked-by-bridge to proved:

- `bridge.kripke.holds.abstract_implies_reflected`

### Expected to remain proved

Expected to stay proved through the model repair:

- `bridge.kripke.holds.abstract_implies_reflected_ancestor`
- `bridge.kripke.holds.reflected_implies_abstract_inherited`
- `paper.sec5.completeness_reflected_scenarios` (the M7 reflected→abstract row)

### Expected new row

May be added in milestone 8 if the composition closes honestly:

- `paper.sec5.completeness_reflected_scenarios.abstract_implies_reflected`

### Expected to remain blocked

Expected to stay blocked after milestone 8:

- `paper.sec5.completeness`
- `paper.sec5.confluence`
- `paper.sec5.provenance.inheritance_preserves_rule_source_chain`
- `paper.sec5.provenance.derivation_source_chain_complete`
- `bridge.rules.activation_reachable_universal_converse`

If any of these move, that is a scope change and must be surfaced explicitly, not treated as
incidental progress.

---

## 7. Zero-axiom contract and proof discipline

Milestone 8 preserves the milestone-7 contract unchanged:

- `trustedKernelAxioms := []`
- every newly proved row must report no axioms under `#print axioms`
- every previously proved row touched by the cascade must be rechecked

Proof-discipline carry-forward:

1. avoid `simp_all` on structure equalities
2. avoid `.mk.injEq`
3. avoid wildcard arms on payload-carrying inductives where explicit enumeration is safer
4. prefer direct structural rewrites and helper lemmas
5. if a standard list/helper lemma leaks axioms transitively, restate it with direct induction

This milestone should close by architecture and proof discipline, not by governance change.

---

## 8. Acceptance criteria

Milestone 8 is complete only if all of the following hold:

1. A written 8A inventory identifies every direct consumer of the `holds.inherited` constructor
   before the constructor change lands.
2. `KripkeLayer.holds.inherited` requires `end_ ∈ layer.endorsements`.
3. All direct Lean consumers of the constructor change build again after re-verification.
4. `bridge.kripke.holds.abstract_implies_reflected` is `proved`, or remains blocked with a newly
   documented blocker that is more specific than the current free-floating-endorsement diagnosis.
5. No previously proved row touched by the cascade regresses out of `proved` status without an
   explicit honest split or retirement.
6. If a new scenario-level abstract→reflected converse row is added, its theorem is axiom-free and
   any new runtime/extractor hypothesis has a Python strict-gate mirror.
7. `paper.sec5.completeness` is not promoted unless its remaining blockers are fully enumerated and
   discharged in this milestone.
8. `paper.sec5.confluence` remains untouched.
9. The three milestone-7 honest-split blocked siblings remain untouched.
10. `paper.sec5.completeness.repair_note` is rewritten to the post-M8
    blocker even if the row remains blocked.
11. `lake build` passes.
12. `lake exe MistaberAudit` reports `0` non-empty `axiomsUsed` on proved rows.
13. `python3 -m tools.lean_audit.generate_report --strict` passes.
14. `pytest tools/lean_audit/tests -q` passes.

---

## 9. Risks and open questions

### 9.1 Cascade size may be bigger than the direct file count suggests

The direct Lean surface is currently four files, but that understates the proof-shape risk:

- `KripkeLayer.holds` is the central judgment
- changing its constructor changes induction hypotheses and inversion shapes
- the exact converse proof may need new helper lemmas even if the file count stays small

If the cascade begins to look larger than milestone 5 Phase 1's PropTerm migration, split 8A
further before proceeding.

### 9.2 The exact converse may still need a second honest split

The current diagnosis says the free-floating endorsement is the blocker. Milestone 8 is designed on
the assumption that fixing that defect is sufficient.

If another structural blocker appears after the repair, milestone 8 must surface it explicitly. The
spec does not authorize a second silent weakening.

### 9.3 Scenario-level converse may deserve its own row even if the exact converse lands

Because milestone 7 already consumed `paper.sec5.completeness_reflected_scenarios` for the opposite
direction, milestone 8 must decide carefully whether:

- to add a new sibling row, or
- to defer that composition entirely

What it must not do is reuse the milestone-7 row name for a second semantic meaning.

### 9.4 Runtime completeness remains a separate blocker even after the model repair

Even a successful exact converse does not by itself prove:

- solver completeness,
- correspondence between intended semantics and emitted atom sets,
- confluence.

Milestone 8 should reduce the blocked surface, not collapse milestone 9 or 10 into itself.

---

## 10. Exit state

If milestone 8 succeeds as designed, the post-M8 state should be:

- the Kripke model defect is repaired,
- the exact converse row is either proved or blocked under a more precise diagnosis,
- completeness-side work is blocked only on the remaining runtime/correspondence obligations,
- the repo remains on the zero-axiom contract,
- milestone 9 can focus on runtime completeness rather than semantic model repair.
