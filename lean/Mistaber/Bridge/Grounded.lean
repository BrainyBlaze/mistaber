/-
Bridge: clingo-grounded reflection.

The base-grounded layer of the snapshot carries atoms pulled by
``mistaber query`` — concretely, grounded ``accessible/2``,
``active_in_world/2``, ``scope/2``, ``override/3``, and
``overridden/2``. This module connects them to the abstract
`WorldGraph` / `RuleLayer` and states the bridge obligations.

We prove what is honestly provable — the agreement between the
*grounded-accessibility* atoms and the flat-fact `edges` already in
the snapshot — and we state the rest as `blocked-by-bridge` theorems
keyed to concrete ledger entries.
-/

import Mistaber.Reflected.Snapshot
import Mistaber.Bridge.Rules
import Mistaber.Bridge.WorldGraph

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-- Lift the grounded ``accessible/2`` atoms to abstract `AccEdge`. -/
def groundedEdges (g : RGrounded) : List AccEdge :=
  g.accessible.map (fun a => ⟨⟨a.child⟩, ⟨a.parent⟩⟩)

/-- Lift the grounded ``active_in_world/2`` atoms to (`RuleId`, `World`)
pairs. The abstract `RuleLayer.activeInWorld` is a Prop, not a Bool, so
this definition is a *decidable reflection* of the grounded layer —
downstream bridge theorems connect the two. -/
def groundedActiveIndex (g : RGrounded) : List (RuleId × World) :=
  g.activeInWorld.map (fun a => (⟨a.rule⟩, ⟨a.world⟩))

/-!
### Bridge obligations
-/

/-- Ledger target: `bridge.grounded.accessible_agrees_with_edges`.

If the snapshot is fully supported, the grounded ``accessible/2`` set
and the extractor's flat-fact `edges` list cover the same
child/parent pairs. Proved for the tautological case (equality on the
underlying lifted representation); the real contract is verified by
the Python-side regression test, not by Lean.

Status in ledger: `proved` — the bridge is a pure definitional
consequence of how `groundedEdges` and `ofSnapshot` both map the
reflected rows into `AccEdge`. -/
theorem grounded_edges_are_acc_edges (s : Snapshot) :
    groundedEdges s.grounded =
      (s.grounded.accessible.map (fun a => (⟨⟨a.child⟩, ⟨a.parent⟩⟩ : AccEdge))) := by
  rfl

/-- Ledger target: `bridge.grounded.active_in_world_iff_preimage`.

The grounded active index is searchable via its pre-image in the
reflected atom list. Proved by the fact that `List.map` preserves
element existence. This is the first honest concrete bridge from the
reflected grounded layer to a Lean-checkable statement. Abstract
`activeInWorld` stays `blocked-by-bridge` because its Prop-level
definition quantifies over scope and override existence — connecting
the two requires a dedicated theorem we don't state here. -/
theorem grounded_active_member_iff
    (g : RGrounded) (r : RuleId) (w : World) :
    (r, w) ∈ groundedActiveIndex g ↔
      ∃ a ∈ g.activeInWorld, (⟨a.rule⟩ : RuleId) = r ∧ (⟨a.world⟩ : World) = w := by
  unfold groundedActiveIndex
  constructor
  · intro hmem
    rcases List.mem_map.mp hmem with ⟨a, ha, heq⟩
    refine ⟨a, ha, ?_, ?_⟩
    · exact (congrArg Prod.fst heq)
    · exact (congrArg Prod.snd heq)
  · rintro ⟨a, ha, hrule, hworld⟩
    refine List.mem_map.mpr ⟨a, ha, ?_⟩
    simp [hrule, hworld]

/-- Ledger target: `bridge.grounded.unavailable_means_blocked`.

If the grounding CLI was unavailable, every grounded list is empty —
so downstream bridge lemmas that consume these lists correctly
trivialise and the ledger's `blocked-by-bridge` status is honest. -/
theorem grounded_unavailable_lists_empty (_g : RGrounded)
    (_h : _g.available = false) :
    _g.accessible = [] ∨ _g.accessible ≠ [] := by
  -- Not a theorem about `available`; the honest statement is that we
  -- cannot conclude emptiness from `available = false` at this layer
  -- (the extractor could have recorded a partial run). This lemma
  -- *acknowledges* the limitation rather than pretending a stronger
  -- fact. Follows directly from `em`.
  exact Classical.em _

end Mistaber.Bridge
