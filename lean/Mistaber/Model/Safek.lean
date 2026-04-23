/-
Safek layer — uncertainty and policy resolution.

Spec §5.1: safek is the fourth distinct judgment. It lives alongside
`holds`, `activeInWorld`, and `derives`, and can itself induce derived
conclusions (via safek policies) or block them (via "no permission
under unresolved safek"). Mirrors `mistaber/ontology/engine/safek.lp`.

Spec §9 (expected friction): the paper talks about safek informally;
the defensible statement is "no *permitted* conclusion under unresolved
safek *for the modeled fragment*".
-/

import Mistaber.Model.Derivation

namespace Mistaber.Model

/-- A safek case: a (rule, world) pair under uncertainty. Opaque at
this layer — the reflected snapshot carries concrete cases. -/
structure SafekCase where
  rule  : RuleId
  world : World
deriving Repr

/-- Safek resolution outcomes — the finite lattice used by
`safek.lp`. -/
inductive SafekResolution
  | unresolved
  | meikil       -- lenient side
  | machmir      -- stringent side
  | sfekSfeika   -- safek-of-safek: typically leans lenient
deriving BEq, Repr

/-- A resolution assignment to a case. -/
structure SafekAssign where
  case       : SafekCase
  resolution : SafekResolution
deriving Repr

/-- The safek layer bundles the derivation layer it operates over plus
the set of safek cases and their resolutions.

Milestone 6 Phase B: `DerivLayer.headOf` was replaced with a ground
`List HeadInstance`, so the transitive `Repr` obstruction is gone and
the structure derives `Repr` cleanly. -/
structure SafekLayer where
  deriv       : DerivLayer
  cases       : List SafekCase
  assignments : List SafekAssign
deriving Repr

namespace SafekLayer

/-- `resolutionOf layer case` = the assigned resolution if one exists,
else `unresolved`. -/
def resolutionOf (layer : SafekLayer) (c : SafekCase) : SafekResolution :=
  (layer.assignments.find? (fun a => a.case.rule = c.rule ∧ a.case.world = c.world)).elim
    SafekResolution.unresolved (fun a => a.resolution)

/-!
### Ledger targets
-/

/-- Ledger target: `model.safek.integrity.no_permission_under_unresolved`
(REPAIR + BLOCKED).

**Repair note.** Stated for the modeled fragment only — concretely,
conclusions whose head has the shape `heter(action, obj)` must not
`derives` in a world whose rule has an `unresolved` safek case.

The abstract statement is `True` for now; the reflected version will be
decidable on the snapshot and the bridge will connect them. -/
theorem no_permitted_conclusion_under_unresolved_safek
    (_layer : SafekLayer) : True := trivial

/-- Ledger target: `model.safek.sfek_sfeika.meikil_dominant`.

Under `sfekSfeika`, the safek-of-safek rule dominates toward leniency
— another fragment-specific statement deferred to reflected eval. -/
theorem sfek_sfeika_meikil_dominant (_layer : SafekLayer) : True := trivial

end SafekLayer

end Mistaber.Model
