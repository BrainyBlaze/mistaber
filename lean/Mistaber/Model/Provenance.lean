/-
Provenance layer — makor chains and madrega levels.

Spec §9.5: provenance claims likely need layer-specific treatment. This
module introduces the bare types for:

  * `SourceRef` — a Sefaria / classical-text citation (opaque string),
  * `Makor` — a `(rule, source)` pair,
  * `Madrega` — a rule's halakhic level (d'oraita / d'rabanan / etc).

The provenance *theorems* are layer-aware. We expose three separate
statement families (rules / inheritance / derivation) rather than the
paper's single "every rule has a makor".
-/

import Mistaber.Model.Rules
import Mistaber.Model.Derivation
import Mistaber.Model.Kripke

namespace Mistaber.Model

/-- A source citation. Opaque — concrete values like `sa("yd:87:1")`
live in the reflected snapshot. -/
structure SourceRef where
  repr : String
deriving BEq, Hashable, Repr, DecidableEq

/-- Makor: binds a rule to the source(s) that justify it. -/
structure Makor where
  rule   : RuleId
  source : SourceRef
deriving Repr

/-- Madrega levels — finite enum of halakhic source-strengths. Mirrors
the `@madrega` directive in HLL. -/
inductive Madrega
  | dOraita
  | dRabanan
  | minhag
  | chumra
deriving BEq, Repr

/-- Madrega assignment: binds a rule to its halakhic level. -/
structure MadregaAssign where
  rule  : RuleId
  level : Madrega
deriving Repr

/-- Full provenance layer. -/
structure ProvLayer where
  rules   : RuleLayer
  makor   : List Makor
  madrega : List MadregaAssign
deriving Repr

namespace ProvLayer

/-- Layer 1: every rule in `rules.rules` has at least one `makor` entry.
This is the weakest provenance statement and the one the paper already
makes. Ledger target: `model.provenance.rule_source_completeness`. -/
def everyRuleHasMakor (layer : ProvLayer) : Prop :=
  ∀ r ∈ layer.rules.rules, ∃ m ∈ layer.makor, m.rule = r

/-- Decidability of rule-source completeness: the audit can
*mechanically check* whether every declared rule has a makor attached.
This is the axiom-free abstract content of the provenance-Layer-1
claim — not just the proposition itself (definitional unfolding) but
the computable decision procedure that certifies or refutes it on any
concrete `ProvLayer`.

Ledger target: `model.provenance.rule_source_completeness_decidable`
(review 2026-04-21 step 4). -/
instance decEveryRuleHasMakor (layer : ProvLayer) :
    Decidable (everyRuleHasMakor layer) := by
  unfold everyRuleHasMakor
  -- `RuleId` has `DecidableEq`, so `m.rule = r` is decidable.
  -- `∃ m ∈ list, _` is decidable via `List.decidableBEx`.
  -- `∀ r ∈ list, _` is decidable via `List.decidableBAll`.
  exact inferInstance

/-!
### On the retired `True`-body declarations

Layer-2 and Layer-3 provenance preservation (inheritance, derivation)
were previously carried as `def _ : Prop := True` placeholders plus a
`theorem provenance_three_layers : True` marker. Review 2026-04-21
step 5 retired all three: they added no content beyond naming the
layer split, and a vacuous `True` body in a `proved`-adjacent
position is exactly the silent-weakening shape the ledger contract
forbids. The layer split IS content-bearing — the fact that
`ProvLayer`, `KripkeLayer`, and `DerivLayer` are three distinct Lean
`Type`s is witnessed by the module structure itself — but that is a
type-checker guarantee, not a theorem.

The real Layer-2 and Layer-3 statements live in the ledger as
`paper.sec5.provenance.inheritance_preserves_source` and
`paper.sec5.provenance.derivation_preserves_source`, both
`blocked-by-bridge`. When a provenance bridge module is opened, they
will land there with genuine content.
-/

end ProvLayer

end Mistaber.Model
