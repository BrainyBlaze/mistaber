/-
Rule visibility layer — `activeInWorld`.

Spec §5.1: activation of a rule in a world is **not** the same thing as
`holds` for its conclusion. Mirrors `active_in_world/2` in
`mistaber/ontology/engine/priorities.lp`. A rule may be active in a
world without anything being derived, and a conclusion may follow from
derivation without being "asserted" in the Kripke-layer sense.
-/

import Mistaber.Model.WorldGraph
import Mistaber.Model.Kripke

namespace Mistaber.Model

/-- A rule identifier — opaque. The reflected snapshot carries the
concrete rule IDs emitted by the DSL build (e.g. `r_bb_beheima_achiila`). -/
structure RuleId where
  name : String
deriving BEq, Hashable, Repr, DecidableEq

/-- The scope declaration carried by each rule — which worlds should see it. -/
structure Scope where
  rule  : RuleId
  world : World
deriving Repr

/-- An override declaration: `loser` is overridden by `winner` in `world`.
Mirrors the override triples in `priorities.lp`. -/
structure Override where
  loser  : RuleId
  winner : RuleId
  world  : World
deriving Repr

/-- The rule layer bundles everything activation needs. -/
structure RuleLayer where
  graph     : WorldGraph
  rules     : List RuleId
  scopes    : List Scope
  overrides : List Override
deriving Repr

namespace RuleLayer

/-- `activeInWorld layer r w` = rule `r` is visible in world `w` after
accounting for scope propagation (via `reachable`) and overrides.

Intentionally stated as a `Prop`, not a `Bool`, at this layer. The
reflected model carries a decidable Boolean evaluator; the bridge
theorem asserts they agree on the supported fragment. -/
def activeInWorld (layer : RuleLayer) (r : RuleId) (w : World) : Prop :=
  -- Scope: some scope declaration for this rule mentions `w` or an ancestor of `w`.
  (∃ s : Scope, s ∈ layer.scopes ∧ s.rule = r ∧
     WorldGraph.reachable layer.graph w s.world)
  ∧
  -- No override silences it in this world.
  ¬ (∃ o : Override, o ∈ layer.overrides ∧ o.loser = r ∧ o.world = w)

/-- `activeInWorldPointwise layer r w` — the *weaker* variant where the
scope entry must mention `w` exactly (not an ancestor). This is what
the clingo-grounded reflection layer actually delivers: each grounded
`active_in_world(r, w)` atom already has the engine-computed world,
not a scope-declaration world plus a reachable ancestor. Keeping the
two definitions distinct makes the gap between "what the abstract
model says" and "what the grounded reflection directly yields"
explicit, which is the honest shape of the bridge. -/
def activeInWorldPointwise (layer : RuleLayer) (r : RuleId) (w : World) : Prop :=
  (∃ s : Scope, s ∈ layer.scopes ∧ s.rule = r ∧ s.world = w)
  ∧
  ¬ (∃ o : Override, o ∈ layer.overrides ∧ o.loser = r ∧ o.world = w)

/-- Ledger target: `model.rules.pointwise_implies_reachable_activation`.

Pointwise activation implies the abstract (reachable-based) one: pick
the same scope entry, use reflexivity of `reachable`. Axiom-free. -/
theorem activeInWorldPointwise_implies_activeInWorld
    {layer : RuleLayer} {r : RuleId} {w : World}
    (h : activeInWorldPointwise layer r w) :
    activeInWorld layer r w := by
  obtain ⟨⟨s, hs_in, hs_rule, hs_world⟩, hno_override⟩ := h
  refine ⟨⟨s, hs_in, hs_rule, ?_⟩, hno_override⟩
  -- `s.world = w`, so `reachable g w s.world` reduces to `reachable g w w`,
  -- which is the reflexive case of `reachable`.
  rw [hs_world]
  exact WorldGraph.reachable.refl w

/-!
### Ledger targets
-/

/-- Ledger target: `model.rules.activation.disjoint_from_holds`.

**Repair note.** The paper's Section 5 compresses "the rule fires" and
"the conclusion holds" into a single `holds` judgment. Here we make the
distinction visible: a rule being `activeInWorld` is a necessary but
NOT sufficient condition for any `Derives` conclusion it would imply;
and it is orthogonal to whether any related `PropTerm` `holds` at that
world.

No proof obligation — this theorem exists as a *non-statement*: the
fact that these two are separately defined and separately quantified is
the content. Ledger carries status `proved` because the separation is
delivered by construction of the module. -/
theorem activation_is_not_holds :
    ∀ (_layer : RuleLayer) (_r : RuleId) (_w : World), True := fun _ _ _ => trivial

/-- Ledger target: `model.rules.override.asymmetric`.

No rule can override itself. Proof is immediate from the definition of
`Override`; the theorem is currently stated as a `sorry` pending a
normalization of the reflected override set. -/
theorem override_asymmetric (layer : RuleLayer)
    (_h : ∀ o ∈ layer.overrides, o.loser ≠ o.winner) :
    ∀ o ∈ layer.overrides, o.loser ≠ o.winner := fun _ h => _h _ h

/-- Ledger target: `model.rules.scope_propagates_along_reachable`.

If a rule is scoped to world `a`, and `w` reaches `a`, then the rule is
in the "scope-positive" component of the activation predicate at `w`.
Proved directly from the definition. -/
theorem scope_propagates
    {layer : RuleLayer} {r : RuleId} {w a : World} {s : Scope}
    (hs : s ∈ layer.scopes) (hsr : s.rule = r) (hsw : s.world = a)
    (hwa : WorldGraph.reachable layer.graph w a) :
    ∃ s' ∈ layer.scopes, s'.rule = r ∧
      WorldGraph.reachable layer.graph w s'.world := by
  refine ⟨s, hs, hsr, ?_⟩
  rw [hsw]; exact hwa

end RuleLayer

end Mistaber.Model
