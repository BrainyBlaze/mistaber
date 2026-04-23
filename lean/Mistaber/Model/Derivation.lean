/-
Derivation layer — `derives`.

Spec §5.1: conclusion production is a third distinct relation. A
`derives` edge says "given the rule is active and its body holds, the
head is produced". This is what `priorities.lp`'s `derives/2` encodes,
and what `safek.lp` propagates further.

Milestone 6 Phase B (2026-04-22): the model was repaired to carry
ground conclusions per-instantiation rather than a single function
`headOf : RuleId → Conclusion`. The failing case was
`r_safek_doraita_chumra_derives`, whose reflected head is
`forbidden(Act, F, Ctx)` — all three arguments are ASP variables (per
the Python extractor's `_tag_arg`), and a single rule id instantiates
to different ground conclusions per scenario. Modelling `headOf` as a
total function silently collapsed that multiplicity.

Repair shape: `DerivLayer.heads : List HeadInstance` where each
instance carries `{rule, world, conclusion}` — a per-use ground
instantiation. The bridge (`Bridge/Derivation.lean`) populates this
list from each scenario's `RDerivesAtom`s, which carry concrete args.
-/

import Mistaber.Model.Rules
import Mistaber.Model.Kripke

namespace Mistaber.Model

/-- A conclusion produced by a rule. Milestone 6 Phase B: structured
`{predicate, args}` mirror of `Mistaber.Model.PropTerm` — the fields
are the same shape, but the types are intentionally distinct so
`derives/2` and `holds/2` carry codomain-level separation at the
abstract layer. The reflection bridge in `Bridge/Derivation.lean`
ferries concrete args from each `RDerivesAtom.term` into this
structure via a pure field-copy (no String serialization), matching
the milestone-5 `propTermOf` convention. -/
structure Conclusion where
  predicate : String
  args      : List String
deriving BEq, Hashable, Repr, DecidableEq

/-- `BodySatisfied` captures the per-rule body-satisfaction predicate
abstractly. Each concrete rule has its own body semantics; we keep
the shape opaque at the abstract layer and let the bridge theorem
link it to the reflected Python-side body witness surface (see
`Bridge/Derivation.lean:derives_witness_rule_body_satisfied_supported`). -/
structure BodySatisfied where
  rule  : RuleId
  world : World
deriving Repr

/-- A head instance — one ground conclusion produced by a rule in a
world. Milestone 6 Phase B: replaces the pre-M6 function-typed
`headOf`. The bridge populates one instance per reflected
`RDerivesAtom` so variable-headed rules (e.g.
`forbidden(Act, F, Ctx)`) can carry multiple concrete conclusions
without collapsing to a single mapping. -/
structure HeadInstance where
  rule       : RuleId
  world      : World
  conclusion : Conclusion
deriving Repr

/-- Derivation layer: rule visibility plus a list of ground head
instances and an opaque body-satisfaction relation.

Milestone 6 Phase B: the `headOf : RuleId → Conclusion` function field
was replaced with a list of ground `HeadInstance`s, so `Repr` is now
derivable (no function field remains). Authors who previously worked
around the missing `Repr` via field-wise printing can now use the
auto-derived instance directly. -/
structure DerivLayer where
  rules  : RuleLayer
  kripke : KripkeLayer
  heads  : List HeadInstance
  body   : List BodySatisfied
deriving Repr

namespace DerivLayer

/-- `derives layer c w` = conclusion `c` is derived in world `w` via
some head instance whose rule is `activeInWorld w` and whose body is
satisfied in `w`.

Milestone 6 Phase B: the witness is a concrete `HeadInstance`
(matching `conclusion = c`, `world = w`), not a single `headOf r`.
This makes the definition compatible with variable-headed rules that
produce different ground conclusions per instantiation. -/
def derives (layer : DerivLayer) (c : Conclusion) (w : World) : Prop :=
  ∃ h : HeadInstance,
    h ∈ layer.heads ∧
    h.conclusion = c ∧
    h.world = w ∧
    layer.rules.activeInWorld h.rule w ∧
    ∃ b : BodySatisfied, b ∈ layer.body ∧ b.rule = h.rule ∧ b.world = w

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
`PropTerm`).

M6 Phase B note: `Conclusion` and `PropTerm` now carry the same
structural shape `{predicate : String, args : List String}`. The
codomain distinction remains nominal — the two are separate Lean
types, so `derives : Conclusion → World → Prop` vs
`holds : PropTerm → World → Prop` does not unify at the type
checker. The theorem body stays axiom-free `trivial`. -/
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
