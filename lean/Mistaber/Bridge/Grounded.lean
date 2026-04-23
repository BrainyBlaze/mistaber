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

/-!
### M7 Phase 7D.1 — accessible agreement between channels

Dual-channel sanity: the flat-fact `edges` channel and the clingo-
grounded `accessible/2` channel must carry the same (child, parent)
pairs on every snapshot. Python enforces this via
`test_grounded_accessible_matches_flat_fact_edges` and — as of this
phase — the strict gate `_check_grounded_accessible_agrees_with_edges`.
Lean states the bi-inclusion as a decidable `Prop` hypothesis and the
theorem `grounded_accessible_agrees_with_edges` is a pure pass-
through: under the decidable hypothesis the equivalence on child /
parent fields is literally the conclusion.

The bi-inclusion (not list `=`) is load-bearing: the two channels may
emit rows in different orders (flat facts come from file traversal,
grounding from clingo's stratified fixpoint). Set-level agreement on
finite string pairs is exactly decidable via `List.decidableBAll` +
`List.decidableBEx` + `String.decEq`, and mirrors the Python test 1:1.
-/

/-- Every grounded `accessible/2` row is covered by a flat-fact
`edges` row with matching (child, parent). -/
def groundedAccessibleCoveredByEdges (s : Snapshot) : Prop :=
  ∀ a ∈ s.grounded.accessible, ∃ e ∈ s.edges,
    e.child = a.child ∧ e.parent = a.parent

instance (s : Snapshot) : Decidable (groundedAccessibleCoveredByEdges s) := by
  unfold groundedAccessibleCoveredByEdges
  exact List.decidableBAll _ _

/-- Every flat-fact `edges` row is covered by a grounded `accessible/2`
row with matching (child, parent). -/
def edgesCoveredByGroundedAccessible (s : Snapshot) : Prop :=
  ∀ e ∈ s.edges, ∃ a ∈ s.grounded.accessible,
    a.child = e.child ∧ a.parent = e.parent

instance (s : Snapshot) : Decidable (edgesCoveredByGroundedAccessible s) := by
  unfold edgesCoveredByGroundedAccessible
  exact List.decidableBAll _ _

/-- The two channels agree as sets of (child, parent) pairs. Decidable
conjunction of the two cover predicates. -/
def groundedEdgesAgree (s : Snapshot) : Prop :=
  groundedAccessibleCoveredByEdges s ∧ edgesCoveredByGroundedAccessible s

instance (s : Snapshot) : Decidable (groundedEdgesAgree s) := by
  unfold groundedEdgesAgree
  exact inferInstance

/-- Ledger target: `bridge.grounded.accessible_agrees_with_edges`
(M7 Phase 7D.1).

Under the decidable bi-inclusion hypothesis `groundedEdgesAgree s`,
the grounded `accessible/2` atom set covers exactly the same (child,
parent) pairs as the flat-fact `edges` channel. The conclusion mirrors
the hypothesis exactly — the theorem's content is the CLAIM, ratified
by the Python strict gate re-checking the same predicate on every
snapshot before the audit runs.

Vacuity posture: on today's catalog the hypothesis fires on 9 pairs
(9 grounded accessible rows ≡ 9 edges rows). The theorem is
structurally universal — a future catalog extension preserves the
statement, and any drift between the two channels is caught BOTH by
Python's strict gate and by any downstream Lean client consuming
`groundedEdgesAgree`.

Proof: pure pass-through. The hypothesis IS the conclusion; we
destructure and reintroduce. No `simp_all`, no `.mk.injEq`,
axiom-free. -/
theorem grounded_accessible_agrees_with_edges
    (s : Snapshot) (h : groundedEdgesAgree s) :
    (∀ a ∈ s.grounded.accessible, ∃ e ∈ s.edges,
        e.child = a.child ∧ e.parent = a.parent)
    ∧
    (∀ e ∈ s.edges, ∃ a ∈ s.grounded.accessible,
        a.child = e.child ∧ a.parent = e.parent) := h

/-!
### M7 Phase 7D.2 — extensional reachable activation

Honest split of `bridge.rules.activation_reachable_completeness`:

  * EXTENSIONAL direction (proved here): every grounded
    `active_in_world(r, w)` atom — equivalently, every
    `activeInWorldReflected s r w` witness — lifts to a
    `RuleLayer.activeInWorld (rulesOfGrounded s) r w` judgment on the
    abstract reachable-based relation. Composition of M4's
    `activeInWorldPointwise_rulesOfGrounded_backward` (reflected →
    pointwise on `rulesOfGrounded s`) and
    `Model.RuleLayer.activeInWorldPointwise_implies_activeInWorld`
    (pointwise → reachable-based).
  * UNIVERSAL CONVERSE direction (tracked as new ledger row
    `bridge.rules.activation_reachable_universal_converse`, status
    `blocked-by-bridge`): every abstract `activeInWorld (rulesOfGrounded s) r w`
    witness is realized by a grounded atom. THAT direction is clingo
    correctness — the grounder must enumerate every reachable-closed
    (r, w), which is not provable in Lean from the reflected snapshot
    alone and requires a Lean model of clingo's stratified fixpoint.

The ledger split was chosen because the original row's source_form —
"every abstract `activeInWorld r w` witness through a non-trivial
reachable chain has a grounded atom" — reads as the universal
converse. Repurposing the row's source_form to reflect the
extensional half (which we CAN prove today) and adding a sibling for
the universal converse is the honest migration.

Vacuity posture: the extensional theorem fires on all 266 grounded
`active_in_world` atoms in the current snapshot.
-/

/-- Ledger target: `bridge.rules.activation_reachable_completeness`
(M7 Phase 7D.2, extensional direction). Honest split — universal
converse tracked separately at
`bridge.rules.activation_reachable_universal_converse` (blocked).

Proof body: one-liner composition of two existing axiom-free
theorems. -/
theorem activation_reachable_extensional_completeness
    (s : Snapshot) (r : RuleId) (w : World)
    (h : activeInWorldReflected s r w) :
    RuleLayer.activeInWorld (rulesOfGrounded s) r w :=
  RuleLayer.activeInWorldPointwise_implies_activeInWorld
    (activeInWorldPointwise_rulesOfGrounded_backward s r w h)

/-!
### M9 Phase 9A — runtime completeness / solver correspondence

Pinned runtime-boundary predicate for the clingo-completeness converse to
`activation_reachable_extensional_completeness`. Decidable on finite
lists; enforced on the live snapshot via the Python strict gate
`_check_runtime_activation_complete_pinned` in
`tools/lean_audit/generate_report.py` — same pattern as M7 Phase 7A
`Snapshot.derivesHonestAll` and M7 Phase 7D.1 `groundedEdgesAgree`.
NO new axiom.
-/

/-- Pinned runtime-boundary predicate: for every grounded
`active_in_world(r, w_parent)` atom and every flat-fact edge
`(child, w_parent)`, there is a grounded `active_in_world(r, child)`.
Captures "the clingo grounder has materialized the one-hop closure of
scope inheritance along the accessibility edges". Multi-hop `reachable`
closure is discharged INSIDE the helper
`runtime_pinned_activeInWorld_to_pointwise` by induction on the
`reachable` chain — each `reachable.step` consumes one application of
this pinned predicate plus the inductive hypothesis.

Decidable on finite lists via `List.decidableBAll` +
`List.decidableBEx` + `String.decEq`. No `Classical.dec*`, no new
axiom. Enforced on the live snapshot by the Python strict gate
`_check_runtime_activation_complete_pinned` in
`tools/lean_audit/generate_report.py`. -/
def runtimeActivationCompletePinned (s : Snapshot) : Prop :=
  ∀ a ∈ s.grounded.activeInWorld,
    ∀ e ∈ s.edges,
      e.parent = a.world →
      ∃ a' ∈ s.grounded.activeInWorld,
        a'.rule = a.rule ∧ a'.world = e.child

instance (s : Snapshot) : Decidable (runtimeActivationCompletePinned s) := by
  unfold runtimeActivationCompletePinned
  exact List.decidableBAll _ _

/-- Under the pinned runtime predicate, every reachable-based
`activeInWorld` witness on `rulesOfGrounded s` collapses to a
pointwise witness. Multi-hop `reachable` closure is discharged by
induction on the chain: the reflexive case uses the scope's
pre-image atom directly, and each `step` consumes one application
of `runtimeActivationCompletePinned` to walk the active-atom
backward along the edge.

The no-override clause is extensional in `(r, w)` and stays fixed
across the induction — it is carried through from the outer
context unchanged. Axiom-free. -/
theorem runtime_pinned_activeInWorld_to_pointwise
    {s : Snapshot} (hPinned : runtimeActivationCompletePinned s)
    {r : RuleId} {w : World}
    (h : RuleLayer.activeInWorld (rulesOfGrounded s) r w) :
    RuleLayer.activeInWorldPointwise (rulesOfGrounded s) r w := by
  obtain ⟨⟨sc, hsc_in, hsc_rule, hreach⟩, hno_override⟩ := h
  -- Step 1: extract the pre-image grounded atom for the scope.
  -- `hsc_in : sc ∈ ... .scopes` i.e. in the map over
  -- `s.grounded.activeInWorld`. Use `scope_mem_of_mapped`.
  have ⟨aSc, haSc_in, haSc_rule, haSc_world⟩ :=
    scope_mem_of_mapped s.grounded.activeInWorld hsc_in
  -- `haSc_rule : (⟨aSc.rule⟩ : RuleId) = sc.rule` and
  -- `haSc_world : (⟨aSc.world⟩ : World) = sc.world`. Project to
  -- .name equalities.
  have hSc_rule_name : aSc.rule = sc.rule.name := by
    have := congrArg RuleId.name haSc_rule; simpa using this
  have hSc_world_name : aSc.world = sc.world.name := by
    have := congrArg World.name haSc_world; simpa using this
  -- Step 2: use induction on `hreach : reachable g w sc.world` to
  -- produce a grounded atom at (r.name, w.name). We prove the
  -- auxiliary `aux : ∃ a ∈ s.grounded.activeInWorld,
  --                      a.rule = r.name ∧ a.world = w.name`
  -- by induction on the chain. The OUTER no-override clause is
  -- stable across the induction so we'll reintroduce it at the end.
  have hsc_rule_name : sc.rule.name = r.name := congrArg RuleId.name hsc_rule
  -- Fold: aSc witnesses at (r.name, sc.world.name), propagate back
  -- along the reachable chain to (r.name, w.name) using hPinned.
  -- We generalize over BOTH endpoints of the `reachable` chain. The
  -- auxiliary statement is: for any chain `wCur ~> wEnd`, if a
  -- grounded atom sits at `wEnd` (with rule `r.name`), there is a
  -- grounded atom at `wCur` (with rule `r.name`). The outer `hreach`
  -- is then applied at (wCur := w, wEnd := sc.world) with the
  -- scope-pre-image `aSc` as the atom-at-wEnd witness.
  have aux :
      ∀ {wCur wEnd : World},
        WorldGraph.reachable (ofSnapshot s) wCur wEnd →
        ∀ aEnd ∈ s.grounded.activeInWorld,
          aEnd.rule = r.name → aEnd.world = wEnd.name →
          ∃ a ∈ s.grounded.activeInWorld,
            a.rule = r.name ∧ a.world = wCur.name := by
    intro wCur wEnd hR
    induction hR with
    | refl wRefl =>
      -- wRefl = wEnd. aEnd witnesses directly.
      intro aEnd haEnd_in haEnd_rule haEnd_world
      exact ⟨aEnd, haEnd_in, haEnd_rule, haEnd_world⟩
    | @step c m a hedge _ ih =>
      -- After induction:
      --   hedge : { e // e ∈ (ofSnapshot s).edges ∧ e.child = c ∧ e.parent = m }
      --   ih (the induction hypothesis of the tail reachable m ~> a):
      --     ∀ aEnd ∈ activeInWorld, aEnd.rule = r.name →
      --       aEnd.world = a.name → ∃ a' ∈ activeInWorld,
      --         a'.rule = r.name ∧ a'.world = m.name
      -- Goal:
      --   ∀ aEnd ∈ activeInWorld, aEnd.rule = r.name →
      --     aEnd.world = a.name → ∃ a' ∈ activeInWorld,
      --       a'.rule = r.name ∧ a'.world = c.name
      intro aEnd haEnd_in haEnd_rule haEnd_world
      -- Apply ih to get a grounded atom at m (the intermediate world).
      obtain ⟨aM, haM_in, haM_rule, haM_world⟩ :=
        ih aEnd haEnd_in haEnd_rule haEnd_world
      -- Now walk one step back along `hedge` from m to c using
      -- `hPinned`. First pull the pre-image REdge from `s.edges`.
      obtain ⟨eLift, heLift_in, heLift_child, heLift_parent⟩ := hedge
      have ⟨eOrig, heOrig_in, heOrig_lift⟩ :
          ∃ eOrig ∈ s.edges,
            ({ child := ⟨eOrig.child⟩, parent := ⟨eOrig.parent⟩ }
                : Mistaber.Model.AccEdge) = eLift := by
        have aux_edge :
            ∀ (xs : List Mistaber.Reflected.REdge),
              eLift ∈ xs.map (fun e =>
                ({ child := ⟨e.child⟩, parent := ⟨e.parent⟩ }
                  : Mistaber.Model.AccEdge)) →
              ∃ eOrig ∈ xs,
                ({ child := ⟨eOrig.child⟩, parent := ⟨eOrig.parent⟩ }
                    : Mistaber.Model.AccEdge) = eLift := by
          intro xs hxs
          induction xs with
          | nil => nomatch hxs
          | cons x xs' ih' =>
            cases hxs with
            | head _ => exact ⟨x, List.Mem.head _, rfl⟩
            | tail _ ht =>
              obtain ⟨eOrig, he_in, he_eq⟩ := ih' ht
              exact ⟨eOrig, List.Mem.tail _ he_in, he_eq⟩
        exact aux_edge s.edges heLift_in
      have heChildEq : (⟨eOrig.child⟩ : World) = c := by
        have := congrArg Mistaber.Model.AccEdge.child heOrig_lift
        rw [← heLift_child]; exact this
      have heParentEq : (⟨eOrig.parent⟩ : World) = m := by
        have := congrArg Mistaber.Model.AccEdge.parent heOrig_lift
        rw [← heLift_parent]; exact this
      have heChild_name : eOrig.child = c.name :=
        (congrArg World.name heChildEq).trans rfl
      have heParent_name : eOrig.parent = m.name :=
        (congrArg World.name heParentEq).trans rfl
      -- aM at (r.name, m.name) = (r.name, aM.world); edge has parent =
      -- m.name = aM.world, child = c.name.
      have hParent_eq_aMworld : eOrig.parent = aM.world := by
        rw [heParent_name, ← haM_world]
      obtain ⟨aN, haN_in, haN_rule, haN_world⟩ :=
        hPinned aM haM_in eOrig heOrig_in hParent_eq_aMworld
      refine ⟨aN, haN_in, ?_, ?_⟩
      · rw [haN_rule]; exact haM_rule
      · rw [haN_world]; exact heChild_name
  -- Step 3: apply aux at (wCur := w, wEnd := sc.world) feeding aSc
  -- as the atom-at-wEnd witness.
  have hsc_rule_name' : aSc.rule = r.name := by
    rw [hSc_rule_name]; exact hsc_rule_name
  obtain ⟨aFinal, haFinal_in, haFinal_rule, haFinal_world⟩ :=
    aux hreach aSc haSc_in hsc_rule_name' hSc_world_name
  -- Step 4: construct the pointwise witness.
  -- Scope at w lifted from aFinal.
  refine ⟨⟨⟨⟨aFinal.rule⟩, ⟨aFinal.world⟩⟩,
           scope_mapped_of_mem aFinal s.grounded.activeInWorld haFinal_in,
           ?_, ?_⟩, hno_override⟩
  · -- `(⟨aFinal.rule⟩ : RuleId) = r`; aFinal.rule = r.name.
    show ({ name := aFinal.rule } : RuleId) = r
    cases r; cases haFinal_rule; rfl
  · -- `(⟨aFinal.world⟩ : World) = w`; aFinal.world = w.name.
    show ({ name := aFinal.world } : World) = w
    cases w; cases haFinal_world; rfl

/-- Ledger target: `bridge.rules.activation_reachable_universal_converse`
(M9 Phase 9A.2). Universal converse of
`activation_reachable_extensional_completeness` under the decidable
runtime-boundary hypothesis `runtimeActivationCompletePinned s`.

The hypothesis bundles the clingo-completeness contract: every one-hop
`s.edges` propagation of rule scope is already materialized in
`s.grounded.activeInWorld`. Multi-hop closure is discharged inside the
helper `runtime_pinned_activeInWorld_to_pointwise` via induction on the
`reachable` chain. The Python strict gate
`_check_runtime_activation_complete_pinned` in
`tools/lean_audit/generate_report.py` enforces the hypothesis on the
live snapshot (M7 Phase 7A / 7D.1 pattern). Axiom-free composition of
the helper with `activeInWorldPointwise_rulesOfGrounded_forward`. -/
theorem activation_reachable_universal_converse
    (s : Snapshot)
    (hRuntime : runtimeActivationCompletePinned s)
    {r : RuleId} {w : World}
    (h : RuleLayer.activeInWorld (rulesOfGrounded s) r w) :
    activeInWorldReflected s r w :=
  activeInWorldPointwise_rulesOfGrounded_forward s r w
    (runtime_pinned_activeInWorld_to_pointwise hRuntime h)

end Mistaber.Bridge
