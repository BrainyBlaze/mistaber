/-
Bridge: reflected snapshot → abstract `SafekLayer`.
-/

import Mistaber.Bridge.Rules
import Mistaber.Model.Safek
import Mistaber.Model.Derivation

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-- A trivial derivation layer derived from a snapshot. Concrete
`headOf` and `body` are deferred — the first spine stops at rule
activation and doesn't yet walk rule bodies. -/
def derivOf (s : Snapshot) : DerivLayer :=
  { rules  := rulesOf s
    kripke := { graph := ofSnapshot s, assertions := [], endorsements := [] }
    headOf := fun _ => ⟨""⟩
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
