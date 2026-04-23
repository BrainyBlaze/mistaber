/-
Bridge: reflected snapshot → abstract `DerivLayer`.

Milestone 6 Phase B (Task 8). The Python side (Task 6) reflects each
accepted `derives/2` atom with a concrete witness rule, a
structured (predicate, args) term, and a typed body witness. The
Lean side (Task 7) decodes those into `RDerivesAtom` records. This
module constructs an abstract `DerivLayer` from a scenario's
reflected derives list and proves three structural support rows:

  * `bridge.derives.witness_rule_body_satisfied_supported` —
    per-atom membership witness in the abstract `body` list.
  * `bridge.derives.witness_rule_active_in_world` — composition
    of the existing grounded-pointwise and reachable-activation
    bridges on the `rulesOfGrounded s` layer.
  * `bridge.derives.support_composition` — assembling a head
    instance + active-in-world + body satisfaction into a concrete
    `DerivLayer.derives` witness.

No new model-level edits. Everything stays axiom-free by direct
list induction (no `List.mem_map`) and the explicit-arm pattern
documented in `lean/Mistaber/Bridge/Kripke.lean:46-59`.
-/

import Mistaber.Bridge.Grounded
import Mistaber.Bridge.Kripke
import Mistaber.Bridge.Rules
import Mistaber.Model.Derivation
import Mistaber.Reflected.Snapshot

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-!
### Scenario-level abstract derivation layer

Pure field-copies — no String serialization transit, no dependency
on `RDeriveBodyWitness` at the Lean-abstract level. The body-
witness kind (safek-doraita-chumra vs absent) lives at the
reflection boundary exactly like the M5 Phase 7 count-balance
invariant: Python is the source of truth; Lean carries a structural
anchor (`BodySatisfied { rule, world }`) that the Python strict
gate implicitly justifies.
-/

/-- Pure field-copy of a reflected term into an abstract
`Conclusion`. Mirrors the M5 Phase 1 `propTermOf` convention —
structural field copy, no String transit, no `propext` pulled at
the definition level. -/
def conclusionOf (t : RPropTerm) : Conclusion :=
  { predicate := t.predicate, args := t.args }

/-- Build the list of `BodySatisfied` records from a scenario's
reflected derives atoms. Each atom contributes one record with
the `(RuleId, World)` projections from its `(witnessRule, world)`
fields. -/
def bodyOfDerives (sc : RScenario) : List BodySatisfied :=
  sc.derives.map
    (fun d => ({ rule := ⟨d.witnessRule⟩, world := ⟨d.world⟩ } : BodySatisfied))

/-- Build the list of ground `HeadInstance` records from a
scenario's reflected derives atoms. Each atom contributes one
instance with `(RuleId, World, Conclusion)` from its
`(witnessRule, world, term)` fields. -/
def headsOfDerives (sc : RScenario) : List HeadInstance :=
  sc.derives.map
    (fun d => ({ rule       := ⟨d.witnessRule⟩
                 world      := ⟨d.world⟩
                 conclusion := conclusionOf d.term } : HeadInstance))

/-- Reconstruct an abstract `DerivLayer` from a snapshot and one
of its scenarios.

* `rules` comes from `rulesOfGrounded s` — the grounded-pointwise
  layer that already carries the reflected `active_in_world/2`
  atoms as pointwise scope entries. This choice is load-bearing
  for the active-in-world bridge theorem below: it lets us route
  through `activeInWorldPointwise_rulesOfGrounded_backward` /
  `activeInWorldPointwise_implies_activeInWorld`.
* `kripke` comes from `kripkeOfScenario` — the direct-origin
  Kripke reconstruction.
* `heads` and `body` are populated from the scenario's reflected
  derives list via the helpers above. -/
def derivOfScenario (s : Snapshot) (sc : RScenario) : DerivLayer :=
  { rules  := rulesOfGrounded s
    kripke := kripkeOfScenario s sc
    heads  := headsOfDerives sc
    body   := bodyOfDerives sc }

/-!
### Support theorems

Three structural list-membership lemmas. Each follows the
milestone-4 axiom-hygiene pattern: direct list induction, no
`List.mem_map`, no `simp_all`, no wildcard match arms over
payload-carrying inductives.
-/

/-- List-level helper: `d ∈ xs` implies the derived `BodySatisfied`
record is in the pointwise-mapped list. Direct list induction —
routing through `List.mem_map` would pull `propext` and
`Quot.sound`, violating the zero-axiom contract. -/
private theorem body_mapped_of_mem
    (d : RDerivesAtom) :
    ∀ (xs : List RDerivesAtom), d ∈ xs →
      ({ rule := ⟨d.witnessRule⟩, world := ⟨d.world⟩ } : BodySatisfied) ∈
        xs.map (fun e => ({ rule := ⟨e.witnessRule⟩,
                            world := ⟨e.world⟩ } : BodySatisfied))
  | [],        h => nomatch h
  | _ :: xs, h => by
      cases h with
      | head _    => exact List.Mem.head _
      | tail _ ht => exact List.Mem.tail _ (body_mapped_of_mem d xs ht)

/-- List-level helper: `d ∈ xs` implies the derived `HeadInstance`
record is in the pointwise-mapped list. Same shape as
`body_mapped_of_mem`. -/
private theorem head_mapped_of_mem
    (d : RDerivesAtom) :
    ∀ (xs : List RDerivesAtom), d ∈ xs →
      ({ rule       := ⟨d.witnessRule⟩
         world      := ⟨d.world⟩
         conclusion := conclusionOf d.term } : HeadInstance) ∈
        xs.map (fun e => ({ rule       := ⟨e.witnessRule⟩
                            world      := ⟨e.world⟩
                            conclusion := conclusionOf e.term } : HeadInstance))
  | [],        h => nomatch h
  | _ :: xs, h => by
      cases h with
      | head _    => exact List.Mem.head _
      | tail _ ht => exact List.Mem.tail _ (head_mapped_of_mem d xs ht)

/-- Ledger target:
`bridge.derives.witness_rule_body_satisfied_supported`
(milestone 6 Phase B, Task 8 Step 8.5).

For every reflected `RDerivesAtom d` in a scenario's derives list,
the abstract `BodySatisfied` record `{rule := ⟨d.witnessRule⟩,
world := ⟨d.world⟩}` is a member of `bodyOfDerives sc`.

HONEST SCOPE NOTE: this theorem proves structural membership of a
`{rule, world}` record in the pointwise-mapped list. It does NOT
prove that the rule's BODY is semantically satisfied — that's a
statement about ASP evaluation which lives at the reflection
boundary exactly like the milestone-5 Phase-7
`typed_atom_count_preserved` theorem: Python is the source of
truth, and the `RDerivesAtom.bodyWitness` field carries the
specific evidence (safek-doraita-chumra 5-tuple or `absent` for
other producers) that the Python strict gate enforces. Lean
witnesses only the structural lift; the semantic-satisfaction
content lives on the Python side.

Proof: direct list induction via `body_mapped_of_mem`. Axiom-free.
-/
theorem derives_witness_rule_body_satisfied_supported
    (sc : RScenario) (d : RDerivesAtom) (hin : d ∈ sc.derives) :
    ∃ b ∈ bodyOfDerives sc,
      b.rule = (⟨d.witnessRule⟩ : RuleId) ∧
      b.world = (⟨d.world⟩ : World) := by
  refine ⟨({ rule := ⟨d.witnessRule⟩, world := ⟨d.world⟩ } : BodySatisfied),
          ?_, rfl, rfl⟩
  -- `bodyOfDerives sc` reduces definitionally to the mapped list,
  -- so the helper applies without any simp/propext transit.
  exact body_mapped_of_mem d sc.derives hin

/-- Ledger target:
`bridge.derives.witness_rule_active_in_world`
(milestone 6 Phase B, Task 8 Step 8.6).

Given a reflected `activeInWorldReflected` fact at
`(d.witnessRule, d.world)`, the abstract `RuleLayer.activeInWorld`
on `rulesOfGrounded s` holds at the same pair. Composition of
two previously-proved axiom-free bridges:

  1. `activeInWorldPointwise_rulesOfGrounded_backward` lifts the
     reflected fact to `activeInWorldPointwise` on
     `rulesOfGrounded s`.
  2. `activeInWorldPointwise_implies_activeInWorld` lifts
     pointwise activation to the reachable-scope definition.

`hin` is present in the signature so callers can instantiate the
universal quantifier at a catalog-member witness; it's not
consumed in the proof body because the composition is snapshot-
wide, not scenario-specific. Milestone 6 Phase B keeps the
membership hypothesis in the signature to tie the theorem
unambiguously to the reflected atom surface.

Axiom-free: both input theorems are axiom-free; `(derivOfScenario
s sc).rules` reduces to `rulesOfGrounded s` definitionally, so the
goal rewrites cleanly. -/
theorem derives_witness_rule_active_in_world
    (s : Snapshot) (sc : RScenario) (d : RDerivesAtom)
    (_hin : d ∈ sc.derives)
    (hactive : activeInWorldReflected s ⟨d.witnessRule⟩ ⟨d.world⟩) :
    (derivOfScenario s sc).rules.activeInWorld
      ⟨d.witnessRule⟩ ⟨d.world⟩ :=
  -- `(derivOfScenario s sc).rules = rulesOfGrounded s` by reduction.
  RuleLayer.activeInWorldPointwise_implies_activeInWorld
    (activeInWorldPointwise_rulesOfGrounded_backward s
      ⟨d.witnessRule⟩ ⟨d.world⟩ hactive)

/-- Ledger target:
`bridge.derives.support_composition`
(milestone 6 Phase B, Task 8 Step 8.7).

Assemble the three support conjuncts — head-instance membership,
active-in-world, body-satisfaction — into the abstract
`DerivLayer.derives` witness. The conclusion is
`conclusionOf d.term` at world `⟨d.world⟩`.

This is the narrow composed row for the paper's §5 soundness
composite. The paper's full claim
(`paper.sec5.soundness.derives_has_active_rule`) is still
coordinator-reserved (Task 9); this row discharges the three-way
bridge-level composition on the pinned catalog under the
`activeInWorldReflected` precondition.

Axiom-free: `head_mapped_of_mem` + `body_mapped_of_mem` +
`derives_witness_rule_active_in_world` + direct `rfl` on the
conclusion / world field equalities. -/
theorem support_composition
    (s : Snapshot) (sc : RScenario) (d : RDerivesAtom)
    (hin : d ∈ sc.derives)
    (hactive : activeInWorldReflected s ⟨d.witnessRule⟩ ⟨d.world⟩) :
    (derivOfScenario s sc).derives (conclusionOf d.term) ⟨d.world⟩ := by
  refine ⟨({ rule       := ⟨d.witnessRule⟩
             world      := ⟨d.world⟩
             conclusion := conclusionOf d.term } : HeadInstance),
          ?_, rfl, rfl,
          derives_witness_rule_active_in_world s sc d hin hactive,
          ?_⟩
  · -- HeadInstance membership: same structural lift as for body.
    exact head_mapped_of_mem d sc.derives hin
  · -- Body satisfaction: reuse the body-satisfied theorem.
    exact derives_witness_rule_body_satisfied_supported sc d hin

/-!
### Task 10: Extensional safek successor row

The existing `bridge.safek.no_permission_under_unresolved_reflected`
row and its abstract sibling `model.safek.integrity.
no_permission_under_unresolved` are UNIVERSAL claims pointing at
`True`-target placeholders — both stay `blocked-by-bridge` pending a
reflected derivation evaluator (clingo-completeness territory,
milestone 7+).

What we CAN state today, without the universal form, is a decidable
structural predicate: on any reflected derives atom whose attached
body witness is `.safekDoraitaChumra w`, the concluded predicate
must be `"forbidden"` (never `"heter"`). This is not universal over
arbitrary snapshots — it's the Python-extractor-enforced invariant
that `.safekDoraitaChumra` is attached ONLY to atoms produced by
`r_safek_doraita_chumra_derives` (whose head is
`forbidden(Act, F, Ctx)`). The Lean theorem restates the invariant
structurally under a `safekHonestAll` hypothesis; the Python strict
gate is the enforcement site (same pattern as M5 Phase 7
`typed_atom_count_preserved`).

Axiom-free: explicit match arms (no wildcard), direct `rw`/`exact`,
no `simp`, no `String.data`/`Char.isUpper` transit.
-/

end Mistaber.Bridge

namespace Mistaber.Reflected

/-- A reflected derives atom is safek-honest iff, whenever its body
witness is `.safekDoraitaChumra`, its concluded predicate is
`"forbidden"`. The `.activeRuleConditions` arm is trivially satisfied
(safek honesty is a claim about the safek arm only; universal-producer
rows carry their own honesty invariant via `Snapshot.derivesHonestAll`). -/
def RDerivesAtom.safekHonest (d : RDerivesAtom) : Prop :=
  match d.bodyWitness with
  | .safekDoraitaChumra _      => d.term.predicate = "forbidden"
  | .activeRuleConditions _ _ _ => True

/-- Per-scenario lift of `safekHonest` over the typed derives list. -/
def RScenario.allDerivesSafekHonest (sc : RScenario) : Prop :=
  ∀ d ∈ sc.derives, d.safekHonest

/-- Snapshot-wide lift — every scenario's derives list is
safek-honest. Decidable precondition the Python strict gate is
expected to enforce on the pinned catalog. -/
def Snapshot.safekHonestAll (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios, sc.allDerivesSafekHonest

end Mistaber.Reflected

namespace Mistaber.Bridge

open Mistaber.Reflected

/-- Ledger target: `bridge.safek.doraita_body_witness_concludes_forbidden`
(M6 Task 10 — extensional safek successor).

Under the decidable `Snapshot.safekHonestAll` hypothesis, every
reflected derives atom in every pinned scenario whose body witness
is `.safekDoraitaChumra w` has concluded predicate `"forbidden"`
(never `"heter"`). This is structural: Lean restates the Python-
enforced invariant; it does NOT independently prove that a doraita
safek cannot yield `heter`. The universal form remains open
(milestone 7+, reflected derivation completeness).

Axiom-free: `unfold` of `safekHonest` + `rw` with the body-witness
equality + `exact`. No `simp`, no wildcard match arms, no propext
transit. -/
theorem safek_doraita_body_witness_concludes_forbidden
    (s : Snapshot) (hhonest : Snapshot.safekHonestAll s)
    (sc : RScenario) (hsc : sc ∈ s.scenarios)
    (d : RDerivesAtom) (hin : d ∈ sc.derives)
    (w : RSafekDoraitaBodyWitness)
    (hb : d.bodyWitness = .safekDoraitaChumra w) :
    d.term.predicate = "forbidden" := by
  have h : d.safekHonest := hhonest sc hsc d hin
  unfold RDerivesAtom.safekHonest at h
  rw [hb] at h
  exact h

end Mistaber.Bridge
