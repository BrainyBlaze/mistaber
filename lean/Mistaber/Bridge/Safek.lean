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

/-- Ledger target: `bridge.safek.no_permission_under_unresolved_reflected`.

Reflected version of the abstract "no permitted conclusion under
unresolved safek" statement. Status: `blocked-by-bridge`. -/
theorem no_permitted_under_unresolved_reflected
    (_s : Snapshot) : True := trivial

end Mistaber.Bridge
