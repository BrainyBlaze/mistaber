/-
Ledger claim status — §4.3 of the Lean formalization spec.

The `ProofStatus` enum is the single source of truth for how every ledger
entry can be classified. It is intentionally an inductive type so that:

  * exhaustiveness checking catches any case we forget downstream, and
  * the audit report generator in Lean speaks the same vocabulary as the
    YAML ledger and the Python report emitter.

The status strings on the right of `toString` MUST stay in lockstep with
`tools/lean_audit/generate_report.py::STATUS_KEYS`.
-/

namespace Mistaber.Claims

/-- One of the six classifications a ledger entry can carry. -/
inductive ProofStatus
  | «proved»
  | «refuted»
  | «underspecified»
  | «artifactMismatch»
  | «blockedByBridge»
  | «deferred»
deriving BEq, Hashable, Repr

namespace ProofStatus

/-- Canonical lowercase-hyphen string used across YAML, JSON, and Markdown. -/
def toString : ProofStatus → String
  | .«proved»            => "proved"
  | .«refuted»           => "refuted"
  | .«underspecified»    => "underspecified"
  | .«artifactMismatch»  => "artifact-mismatch"
  | .«blockedByBridge»   => "blocked-by-bridge"
  | .«deferred»          => "deferred"

/-- Inverse of `toString`. Returns `none` on any unrecognized string so
callers can surface the mismatch rather than silently default. -/
def ofString? : String → Option ProofStatus
  | "proved"            => some .«proved»
  | "refuted"           => some .«refuted»
  | "underspecified"    => some .«underspecified»
  | "artifact-mismatch" => some .«artifactMismatch»
  | "blocked-by-bridge" => some .«blockedByBridge»
  | "deferred"          => some .«deferred»
  | _                   => none

/-- True iff a `proved` status is honest — i.e. no `sorryAx` reaches the
target. The Lean audit binary cross-checks each `proved` entry against
`Lean.getAxioms`. See `scripts/audit_axioms.sh`. -/
def requiresAxiomAudit : ProofStatus → Bool
  | .«proved» => true
  | _        => false

end ProofStatus

instance : ToString ProofStatus := ⟨ProofStatus.toString⟩

/-- Classes the spec §4.2 recognises. An entry may carry several; we store
as a flat list of strings rather than a sum type because the real ledger
uses tags freely (e.g. `definition+invariant`). -/
structure ClaimClasses where
  tags : List String
deriving Repr

end Mistaber.Claims
