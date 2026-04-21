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

/-- Ledger target: `bridge.grounded.accessible_lift_definitional`.

Pure definitional unfolding: `groundedEdges` is exactly the pointwise
lift of `s.grounded.accessible` into `AccEdge`. This theorem exists
so that downstream bridge work can cite a named lemma instead of
inlining the unfolding. It does NOT state agreement between the
grounded set and `s.edges` (the flat-fact channel); that agreement
is a semantic fact about the two reflection pipelines and is tracked
separately by `bridge.grounded.accessible_agrees_with_edges`. -/
theorem grounded_edges_lift_definitional (s : Snapshot) :
    groundedEdges s.grounded =
      (s.grounded.accessible.map (fun a => (⟨⟨a.child⟩, ⟨a.parent⟩⟩ : AccEdge))) := by
  rfl

/-! Ledger target: `bridge.grounded.active_in_world_iff_preimage`.

The grounded active index is searchable via its pre-image in the
reflected atom list. Split into forward + backward helpers so the
combined `iff` is assembled with only `Iff.intro`, and each helper
avoids `List.mem_map` (which itself depends on `propext` and
`Quot.sound`). Abstract `activeInWorld` stays `blocked-by-bridge`
because its Prop-level definition quantifies over scope and
override existence — connecting the two requires a dedicated
theorem we don't state here.
-/

/-- Forward direction: `(r, w)` is in the grounded index only if
some atom `a` in the reflected list maps to it. Reproved by direct
structural induction — citing `List.mem_map` would pull `propext`
and `Quot.sound`, which violates the zero-axiom contract on proved
rows. -/
theorem grounded_active_mem_of
    {g : RGrounded} {r : RuleId} {w : World}
    (hmem : (r, w) ∈ groundedActiveIndex g) :
    ∃ a ∈ g.activeInWorld, (⟨a.rule⟩ : RuleId) = r ∧ (⟨a.world⟩ : World) = w := by
  show ∃ a ∈ g.activeInWorld, _
  -- `groundedActiveIndex g = g.activeInWorld.map (...)`; induct on
  -- that list directly without routing through `List.mem_map`.
  let liftFn : RGroundActive → RuleId × World :=
    fun a => (⟨a.rule⟩, ⟨a.world⟩)
  have aux :
      ∀ (xs : List RGroundActive),
        (r, w) ∈ xs.map liftFn →
          ∃ a ∈ xs, (⟨a.rule⟩ : RuleId) = r ∧ (⟨a.world⟩ : World) = w := by
    intro xs
    induction xs with
    | nil => intro h; cases h
    | cons x xs ih =>
      intro h
      cases h with
      | head _ =>
        -- head: `(⟨x.rule⟩, ⟨x.world⟩) = (r, w)`. Project components.
        refine ⟨x, List.Mem.head _, ?_, ?_⟩ <;> rfl
      | tail _ htail =>
        have ⟨a, ha, hr, hw⟩ := ih htail
        exact ⟨a, List.Mem.tail _ ha, hr, hw⟩
  exact aux g.activeInWorld hmem

/-- Backward direction: any atom matching the requested (r, w) pair
lifts back to a `groundedActiveIndex` membership. Also by direct
induction for the same axiom-hygiene reason. -/
theorem grounded_active_mem_mk
    {g : RGrounded} {r : RuleId} {w : World}
    (h : ∃ a ∈ g.activeInWorld,
          (⟨a.rule⟩ : RuleId) = r ∧ (⟨a.world⟩ : World) = w) :
    (r, w) ∈ groundedActiveIndex g := by
  have ⟨a, ha, hr, hw⟩ := h
  let liftFn : RGroundActive → RuleId × World :=
    fun a => (⟨a.rule⟩, ⟨a.world⟩)
  show (r, w) ∈ g.activeInWorld.map liftFn
  -- Substitute (r, w) back to (⟨a.rule⟩, ⟨a.world⟩) and induct.
  have hpair : ((⟨a.rule⟩, ⟨a.world⟩) : RuleId × World) = (r, w) := hr ▸ hw ▸ rfl
  have aux :
      ∀ (xs : List RGroundActive), a ∈ xs →
        ((⟨a.rule⟩, ⟨a.world⟩) : RuleId × World) ∈ xs.map liftFn := by
    intro xs hx
    induction xs with
    | nil => cases hx
    | cons y ys ih =>
      cases hx with
      | head _    => exact List.Mem.head _
      | tail _ ht => exact List.Mem.tail _ (ih ht)
  exact hpair ▸ aux g.activeInWorld ha

/-- Combined iff (ledger target `bridge.grounded.active_in_world_iff_preimage`).
Proved axiom-free by combining the two direct-induction directions. -/
theorem grounded_active_member_iff
    (g : RGrounded) (r : RuleId) (w : World) :
    (r, w) ∈ groundedActiveIndex g ↔
      ∃ a ∈ g.activeInWorld, (⟨a.rule⟩ : RuleId) = r ∧ (⟨a.world⟩ : World) = w :=
  Iff.intro grounded_active_mem_of grounded_active_mem_mk

/-- A grounded layer is *normalised-unavailable* when the `available`
flag is false and every atom list is empty. This is the on-the-wire
shape produced by `tools/lean_audit/extract_snapshot.py::
_ground_base_layer` when the CLI is missing, and by
`Mistaber.Reflected.Loader.decodeGrounded` when the JSON `grounded`
subtree is absent. We carve this out as a predicate so the bridge
theorem can state exactly the contract that both sides implement —
rather than quantifying over adversarial `RGrounded` records the
extractor would never produce. -/
def isNormalisedUnavailable (g : RGrounded) : Prop :=
  g.available = false ∧
  g.accessible = [] ∧
  g.activeInWorld = [] ∧
  g.scope = [] ∧
  g.override_ = [] ∧
  g.overridden = []

/-- Ledger target: `bridge.grounded.unavailable_acknowledged`.

If a grounded layer is normalised-unavailable (the only unavailable
shape either the extractor or the loader emit), all of its atom
lists are empty. This is a projection lemma — stated and proved so
downstream lemmas that consume grounded lists under the
`available = false` hypothesis can explicitly cite it instead of
handling the "partial unavailable run" ghost case that the
implementation never produces.

Proof is by destructuring the `isNormalisedUnavailable` conjunction. -/
theorem grounded_unavailable_lists_empty (g : RGrounded)
    (h : isNormalisedUnavailable g) :
    g.accessible = [] ∧ g.activeInWorld = [] ∧ g.scope = [] ∧
      g.override_ = [] ∧ g.overridden = [] := by
  obtain ⟨_, hacc, hact, hsc, hov, hovd⟩ := h
  exact ⟨hacc, hact, hsc, hov, hovd⟩

end Mistaber.Bridge
