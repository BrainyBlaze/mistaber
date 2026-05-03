/-
Bridge: reflected snapshot → abstract `KripkeLayer`.

MILESTONE 5 STATUS (2026-04-22 redesign, Phase 1 closed):
`#print axioms` on every declaration below returns "does not
depend on any axioms". The module is now audit-eligible; the
Phase 2 work promotes the ledger row
`bridge.kripke.holds.reflected_implies_abstract` from
`blockedByBridge` to `proved` by wiring the Audit seed.

History — why this file was REFERENCE-ONLY before milestone 5:

  * `Mistaber.Model.PropTerm` was `{ repr : String }`
  * `propTermOf` injected via `canonicalRepr`, which uses
    `String.intercalate` — and Lean core String operations pull
    `propext` transitively
  * `assertionsOfHoldsVia` also used `match a.origin with | .asserted
    => ... | _ => ...`; the wildcard arm over an inductive with the
    `.inherited (String)` constructor pulled `propext` a second,
    independent time

Milestone 5 Phase 1 redesign (`docs/superpowers/plans/
2026-04-22-milestone-5-zero-axiom-bridge-closure.md`):

  * `PropTerm` is now `{ predicate : String, args : List String }`
    — a structural mirror of `RPropTerm`. `canonicalRepr` is kept
    PRESENTATION-ONLY for debug / audit reporting and is no longer
    on the path into any `proved` row's theorem statement.
  * `propTermOf` is a pure field-copy — no String transit.
  * `assertionsOfHoldsVia` / `endorsementsOfHoldsVia` now enumerate
    all three `RHoldsOrigin` arms explicitly (no `_ => ...`
    wildcard), removing the second propext source.

Scope (spec §6.1 / F1 + narrowing note, preserved for context):

* The Phase D theorem targets the direct-origin fragment of
  `holds_via`: atoms with `origin = asserted` or
  `origin = endorsed`. These lift to `holds.asserted` and
  `holds.endorsed` respectively via direct constructor application.
* The `inherited` origin case requires a well-founded recursion on
  the holds_via list to chain back to a direct-origin source atom.
  That closure argument is tracked as its own row
  `bridge.kripke.holds.reflected_implies_abstract_inherited` and
  is milestone-5 Phase 3 work.

AXIOM-HYGIENE CONVENTION (milestone 5, docs/superpowers/plans/
2026-04-22-milestone-5-zero-axiom-bridge-closure.md):

Every proof in this module (and in `Bridge/Rules.lean`) must be
axiom-free under `#print axioms <decl>`. Never use `simp_all` or
Lean-auto-generated `.mk.injEq` on structure equalities — both
pull `propext` from Lean core. Also avoid `| _ => ...` wildcard
arms on `match` over inductives with constructors that carry
payloads; enumerate every constructor explicitly. Use instead
direct `cases`/`rfl`/`subst`/`congrArg` and structural
list-membership induction. Reference patterns:
`Bridge/Grounded.lean:246-273` (list induction helpers),
`Bridge/Rules.lean:46-61` (anonymous-constructor mirroring),
this file's `assertionsOfHoldsVia` (explicit-arm enumeration).
-/

import Mistaber.Bridge.WorldGraph
import Mistaber.Model.Kripke
import Mistaber.Reflected.Atom

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-- Extract Assertions from the `asserted`-origin typed `holds_via`
atoms in a list. Each contributes exactly one `Assertion` via
`propTermOf` injection. Defined by direct structural recursion with
EXPLICIT enumeration of all `RHoldsOrigin` constructors — the
shorthand `| _ => ...` wildcard over an inductive pulls `propext`
via Lean's default elaboration of the fall-through arm (milestone 5
§3.4 note). Keeping the three arms explicit preserves zero-axiom
status for every downstream membership lemma. -/
def assertionsOfHoldsVia : List RHoldsViaAtom → List Assertion
  | []       => []
  | a :: as  =>
    match a.origin with
    | .asserted     => { world := ⟨a.world⟩, prop := propTermOf a.term }
                        :: assertionsOfHoldsVia as
    | .endorsed     => assertionsOfHoldsVia as
    | .inherited _  => assertionsOfHoldsVia as

/-- Endorsements induced by a typed `holds_via` list.

Milestone 4: only `.endorsed`-origin atoms contributed endorsements,
tagged `"endorse_direct"`, and the `.inherited` arm dropped the atom.
Milestone 6 Phase A (Task 2) extends the function so `.inherited`
atoms also contribute an endorsement, tagged `"endorse_inherit"`, at
the CHILD world (`a.world`). Rationale: the abstract
`KripkeLayer.holds.inherited` constructor consumes an endorsement
record whose `world = child`, `prop = p`, `mode = "endorse_inherit"`;
emitting one here lets the inherited-soundness theorem supply that
record directly from the scenario's reflected data instead of having
to synthesize it out of thin air.

Same explicit-arm discipline as `assertionsOfHoldsVia` — no wildcard
matching — to keep the function axiom-free under `#print axioms`. -/
def endorsementsOfHoldsVia : List RHoldsViaAtom → List Endorsement
  | []       => []
  | a :: as  =>
    match a.origin with
    | .asserted     => endorsementsOfHoldsVia as
    | .endorsed     => { world := ⟨a.world⟩, prop := propTermOf a.term,
                         mode  := "endorse_direct" }
                        :: endorsementsOfHoldsVia as
    | .inherited _  => { world := ⟨a.world⟩, prop := propTermOf a.term,
                         mode  := "endorse_inherit" }
                        :: endorsementsOfHoldsVia as

/-- Reconstruct an abstract `KripkeLayer` from the snapshot and one
of its scenarios. Graph comes from the snapshot's lifted world graph;
direct-origin atoms contribute Assertions / Endorsements. -/
def kripkeOfScenario (s : Snapshot) (sc : RScenario) : KripkeLayer :=
  { graph        := ofSnapshot s
    assertions   := assertionsOfHoldsVia sc.holdsVia
    endorsements := endorsementsOfHoldsVia sc.holdsVia }

/-- Helper: an `asserted`-origin atom's induced `Assertion` is a
member of `assertionsOfHoldsVia` on its own list. Proved by direct
list induction, axiom-free. -/
theorem asserted_atom_lifts_to_membership
    (l : List RHoldsViaAtom) (hv : RHoldsViaAtom)
    (hin : hv ∈ l) (hass : hv.origin = .asserted) :
    ({ world := ⟨hv.world⟩, prop := propTermOf hv.term } : Assertion) ∈
      assertionsOfHoldsVia l := by
  induction l with
  | nil => cases hin
  | cons a as ih =>
    cases hin with
    | head _ =>
      -- Cons binder `a` unified with `hv`. Destructure `hv` into
      -- its fields, substitute via `hass` to make the origin a
      -- literal `.asserted`, then reduce by `rfl`.
      obtain ⟨origin, term, world, immediateRule, sourceRule⟩ := hv
      -- `hass : origin = .asserted` now.
      subst hass
      -- After subst, the goal's `assertionsOfHoldsVia (⟨.asserted, ...⟩ :: as)`
      -- reduces definitionally to the cons-arm.
      exact List.Mem.head _
    | tail _ hrest =>
      -- Case on a.origin via destructuring into fields + subst.
      have hin_rest := ih hrest
      obtain ⟨origin, term, world, immediateRule, sourceRule⟩ := a
      cases origin with
      | asserted => exact List.Mem.tail _ hin_rest
      | endorsed => exact hin_rest
      | inherited _ => exact hin_rest

/-- Helper: an `endorsed`-origin atom's induced `Endorsement` is a
member of `endorsementsOfHoldsVia` on its own list. Same shape as
`asserted_atom_lifts_to_membership`. -/
theorem endorsed_atom_lifts_to_membership
    (l : List RHoldsViaAtom) (hv : RHoldsViaAtom)
    (hin : hv ∈ l) (hend : hv.origin = .endorsed) :
    ({ world := ⟨hv.world⟩, prop := propTermOf hv.term,
       mode := "endorse_direct" } : Endorsement) ∈
      endorsementsOfHoldsVia l := by
  induction l with
  | nil => cases hin
  | cons a as ih =>
    cases hin with
    | head _ =>
      obtain ⟨origin, term, world, immediateRule, sourceRule⟩ := hv
      subst hend
      exact List.Mem.head _
    | tail _ hrest =>
      have hin_rest := ih hrest
      obtain ⟨origin, term, world, immediateRule, sourceRule⟩ := a
      cases origin with
      | asserted => exact hin_rest
      | endorsed => exact List.Mem.tail _ hin_rest
      | inherited _ => exact List.Mem.tail _ hin_rest

/-- Milestone 6 Phase A (Task 2): an `.inherited`-origin atom's induced
`"endorse_inherit"` `Endorsement` is a member of
`endorsementsOfHoldsVia` on its own list. Same shape as
`endorsed_atom_lifts_to_membership`; destructuring on `hv.origin` uses
an anonymous constructor pattern because `RHoldsOrigin.inherited`
carries a `String` payload (the source world). -/
theorem inherited_atom_lifts_to_endorsement_membership
    (l : List RHoldsViaAtom) (hv : RHoldsViaAtom) (src : String)
    (hin : hv ∈ l) (hinh : hv.origin = .inherited src) :
    ({ world := ⟨hv.world⟩, prop := propTermOf hv.term,
       mode := "endorse_inherit" } : Endorsement) ∈
      endorsementsOfHoldsVia l := by
  induction l with
  | nil => cases hin
  | cons a as ih =>
    cases hin with
    | head _ =>
      obtain ⟨origin, term, world, immediateRule, sourceRule⟩ := hv
      subst hinh
      exact List.Mem.head _
    | tail _ hrest =>
      have hin_rest := ih hrest
      obtain ⟨origin, term, world, immediateRule, sourceRule⟩ := a
      cases origin with
      | asserted => exact hin_rest
      | endorsed => exact List.Mem.tail _ hin_rest
      | inherited _ => exact List.Mem.tail _ hin_rest

/-- Structural sanity: one-element inherited-origin list produces an
`"endorse_inherit"` endorsement at the child world. Kept inline so any
regression in the Task 2 `.inherited` arm fails here before cascading
into the inherited-soundness theorem. -/
example (t : RPropTerm) (child parent : String) :
    ({ world := ⟨child⟩, prop := propTermOf t, mode := "endorse_inherit" }
      : Endorsement)
      ∈ endorsementsOfHoldsVia
        [{ origin := .inherited parent, term := t, world := child,
           immediateRule := "", sourceRule := "" }] :=
  List.Mem.head _

/-- Ledger target: `bridge.kripke.holds.reflected_implies_abstract`
(F1 renamed from the retired `bridge.kripke.evaluator_agrees`).

MILESTONE 5 PHASE 1 STATUS (2026-04-22): this theorem and its
two helper lemmas are AXIOM-FREE under `#print axioms`. The
proof body below is unchanged from milestone 4 — the propext
leak was structural (see file docstring) and was closed by the
PropTerm / `match .. | _ => ..` redesign at the *definition*
layer, not by a proof-body edit. Ledger promotion from
`blockedByBridge` to `proved` is Phase 2 (Audit seed + ledger
migration).

DIRECT-ORIGIN fragment (milestone 4 Phase D narrowing): every typed
`holds_via` atom with origin in `{asserted, endorsed}` lifts to an
abstract `holds` judgment on the reconstructed Kripke layer for
that scenario.

The `inherited`-origin case requires a well-founded recursion on
the holds_via list — it is tracked as a separate row
`bridge.kripke.holds.reflected_implies_abstract_inherited` and
is milestone-5 Phase 3 scope.

Proof: case on the origin. Asserted lifts via `holds.asserted` +
the direct-origin membership helper; endorsed lifts via
`holds.endorsed` + its twin helper. Both paths are axiom-free. -/
theorem reflected_implies_abstract
    (s : Snapshot) (sc : RScenario)
    (hv : RHoldsViaAtom) (hin : hv ∈ sc.holdsVia)
    (hdir : hv.origin = .asserted ∨ hv.origin = .endorsed) :
    (kripkeOfScenario s sc).holds (propTermOf hv.term) ⟨hv.world⟩ :=
  hdir.elim
    (fun hass =>
      KripkeLayer.holds.asserted
        (kripkeOfScenario s sc)
        ({ world := ⟨hv.world⟩, prop := propTermOf hv.term } : Assertion)
        (asserted_atom_lifts_to_membership sc.holdsVia hv hin hass))
    (fun hend =>
      KripkeLayer.holds.endorsed
        (kripkeOfScenario s sc)
        (propTermOf hv.term)
        ⟨hv.world⟩
        ({ world := ⟨hv.world⟩,
           prop  := propTermOf hv.term,
           mode  := "endorse_direct" } : Endorsement)
        (endorsed_atom_lifts_to_membership sc.holdsVia hv hin hend)
        rfl rfl)

/-- Milestone 6 Phase A (Task 4) inverse helper: every `Assertion` in
`assertionsOfHoldsVia l` comes from some `.asserted`-origin atom in
`l`. Direct list induction; axiom-free.

Converse of `asserted_atom_lifts_to_membership`: where the lift says
"asserted atoms land as assertions", this says "every assertion came
from an asserted atom". Needed by `abstract_implies_reflected` to
invert the `holds.asserted` constructor back into a typed
`RHoldsViaAtom`. -/
theorem assertion_membership_implies_holdsVia
    (l : List RHoldsViaAtom) (a : Assertion)
    (ha : a ∈ assertionsOfHoldsVia l) :
    ∃ hv, hv ∈ l ∧ hv.origin = .asserted ∧
      propTermOf hv.term = a.prop ∧ (⟨hv.world⟩ : World) = a.world := by
  induction l with
  | nil =>
    -- `assertionsOfHoldsVia [] = []` so `ha : a ∈ []` is impossible.
    cases ha
  | cons x xs ih =>
    -- Split on x.origin. In the `.asserted` arm the cons-equation of
    -- `assertionsOfHoldsVia` fires and we case on `ha` into head/tail.
    -- In the other two arms the cons-equation skips the head, so `ha`
    -- directly feeds `ih`.
    obtain ⟨origin, term, world, immediateRule, sourceRule⟩ := x
    cases origin with
    | asserted =>
      -- Goal list: `{world:=⟨world⟩, prop:=propTermOf term} :: assertionsOfHoldsVia xs`.
      cases ha with
      | head _ =>
        -- The head assertion IS from `x`. Provide it directly.
        refine ⟨⟨.asserted, term, world, immediateRule, sourceRule⟩,
          List.Mem.head _, rfl, ?_, ?_⟩ <;> rfl
      | tail _ hrest =>
        obtain ⟨hv, hin, horigin, hterm, hworld⟩ := ih hrest
        exact ⟨hv, List.Mem.tail _ hin, horigin, hterm, hworld⟩
    | endorsed =>
      obtain ⟨hv, hin, horigin, hterm, hworld⟩ := ih ha
      exact ⟨hv, List.Mem.tail _ hin, horigin, hterm, hworld⟩
    | inherited _ =>
      obtain ⟨hv, hin, horigin, hterm, hworld⟩ := ih ha
      exact ⟨hv, List.Mem.tail _ hin, horigin, hterm, hworld⟩

/-- Milestone 6 Phase A (Task 4) inverse helper, direct-mode variant.
Every `"endorse_direct"`-mode `Endorsement` in `endorsementsOfHoldsVia l`
comes from some `.endorsed`-origin atom in `l`.

Split from the inherit-mode inverse so each case avoids a wildcard
arm on the mode string (there is no `_` fallback we can take without
pulling propext on string equality decisions). -/
theorem direct_endorsement_membership_implies_holdsVia
    (l : List RHoldsViaAtom) (end_ : Endorsement)
    (hend : end_ ∈ endorsementsOfHoldsVia l)
    (hmode : end_.mode = "endorse_direct") :
    ∃ hv, hv ∈ l ∧ hv.origin = .endorsed ∧
      propTermOf hv.term = end_.prop ∧ (⟨hv.world⟩ : World) = end_.world := by
  induction l with
  | nil => cases hend
  | cons x xs ih =>
    obtain ⟨origin, term, world, immediateRule, sourceRule⟩ := x
    cases origin with
    | asserted =>
      -- `.asserted` skips in `endorsementsOfHoldsVia`; defer to ih.
      obtain ⟨hv, hin, ho, ht, hw⟩ := ih hend
      exact ⟨hv, List.Mem.tail _ hin, ho, ht, hw⟩
    | endorsed =>
      -- `.endorsed` emits an `"endorse_direct"` endorsement at the head.
      cases hend with
      | head _ =>
        refine ⟨⟨.endorsed, term, world, immediateRule, sourceRule⟩,
          List.Mem.head _, rfl, ?_, ?_⟩ <;> rfl
      | tail _ hrest =>
        obtain ⟨hv, hin, ho, ht, hw⟩ := ih hrest
        exact ⟨hv, List.Mem.tail _ hin, ho, ht, hw⟩
    | inherited src =>
      -- `.inherited` emits an `"endorse_inherit"` endorsement at the head.
      -- If `end_` is that head, `hmode` forces `"endorse_inherit" =
      -- "endorse_direct"` — a decidable string inequality, discharged
      -- axiom-free by `absurd h (by decide)`. The `head` case needs an
      -- explicit `have` to surface the literal equality: `cases` alone
      -- doesn't substitute `end_`'s mode into `hmode`.
      cases hend with
      | head _ =>
        -- Definitionally `{... mode := "endorse_inherit"}.mode =
        -- "endorse_inherit"`, so `hmode` rewrites to the literal form.
        have : ("endorse_inherit" : String) = "endorse_direct" := hmode
        exact absurd this (by decide)
      | tail _ hrest =>
        obtain ⟨hv, hin, ho, ht, hw⟩ := ih hrest
        exact ⟨hv, List.Mem.tail _ hin, ho, ht, hw⟩

/-- Milestone 6 Phase A (Task 4) inverse helper, inherit-mode variant.
Every `"endorse_inherit"`-mode `Endorsement` in
`endorsementsOfHoldsVia l` comes from some `.inherited _`-origin atom
in `l`. The existential also produces the source world `src` the
origin carries. -/
theorem inherit_endorsement_membership_implies_holdsVia
    (l : List RHoldsViaAtom) (end_ : Endorsement)
    (hend : end_ ∈ endorsementsOfHoldsVia l)
    (hmode : end_.mode = "endorse_inherit") :
    ∃ hv src, hv ∈ l ∧ hv.origin = .inherited src ∧
      propTermOf hv.term = end_.prop ∧ (⟨hv.world⟩ : World) = end_.world := by
  induction l with
  | nil => cases hend
  | cons x xs ih =>
    obtain ⟨origin, term, world, immediateRule, sourceRule⟩ := x
    cases origin with
    | asserted =>
      obtain ⟨hv, src, hin, ho, ht, hw⟩ := ih hend
      exact ⟨hv, src, List.Mem.tail _ hin, ho, ht, hw⟩
    | endorsed =>
      -- `.endorsed` emits an `"endorse_direct"` endorsement. If it's
      -- the head, `hmode` contradicts (same `have` + decide pattern as
      -- the direct-mode helper); else defer.
      cases hend with
      | head _ =>
        have : ("endorse_direct" : String) = "endorse_inherit" := hmode
        exact absurd this (by decide)
      | tail _ hrest =>
        obtain ⟨hv, src, hin, ho, ht, hw⟩ := ih hrest
        exact ⟨hv, src, List.Mem.tail _ hin, ho, ht, hw⟩
    | inherited src =>
      cases hend with
      | head _ =>
        refine ⟨⟨.inherited src, term, world, immediateRule, sourceRule⟩,
          src, List.Mem.head _, rfl, ?_, ?_⟩ <;> rfl
      | tail _ hrest =>
        obtain ⟨hv, src', hin, ho, ht, hw⟩ := ih hrest
        exact ⟨hv, src', List.Mem.tail _ hin, ho, ht, hw⟩

/-- M6 Phase A + M13 transitive extension. A chain witness from world
`w` for proposition `prop`, asserting that `sc.holdsVia` carries an
atom at `w` matching `prop` whose chain bottoms out at a direct-origin
ancestor (asserted/endorsed) with valid accessibility edges along
every hop.

Two constructors:

  * `direct` — base case. The atom at `w` is itself directly asserted
    or endorsed; no further hops needed.
  * `step` — inductive case. The atom at `w` has `inherited parentSrc`
    origin, with an accessibility edge `(w, parentSrc)` in the lifted
    world graph and a recursive chain witness from `parentSrc`.

The structure mirrors the runtime: `kripke_rules.hll:61-66` emits one
`inherited(W_parent)` step per single hop; M12 propagates `sourceRule`
transitively; the chain unfolds the runtime steps into a Lean-proven
inductive witness. -/
inductive InheritedChain (s : Snapshot) (sc : RScenario) (prop : RPropTerm) :
    String → Prop where
  | direct (w : String)
      (atomHv : RHoldsViaAtom)
      (hAtom : atomHv ∈ sc.holdsVia)
      (hWorld : atomHv.world = w)
      (hTerm : atomHv.term = prop)
      (hDir : atomHv.origin = .asserted ∨ atomHv.origin = .endorsed) :
      InheritedChain s sc prop w
  | step (w parentSrc : String)
      (atomHv : RHoldsViaAtom)
      (hAtom : atomHv ∈ sc.holdsVia)
      (hWorld : atomHv.world = w)
      (hTerm : atomHv.term = prop)
      (hInh : atomHv.origin = .inherited parentSrc)
      (e : AccEdge) (heIn : e ∈ (ofSnapshot s).edges)
      (heChild : e.child = ⟨w⟩) (heParent : e.parent = ⟨parentSrc⟩)
      (hRec : InheritedChain s sc prop parentSrc) :
      InheritedChain s sc prop w

/-- M6 Phase A + M13 transitive extension. The scenario-level
precondition that licenses inherited-origin soundness.

For every inherited-origin typed atom `hv` with source `src`, there
must exist:

  * an accessibility edge `e ∈ (ofSnapshot s).edges` with
    `e.child = ⟨hv.world⟩` and `e.parent = ⟨src⟩` (immediate hop), and
  * an `InheritedChain` from `src` for `hv.term` (the chain from the
    immediate parent world bottoms out at a direct-origin ancestor).

M13 generalizes the original Phase A single-hop formulation. With the
levush world (`ashk_ah → levush → rema → mechaber`) introduced for
YD 87:4 bitul machloket, transitive chains are empirically present in
the snapshot (~126 atoms), so the gate must accept them. The Python
strict gate `_check_inherited_holds_via_parent_support` is the
operational mirror; both sides validate the chain bottoms out cleanly
with valid per-hop edges. -/
def inheritedParentSupport (s : Snapshot) (sc : RScenario) : Prop :=
  ∀ (hv : RHoldsViaAtom), hv ∈ sc.holdsVia →
    ∀ (src : String), hv.origin = .inherited src →
      (∃ (e : AccEdge), e ∈ (ofSnapshot s).edges ∧
         e.child = ⟨hv.world⟩ ∧ e.parent = ⟨src⟩)
      ∧
      InheritedChain s sc hv.term src

/-- Soundness of the chain witness for `holds`. Given a chain from `w`
for `prop`, the abstract `(kripkeOfScenario s sc).holds` judgment
holds at `⟨w⟩`. Proof: structural induction on the chain. The `direct`
arm dispatches to `reflected_implies_abstract`; the `step` arm applies
`KripkeLayer.holds.inherited` once per hop, with the endorsement
membership supplied by `inherited_atom_lifts_to_endorsement_membership`
on the inherit-origin atom at the current world.

Axiom-free: every helper invoked here
(`reflected_implies_abstract`, `inherited_atom_lifts_to_endorsement_membership`,
`KripkeLayer.holds.inherited`) is axiom-free. -/
theorem inheritedChain_holds_sound
    {s : Snapshot} {sc : RScenario} {prop : RPropTerm} {w : String}
    (hChain : InheritedChain s sc prop w) :
    (kripkeOfScenario s sc).holds (propTermOf prop) ⟨w⟩ := by
  induction hChain with
  | direct w atomHv hAtom hWorld hTerm hDir =>
    have h := reflected_implies_abstract s sc atomHv hAtom hDir
    -- `h : (kripkeOfScenario s sc).holds (propTermOf atomHv.term) ⟨atomHv.world⟩`
    -- Goal: `... (propTermOf prop) ⟨w⟩`
    rw [hTerm] at h
    rw [hWorld] at h
    exact h
  | step w parentSrc atomHv hAtom hWorld hTerm hInh e heIn heChild heParent _hRec ih =>
    -- `ih : (kripkeOfScenario s sc).holds (propTermOf prop) ⟨parentSrc⟩`
    -- Build the endorsement at child world `w` from the inherit-origin
    -- atom membership lemma, then rewrite to match `propTermOf prop`.
    have hEndMem :
        ({ world := ⟨w⟩, prop := propTermOf prop,
           mode := "endorse_inherit" } : Endorsement) ∈
          (kripkeOfScenario s sc).endorsements := by
      have h := inherited_atom_lifts_to_endorsement_membership
                  sc.holdsVia atomHv parentSrc hAtom hInh
      rw [hTerm] at h
      rw [hWorld] at h
      exact h
    exact KripkeLayer.holds.inherited
      (kripkeOfScenario s sc) (propTermOf prop) ⟨w⟩ ⟨parentSrc⟩ e
      ({ world := ⟨w⟩, prop := propTermOf prop,
         mode := "endorse_inherit" } : Endorsement)
      heIn hEndMem heChild heParent rfl rfl rfl ih

/-- Ancestor extractor. Given a chain from `w`, produces a direct-
origin ancestor atom in `sc.holdsVia` whose term equals `prop` and
whose world is reachable from `⟨w⟩` in the lifted world graph.

Used by `abstract_implies_reflected_ancestor` and
`inheritance_preserves_source` to recover a direct-origin witness for
transitive chains. The reachable-ancestor formulation matches the
existing M6 Phase A ancestor-form theorem.

Proof: structural induction on the chain. The `direct` arm returns
the atom itself with `reachable.refl`; the `step` arm prepends the
hop's edge to the IH's reachable witness via `reachable.step`. -/
theorem inheritedChain_ancestor_exists
    {s : Snapshot} {sc : RScenario} {prop : RPropTerm} {w : String}
    (hChain : InheritedChain s sc prop w) :
    ∃ ancestorHv, ancestorHv ∈ sc.holdsVia ∧
      ancestorHv.term = prop ∧
      (ancestorHv.origin = .asserted ∨ ancestorHv.origin = .endorsed) ∧
      WorldGraph.reachable (ofSnapshot s) ⟨w⟩ ⟨ancestorHv.world⟩ := by
  induction hChain with
  | direct w atomHv hAtom hWorld hTerm hDir =>
    refine ⟨atomHv, hAtom, hTerm, hDir, ?_⟩
    -- Goal: reachable (ofSnapshot s) ⟨w⟩ ⟨atomHv.world⟩
    -- `hWorld : atomHv.world = w` so `⟨atomHv.world⟩ = ⟨w⟩`, and
    -- `reachable.refl` discharges.
    rw [hWorld]
    exact WorldGraph.reachable.refl _
  | step w parentSrc atomHv hAtom hWorld hTerm hInh e heIn heChild heParent _hRec ih =>
    obtain ⟨ancHv, hAnc, htAnc, hDirAnc, hReach⟩ := ih
    refine ⟨ancHv, hAnc, htAnc, hDirAnc, ?_⟩
    -- Prepend `reachable.step` using the hop's edge.
    -- Goal: reachable (ofSnapshot s) ⟨w⟩ ⟨ancHv.world⟩
    -- IH gives reachable from ⟨parentSrc⟩; edge has child=⟨w⟩, parent=⟨parentSrc⟩.
    exact WorldGraph.reachable.step
      ⟨e, ⟨heIn, heChild, heParent⟩⟩
      hReach

/-- Ledger target:
`bridge.kripke.holds.reflected_implies_abstract_inherited`
(milestone 6 Phase A Task 3, M13 transitive extension).

Every typed `holds_via` atom with an `inherited src` origin lifts to
an abstract `holds` judgment on the reconstructed Kripke layer,
PROVIDED the scenario satisfies `inheritedParentSupport`: the
inherited atom has an immediate-hop edge `(⟨hv.world⟩ ← ⟨src⟩)` AND
an `InheritedChain` from `src` for `hv.term` that bottoms out at a
direct-origin ancestor.

Proof structure:

  1. `hSupport hv hin src hinh` yields the immediate edge AND a chain
     witness rooted at `src`.
  2. `inheritedChain_holds_sound` discharges abstract `holds` at
     `⟨src⟩` by induction on the chain — the chain may have arbitrary
     length, with each step applying `KripkeLayer.holds.inherited`
     once per hop.
  3. Apply `KripkeLayer.holds.inherited` once more with the immediate
     edge + the `"endorse_inherit"` endorsement at `⟨hv.world⟩`
     produced by `inherited_atom_lifts_to_endorsement_membership` from
     Task 2. This closes the final hop from `src` back to `hv.world`.

M13 generalizes the M6 Phase A single-hop formulation. The runtime
emits per-hop inherited atoms (`kripke_rules.hll:61-66`), and the
chain-based hypothesis lets the theorem cover arbitrary depth without
sacrificing axiom-freedom or pulling well-founded recursion.

Axiom-free: every helper invoked here
(`inheritedChain_holds_sound`,
`inherited_atom_lifts_to_endorsement_membership`,
`KripkeLayer.holds.inherited`) is axiom-free. -/
theorem reflected_implies_abstract_inherited
    (s : Snapshot) (sc : RScenario)
    (hSupport : inheritedParentSupport s sc)
    (hv : RHoldsViaAtom) (hin : hv ∈ sc.holdsVia)
    (src : String) (hinh : hv.origin = .inherited src) :
    (kripkeOfScenario s sc).holds (propTermOf hv.term) ⟨hv.world⟩ := by
  -- Pull the immediate edge AND the chain witness out of the support
  -- hypothesis. The chain rooted at `src` witnesses that the parent
  -- side bottoms out at a direct-origin ancestor.
  obtain ⟨⟨e, heIn, heChild, heParent⟩, hChain⟩ := hSupport hv hin src hinh
  -- Step 1: abstract `holds` at the source world via the chain
  -- soundness lemma (induction on the chain handles arbitrary depth).
  have hParentHolds :
      (kripkeOfScenario s sc).holds (propTermOf hv.term) ⟨src⟩ :=
    inheritedChain_holds_sound hChain
  -- Step 2: the inherited endorsement record at `⟨hv.world⟩` licensed
  -- by Task 2's helper.
  have hEndMem :
      ({ world := ⟨hv.world⟩, prop := propTermOf hv.term,
         mode := "endorse_inherit" } : Endorsement) ∈
        (kripkeOfScenario s sc).endorsements :=
    inherited_atom_lifts_to_endorsement_membership sc.holdsVia hv src hin hinh
  -- Step 3: glue with `holds.inherited` for the immediate hop.
  exact KripkeLayer.holds.inherited
    (kripkeOfScenario s sc)
    (propTermOf hv.term)
    ⟨hv.world⟩ ⟨src⟩
    e
    ({ world := ⟨hv.world⟩, prop := propTermOf hv.term,
       mode := "endorse_inherit" } : Endorsement)
    heIn hEndMem heChild heParent
    rfl rfl rfl
    hParentHolds

/-- Ledger target:
`bridge.kripke.holds.abstract_implies_reflected_ancestor`
(milestone 6 Phase A Task 4, honest-converse variant).

The plan's Task 4 target was a STRONG existential at the
exact-witness world:
  `(kripkeOfScenario s sc).holds p w →
     ∃ hv ∈ sc.holdsVia, propTermOf hv.term = p ∧ ⟨hv.world⟩ = w`

Historical note (M6 Phase A, superseded by M8 Phase 8A): before
milestone 8 the abstract `Mistaber.Model.KripkeLayer.holds.inherited`
constructor did NOT require `end_ ∈ layer.endorsements`, and the
inherited case of the induction had no reflected witness at the
child world to invert — leaving only the reachable-ancestor
variant provable. M8 Phase 8A strengthens the constructor to
require endorsement membership (see
`lean/Mistaber/Model/Kripke.lean:82-89`), which unblocks the
exact-witness converse `bridge.kripke.holds.abstract_implies_reflected`
(promoted in Phase 8B).

This theorem remains the reachable-ancestor variant and is
preserved as a weaker helper per M8 spec §4.4: every abstract
`holds` judgment at `w` traces back to SOME reflected `holds_via`
atom at a reachable-ancestor world, via the assertion or
direct-endorsement path. The inherited constructor contributes a
`reachable.step` rather than a new inherit-origin witness, because
the inductive hypothesis on the parent already carries a reflected
witness. The new endorsement-membership hypothesis is available in
the inherited case but unused in this proof shape.

Shape and scope:

* EXISTENTIAL witness, weakened to a reachable-ancestor. The
  exact-world converse is separately tracked as
  `bridge.kripke.holds.abstract_implies_reflected` (status
  `blocked-by-bridge`) because it needs the model strengthening
  described above.
* The returned hv's origin is either `.asserted` or `.endorsed` (a
  DIRECT origin). Inherit-origin rows do not appear in this
  conclusion; they are handled by the Task 3 soundness direction.
* `reachable.step`'s edge comes from the `holds.inherited`
  constructor's `e ∈ layer.graph.edges` hypothesis, which matches
  `(ofSnapshot s).edges` definitionally.

Proof: direct induction on `KripkeLayer.holds`.

  * `asserted`: `assertion_membership_implies_holdsVia` gives an
    `.asserted`-origin hv with propTermOf-term = p and
    ⟨hv.world⟩ = w. Reachability is `reachable.refl`.
  * `endorsed` (mode split): `end_ ∈ layer.endorsements`, so we split
    on `end_.mode`.
    - `"endorse_direct"` → `.endorsed`-origin hv via
      `direct_endorsement_membership_implies_holdsVia`, refl reach.
    - `"endorse_inherit"` → by the internal lemma
      `endorsement_modes_are_direct_or_inherit`, mode not direct
      implies mode inherit. The child-endorsement came from an
      `.inherited src`-origin hv at `w`, but our conclusion wants a
      DIRECT-origin hv. We cannot produce one from this information
      alone — in the abstract model this is a `holds.endorsed` that
      doesn't trace to an assertion. This leaves a tiny orphan case:
      `holds.endorsed` with inherit-mode endorsement. The abstract
      model sanctions this as "direct local support via an
      endorsement record" (milestone 4 F2), but the reflected lifter
      only emits `"endorse_inherit"` for `.inherited`-origin atoms,
      whose direct-origin ancestor is found by
      `inheritedParentSupport` + Phase A's hypothesis from Task 3.
      We thread the scenario-level inheritedParentSupport as an
      additional hypothesis to close this case: the inherit-origin
      hv's parent row (direct origin, world = src) + the edge
      `(w ← src)` give the reachable-step witness.
  * `inherited`: IH on the parent gives `(hv, reach_parent)`. Extend
    by `reachable.step` over the constructor's edge `e` to reach the
    child. Conclusion's `p` comes from the constructor's `hep :
    end_.prop = p` composed with the IH's witness.

Axiom-free: every inverse helper + `reachable.refl/.step` +
ground-literal `by decide` are axiom-free. -/
theorem abstract_implies_reflected_ancestor
    (s : Snapshot) (sc : RScenario)
    (hSupport : inheritedParentSupport s sc)
    (p : PropTerm) (w : World)
    (h : (kripkeOfScenario s sc).holds p w) :
    ∃ hv, hv ∈ sc.holdsVia ∧ propTermOf hv.term = p ∧
      (hv.origin = .asserted ∨ hv.origin = .endorsed) ∧
      WorldGraph.reachable (ofSnapshot s) w ⟨hv.world⟩ := by
  -- Internal lemma: every endorsement our lifter emits has mode in
  -- `{"endorse_direct", "endorse_inherit"}`. Direct list induction.
  have modes_direct_or_inherit :
      ∀ (l : List RHoldsViaAtom) (e0 : Endorsement),
        e0 ∈ endorsementsOfHoldsVia l →
        e0.mode = "endorse_direct" ∨ e0.mode = "endorse_inherit" := by
    intro l
    induction l with
    | nil =>
      intro e0 he0
      cases he0
    | cons x xs ih =>
      intro e0 he0
      obtain ⟨origin, term, world, immediateRule, sourceRule⟩ := x
      cases origin with
      | asserted => exact ih _ he0
      | endorsed =>
        cases he0 with
        | head _ => exact Or.inl rfl
        | tail _ hrest => exact ih _ hrest
      | inherited _ =>
        cases he0 with
        | head _ => exact Or.inr rfl
        | tail _ hrest => exact ih _ hrest
  induction h with
  | asserted a ha =>
    obtain ⟨hv, hin, ho, ht, hw⟩ :=
      assertion_membership_implies_holdsVia sc.holdsVia a ha
    refine ⟨hv, hin, ht, Or.inl ho, ?_⟩
    rw [hw]
    exact WorldGraph.reachable.refl _
  | endorsed p w end_ hend hew hep =>
    by_cases hmode : end_.mode = "endorse_direct"
    case pos =>
      obtain ⟨hv, hin, ho, ht, hw⟩ :=
        direct_endorsement_membership_implies_holdsVia sc.holdsVia end_ hend hmode
      refine ⟨hv, hin, ht.trans hep, Or.inr ho, ?_⟩
      -- `hw : ⟨hv.world⟩ = end_.world`, `hew : end_.world = w`, so
      -- `w = ⟨hv.world⟩` and `reachable.refl` closes.
      rw [← hew, ← hw]
      exact WorldGraph.reachable.refl _
    case neg =>
      -- Inherit-mode endorsement. Invert via the inherit helper, then
      -- use `inheritedParentSupport` on the recovered `.inherited`-
      -- origin hv to get a chain witness + edge. M13 transitive
      -- extension: chain may have arbitrary depth; the ancestor
      -- extractor produces a direct-origin atom with reachable
      -- witness from the source world.
      have hmode_inh : end_.mode = "endorse_inherit" := by
        rcases modes_direct_or_inherit sc.holdsVia end_ hend with h1 | h2
        · exact absurd h1 hmode
        · exact h2
      obtain ⟨hvC, src, hinC, hoC, htC, hwC⟩ :=
        inherit_endorsement_membership_implies_holdsVia sc.holdsVia end_ hend hmode_inh
      -- hvC is the inherit-origin child row. Use support to get
      -- the immediate edge + chain rooted at src.
      obtain ⟨⟨e, heIn, heChild, heParent⟩, hChain⟩ := hSupport hvC hinC src hoC
      -- Extract the direct-origin ancestor with reachable witness from src.
      obtain ⟨ancHv, hAnc, htAnc, hDirAnc, hReachAnc⟩ :=
        inheritedChain_ancestor_exists hChain
      refine ⟨ancHv, hAnc, ?_, hDirAnc, ?_⟩
      · -- propTermOf ancHv.term = propTermOf hvC.term = end_.prop = p
        -- (term equality preserved through every chain step)
        rw [htAnc]
        exact htC.trans hep
      · -- reachable w ⟨ancHv.world⟩ via:
        --   step (w ← src) + IH-reachable (src → ancHv.world)
        -- where w = end_.world = ⟨hvC.world⟩ via hew + hwC.
        have hw_eq : w = ⟨hvC.world⟩ := by rw [← hew, ← hwC]
        rw [hw_eq]
        -- Now want: reachable (ofSnapshot s) ⟨hvC.world⟩ ⟨ancHv.world⟩
        -- From e with child=⟨hvC.world⟩ and parent=⟨src⟩, step to
        -- reachable from ⟨src⟩ to ⟨ancHv.world⟩ (the chain's reach).
        exact WorldGraph.reachable.step
          ⟨e, ⟨heIn, heChild, heParent⟩⟩
          hReachAnc
  | inherited p child parent e end_ heIn _hendMem heChild heParent _hew _hep _hem _hp_parent ih =>
    -- IH : ∃ hv, hv ∈ sc.holdsVia ∧ propTermOf hv.term = p ∧
    --        (hv.origin = .asserted ∨ hv.origin = .endorsed) ∧
    --        reachable (ofSnapshot s) parent ⟨hv.world⟩
    obtain ⟨hv, hin, ht, ho, hreach⟩ := ih
    refine ⟨hv, hin, ht, ho, ?_⟩
    -- Prepend `reachable.step` using the constructor's edge. The edge
    -- has child=child and parent=parent; we want a reach from `child`
    -- that lands at ⟨hv.world⟩.
    exact WorldGraph.reachable.step
      ⟨e, ⟨heIn, heChild, heParent⟩⟩
      hreach

/-- Ledger target: `bridge.kripke.holds.abstract_implies_reflected`
(milestone 8 Phase 8B.1, exact-world converse).

This is the STRONG EXACT-WORLD existential that the M6 Phase A split
deferred. Every abstract `KripkeLayer.holds p w` judgment on
`kripkeOfScenario s sc` corresponds to a typed `holds_via` atom
`hv ∈ sc.holdsVia` with `propTermOf hv.term = p` AND `⟨hv.world⟩ = w`
(exact-world witness, no reachability slack).

The M6 Phase A diagnosis noted the free-floating endorsement in the
abstract `holds.inherited` constructor as the obstruction: without
`end_ ∈ layer.endorsements`, the inherited arm of the induction had
no way to invert the child-mode endorsement back to a reflected
atom. M8 Phase 8A strengthens the constructor to require endorsement
membership (see `Mistaber.Model.KripkeLayer.holds.inherited`), which
unblocks the inverse. The inherited arm now closes DIRECTLY: the
endorsement-membership hypothesis `_hendMem` + the constructor's
`hem : end_.mode = "endorse_inherit"` feed
`inherit_endorsement_membership_implies_holdsVia` to recover an
`.inherited`-origin `hv` at the child world. Exact-world match by
construction — no routing through `inheritedParentSupport` needed
in this arm.

The `endorsed` arm splits on `end_.mode`:

  * `"endorse_direct"` → `direct_endorsement_membership_implies_holdsVia`
    gives hv with `⟨hv.world⟩ = end_.world = w`. Exact.
  * `"endorse_inherit"` → `inherit_endorsement_membership_implies_holdsVia`
    gives an `.inherited`-origin hv with `⟨hv.world⟩ = end_.world = w`.
    Also exact — the exact-world conclusion doesn't require a
    direct-origin witness, so the ancestor form's detour through
    `inheritedParentSupport` is not needed here.

The `inheritedParentSupport` hypothesis is threaded in the signature
to match the M6 Phase A ancestor form + spec §5B.2 expectation, but
the proof body does not consume it — it is preserved for
compositional use and future-proofing. (The strict gate on the
Python side still enforces the invariant, so this is contract
parity, not vacuous threading.)

Relation to M6 Phase A ancestor form: the weaker reachable-ancestor
variant `abstract_implies_reflected_ancestor` stays proved alongside
as a named helper per spec §4.4. No row is retired; both rows
survive as distinct ledger entries.

Axiom-free: every helper invoked here
(`assertion_membership_implies_holdsVia`,
`direct_endorsement_membership_implies_holdsVia`,
`inherit_endorsement_membership_implies_holdsVia`) reports "does not
depend on any axioms"; the mode-dichotomy uses the same
`modes_direct_or_inherit` local lemma pattern as the ancestor form,
closing via ground-literal `by decide`. -/
theorem abstract_implies_reflected
    (s : Snapshot) (sc : RScenario) (_hsc : sc ∈ s.scenarios)
    (_hSupport : inheritedParentSupport s sc)
    (p : PropTerm) (w : World)
    (h : (kripkeOfScenario s sc).holds p w) :
    ∃ hv, hv ∈ sc.holdsVia ∧ propTermOf hv.term = p ∧
      (⟨hv.world⟩ : World) = w := by
  -- Internal mode-dichotomy lemma — same shape as the ancestor form's.
  -- Every endorsement the lifter emits has mode in
  -- `{"endorse_direct", "endorse_inherit"}`.
  have modes_direct_or_inherit :
      ∀ (l : List RHoldsViaAtom) (e0 : Endorsement),
        e0 ∈ endorsementsOfHoldsVia l →
        e0.mode = "endorse_direct" ∨ e0.mode = "endorse_inherit" := by
    intro l
    induction l with
    | nil =>
      intro e0 he0
      cases he0
    | cons x xs ih =>
      intro e0 he0
      obtain ⟨origin, term, world, immediateRule, sourceRule⟩ := x
      cases origin with
      | asserted => exact ih _ he0
      | endorsed =>
        cases he0 with
        | head _ => exact Or.inl rfl
        | tail _ hrest => exact ih _ hrest
      | inherited _ =>
        cases he0 with
        | head _ => exact Or.inr rfl
        | tail _ hrest => exact ih _ hrest
  induction h with
  | asserted a ha =>
    -- `ha : a ∈ (kripkeOfScenario s sc).assertions`
    -- = `a ∈ assertionsOfHoldsVia sc.holdsVia`
    obtain ⟨hv, hin, _ho, ht, hw⟩ :=
      assertion_membership_implies_holdsVia sc.holdsVia a ha
    exact ⟨hv, hin, ht, hw⟩
  | endorsed p w end_ hend hew hep =>
    by_cases hmode : end_.mode = "endorse_direct"
    case pos =>
      obtain ⟨hv, hin, _ho, ht, hw⟩ :=
        direct_endorsement_membership_implies_holdsVia sc.holdsVia end_ hend hmode
      refine ⟨hv, hin, ht.trans hep, ?_⟩
      -- `hw : ⟨hv.world⟩ = end_.world`, `hew : end_.world = w`.
      exact hw.trans hew
    case neg =>
      have hmode_inh : end_.mode = "endorse_inherit" := by
        rcases modes_direct_or_inherit sc.holdsVia end_ hend with h1 | h2
        · exact absurd h1 hmode
        · exact h2
      obtain ⟨hv, _src, hin, _ho, ht, hw⟩ :=
        inherit_endorsement_membership_implies_holdsVia sc.holdsVia end_ hend hmode_inh
      refine ⟨hv, hin, ht.trans hep, ?_⟩
      -- Same exact-world chain: `⟨hv.world⟩ = end_.world = w`.
      exact hw.trans hew
  | inherited p child _parent _e end_ _heIn hendMem heChild _heParent hew hep hem _hp_parent _ih =>
    -- Post-M8 Phase 8A, the inherited constructor now carries
    -- `hendMem : end_ ∈ layer.endorsements`. Combined with `hem :
    -- end_.mode = "endorse_inherit"`, the inherit-mode inverse helper
    -- recovers an `.inherited`-origin hv at end_.world. The
    -- constructor pins `end_.world = child` via `hew`, so the exact-
    -- world match is `⟨hv.world⟩ = end_.world = child = w` where `w =
    -- child` is the conclusion world of the constructor.
    obtain ⟨hv, _src, hin, _ho, ht, hw⟩ :=
      inherit_endorsement_membership_implies_holdsVia sc.holdsVia end_ hendMem hem
    refine ⟨hv, hin, ht.trans hep, ?_⟩
    -- Exact-world chain: `⟨hv.world⟩ = end_.world = child`.
    -- `heChild : _e.child = child`, unused here; the endorsement's
    -- `hew : end_.world = child` is what we need.
    exact hw.trans hew

end Mistaber.Bridge
