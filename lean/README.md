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

## First-milestone scope

The first milestone delivers the *spine* — infrastructure that runs end to
end on real repo artifacts, with honest classifications. Most claims in
the initial ledger are expected to ship as `blocked-by-bridge` or
`underspecified`. The job of subsequent milestones is to repair, prove, or
refute them one by one — not to make the first build of this tree look
more proved than it actually is.
