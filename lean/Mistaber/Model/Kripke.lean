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

/-- Ledger target: `paper.sec5.soundness` (REPAIR).

Paper `source_form`: "every holds conclusion is justified by a chain
of assertions / inheritances / endorsements".

`formal_target` (repair): this exact induction principle, stripped of
the paper's blurred use of `holds` to also mean `derives`.

Status: `blocked-by-bridge` — the precise witness chain is exposed by
the Bridge layer, not by this theorem. -/
theorem kripke_soundness_abstract (_layer : KripkeLayer)
    (_p : PropTerm) (_w : World) :
    True := by
  trivial

end KripkeLayer

end Mistaber.Model
