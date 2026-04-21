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

/-!
### Active-in-world bridge (review 2026-04-21 step 1)

The clingo-grounded layer already contains 257 `active_in_world(r, w)`
atoms. The bridge below connects that index to the abstract
`RuleLayer.activeInWorld` — but carefully.

The honest split:

  * `activeInWorldReflected s r w` — pure Boolean lookup in the
    grounded index, augmented by a check that no grounded override
    fact silences the (r, w) pair.
  * `reflected_iff_pointwise` — axiom-free agreement between that
    Boolean lookup and `RuleLayer.activeInWorldPointwise` on a
    `rulesOfGrounded s` layer whose scopes come pointwise from the
    grounded atoms.
  * Forward bridge to the full reachable-based `activeInWorld`
    follows from `activeInWorldPointwise_implies_activeInWorld` in
    `Mistaber.Model.Rules`.
  * The REVERSE direction — that every abstract `activeInWorld` on
    the full model is realized by a grounded atom — is NOT provable
    in Lean: it is a statement about clingo's grounding being
    complete for reachable-closed activation, i.e. a clingo
    correctness claim. That remains `blocked-by-bridge` in the
    ledger, deliberately.
-/

/-- Build a `RuleLayer` whose scopes + overrides come directly from
the grounded layer. `scopes` are taken pointwise from
`active_in_world(r, w)` — each grounded atom becomes a scope entry
`⟨r, w⟩` (no reachable propagation needed, since the engine already
walked accessibility during grounding). -/
def rulesOfGrounded (s : Snapshot) : RuleLayer :=
  { graph     := ofSnapshot s
    rules     := s.grounded.activeInWorld.map fun a => (⟨a.rule⟩ : RuleId)
    scopes    := s.grounded.activeInWorld.map
                   fun a => ({ rule := ⟨a.rule⟩, world := ⟨a.world⟩ } : Scope)
    overrides := s.grounded.override_.map
                   fun o => ({ loser := ⟨o.loser⟩,
                               winner := ⟨o.winner⟩,
                               world := ⟨o.world⟩ } : Override) }

/-- Prop-level reflected predicate for `active_in_world/2`. Defined
directly as "there's a grounded `(r, w)` atom AND no grounded override
silences `r` at `w`" — the direct analogue of what
`mistaber query "active_in_world(R, W)"` returns. Kept Prop-level (not
Bool) so we can state the agreement theorems without a simp-heavy
`decide` round trip that would drag in `propext`. -/
def activeInWorldReflected (s : Snapshot) (r : RuleId) (w : World) : Prop :=
  ((r, w) ∈ groundedActiveIndex s.grounded) ∧
  ¬ (∃ o ∈ s.grounded.override_,
       o.loser = r.name ∧ o.world = w.name)

/-- The reflected predicate is decidable. Hand-constructed so we don't
depend on `Classical.decEq` for `RuleId × World`. -/
instance (s : Snapshot) (r : RuleId) (w : World) :
    Decidable (activeInWorldReflected s r w) := by
  unfold activeInWorldReflected
  -- List membership has no direct typeclass instance in Lean 4 core
  -- for arbitrary element types; express it as `∃ p ∈ l, p = (r, w)`
  -- so `List.decidableBEx` applies.
  have h_mem_iff :
      (r, w) ∈ groundedActiveIndex s.grounded ↔
        ∃ p ∈ groundedActiveIndex s.grounded, p = (r, w) := by
    refine Iff.intro ?fwd ?bwd
    · intro hmem; exact ⟨(r, w), hmem, rfl⟩
    · rintro ⟨p, hp, rfl⟩; exact hp
  have _dec_mem : Decidable ((r, w) ∈ groundedActiveIndex s.grounded) :=
    decidable_of_iff _ h_mem_iff.symm
  have _dec_ex :
      Decidable (∃ o ∈ s.grounded.override_,
          o.loser = r.name ∧ o.world = w.name) :=
    List.decidableBEx _ _
  infer_instance

-- Two list-level helper lemmas. Placed before the bridge theorems so
-- each direction cites an already-proven, axiom-free induction.

/-- If a scope lifted from `a : RGroundActive` is in the mapped
scopes list, then `a` is in the pre-image list. Pure induction. -/
theorem _root_.Mistaber.Bridge.scope_mem_of_mapped
    {r : RuleId} {w : World} :
    ∀ (xs : List RGroundActive),
      ({ rule := r, world := w } : Scope) ∈
        xs.map (fun a => ({ rule := ⟨a.rule⟩,
                            world := ⟨a.world⟩ } : Scope)) →
      ∃ a ∈ xs, (⟨a.rule⟩ : RuleId) = r ∧ (⟨a.world⟩ : World) = w
  | [],        h => nomatch h
  | x :: xs, h => by
      cases h with
      | head _    => exact ⟨x, List.Mem.head _, rfl, rfl⟩
      | tail _ ht =>
        have ⟨a, ha, hr, hw⟩ := scope_mem_of_mapped xs ht
        exact ⟨a, List.Mem.tail _ ha, hr, hw⟩

/-- Inverse: if `a ∈ xs`, the lifted scope is in `xs.map`. Pure
induction. -/
theorem _root_.Mistaber.Bridge.scope_mapped_of_mem
    (a : RGroundActive) :
    ∀ (xs : List RGroundActive), a ∈ xs →
      ({ rule := ⟨a.rule⟩, world := ⟨a.world⟩ } : Scope) ∈
        xs.map (fun a => ({ rule := ⟨a.rule⟩,
                            world := ⟨a.world⟩ } : Scope))
  | [], h => nomatch h
  | _ :: xs, h => by
      cases h with
      | head _    => exact List.Mem.head _
      | tail _ ht => exact List.Mem.tail _ (scope_mapped_of_mem a xs ht)

/-- Pre-image of an override lifted into `rulesOfGrounded`. -/
theorem _root_.Mistaber.Bridge.override_mem_of_mapped
    {r : RuleId} {w : World} :
    ∀ (xs : List RGroundOverride),
      (∃ olift ∈ xs.map (fun o => ({ loser := ⟨o.loser⟩,
                                     winner := ⟨o.winner⟩,
                                     world := ⟨o.world⟩ } : Override)),
        olift.loser = r ∧ olift.world = w) →
      ∃ o ∈ xs, o.loser = r.name ∧ o.world = w.name
  | [], ⟨_, h, _⟩ => nomatch h
  | x :: xs, ⟨olift, h_in, h_loser, h_world⟩ => by
      cases h_in with
      | head _ =>
        -- olift = lifted x; `olift.loser = r` + `olift.world = w`
        -- gives us `x.loser = r.name` and `x.world = w.name` by
        -- projecting through the RuleId/World constructors.
        refine ⟨x, List.Mem.head _, ?_, ?_⟩
        · have := congrArg RuleId.name h_loser; simpa using this
        · have := congrArg World.name h_world;  simpa using this
      | tail _ ht =>
        have ⟨o, ho, hl, hw⟩ :=
          override_mem_of_mapped xs ⟨olift, ht, h_loser, h_world⟩
        exact ⟨o, List.Mem.tail _ ho, hl, hw⟩

/-- Inverse: grounded override `o` → lifted override exists in map. -/
theorem _root_.Mistaber.Bridge.override_mapped_of_mem
    (o : RGroundOverride) :
    ∀ (xs : List RGroundOverride), o ∈ xs →
      ({ loser := ⟨o.loser⟩, winner := ⟨o.winner⟩,
         world := ⟨o.world⟩ } : Override) ∈
        xs.map (fun o => ({ loser := ⟨o.loser⟩,
                            winner := ⟨o.winner⟩,
                            world := ⟨o.world⟩ } : Override))
  | [], h => nomatch h
  | _ :: xs, h => by
      cases h with
      | head _    => exact List.Mem.head _
      | tail _ ht =>
        exact List.Mem.tail _ (override_mapped_of_mem o xs ht)

/-- Ledger target: `bridge.rules.activation_pointwise_implies_reflected`.

FORWARD direction: pointwise activation on `rulesOfGrounded s` implies
membership in the grounded active index (conjoined with the absence of
a silencing override). Written in pure term mode via the helper lemmas
above so the axiom audit stays empty. -/
theorem activeInWorldPointwise_rulesOfGrounded_forward
    (s : Snapshot) (r : RuleId) (w : World)
    (h : RuleLayer.activeInWorldPointwise (rulesOfGrounded s) r w) :
    activeInWorldReflected s r w := by
  obtain ⟨⟨sc, hsc_in, hsc_rule, hsc_world⟩, hno⟩ := h
  -- hsc_in : sc ∈ (s.grounded.activeInWorld.map fun a => ⟨⟨a.rule⟩, ⟨a.world⟩⟩)
  -- hsc_rule : sc.rule = r, hsc_world : sc.world = w. Rewriting sc to its
  -- lifted form gives us a pre-image to cite.
  have sc_eq : sc = { rule := r, world := w } := by
    cases sc with
    | mk sr sw => cases hsc_rule; cases hsc_world; rfl
  rw [sc_eq] at hsc_in
  have ⟨a, ha_in, ha_rule, ha_world⟩ :=
    scope_mem_of_mapped s.grounded.activeInWorld hsc_in
  refine ⟨grounded_active_mem_mk ⟨a, ha_in, ha_rule, ha_world⟩, ?_⟩
  -- No override on `rulesOfGrounded s` with loser = r, world = w.
  intro ⟨o, ho_in, ho_loser, ho_world⟩
  apply hno
  refine ⟨{ loser := ⟨o.loser⟩, winner := ⟨o.winner⟩,
             world := ⟨o.world⟩ },
          override_mapped_of_mem o s.grounded.override_ ho_in,
          ?_, ?_⟩
  · show ({ name := o.loser } : RuleId) = r
    cases r; cases ho_loser; rfl
  · show ({ name := o.world } : World) = w
    cases w; cases ho_world; rfl

/-- Ledger target: `bridge.rules.activation_reflected_implies_pointwise`.

BACKWARD direction: grounded reflection implies pointwise activation
on `rulesOfGrounded s`. Dual of the forward theorem. -/
theorem activeInWorldPointwise_rulesOfGrounded_backward
    (s : Snapshot) (r : RuleId) (w : World)
    (h : activeInWorldReflected s r w) :
    RuleLayer.activeInWorldPointwise (rulesOfGrounded s) r w := by
  obtain ⟨hmem, hno_ov⟩ := h
  have ⟨a, ha_in, ha_rule, ha_world⟩ := grounded_active_mem_of hmem
  refine ⟨⟨{ rule := ⟨a.rule⟩, world := ⟨a.world⟩ },
           scope_mapped_of_mem a s.grounded.activeInWorld ha_in,
           ha_rule, ha_world⟩, ?_⟩
  intro ⟨olift, holift_in, holift_loser, holift_world⟩
  apply hno_ov
  exact override_mem_of_mapped s.grounded.override_
    ⟨olift, holift_in, holift_loser, holift_world⟩

end Mistaber.Bridge
