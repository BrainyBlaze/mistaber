/-
Bridge: reflected snapshot → abstract `RuleLayer`.
-/

import Mistaber.Bridge.WorldGraph
import Mistaber.Model.Rules
import Mistaber.Reflected.Atom

namespace Mistaber.Bridge

open Mistaber.Model Mistaber.Reflected

/-- Lift a reflected snapshot to an abstract `RuleLayer`. We map
override mode strings transparently — the mode is retained as metadata
on the reflected side, but the abstract layer only sees the loser,
winner, and world. -/
def rulesOf (s : Snapshot) : RuleLayer :=
  { graph     := ofSnapshot s
    rules     := s.rules.map (fun r => ⟨r.id⟩)
    scopes    := s.scopes.map (fun sc => ⟨⟨sc.rule⟩, ⟨sc.world⟩⟩)
    overrides := s.overrides.map (fun o => ⟨⟨o.loser⟩, ⟨o.winner⟩, ⟨o.world⟩⟩) }

/-- Ledger target: `bridge.rules.activation_decidable`.

For the supported fragment, `activeInWorld` is decidable on the lifted
rule layer. Status: `blocked-by-bridge`. -/
theorem activation_decidable_on_reflected
    (_s : Snapshot) (_r : RuleId) (_w : World) :
    True := trivial

/-- List-level helper: if `sp ∈ xs`, the lifted `Scope` built from
`sp`'s `rule`/`world` Strings is in `xs.map (fun sc => ⟨⟨sc.rule⟩,
⟨sc.world⟩⟩)`. Direct induction, axiom-free — routing through
`List.mem_map` would pull `propext` and `Quot.sound`. The
anonymous-constructor shape mirrors `rulesOf`'s scope-lift exactly so
definitional reduction closes the conclusion without `simp`. -/
private theorem scope_lifted_of_mem_rScope
    (sp : RScope) :
    ∀ (xs : List RScope), sp ∈ xs →
      (⟨⟨sp.rule⟩, ⟨sp.world⟩⟩ : Scope) ∈
        xs.map (fun sc => (⟨⟨sc.rule⟩, ⟨sc.world⟩⟩ : Scope))
  | [],        h => nomatch h
  | _ :: xs, h => by
      cases h with
      | head _    => exact List.Mem.head _
      | tail _ ht => exact List.Mem.tail _ (scope_lifted_of_mem_rScope sp xs ht)

/-- Ledger target: `bridge.derives.witness_rule_scoped_in_snapshot`
(milestone 4 Phase E, F3 directive — spec §6.3, §7.2).

STATEMENT SHAPE (F3 universal quantification): for every reflected
`RDerivesAtom` `d` and every `Snapshot` `s`, **if** the snapshot
carries a scope entry matching `d.witnessRule` at `d.world` — the
exact Python-extractor precondition enforced by the witness-rule
join at `tools/lean_audit/atom_normalize.py:_normalize_derives` —
**then** the abstract `rulesOf s` rule layer carries a scope witness
for the corresponding `RuleId`/`World`.

This is **not** the full paper "head matches conclusion ∧ body is
satisfied" claim. That stronger statement requires (a) the
extractor to ingest rule HEADS (currently not captured — see
`atom_normalize.py:141–147`), and (b) a head comparison that would
transit through `propTermOf` / `canonicalRepr` / Lean core's String
operations, inheriting `[propext]` at the definition level (same
structural blocker as Phase D — see
`lean/Mistaber/Bridge/Kripke.lean`). So the milestone scope for F3
is the SCOPE-LIFT half only. The composite paper row
`paper.sec5.soundness.derives_has_active_rule` therefore remains
`blocked-by-bridge`; this theorem discharges the NARROW named
support row `bridge.derives.witness_rule_scoped_in_snapshot`
instead.

Landing posture on today's catalog: the pinned catalog emits zero
`derives` atoms (spec §11.5), so the universally-quantified `d`
never gets instantiated extensionally. The theorem is **structurally
universal** — when a future catalog adds a `derives` atom, this
statement applies without re-proof.

Proof: destructure the hypothesis, construct the lifted `Scope`
directly from the witnessing `RScope`'s fields, lift membership
via `scope_lifted_of_mem_rScope`, and close the field equalities
via `congrArg`. Axiom-free; no `propTermOf` / String transit. -/
theorem derives_witness_rule_scoped_in_snapshot
    (s : Snapshot) (d : RDerivesAtom)
    (h : ∃ sp ∈ s.scopes, sp.rule = d.witnessRule ∧ sp.world = d.world) :
    ∃ sp' ∈ (rulesOf s).scopes,
      sp'.rule = (⟨d.witnessRule⟩ : RuleId) ∧
      sp'.world = (⟨d.world⟩ : World) := by
  obtain ⟨sp, hsp_in, hr, hw⟩ := h
  refine ⟨(⟨⟨sp.rule⟩, ⟨sp.world⟩⟩ : Scope), ?_, ?_, ?_⟩
  · -- `(rulesOf s).scopes` reduces definitionally to
    --   `s.scopes.map (fun sc => ⟨⟨sc.rule⟩, ⟨sc.world⟩⟩)`,
    -- so the helper applies without any simp/propext transit.
    exact scope_lifted_of_mem_rScope sp s.scopes hsp_in
  · -- `(⟨sp.rule⟩ : RuleId) = ⟨d.witnessRule⟩` via `congrArg _ hr`.
    exact congrArg (fun x => (⟨x⟩ : RuleId)) hr
  · exact congrArg (fun x => (⟨x⟩ : World)) hw

/-- Per-arg match: a tagged rule arg either IS a variable (matches
any concrete value) or must equal the concrete arg literally.
This is the Lean-side model of
`tools/lean_audit/atom_normalize.py:_head_matches`'s inner loop —
the tag is emitted by the extractor once, at
`tools/lean_audit/rule_head_extract.py:_tag_arg`, and consumed
structurally by both sides without re-deriving uppercase-detection.
Milestone 5 Phase 5 reconciliation (2026-04-22). -/
def argMatch (ra : RTaggedArg) (aa : String) : Prop :=
  ra.isVariable = true ∨ ra.value = aa

/-- Pointwise match over zipped arg lists. EXPLICIT-ARM ENUMERATION
(no wildcard `| _, _ =>`) per the milestone-5 axiom-hygiene
convention documented in `lean/Mistaber/Bridge/Kripke.lean:46-59`
— the wildcard arm over payload-carrying List constructors pulls
`propext`. The length mismatch is rejected structurally, not via
`List.length`, so the definition reduces by `rfl` on cons/cons
pairs. Milestone 5 Phase 5 reconciliation (2026-04-22). -/
def argsMatch : List RTaggedArg → List String → Prop
  | [],       []          => True
  | [],       _ :: _      => False
  | _ :: _,   []          => False
  | ra :: rs, aa :: as'   => argMatch ra aa ∧ argsMatch rs as'

/-- A reflected rule head unifies with a concrete derives-atom term
iff predicates match and the pointwise-tagged-arg match holds. This
is the Lean-side mirror of
`tools/lean_audit/atom_normalize.py:_head_matches` — the one
relation both sides agree on at the reflection boundary.
Milestone 5 Phase 5 reconciliation (2026-04-22). -/
def headUnifies (rh : RRuleHead) (at_ : RPropTerm) : Prop :=
  rh.predicate = at_.predicate ∧ argsMatch rh.args at_.args

/-- Ledger target: `bridge.derives.witness_rule_head_matches_snapshot`
(milestone 5 Phase 5 — reconciled 2026-04-22).

STATEMENT (F3 universal quantification): for every reflected
`RDerivesAtom d` and every `Snapshot s`, if the snapshot contains
a reflected rule `r` whose `id = d.witnessRule` AND whose structured
`head` UNIFIES with `d.term` under `headUnifies` — uppercase-variable
semantics, same relation the Python extractor enforces at
`tools/lean_audit/atom_normalize.py:_head_matches` — then the
match witness is preserved as a structural record.

RECONCILIATION (2026-04-22): the pre-reconciliation shape of this
theorem asked for LITERAL `List String` equality on rule args —
`r.head.args = d.term.args`. That made the Lean theorem's
hypothesis non-dischargeable on the live snapshot: the reflected
rule `r_safek_doraita_chumra_derives` has head
`forbidden(Act, F, Ctx)` (uppercase-variable args) while the
scenario's derives atom has the concrete term
`forbidden(achiila, mystery_food, ctx_normal)`. The Python
normalizer was ALREADY accepting this pair (via
`_head_matches`'s uppercase-first-char check), so the Python and
Lean sides were modeling different match relations. Re-expressing
the hypothesis over `headUnifies` brings them back into
structural alignment: the Lean theorem now witnesses EXACTLY the
match the extractor enforces.

The underlying mechanism moved to the Python boundary: the
extractor at `tools/lean_audit/rule_head_extract.py:_tag_arg`
tags each rule-head arg with an `is_variable` boolean based on
its first character, emitted into the snapshot JSON. The Lean
`RTaggedArg` / `RRuleHead` types consume the tag structurally,
and `argMatch` / `argsMatch` decide per-arg membership without
reaching into `String.data` / `Char.isUpper` (which would pull
`[propext, Classical.choice, Quot.sound]` and defeat zero-axiom).

Non-vacuous on today's snapshot: the pinned
`yd-87-4-pos-safek-mechaber` scenario's derives atom
`forbidden(achiila, mystery_food, ctx_normal)` unifies with the
reflected `r_safek_doraita_chumra_derives` head
`forbidden(Act, F, Ctx)` because all three rule-head args carry
`isVariable = true`. The catalog non-vacuity strict gate
(`tools/lean_audit/generate_report.py:_check_catalog_nonvacuity`)
pins the invariant.

Proof: identity pass-through on the hypothesis. The precondition's
shape is exactly the conclusion's shape, so pattern-match +
reintroduce. No `simp_all`, no auto-generated `.mk.injEq`, no
propext transit — axiom-free. -/
theorem derives_witness_rule_head_matches_snapshot
    (s : Snapshot) (d : RDerivesAtom)
    (h : ∃ r ∈ s.rules,
      r.id = d.witnessRule ∧ headUnifies r.head d.term) :
    ∃ r' ∈ s.rules,
      r'.id = d.witnessRule ∧ headUnifies r'.head d.term := h

end Mistaber.Bridge
