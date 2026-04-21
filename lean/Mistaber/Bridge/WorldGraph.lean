/-
Bridge: reflected `Snapshot` → abstract `WorldGraph`.

The bridge obligation is that the edge list extracted from the repo
defines a valid abstract `WorldGraph` (finite node/edge sets, acyclic
for the supported fragment).
-/

import Mistaber.Reflected.Snapshot
import Mistaber.Model.WorldGraph

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-- Lift a reflected snapshot to an abstract `WorldGraph`. This is total
— it always produces a `WorldGraph`; whether that graph satisfies the
abstract assumptions is a separate (bridge) question. -/
def ofSnapshot (s : Snapshot) : WorldGraph :=
  { worlds := s.worlds.map (fun w => ⟨w.name⟩)
    edges  := s.edges.map (fun e => ⟨⟨e.child⟩, ⟨e.parent⟩⟩) }

/-- Ledger target: `bridge.worldgraph.acyclic_at_snapshot`.

Status: `blocked-by-bridge`. The proof depends on (i) the acyclicity
property of the abstract graph and (ii) a snapshot-level guarantee that
the extractor cannot produce a cycle. The extractor *does* guarantee
this in practice, but we stage it as a theorem rather than a comment. -/
theorem snapshot_yields_acyclic_graph (s : Snapshot)
    (_hsupp : Snapshot.isFullySupported s) :
    WorldGraph.isAcyclic (ofSnapshot s) := by
  sorry

end Mistaber.Bridge
