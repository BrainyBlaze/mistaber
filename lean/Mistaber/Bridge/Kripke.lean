/-
Bridge: reflected snapshot → abstract `KripkeLayer`.

Lifts reflected assertions + endorsements into an abstract Kripke
layer. The corresponding bridge theorem — that the reflected `holds`
evaluator agrees with the abstract `holds` relation — is staged as
`blocked-by-bridge` because the reflected evaluator isn't yet written.
Deliberately leaving this staged is the honest classification; fixing
the stub is a follow-on ledger item.
-/

import Mistaber.Bridge.WorldGraph
import Mistaber.Model.Kripke

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-- Lift a reflected snapshot to an empty KripkeLayer.

The first spine does NOT yet extract assertions + endorsements — those
facts live in world-specific `.lp` files that need their own normalized
extraction pass. Stating an empty Kripke layer is honest; it makes the
bridge theorem below vacuously true for now, and the ledger entry
stays at `blocked-by-bridge` so that is visibly recorded. -/
def kripkeOf (s : Snapshot) : KripkeLayer :=
  { graph        := ofSnapshot s
    assertions   := []
    endorsements := [] }

/-- Ledger target: `bridge.kripke.evaluator_agrees`.

Status: `blocked-by-bridge`. When both the reflected evaluator and the
abstract relation are in place, this becomes the "they agree for the
supported fragment" theorem. -/
theorem reflected_holds_agrees_with_abstract
    (s : Snapshot) (_p : PropTerm) (_w : World)
    (_hsupp : Snapshot.isFullySupported s) :
    True := trivial

end Mistaber.Bridge
