/-
Bridge: reflected snapshot → abstract `KripkeLayer`.

REFERENCE-ONLY STATUS (milestone 4 Phase D — blocked-by-bridge
under the current zero-axiom kernel policy).

Contents of this module compile and the three named theorems
below hold, but `#print axioms` reports `[propext]` on all of
them. The leak is structural, not a proof-level issue:

  * `RPropTerm.canonicalRepr` uses `String.intercalate`
  * Lean 4 core's String operations pull `propext`
  * `propTermOf` depends on `canonicalRepr`, so every
    declaration transitively mentioning `propTermOf`
    (including `assertionsOfHoldsVia`, `endorsementsOfHoldsVia`,
    and the theorems that quantify over their membership)
    inherits `[propext]` at the definition level

Under `lean/Audit.lean:140` (`trustedKernelAxioms := []`) and
the ledger's `axioms_used: []` contract on `proved` rows, these
theorems are therefore NOT `proved`. The ledger row
`bridge.kripke.holds.reflected_implies_abstract` carries status
`blockedByBridge` with a repair_note naming propext as the
blocker.

Rebaseline (2026-04-22): the file is kept in-tree as reference
material so the bridge design is discoverable and so a future
governance change (admit propext into the trusted kernel set,
or redesign PropTerm to avoid String) can re-enable the row
without re-implementation. Until such a change happens, the
declarations below are NOT exposed to the audit seed as
`proved` targets.

Scope (spec §6.1 / F1 + narrowing note, preserved for context):

* The narrowed Phase D theorem targets the direct-origin fragment
  of `holds_via`: atoms with `origin = asserted` or
  `origin = endorsed`. These lift to `holds.asserted` and
  `holds.endorsed` respectively via direct constructor application.
* The `inherited` origin case requires a well-founded recursion on
  the holds_via list to chain back to a direct-origin source atom.
  That closure argument is milestone-5 input and is tracked as its
  own blocked-by-bridge row.

AXIOM-HYGIENE CONVENTION (milestone 5, docs/superpowers/plans/
2026-04-22-milestone-5-zero-axiom-bridge-closure.md):

Every proof in this module (and in `Bridge/Rules.lean`) must be
axiom-free under `#print axioms <decl>`. Never use `simp_all` or
Lean-auto-generated `.mk.injEq` on structure equalities — both
pull `propext` from Lean core. Use instead direct `cases`/`rfl`/
`subst`/`congrArg` and structural list-membership induction.
Reference patterns: `Bridge/Grounded.lean:246-273` (list induction
helpers), `Bridge/Rules.lean:46-61` (anonymous-constructor
mirroring).
-/

import Mistaber.Bridge.WorldGraph
import Mistaber.Model.Kripke
import Mistaber.Reflected.Atom

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-- Extract Assertions from the `asserted`-origin typed `holds_via`
atoms in a list. Each contributes exactly one `Assertion` via
`propTermOf` serialization. Defined by direct structural recursion
so membership lemmas stay axiom-free. -/
def assertionsOfHoldsVia : List RHoldsViaAtom → List Assertion
  | []       => []
  | a :: as  =>
    match a.origin with
    | .asserted => { world := ⟨a.world⟩, prop := propTermOf a.term }
                    :: assertionsOfHoldsVia as
    | _         => assertionsOfHoldsVia as

/-- Analogous for `endorsed`-origin atoms. Mode is tagged
`"endorse_direct"` to keep the abstract-layer record distinguishable
from the `"endorse_inherit"` endorsements that license the
`inherited` constructor (milestone 5 territory). -/
def endorsementsOfHoldsVia : List RHoldsViaAtom → List Endorsement
  | []       => []
  | a :: as  =>
    match a.origin with
    | .endorsed => { world := ⟨a.world⟩, prop := propTermOf a.term,
                     mode  := "endorse_direct" }
                    :: endorsementsOfHoldsVia as
    | _         => endorsementsOfHoldsVia as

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
      | inherited _ => exact hin_rest

/-- Ledger target: `bridge.kripke.holds.reflected_implies_abstract`
(F1 renamed from the retired `bridge.kripke.evaluator_agrees`).

REFERENCE-ONLY (2026-04-22 rebaseline): under the current
zero-axiom kernel policy this theorem is blocked-by-bridge
because `propTermOf` in its conclusion pulls `propext` through
`canonicalRepr` / Lean core String operations. See file
docstring for the full analysis. The ledger row carries
status `blockedByBridge`; the Audit.lean seed for this row
has no Lean target.

DIRECT-ORIGIN fragment (milestone 4 Phase D narrowing): every typed
`holds_via` atom with origin in `{asserted, endorsed}` lifts to an
abstract `holds` judgment on the reconstructed Kripke layer for
that scenario.

The `inherited`-origin case requires a well-founded recursion on
the holds_via list — it is tracked as a separate blocked-by-bridge
row `bridge.kripke.holds.reflected_implies_abstract_inherited` and
is milestone-5 scope.

Proof: case on the origin. Asserted lifts via `holds.asserted` +
the direct-origin membership helper; endorsed lifts via
`holds.endorsed` + its twin helper. Would be axiom-free if the
propext leak through `propTermOf`/String were resolved (either by
an audit-contract change or by redesigning PropTerm off String). -/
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
