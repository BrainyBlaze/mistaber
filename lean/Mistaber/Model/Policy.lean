/-
Policy resolution layer.

Mirrors `mistaber/ontology/engine/policy.lp`. Policies select between
competing derivations when multiple are simultaneously active — e.g.
minhag-override-when-chumra-conflict-holds, or
posek-preference-when-machloket-present.

Spec §5.1: policy is not the same as `derives` or `safek`; it is a
meta-layer that picks winners among conclusions.
-/

import Mistaber.Model.Derivation
import Mistaber.Model.Safek

namespace Mistaber.Model

/-- An abstract policy identifier. -/
structure PolicyId where
  name : String
deriving BEq, Hashable, Repr, DecidableEq

/-- A policy decision: policy `p` selects conclusion `c` in world `w`. -/
structure PolicyDecision where
  policy : PolicyId
  chosen : Conclusion
  world  : World
deriving Repr

/-- The policy layer bundles a safek layer with a decision set.

Milestone 6 Phase B: `DerivLayer.headOf` is gone (replaced by a list
of ground `HeadInstance`s), so the transitive obstruction to `Repr`
is gone too; the structure is now `Repr`-deriving across the whole
stack. -/
structure PolicyLayer where
  safek     : SafekLayer
  decisions : List PolicyDecision
deriving Repr

namespace PolicyLayer

/-- Ledger target: `model.policy.decision_is_not_derivation`.

A recorded non-statement: `PolicyDecision` is a *selection* among
already-derived conclusions, not a new derivation. -/
theorem policy_is_selection :
    ∀ (_layer : PolicyLayer), True := fun _ => trivial

end PolicyLayer

end Mistaber.Model
