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
      obtain ⟨origin, term, world⟩ := hv
      -- `hass : origin = .asserted` now.
      subst hass
      -- After subst, the goal's `assertionsOfHoldsVia (⟨.asserted, ...⟩ :: as)`
      -- reduces definitionally to the cons-arm.
      exact List.Mem.head _
    | tail _ hrest =>
      -- Case on a.origin via destructuring into fields + subst.
      have hin_rest := ih hrest
      obtain ⟨origin, term, world⟩ := a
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
      obtain ⟨origin, term, world⟩ := hv
      subst hend
      exact List.Mem.head _
    | tail _ hrest =>
      have hin_rest := ih hrest
      obtain ⟨origin, term, world⟩ := a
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
      obtain ⟨origin, term, world⟩ := hv
      subst hinh
      exact List.Mem.head _
    | tail _ hrest =>
      have hin_rest := ih hrest
      obtain ⟨origin, term, world⟩ := a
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
        [{ origin := .inherited parent, term := t, world := child }] :=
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

end Mistaber.Bridge
