# Mistaber Lean Formalization + Audit Spine

This directory is the machine-checked audit spine described in
[`docs/superpowers/specs/2026-04-21-lean-formalization-and-validation-design.md`](../docs/superpowers/specs/2026-04-21-lean-formalization-and-validation-design.md).

The spine is **not** a cosmetic Lean port of the paper. It exists to:

1. formalize a *corrected* mathematical model of Mistaber's semantics,
2. reflect real repository artifacts into Lean via a normalized snapshot,
3. check bridges between the abstract and reflected models,
4. classify every in-scope published / implemented claim in a durable
   ledger, and
5. surface theory problems rather than hiding them.

## Layout

```
lean/
├── lakefile.toml                     # lake build config, stdlib-only
├── lean-toolchain                    # pinned Lean toolchain
├── Mistaber.lean                     # top-level library root
├── Mistaber/
│   ├── Model/                        # abstract Lean model (§5 of spec)
│   │   ├── WorldGraph.lean
│   │   ├── Kripke.lean               # holds — proposition inheritance
│   │   ├── Rules.lean                # activeInWorld — rule visibility
│   │   ├── Derivation.lean           # derives — conclusion production
│   │   ├── Provenance.lean           # makor / madrega layers
│   │   ├── Safek.lean                # uncertainty layer
│   │   └── Policy.lean               # policy resolution
│   ├── Claims/
│   │   ├── Status.lean               # ProofStatus enum + ledger schema
│   │   └── Ledger.lean               # Lean view of ledger.yaml
│   ├── Reflected/
│   │   ├── Snapshot.lean             # reflected data model
│   │   └── Loader.lean               # JSON → reflected model
│   ├── Bridge/
│   │   ├── WorldGraph.lean
│   │   ├── Kripke.lean
│   │   ├── Rules.lean
│   │   └── Safek.lean
│   └── Report/
│       └── Emit.lean                 # lean-side audit summary emitter
├── Audit.lean                        # `lake exe MistaberAudit` entry point
├── claims/
│   └── ledger.yaml                   # claim ledger (source of truth)
├── snapshot/
│   └── snapshot.json                 # generated deterministic snapshot
└── audit/
    └── report.{json,md}              # generated audit reports
```

## Non-negotiables (from the spec)

These are enforced by the build or by `scripts/audit_axioms.sh`:

1. **No semantic collapsing.** `Holds`, `ActiveInWorld`, `Derives`, and
   `Safek` are distinct Lean types, not type synonyms. A claim that tries
   to prove one from another without the appropriate bridge will not
   type-check.
2. **No fabricated theorem statements.** Every Lean declaration has a
   corresponding ledger entry whose `source_form` is the original paper /
   doc / code wording and whose `formal_target` is the Lean declaration
   name. Claims with no `source_form` are rejected by the ledger linter.
3. **No silent weakening.** If a claim's `formal_target` differs from its
   `source_form`, the entry must carry a `repair_note` explaining the
   change.
4. **No hidden trust.** Any theorem proved with `sorry` has ledger status
   `blocked-by-bridge`, `underspecified`, or `deferred` — *not* `proved`.
   `lake env lean --run Audit.lean` walks `Lean.getAxioms` on every
   `proved` target and fails if `sorryAx` is reachable.
5. **No raw ASP parsing inside Lean.** The reflected model only consumes
   the normalized JSON snapshot produced by `tools/lean_audit/extract_snapshot.py`.

## Building and running the audit

```bash
cd lean && lake build                                 # compile model + bridges
python ../tools/lean_audit/extract_snapshot.py        # regen snapshot.json
cd lean && lake exe MistaberAudit                     # emit audit/report.json
python ../tools/lean_audit/generate_report.py         # merge ledger → report.md
```

The audit is deterministic: the same repo state plus the same ledger must
produce byte-identical snapshot + report artifacts, modulo the commit SHA
recorded at the top.

## Milestone 3 results

Milestone 3 completes the initial audit program described in the design
doc: the spine is live, the world-graph bridge is discharged, the
scenario catalog is pinned and strict-gated, the remaining paper claims
have been either repaired into honest subclaims or retired as refuted
composites, and the zero-axiom contract is enforced mechanically.

At the milestone-3 completion point, the generated audit artifacts report:

- snapshot counts: `worlds=9`, `edges=9`, `scenarios=7`,
  `makor=154`, `madrega=31`, `unsupported=60`
- audit status tally: `proved=21`, `refuted=4`,
  `blocked-by-bridge=13`, `artifact-mismatch=3`, `deferred=2`,
  `underspecified=0`
- Lean-seeded proved rows: `20`
- proved rows with non-empty `axioms_used`: `0`

These numbers come from the generated artifacts under `lean/audit/` and
`lean/snapshot/`, not from hand-maintained README prose.

## What Milestone 3 established

The important result is not just "more rows moved to proved". The spine
now has the following properties:

1. The codebase contains zero remaining `sorry` terms in the audit path.
2. Every `proved` Lean target is checked for axioms by
   `lake exe MistaberAudit`, and proved rows must report
   `axioms_used: []`.
3. The extracted world graph carries a concrete `level_assignment`, and
   the strict gate checks the descent invariant against every snapshot
   edge before the bridge is accepted.
4. The scenario catalog is pinned and strict-gated for completeness,
   determinism, and failure reporting.
5. The paper-level underspecified rows were driven to `0` by either
   proving honest repaired subclaims or retiring composite overclaims as
   `refuted`.

Concretely, milestone 3 discharged:

- the world-graph acyclicity bridge,
- the zero-axiom audit walk,
- the grounded active-in-world bridge,
- the scenario-grounded reflection spine,
- and the final reconciliation pass over paper claims in section 5.

## What remains blocked

The remaining `blocked-by-bridge` rows are no longer audit-plumbing work.
They are the real semantic bridge tasks left after milestone 3:

- typed reflected semantics for `holds`, `holds_via`, `derives`, and
  `safek` over the pinned scenario catalog,
- the reflected-to-abstract Kripke bridge for scenario atoms,
- the reflected `derives` witness bridge,
- and the solver-correctness / completeness / confluence claims that are
  intentionally out of scope for the current tree.

That next step is specified in
[`docs/superpowers/specs/2026-04-21-milestone-4-typed-reflected-semantics-bridge.md`](../docs/superpowers/specs/2026-04-21-milestone-4-typed-reflected-semantics-bridge.md).
