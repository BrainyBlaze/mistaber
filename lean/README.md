# Mistaber Lean Formalization + Audit Spine

This directory is the machine-checked audit spine described in
[`docs/superpowers/specs/2026-04-21-lean-formalization-and-validation-design.md`](../docs/superpowers/specs/2026-04-21-lean-formalization-and-validation-design.md).

The spine is not a cosmetic Lean port of the paper. It exists to:

1. formalize a corrected mathematical model of Mistaber's semantics,
2. reflect real repository artifacts into Lean via a normalized snapshot,
3. check bridges between the abstract and reflected models,
4. classify every in-scope published / implemented claim in a durable
   ledger, and
5. surface theory problems rather than hiding them.

## Current state

Post-milestone-13, the live audit on `main` reports:

- `proved = 59`
- `refuted = 8`
- `blocked-by-bridge = 0`
- `artifact-mismatch = 0`
- `deferred = 0`
- `underspecified = 0`
- Lean-seeded proved rows = `54`
- proved rows with non-empty `axiomsUsed` = `0`

These numbers come from generated artifacts under `lean/audit/`, not
from hand-maintained README prose. The milestone-13 closeout is
documented in
[`docs/superpowers/specs/2026-04-24-milestone-13-evidence.md`](../docs/superpowers/specs/2026-04-24-milestone-13-evidence.md)
(local-only per the gitignored docs/superpowers/ path; last pushed
milestone evidence is M11).

## Layout

```text
lean/
├── lakefile.toml                     # lake build config, stdlib-only
├── lean-toolchain                    # pinned Lean toolchain
├── Mistaber.lean                     # top-level library root
├── Mistaber/
│   ├── Model/                        # abstract Lean model
│   │   ├── WorldGraph.lean
│   │   ├── StratifiedFragment.lean
│   │   ├── Kripke.lean
│   │   ├── Rules.lean
│   │   ├── Derivation.lean
│   │   ├── Provenance.lean
│   │   ├── Safek.lean
│   │   └── Policy.lean
│   ├── Claims/
│   │   ├── Status.lean
│   │   └── Ledger.lean
│   ├── Reflected/
│   │   ├── Atom.lean
│   │   ├── Snapshot.lean
│   │   └── Loader.lean
│   ├── Bridge/
│   │   ├── WorldGraph.lean
│   │   ├── Grounded.lean
│   │   ├── Kripke.lean
│   │   ├── Rules.lean
│   │   ├── Derivation.lean
│   │   ├── Provenance.lean
│   │   ├── Safek.lean
│   │   ├── Scenarios.lean
│   │   └── StratifiedFragment.lean
│   └── Report/
│       └── Emit.lean
├── Audit.lean                        # `lake exe MistaberAudit`
├── claims/
│   └── ledger.yaml                   # claim ledger (source of truth)
├── snapshot/
│   └── snapshot.json                 # generated deterministic snapshot
└── audit/
    ├── lean_summary.json             # Lean-side audit rows + axioms used
    └── report.{json,md}              # merged ledger/report artifacts
```

## Non-negotiables

1. **No semantic collapsing.** `Holds`, `ActiveInWorld`, `Derives`, and
   `Safek` are distinct Lean types, not aliases.
2. **No fabricated theorem statements.** Every Lean target used by the
   audit has a ledger entry naming the original claim text and the Lean
   declaration it maps to.
3. **No silent weakening.** If a formal target is narrower than the
   original paper / doc / code claim, the ledger entry must carry a
   repair note explaining the split or narrowing.
4. **No hidden trust.** `proved` rows may not depend on `sorryAx`; the
   audit walks axiom dependencies for every proved target.
5. **No raw ASP parsing inside Lean.** Lean consumes only the normalized
   JSON snapshot produced by `tools/lean_audit/*`.
6. **Zero-axiom policy stays explicit.** `trustedKernelAxioms := []`
   remains the working policy until changed by an explicit governance
   decision and reflected in the audit.

## Building and running the audit

```bash
cd lean && lake build
python ../tools/lean_audit/extract_snapshot.py
cd lean && lake exe MistaberAudit
python ../tools/lean_audit/generate_report.py --strict
python -m pytest ../tools/lean_audit/tests/ -q
```

The audit is deterministic: the same repo state plus the same ledger
must produce byte-identical snapshot + report artifacts, modulo recorded
commit metadata.

## Milestone Roadmap

The roadmap below is historical + future. Milestones `1–13` are shipped
on `main`; milestone `14` is the remaining audit-freeze work needed to
close the final paper/codebase reconciliation.

### Milestones 1–6 (shipped)

**Milestone 1 — Audit spine and claim ledger**
- Goal: establish the Lean project, YAML ledger, abstract four-way type
  split, and deterministic audit/report pipeline.
- Scope: abstract model skeleton, reflected snapshot loader, first
  ledger rows, report generation.
- Outcome: the project gained a machine-checked claim inventory instead
  of hand-wavy proof status prose.

**Milestone 2 — Grounded reflection and strict snapshot contracts**
- Goal: reflect repository artifacts honestly, especially grounded
  clingo output, and fail loudly on unsupported shapes.
- Scope: deterministic snapshot extraction, grounded atoms, unsupported
  bucket, scenario catalog, strict gate foundations.
- Outcome: the audit moved from mock reflection to real repository-fed
  reflection.

**Milestone 3 — Worldgraph closure and zero-axiom audit enforcement**
- Goal: discharge the worldgraph bridge and make the zero-axiom policy
  mechanically enforceable.
- Scope: level-assignment descent witness, acyclicity bridge, axiom walk,
  first major paper-claim reconciliation.
- Outcome: the audit path reached zero `sorry`, and proved rows were
  checked for `axiomsUsed = []`.

**Milestone 4 — Typed reflected semantics over pinned scenarios**
- Goal: move from raw-string scenario atoms to typed reflected atoms for
  `holds`, `holds_via`, `derives`, and `safek`.
- Scope: typed scenario normalization, scenario strict gates, typed
  loaders, first reflected semantic bridge rows.
- Outcome: the pinned scenario catalog became a serious semantic input,
  not just a string dump.

**Milestone 5 — Zero-axiom bridge closure on the direct/supported fragment**
- Goal: eliminate the earlier `propext` pressure and close the direct /
  supported bridge rows honestly.
- Scope: structured `PropTerm`, head unification via tagged args,
  supported-fragment derivation bridge foundations, stricter report
  contracts.
- Outcome: the bridge surface expanded substantially while preserving
  `trustedKernelAxioms := []`.

**Milestone 6 — Kripke inherited closure and reflected derivation support**
- Goal: close the inherited Kripke soundness gap, repair the abstract
  derivation model for variable-headed rules, and resolve derives/safek
  paper claims honestly via row splits.
- Scope: inherited single-hop soundness, weaker ancestor converse,
  typed derives body witnesses, support composition, supported-fragment
  derives soundness, extensional safek successor, retirement of the
  legacy activation placeholder.
- Outcome: the audit now proves the supported reflected fragment
  honestly, with explicit non-promotions where the universal statements
  still outrun the semantics.

### Milestones 7–13 (shipped)

**Milestone 7 — Universal semantics bridge and first runtime-completeness layer**
- Goal: broaden the current supported-fragment bridge into a universal
  semantic/runtime bridge with explicit subphases `7A–7D`.
- Scope:
  - `7A` universal derivation semantics
  - `7B` universal safek closure
  - `7C` provenance bridge
  - `7D` first runtime-completeness layer
- Unlocks: promotion of universal derives/safek/provenance rows and the
  first honest scenario-level completeness claims.
- Spec: [2026-04-23-milestone-7-universal-semantics-provenance-and-first-runtime-completeness-layer.md](../docs/superpowers/specs/2026-04-23-milestone-7-universal-semantics-provenance-and-first-runtime-completeness-layer.md)

**Milestone 8 — Abstract Kripke model repair**
- Goal: repair `KripkeLayer.holds.inherited` so inherited witnesses are
  tied to actual layer endorsements.
- Scope: exact-world converse, transitive inherited closure, downstream
  proof updates caused by the model strengthening.
- Unlocks: promotion of `bridge.kripke.holds.abstract_implies_reflected`
  and removal of the main abstract-model blocker left after milestone 6.

**Milestone 9 — Runtime completeness and solver correspondence**
- Goal: prove the runtime/grounded layer is complete enough to close
  the remaining completeness-side blocker after M8 by pinning the real
  `mistaber analyze` / `clingo` execution path as the theorem subject.
- Scope: new decidable runtime-boundary predicate
  `runtimeActivationCompletePinned`, universal activation-reachable
  converse, paper §5 completeness promotion, zero-new-axiom discharge.
- Outcome: `bridge.rules.activation_reachable_universal_converse` and
  `paper.sec5.completeness` moved to `proved` via composition of the
  M4/M7 activation bridge family + the M6/M8 Kripke-converse bridges +
  the new M9 runtime-completeness predicate. `trustedKernelAxioms := []`
  preserved.
- Spec: [2026-04-23-milestone-9-runtime-completeness.md](../docs/superpowers/specs/2026-04-23-milestone-9-runtime-completeness.md)

**Milestone 10 — Confluence successors and bounded paper-claim cleanup**
- Goal: retire the composite `paper.sec5.confluence` row (wrong theorem
  shape — ASP-solver-evaluation-order claim, not snapshot-semantic) and
  promote three bridge-layer successor rows that capture the
  formalization's honest confluence-adjacent content.
- Scope: successor rows `paper.sec5.confluence.path_insensitive_inheritance`,
  `paper.sec5.confluence.no_duplicate_reflected_holds`,
  `paper.sec5.confluence.world_local_consistency`, each with mandatory
  Python strict-gate mirror; composite retirement; bounded Sweep-2
  `paper.sec5.*` ledger cleanup (verified no-op — all rows already
  honest post-M4-M9); no paper source-file rewrite.
- Outcome: all three successors moved to `proved`; `paper.sec5.confluence`
  retired (refuted) with repair_note naming successors + solver-vs-
  semantic distinction. `trustedKernelAxioms := []` preserved.
- Spec: [2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md](../docs/superpowers/specs/2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md)

**Milestone 11 — Reflection fidelity and artifact closure**
- Goal: clear the remaining `artifact-mismatch` rows and the two
  provenance completeness rows through honest-clearance — Lean theorems
  where content belongs in Lean, executable-contract closures where
  content lives at the raw runtime boundary.
- Scope: typed-atom roundtrip executable contract via per-scenario
  normalization counts, grounded-output reflection contracts for
  `priorities.lp` (top-level grounded channels) / `kripke_rules.lp`
  and `safek.lp` (scenario-typed surfaces), source-chain completeness
  as `allRulesHaveMakor ∧ severityRulesHaveMadrega`
  (predicate-conditioned — madrega required only for
  `{issur, chumra, forbidden}` severity predicates), and an
  attribution-design investigation for per-atom rule attribution.
- Outcome: all four `artifact-mismatch` rows cleared as
  implementation-constraint proved rows with Python strict gates.
  `paper.sec5.provenance.derivation_source_chain_complete` promoted
  to `proved` via `sourceChainComplete` conjunction.
  `paper.sec5.provenance.inheritance_preserves_rule_source_chain`
  stays `blocked-by-bridge` under a refined post-11B diagnosis:
  coarse predicate-arity matching insufficient; empirical sampling
  shows transitive scope-ancestor walk + per-atom `originRule`
  emission needed; deferred to a future attribution-design milestone.
  Strict check #5 relaxed to accept `implementation-constraint` rows
  as unsupported-bucket acknowledgment. `trustedKernelAxioms := []`
  preserved.

**Milestone 12 — Provenance attribution design**
- Goal: resolve the final `blocked-by-bridge` row
  `paper.sec5.provenance.inheritance_preserves_rule_source_chain`
  by emitting first-class runtime provenance for every `holds_via/3`
  atom and proving the strong-form attribution theorem axiom-free.
- Scope: HLL-compiler-threaded companion ASP predicate emission
  (`asserts_rule/3` + `endorses_rule/3` in world files;
  `holds_via_rule/5` in `kripke_rules.hll`) with direct ASP
  propagation for inherited `sourceRule`; `@endorses` directive
  schema extension with structured `makor=[...]` / `madrega=...`
  (4 gra.hll directives transcribed from existing encoding_note
  prose); `RHoldsViaAtom` schema extension with
  `immediateRule : String` + `sourceRule : String` (additive,
  non-breaking, cascaded through Kripke bridge); origin-aware
  consistency strict gate `_check_inheritance_rule_attribution`
  enforcing six conditions (non-empty fields, rule membership,
  sourceChainComplete per M11, asserted/endorsed equality,
  inherited parent propagation); two successor Lean theorems
  (`inheritance_immediate_rule_sound` + `inheritance_source_rule_preserved`)
  + thin composition theorem for the original strong-form row.
- Outcome: all three theorems proved axiom-free via pass-through
  of decidable hypothesis `inheritanceRuleAttributionConsistent s`;
  original row promoted via thin composition per spec §7.2;
  `blocked-by-bridge = 0`; `trustedKernelAxioms := []` preserved.

**Milestone 13 — Complexity metatheory**
- Goal: resolve the two inherited `deferred` complexity rows
  (`paper.sec5.termination`, `paper.sec5.decidability`) for the
  supported stratified fragment without weakening the zero-axiom
  contract or absorbing clingo-internal verification.
- Scope: abstract stratified-fragment model
  (`Mistaber.Model.StratifiedFragment`) with finite atoms / rules /
  strata, bounded-iteration `fixpointCandidate` via finite fuel,
  bounded-iteration termination theorem, decidable query membership
  (Decidable-as-`def` since `Decidable` is `Type`), bounded-iteration
  `ground_fragment_iteration_bound` witness for the P-clause;
  thin bridge module (`Mistaber.Bridge.StratifiedFragment`) lifting
  the reflected snapshot to an abstract `Fragment` under the
  decidable hypothesis `Snapshot.supportedFragment`; the hypothesis
  is a 10-conjunct composition of existing live-passing bridge/reflected
  predicates carrying the cumulative M7/M9/M10/M11/M12 contract family
  (`countsBalanced`, `groundedEdgesAgree`,
  `runtimeActivationCompletePinned`, `noDuplicateReflectedHolds`,
  `derivesWitnessRulesInRules`, `sourceChainComplete`,
  `inheritanceRuleAttributionConsistent`, `derivesHonestAll`,
  `safekHonestAll`, `noPermittedUnderUnresolvedAll`); Python strict
  gate `_check_supported_fragment` mirrors the 10-conjunct composition
  and delegates to existing sub-gates (no predicate-vocabulary
  whitelist, no `unsupported == 0` requirement — engine-definition
  unsupported lines stay acknowledged via the existing
  cross-reference implementation-constraint rule); honest
  source-form for the P-clause successor row
  (`paper.sec5.decidability.polynomial_ground_fragment`) as a
  bounded-iteration witness, NOT an asymptotic "in P" / PTIME claim.
- Outcome: three paper rows proved axiom-free:
  `paper.sec5.termination` (bounded-iteration termination witness),
  `paper.sec5.decidability` (decidable query membership),
  `paper.sec5.decidability.polynomial_ground_fragment` (bounded-
  iteration witness successor; a full asymptotic-complexity "in P"
  theorem would require a cost model M13 deliberately does not
  formalize). Zero deferred rows remaining. `trustedKernelAxioms := []`
  preserved; no new `axiom` declarations.

### Milestone 14 (planned)

**Milestone 14 — Final paper/codebase reconciliation and audit freeze**
- Goal: align the paper, codebase, ledger, and Lean audit into one final
  coherent semantics package.
- Scope: remove stale claims, finalize repaired theorem naming, close the
  last review-facing gaps, regenerate final evidence artifacts.
- Unlocks: the project’s “finished semantics” state: no stale paper
  claims, no silent bridge gaps, and a final audit snapshot that matches
  the shipped code and thesis text.

## Reading order

If you are orienting yourself now, the useful order is:

1. the main design doc:
   [`2026-04-21-lean-formalization-and-validation-design.md`](../docs/superpowers/specs/2026-04-21-lean-formalization-and-validation-design.md)
2. milestone evidence docs for the shipped bridge work (M4–M13 ship
   on `main`; spec/evidence files under `docs/superpowers/` are
   gitignored, so the most-recent pushed evidence is M11):
   - [`2026-04-22-milestone-4-evidence.md`](../docs/superpowers/specs/2026-04-22-milestone-4-evidence.md)
   - [`2026-04-22-milestone-5-evidence.md`](../docs/superpowers/specs/2026-04-22-milestone-5-evidence.md)
   - [`2026-04-23-milestone-6-evidence.md`](../docs/superpowers/specs/2026-04-23-milestone-6-evidence.md)
   - subsequent milestone evidence (M7–M13) lives under the same
     directory but is local-only per the gitignore policy
3. the live ledger and audit:
   - [`claims/ledger.yaml`](claims/ledger.yaml) — source of truth
     for every claim's status + repair_note
   - regenerate via the build/audit commands above; the
     `--strict` report tally must match the "Current state"
     numbers above
