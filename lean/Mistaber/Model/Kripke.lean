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

/-- A proposition term. Structured shape aligned with reflected
`RPropTerm` (milestone 5 §3.2). Before milestone 5 this was a
`String` wrapper; the redesign removes the `String.intercalate` /
`propext` dependency that blocked the direct Kripke bridge under
the zero-axiom contract. The canonical string rendering survives
only as an executable helper (`Reflected.Atom.canonicalRepr`) for
debugging/reporting — no `proved` row depends on it. -/
structure PropTerm where
  predicate : String
  args      : List String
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
Kripke layer. Defined as the smallest relation closed under three
distinct forms of support:

  * direct assertion at `w`,
  * inheritance via an accessibility edge from a parent that already
    holds the proposition, licensed by an `endorse_inherit` endorsement,
  * direct local support at `w` via an endorsement (milestone 4 F2).

Milestone 4 (review 2026-04-21): the `endorsed` constructor was added
to mirror the runtime rule
  `holds(Prop, W) :- holds_via(endorsed, Prop, W).`
in `mistaber/ontology/worlds/kripke_rules.lp`, which encodes
endorsement as a DIRECT LOCAL SUPPORT at `W`, not as parent-mediated
inheritance. Collapsing this onto the `inherited` constructor would
be a semantic distortion — see spec §3.3. -/
inductive holds : KripkeLayer → PropTerm → World → Prop
  /-- Directly asserted. -/
  | asserted  : ∀ (layer : KripkeLayer) (a : Assertion),
                a ∈ layer.assertions → holds layer a.prop a.world
  /-- Inherited along a single accessibility edge, provided the child
  world has endorsed this proposition in inherit mode. The endorsement
  record MUST be a member of `layer.endorsements` — milestone 8
  closes the M6 Phase A asymmetry where the constructor accepted any
  free-floating endorsement record. Requiring membership here is what
  makes the abstract→reflected converse exact-witness provable (see
  `bridge.kripke.holds.abstract_implies_reflected`). -/
  | inherited : ∀ (layer : KripkeLayer) (p : PropTerm)
                  (child parent : World) (e : AccEdge) (end_ : Endorsement),
                e ∈ layer.graph.edges →
                end_ ∈ layer.endorsements →
                e.child = child → e.parent = parent →
                end_.world = child → end_.prop = p →
                end_.mode = "endorse_inherit" →
                holds layer p parent →
                holds layer p child
  /-- Direct local support at `w` via a matching endorsement record.
  Milestone 4 F2: this is the abstract analogue of
  `holds_via(endorsed, Prop, W)` in the ASP rule base. No
  accessibility chain is required; the endorsement by itself
  licenses `holds` locally at its own world. -/
  | endorsed  : ∀ (layer : KripkeLayer) (p : PropTerm) (w : World)
                  (end_ : Endorsement),
                end_ ∈ layer.endorsements →
                end_.world = w → end_.prop = p →
                holds layer p w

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
  exact holds.inherited layer p e.child e.parent e end_ he hend rfl rfl hew hep hem hp

/-- Ledger target:
`paper.sec5.soundness.holds_traces_to_assertion_or_endorsement`
(SPLIT-REPAIR, review 2026-04-21 milestone 4 Phase C).

Paper `source_form`: "every holds conclusion is justified by a chain
of assertions / inheritances / endorsements".

Milestone 3 carried this under the name `holds_traces_to_assertion`
with the conclusion
    `∃ a ∈ assertions, a.prop = p ∧ reachable w a.world`.
That statement was honest for the two-constructor `holds`
(`asserted` + `inherited`): every `holds` fact chained back to an
assertion. Milestone 4 adds the `endorsed` constructor (direct local
support at `w` via an endorsement record), so an endorsed `holds`
does not in general trace to any assertion — the endorsement is
itself the witness. The previous theorem would be false under the
extended inductive.

Honest split: every `holds` fact traces either to an Assertion
ancestor OR to an Endorsement at some reachable ancestor. Both
disjuncts range over reachable-ancestor worlds; the asymmetry is
in which list (assertions / endorsements) carries the witness.

Proof: structural induction on `holds`.
  * `asserted` — Or.inl at the assertion's world, refl reach.
  * `inherited` — transport ih by one `reachable.step`; both
    disjuncts preserve shape under the edge extension.
  * `endorsed`  — Or.inr at the endorsement's world, refl reach.

Axiom-free. The milestone-3 row `holds_traces_to_assertion` is
retired (see ledger repair_note); no silent re-proof under the
original narrower name. -/
theorem holds_traces_to_assertion_or_endorsement
    {layer : KripkeLayer} {p : PropTerm} {w : World}
    (h : holds layer p w) :
    (∃ a : Assertion, a ∈ layer.assertions ∧ a.prop = p ∧
      WorldGraph.reachable layer.graph w a.world)
    ∨
    (∃ end_ : Endorsement, end_ ∈ layer.endorsements ∧ end_.prop = p ∧
      WorldGraph.reachable layer.graph w end_.world) := by
  induction h with
  | asserted a ha =>
    -- `asserted` witnesses `holds` at `a.world` with `a.prop = p`.
    -- Take the assertion itself as the Or.inl witness; refl reach.
    exact Or.inl ⟨a, ha, rfl, WorldGraph.reachable.refl _⟩
  | inherited p' child parent e end_ he _hend hc hp _ _ _ _ ih =>
    -- Extend ih's reach by one edge `child → parent`. Both Or
    -- branches carry `reachable ... ancestor_world`, so the same
    -- `reachable.step` closes either one.
    match ih with
    | Or.inl ⟨a, ha, hap, hreach⟩ =>
      exact Or.inl
        ⟨a, ha, hap, WorldGraph.reachable.step ⟨e, he, hc, hp⟩ hreach⟩
    | Or.inr ⟨end0, hend0, hp0, hreach⟩ =>
      exact Or.inr
        ⟨end0, hend0, hp0, WorldGraph.reachable.step ⟨e, he, hc, hp⟩ hreach⟩
  | endorsed _p _w end_ hend _hew hep =>
    -- Direct local support — the endorsement itself witnesses
    -- Or.inr. The asserted/inherited Or.inl branch has no
    -- assertion ancestor to produce here, and that is by design:
    -- endorsed holds do not trace through assertions.
    exact Or.inr ⟨end_, hend, hep, by rw [_hew]; exact WorldGraph.reachable.refl _⟩

end KripkeLayer

end Mistaber.Model
