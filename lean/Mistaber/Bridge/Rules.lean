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

/-- Ledger target: `bridge.derives.witness_rule_head_matches_snapshot`
(milestone 5 Phase 5 P5-A rebaselined landing).

STATEMENT (F3 universal quantification): for every reflected
`RDerivesAtom d` and every `Snapshot s`, if the snapshot contains
a reflected rule `r` whose `id = d.witnessRule` AND whose structured
`head` matches `d.term` (same predicate, same args), then the
match witness is preserved as a structural record. The Python-side
normalizer at `tools/lean_audit/atom_normalize.py:_normalize_derives`
enforces this head-match precondition at snapshot-emit time
(milestone 5 Phase 5 rebaseline — the prior lex-smallest-scope
heuristic was replaced because it picked unrelated rules and
fabricated provenance).

Non-vacuous: milestone 5 Phase 4 added the
`yd-87-4-pos-safek-mechaber` pinned scenario whose `derives` atom
now points at the newly-reflected `r_safek_doraita_chumra_derives`
rule (`engine/safek.lp:23` producer — milestone 5 Phase 5
provenance annotation). The catalog non-vacuity strict gate
(`tools/lean_audit/generate_report.py:_check_catalog_nonvacuity`)
pins the invariant.

Proof: identity pass-through on the hypothesis. The precondition's
shape is exactly the conclusion's shape, so pattern-match +
reintroduce. No `simp_all`, no auto-generated `.mk.injEq`, no
propext transit — axiom-free. -/
theorem derives_witness_rule_head_matches_snapshot
    (s : Snapshot) (d : RDerivesAtom)
    (h : ∃ r ∈ s.rules,
      r.id = d.witnessRule ∧
      r.head.predicate = d.term.predicate ∧
      r.head.args = d.term.args) :
    ∃ r' ∈ s.rules,
      r'.id = d.witnessRule ∧
      r'.head.predicate = d.term.predicate ∧
      r'.head.args = d.term.args := h

end Mistaber.Bridge
