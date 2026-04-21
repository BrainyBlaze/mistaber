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

/-- A reflected rule ID. -/
structure RRule where
  id   : String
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
