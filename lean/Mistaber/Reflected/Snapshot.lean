/-
Reflected snapshot — the Lean-side schema of the normalized artifact
produced by `tools/lean_audit/extract_snapshot.py`.

This module only defines the *types*. Loading from JSON is in
`Mistaber.Reflected.Loader`. Keeping the two apart means the schema can
be referenced from bridge theorems without pulling in JSON machinery.
-/

import Mistaber.Model.WorldGraph
import Mistaber.Model.Rules
import Mistaber.Model.Kripke
import Mistaber.Model.Safek
import Mistaber.Reflected.Atom

namespace Mistaber.Reflected

open Mistaber.Model

/-- Provenance for a single reflected datum — records which source file
and extraction phase produced it. -/
structure Prov where
  sourceFile  : String
  sourceLine  : Nat
  phase       : String
deriving Repr

/-- A reflected world declaration. -/
structure RWorld where
  name : String
  prov : Prov
deriving Repr

/-- A reflected accessibility edge. -/
structure REdge where
  child  : String
  parent : String
  prov   : Prov
deriving Repr

/-- A reflected rule — id + structured head recovered from the
generated `%!trace_rule` pairing primitive (milestone 5 §3.4).
`head.predicate = ""` means no trace_rule comment was paired with
this rule_id in the extractor scan; downstream theorems should
treat such rules as head-unknown rather than head-empty.

Milestone 5 Phase 5 reconciliation (2026-04-22): `head` is now
`RRuleHead` (not `RPropTerm`). The two types differ in arg shape:
`RRuleHead.args : List RTaggedArg` carries per-arg uppercase-
variable tags emitted by the Python extractor; `RPropTerm.args :
List String` remains the concrete-terms shape for derives-atom
terms. See `lean/Mistaber/Bridge/Rules.lean:argsMatch` for why
the two shapes intentionally diverge at the type level. -/
structure RRule where
  id   : String
  head : RRuleHead
  prov : Prov
deriving Repr

/-- A reflected scope fact. -/
structure RScope where
  rule  : String
  world : String
  prov  : Prov
deriving Repr

/-- A reflected override fact. -/
structure ROverride where
  loser  : String
  winner : String
  world  : String
  mode   : String   -- exact reflect of priorities.lp's override-mode tag
  prov   : Prov
deriving Repr

/-- A reflected makor fact. `kind` + `ref` are the structured
components of the source term (e.g. `sa("yd:87:1")` becomes
`kind = "sa"`, `ref = "yd:87:1"`). `source` is the canonical round-
trippable string `kind("ref")`, kept for convenience. `rule` may be
either a flat rule id or a compound `interpretation(agent, rule_id)`
— the extractor preserves it verbatim. -/
structure RMakor where
  rule   : String
  kind   : String
  ref    : String
  source : String
  prov   : Prov
deriving Repr

/-- A reflected madrega fact. -/
structure RMadrega where
  rule  : String
  level : String
  prov  : Prov
deriving Repr

/-- A reflected safek case. -/
structure RSafek where
  rule       : String
  world      : String
  resolution : String
  prov       : Prov
deriving Repr

/-- A grounded-accessibility row from the ``mistaber query`` reflection. -/
structure RGroundAccessible where
  child  : String
  parent : String
deriving Repr

/-- A grounded ``active_in_world/2`` row. Represents "rule R is active
in world W" after scope propagation and override resolution have been
evaluated by the engine — a fact the abstract `RuleLayer.activeInWorld`
relation corresponds to. -/
structure RGroundActive where
  rule  : String
  world : String
deriving Repr

/-- A grounded ``scope/2`` row — where the reasoner thinks each rule
is in scope. -/
structure RGroundScope where
  rule  : String
  world : String
deriving Repr

/-- A grounded ``override/3`` row. -/
structure RGroundOverride where
  loser  : String
  winner : String
  world  : String
deriving Repr

/-- A grounded ``overridden/2`` row — proposition blocked in world. -/
structure RGroundOverridden where
  prop  : String
  world : String
deriving Repr

/-- Base-grounded reflection layer. Produced by invoking
``mistaber query`` (which routes through ``MistaberEngine``, never raw
``clingo``) on a fixed list of scenario-independent predicates. When
the CLI is unavailable, ``available = false`` and all lists are empty;
downstream bridges then classify honestly instead of pretending to
verify emptiness. -/
structure RGrounded where
  available     : Bool
  cliVersion    : String
  unavailReason : String
  accessible    : List RGroundAccessible
  activeInWorld : List RGroundActive
  scope         : List RGroundScope
  override_     : List RGroundOverride
  overridden    : List RGroundOverridden
  errors        : List String
deriving Repr

/-- Per-world topological level emitted by the Python extractor.
Level 0 = no outgoing accessibility edges; level `n` = one more than
the max level of any parent. The Lean bridge re-checks the descent
invariant decidably before invoking the abstract acyclicity theorem. -/
structure RLevel where
  world : String
  level : Nat
deriving Repr

/-- A reflected scenario-grounded row — the per-scenario output of
`mistaber analyze` on the pinned catalog.

Milestone 4: atom lists are typed, not raw strings (spec §5.1 all-
at-once replacement; no dual Lean truth). Each of the four scenario-
level predicate classes carries its own structured shape defined in
`Mistaber.Reflected.Atom`. The raw string forms still exist in the
JSON for the Python-side count-preservation strict gate, but they
are not decoded on the Lean side — this is the load-bearing
ambiguity boundary the milestone is removing. -/
structure RScenario where
  id           : String
  world        : String
  path         : String
  status       : String    -- "ok" | "failed"
  durationMs   : Nat
  holds        : List RHoldsAtom
  holdsVia     : List RHoldsViaAtom
  derives      : List RDerivesAtom
  safek        : List RSafekAtom
  errorKind    : String
  errorMessage : String
deriving Repr

/-- The normalized snapshot — one-to-one with the JSON produced by the
extractor. Unsupported artifacts surface as `unsupported` entries so the
audit can classify them as `artifact-mismatch` rather than silently drop. -/
structure Snapshot where
  commitSha        : String
  snapshotHash     : String
  worlds           : List RWorld
  edges            : List REdge
  rules            : List RRule
  scopes           : List RScope
  overrides        : List ROverride
  makor            : List RMakor
  madrega          : List RMadrega
  safekCases       : List RSafek
  grounded         : RGrounded
  levelAssignment  : List RLevel
  scenarios        : List RScenario
  /-- Raw normalized records that the extractor couldn't classify
  against the supported schema. Non-empty means at least one ledger
  entry will flip to `artifact-mismatch`. -/
  unsupported      : List String
deriving Repr

namespace Snapshot

/-- A "well-formed" snapshot is one with no `unsupported` entries. This
is a necessary-but-not-sufficient condition for the bridge theorems to
discharge. -/
def isFullySupported (s : Snapshot) : Prop := s.unsupported = []

instance (s : Snapshot) : Decidable (isFullySupported s) := by
  unfold isFullySupported
  exact inferInstance

end Snapshot

end Mistaber.Reflected
