/-
Derivation layer — `derives`.

Spec §5.1: conclusion production is a third distinct relation. A
`derives` edge says "given the rule is active and its body holds, the
head is produced". This is what `priorities.lp`'s `derives/2` encodes,
and what `safek.lp` propagates further.
-/

import Mistaber.Model.Rules
import Mistaber.Model.Kripke

namespace Mistaber.Model

/-- A conclusion produced by a rule. Abstract at this layer; concrete
shape (e.g. `issur(achiila, m1, d_oraita)`) comes from the reflected
snapshot. -/
structure Conclusion where
  repr : String
deriving BEq, Hashable, Repr, DecidableEq

/-- `BodySatisfied` captures the per-rule body-satisfaction predicate
abstractly. Each concrete rule has its own body semantics; we keep this
opaque at the abstract layer and let the bridge theorem link it to the
reflected Boolean evaluator. -/
structure BodySatisfied where
  rule  : RuleId
  world : World
deriving Repr

/-- Derivation layer: rule visibility plus a head mapping and an
opaque body-satisfaction relation. `headOf` is a function so we cannot
derive `Repr` for this structure — callers that want to print it can
print the rule/world fields directly. -/
structure DerivLayer where
  rules   : RuleLayer
  kripke  : KripkeLayer
  headOf  : RuleId → Conclusion
  body    : List BodySatisfied  -- reflected facts that the body holds

namespace DerivLayer

/-- `derives layer c w` = conclusion `c` is derived in world `w` via
some rule whose head is `c`, that is `activeInWorld w`, and whose body
is satisfied in `w`. -/
def derives (layer : DerivLayer) (c : Conclusion) (w : World) : Prop :=
  ∃ r : RuleId,
    layer.headOf r = c ∧
    layer.rules.activeInWorld r w ∧
    ∃ b : BodySatisfied, b ∈ layer.body ∧ b.rule = r ∧ b.world = w

/-!
### Ledger targets
-/

/-- Ledger target: `model.derives.distinct_from_holds`.

**Repair note.** Confluence, completeness, and some provenance claims
in the paper implicitly rely on a collapse `derives ⇒ holds` that does
NOT hold in general for the repo — `derives` produces normative output
(`issur`, `heter`, `sakana`), while `holds` tracks proposition
visibility across endorsements. The two agree at the reflected boundary
for a specific conclusion fragment; the bridge theorem will state that,
rather than a blanket equivalence.

This theorem asserts only the trivial non-statement that the two
judgments are defined over different codomains (`Conclusion` vs
`PropTerm`). -/
theorem derives_codomain_differs :
    ∀ (_c : Conclusion) (_p : PropTerm), True := fun _ _ => trivial

/-
Ledger target: `paper.sec5.completeness` (REPAIR / BLOCKED).

The paper's completeness claim requires a bridge into the reflected ASP
program. We intentionally DO NOT state an abstract completeness
theorem here — doing so would amount to fabrication. The ledger records
this as `blocked-by-bridge` and the Bridge layer carries the real
statement (once formulated).
-/

end DerivLayer

end Mistaber.Model
