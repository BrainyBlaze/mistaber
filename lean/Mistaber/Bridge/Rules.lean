/-
Bridge: reflected snapshot → abstract `RuleLayer`.
-/

import Mistaber.Bridge.WorldGraph
import Mistaber.Model.Rules

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-- Lift a reflected snapshot to an abstract `RuleLayer`. We map
override mode strings transparently — the mode is retained as metadata
on the reflected side, but the abstract layer only sees the loser,
winner, and world. -/
def rulesOf (s : Snapshot) : RuleLayer :=
  { graph     := ofSnapshot s
    rules     := s.rules.map (fun r => ⟨r.id⟩)
    scopes    := s.scopes.map (fun sc => ⟨⟨sc.rule⟩, ⟨sc.world⟩⟩)
    overrides := s.overrides.map (fun o => ⟨⟨o.loser⟩, ⟨o.winner⟩, ⟨o.world⟩⟩) }

/-- Ledger target: `bridge.rules.activation_decidable`.

For the supported fragment, `activeInWorld` is decidable on the lifted
rule layer. Status: `blocked-by-bridge`. -/
theorem activation_decidable_on_reflected
    (_s : Snapshot) (_r : RuleId) (_w : World) :
    True := trivial

end Mistaber.Bridge
