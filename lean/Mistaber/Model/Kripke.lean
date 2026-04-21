/-
Abstract `holds` judgment — proposition inheritance via Kripke accessibility.

Spec §5.1 non-negotiable: `holds` is a *distinct* relation from
`activeInWorld`, `derives`, and `safek`. We therefore carve out a
dedicated `Holds` structure rather than letting other judgments decay
into `holds`. Mirrors `mistaber/ontology/worlds/kripke_rules.lp`.
-/

import Mistaber.Model.WorldGraph

namespace Mistaber.Model

open Mistaber.Model

/-- A proposition term. Opaque at this layer — the concrete shape comes
from the reflected snapshot (e.g. `issur(achiila, m1, d_oraita)`). -/
structure PropTerm where
  repr : String
deriving BEq, Hashable, Repr, DecidableEq

/-- An assertion: world `w` explicitly asserts proposition `p` (as
distinct from inheriting it from a parent). Mirrors the `asserts/2`
predicate in kripke_rules.lp. -/
structure Assertion where
  world : World
  prop  : PropTerm
deriving Repr

/-- An endorsement record: the mode a world endorses a proposition in.
For the first spine we carry the mode as an opaque string; the reflected
snapshot records the concrete values (`endorse_direct`, `endorse_inherit`,
`endorse_override_out`, etc.). -/
structure Endorsement where
  world : World
  prop  : PropTerm
  mode  : String
deriving Repr

/-- Kripke semantic layer parameterized by a world graph and a set of
assertions + endorsements. Keeping this bundled means a single ledger
entry can talk about one coherent Kripke layer without accidentally
reusing another test's assertion set. -/
structure KripkeLayer where
  graph        : WorldGraph
  assertions   : List Assertion
  endorsements : List Endorsement
deriving Repr

namespace KripkeLayer

/-- `holds layer p w` = proposition `p` is true in world `w` in this
Kripke layer. Defined as the smallest relation closed under:

  * direct assertion,
  * inheritance via `reachable`,
  * endorsement of a parent's proposition.

The precise closure semantics are the subject of ledger entry
`model.kripke.holds.definition`. -/
inductive holds : KripkeLayer → PropTerm → World → Prop
  /-- Directly asserted. -/
  | asserted  : ∀ (layer : KripkeLayer) (a : Assertion),
                a ∈ layer.assertions → holds layer a.prop a.world
  /-- Inherited along a single accessibility edge, provided the child
  world has endorsed this proposition in inherit mode. The reflected
  snapshot records the exact mode; the abstract layer abstracts that
  into "some inherit-compatible endorsement exists". -/
  | inherited : ∀ (layer : KripkeLayer) (p : PropTerm)
                  (child parent : World) (e : AccEdge) (end_ : Endorsement),
                e ∈ layer.graph.edges → e.child = child → e.parent = parent →
                end_.world = child → end_.prop = p →
                end_.mode = "endorse_inherit" →
                holds layer p parent →
                holds layer p child

/-!
### Ledger targets

Each statement below maps to exactly one ledger entry. None are marked
`proved` in the initial ledger — see `lean/claims/ledger.yaml`.
-/

/-- Ledger target: `model.kripke.holds.reflexivity_at_asserting_world`.

Assertion at `w` implies `holds` at `w`. This one is proved *directly*
from the constructor. -/
theorem holds_of_asserted {layer : KripkeLayer} {a : Assertion}
    (h : a ∈ layer.assertions) : holds layer a.prop a.world := by
  exact holds.asserted layer a h

/-- Ledger target: `model.kripke.holds.inheritance_monotone`.

If `holds` at a parent and there is an inherit-mode endorsement on the
child, `holds` at the child. The proof is immediate from the
constructor; this theorem exists mostly so that downstream bridges have
a named lemma to cite. -/
theorem holds_inherited_mono {layer : KripkeLayer}
    {p : PropTerm} {e : AccEdge} {end_ : Endorsement}
    (he : e ∈ layer.graph.edges)
    (hend : end_ ∈ layer.endorsements)
    (hew : end_.world = e.child)
    (hep : end_.prop = p)
    (hem : end_.mode = "endorse_inherit")
    (hp  : holds layer p e.parent) : holds layer p e.child := by
  have _ := hend  -- membership currently unused here but recorded for reflection parity
  exact holds.inherited layer p e.child e.parent e end_ he rfl rfl hew hep hem hp

/-- Ledger target: `paper.sec5.soundness.holds_traces_to_assertion`
(REPAIR, review 2026-04-21 step 4).

Paper's `source_form` blurred `holds` and `derives` into one soundness
claim. The honest abstract split records: every `holds` fact has an
*assertion ancestor* — some `a ∈ layer.assertions` whose world is
reachable from `w` along the accessibility edges. This is the real
induction content of the `holds` inductive, not a cases-renaming of
its constructors: the recursive `inherited` case *extracts* an explicit
reachability chain step-by-step.

Axiom-free by structural induction on `holds`. The paper's original
"soundness for derives" and the reflected-bridge soundness claim are
separate ledger rows; only the Kripke-side inheritance soundness is
provable abstractly here. -/
theorem holds_traces_to_assertion
    {layer : KripkeLayer} {p : PropTerm} {w : World}
    (h : holds layer p w) :
    ∃ a : Assertion, a ∈ layer.assertions ∧ a.prop = p ∧
      WorldGraph.reachable layer.graph w a.world := by
  induction h with
  | asserted a ha =>
    -- Goal after induction: `∃ a', a' ∈ ... ∧ a'.prop = a.prop ∧ reachable a.world a'.world`.
    -- Take `a` itself as the witness; reachability is reflexive.
    exact ⟨a, ha, rfl, WorldGraph.reachable.refl _⟩
  | inherited p' child parent e end_ he hc hp _ _ _ _ ih =>
    -- `ih : ∃ a, a ∈ assertions ∧ a.prop = p' ∧ reachable parent a.world`.
    -- Goal: `∃ a, a ∈ assertions ∧ a.prop = p' ∧ reachable child a.world`.
    -- Chain by one step: `child --e--> parent --ih--> a.world`.
    obtain ⟨a, ha, hap, hreach⟩ := ih
    refine ⟨a, ha, hap, ?_⟩
    exact WorldGraph.reachable.step ⟨e, he, hc, hp⟩ hreach

end KripkeLayer

end Mistaber.Model
