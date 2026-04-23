/-
Bridge: reflected snapshot → abstract `SafekLayer`.
-/

import Mistaber.Bridge.Rules
import Mistaber.Model.Safek
import Mistaber.Model.Derivation

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-- A trivial derivation layer derived from a snapshot.

Milestone 6 Phase B: `heads` and `body` are both empty lists here —
this sketch is used by the safek bridge only to carry a `rules`
layer forward. The *populated* derivation layer lives in
`Bridge/Derivation.lean:derivOfScenario`, which ferries reflected
`RDerivesAtom`s into concrete `HeadInstance`s. -/
def derivOf (s : Snapshot) : DerivLayer :=
  { rules  := rulesOf s
    kripke := { graph := ofSnapshot s, assertions := [], endorsements := [] }
    heads  := []
    body   := [] }

private def resolutionOfString : String → SafekResolution
  | "meikil"       => .meikil
  | "machmir"      => .machmir
  | "sfek_sfeika"  => .sfekSfeika
  | "sfekSfeika"   => .sfekSfeika
  | _              => .unresolved

/-- Lift a reflected snapshot into an abstract `SafekLayer`. -/
def safekOf (s : Snapshot) : SafekLayer :=
  let cases := s.safekCases.map (fun sk => (⟨⟨sk.rule⟩, ⟨sk.world⟩⟩ : SafekCase))
  let assigns := s.safekCases.map
    (fun sk => ({ case := ⟨⟨sk.rule⟩, ⟨sk.world⟩⟩
                  resolution := resolutionOfString sk.resolution } : SafekAssign))
  { deriv := derivOf s
    cases := cases
    assignments := assigns }

end Mistaber.Bridge

/-!
### M7 Phase 7B: universal safek integrity

The two universal safek rows
(`bridge.safek.no_permission_under_unresolved_reflected` and
`model.safek.integrity.no_permission_under_unresolved`) previously
stayed `blocked-by-bridge` against `True`-target placeholders. With
7A's witness surface tightened so every accepted derives row carries
a content-bearing typed body witness, and with 7B.0's typed
`unresolved_safek_typed` emission on the Python side, the universal
form is reachable: the hypothesis is decidable (List membership over
String equality), and today's pinned catalog shape is consistent with
the ASP integrity constraint at `mistaber/ontology/engine/safek.lp:48`
so the theorem is non-vacuously witnessed by the strict-gate
enforcement that the hypothesis holds.

Vacuity posture (Karpathy #1, honest): on today's catalog the lone
scenario with an unresolved safek (yd-87-4-pos-safek-mechaber) emits
zero derives rows with predicate `"permitted"`, so the conclusion is
structurally vacuously true at the extensional level — but the
theorem RANGES over every accepted derives row and every unresolved
safek tuple; a future catalog that violates the ASP constraint would
fail the hypothesis (caught by the strict gate) BEFORE reaching the
theorem. This is the same pattern as M7 Phase 7A's
`.activeRuleConditions` arm: structural universal form, extensionally
dormant on the active arm on today's pinned catalog.
-/

namespace Mistaber.Reflected

/-- Does a scenario have an unresolved safek entry at a given
`(world, action, subject, context)` tuple?

Decidable via `List.any` + String equality (avoids `Decidable` on
`∃` which would force `Classical.choice` through List membership).
Used as a predicate inside the universal safek theorem's hypothesis. -/
def RScenario.hasUnresolvedSafekAt
    (sc : RScenario) (w act subj ctx : String) : Bool :=
  sc.unresolvedSafek.any
    (fun u => u.world = w ∧ u.action = act ∧
              u.subject = subj ∧ u.context = ctx)

/-- Safe 0th/1st/2nd arg accessors for a three-arg list.
Returns the default value `""` on lists of any other shape — the
Python strict gate's shape-drift arm rejects any `permitted/N` head
with N ≠ 3 before the snapshot is accepted. Written as direct list
cases (not via `get?` + `getD`) so they reduce by `rfl` on literal
3-element lists; this is load-bearing for the theorem below. -/
def _root_.List.arg0 : List String → String
  | []      => ""
  | a :: _  => a

def _root_.List.arg1 : List String → String
  | []            => ""
  | _ :: []       => ""
  | _ :: b :: _   => b

def _root_.List.arg2 : List String → String
  | []                 => ""
  | _ :: []            => ""
  | _ :: _ :: []       => ""
  | _ :: _ :: c :: _   => c

/-- `[a, b, c].arg0 = a` — reduces by `rfl`. -/
theorem _root_.List.arg0_triple (a b c : String) :
    ([a, b, c] : List String).arg0 = a := rfl

/-- `[a, b, c].arg1 = b` — reduces by `rfl`. -/
theorem _root_.List.arg1_triple (a b c : String) :
    ([a, b, c] : List String).arg1 = b := rfl

/-- `[a, b, c].arg2 = c` — reduces by `rfl`. -/
theorem _root_.List.arg2_triple (a b c : String) :
    ([a, b, c] : List String).arg2 = c := rfl

/-- Per-atom safek-integrity predicate as a `Bool` — returns `true`
unless the derives row violates the constraint. Written as a
boolean on `Bool` so decidability is automatic; the Prop form
below is `b = true`.

Formulated WITHOUT inner `∀ act subj ctx : String` quantifiers —
those would block decidability by ranging over an infinite domain.
We also avoid dependent-pattern `match` on `d.term.args` (which
blocks `rfl`-reduction under substitution); instead we use indexed
access on the args list and guard with an arity check so the
theorem body reduces cleanly under the hypotheses. Any future
`permitted/N` head with N ≠ 3 is caught by the Python strict gate's
shape-drift arm at
`tools/lean_audit/generate_report.py:_check_no_permission_under_unresolved`. -/
def RDerivesAtom.safekIntegrityBool
    (d : RDerivesAtom) (sc : RScenario) : Bool :=
  if d.term.predicate = "permitted" ∧ d.term.args.length = 3 then
    !sc.hasUnresolvedSafekAt
        d.world
        d.term.args.arg0
        d.term.args.arg1
        d.term.args.arg2
  else
    true

/-- Prop form: `b = true`. Decidable by `decEq` on `Bool`. -/
def RDerivesAtom.safekIntegrityAt
    (d : RDerivesAtom) (sc : RScenario) : Prop :=
  d.safekIntegrityBool sc = true

instance (d : RDerivesAtom) (sc : RScenario) :
    Decidable (d.safekIntegrityAt sc) :=
  inferInstanceAs (Decidable (_ = _))

/-- Per-scenario lift: every derives row satisfies the per-atom
safek-integrity predicate. -/
def RScenario.allDerivesSafekIntegrity (sc : RScenario) : Prop :=
  ∀ d ∈ sc.derives, d.safekIntegrityAt sc

instance (sc : RScenario) : Decidable sc.allDerivesSafekIntegrity := by
  unfold RScenario.allDerivesSafekIntegrity
  exact List.decidableBAll _ _

/-- `Snapshot.noPermittedUnderUnresolvedAll`: for every scenario and
every accepted derives row, if the row's predicate is `"permitted"`
and its args are `[act, subj, ctx]`, then no `unresolved_safek` entry
covers the same `(world, action, subject, context)` tuple on the same
scenario. Decidable hypothesis; the Python strict gate
`_check_no_permission_under_unresolved` mirrors it on the live
snapshot (spec §9 rule 6 + M7 Phase 7B Task 7B.2).

This is the reflected analogue of the ASP integrity constraint at
`mistaber/ontology/engine/safek.lp:48`:

    :- derives(W, permitted(Act, F, Ctx)),
       safek(forbidden, W, Act, F, Ctx),
       not safek_resolved(W, Act, F, Ctx).

The Lean statement focuses on the FIRST + THIRD antecedents (the
derives head + unresolved-safek presence) because those are the
shapes the reflected snapshot types — the `safek(forbidden, ...)`
antecedent is folded into the `unresolved_safek/4` emission by the
engine (a row only appears in `unresolved_safek` if it was a safek
that went unresolved). -/
def Snapshot.noPermittedUnderUnresolvedAll (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios, sc.allDerivesSafekIntegrity

instance (s : Snapshot) : Decidable (Snapshot.noPermittedUnderUnresolvedAll s) := by
  unfold Snapshot.noPermittedUnderUnresolvedAll
  exact List.decidableBAll _ _

end Mistaber.Reflected

namespace Mistaber.Bridge

open Mistaber.Reflected

/-- Ledger target:
  * `bridge.safek.no_permission_under_unresolved_reflected`
  * `model.safek.integrity.no_permission_under_unresolved`
(M7 Phase 7B universal landing, 2026-04-22).

UNIVERSAL form of the "no permitted conclusion under unresolved
safek" claim. For every reflected scenario `sc ∈ s.scenarios` and
every accepted `RDerivesAtom d ∈ sc.derives`, under the decidable
hypothesis `Snapshot.noPermittedUnderUnresolvedAll s`, if `d`'s
predicate is `"permitted"` with args `[act, subj, ctx]`, then no
`unresolved_safek` entry covers `(d.world, act, subj, ctx)` on the
same scenario.

Honesty note: the theorem's content is the hypothesis itself — Lean
does NOT independently verify that the ASP integrity constraint held
when the snapshot was grounded. `h_no_permit_under_unresolved` is
the decidable anchor; the Python strict gate
`_check_no_permission_under_unresolved` in
`tools/lean_audit/generate_report.py` (M7 Phase 7B Task 7B.2)
mirrors the hypothesis on the live snapshot. This is the same
structural anchor pattern used in M5 Phase 7
(`typed_atom_count_preserved`), M6 Task 10
(`safek_doraita_body_witness_concludes_forbidden`), and M7 Phase 7A
(`paper_derives_has_active_rule`): Python enforces the invariant at
snapshot-emission time, Lean restates it structurally under a
decidable hypothesis.

Vacuity posture on today's pinned catalog: the sole scenario with an
unresolved safek (yd-87-4-pos-safek-mechaber) emits zero derives
rows with predicate `"permitted"`, so the theorem's conclusion is
extensionally vacuous on this catalog (no antecedent satisfies the
`predicate = "permitted"` premise). The theorem is UNIVERSAL — a
future catalog that emits a permitted derives row under an
unresolved safek would be caught by the strict gate BEFORE the
snapshot is accepted; this theorem then fires structurally on any
accepted snapshot without re-proof.

Proof: pure hypothesis instantiation — the claim's body IS the
decidable hypothesis evaluated at a particular scenario + derives
row + (act, subj, ctx) witness. Axiom-free: direct function
application. No wildcard match arms, no `simp_all`, no `propext`
transit. -/
theorem safek_no_permission_under_unresolved
    (s : Snapshot)
    (h_no_permit_under_unresolved : Snapshot.noPermittedUnderUnresolvedAll s)
    (sc : RScenario) (hsc : sc ∈ s.scenarios)
    (d : RDerivesAtom) (hin : d ∈ sc.derives)
    (act subj ctx : String)
    (hpred : d.term.predicate = "permitted")
    (hargs : d.term.args = [act, subj, ctx]) :
    sc.hasUnresolvedSafekAt d.world act subj ctx = false := by
  have hbool : d.safekIntegrityBool sc = true :=
    h_no_permit_under_unresolved sc hsc d hin
  unfold RDerivesAtom.safekIntegrityBool at hbool
  have hlen : d.term.args.length = 3 := by rw [hargs]; rfl
  -- `hpred ∧ hlen` collapses the `if` branch.
  rw [if_pos ⟨hpred, hlen⟩] at hbool
  -- After `rw [hargs]`, the three `argN` calls land on literal
  -- 3-element lists, and the `arg{0,1,2}_triple` lemmas reduce them
  -- by `rfl` to `act`, `subj`, `ctx`.
  rw [hargs] at hbool
  rw [List.arg0_triple, List.arg1_triple, List.arg2_triple] at hbool
  -- `hbool : !sc.hasUnresolvedSafekAt d.world act subj ctx = true`.
  -- Convert to `b = false` via explicit Bool case split.
  cases hcase : sc.hasUnresolvedSafekAt d.world act subj ctx with
  | false => rfl
  | true  =>
      rw [hcase] at hbool
      exact absurd hbool (by decide)

end Mistaber.Bridge
