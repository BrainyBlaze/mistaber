/-
`lake exe MistaberAudit` — Lean-side audit step.

Per the zero-axiom contract (review 2026-04-21): every ledger row
with status = `proved` MUST have an empty transitive-axiom set. This
binary enforces that by:

  1. importing the compiled `Mistaber` library,
  2. for every known `(claim_id, formal_target, status)` triple,
     walking the environment with `Lean.CollectAxioms.collect` to
     find the transitive axiom dependencies,
  3. emitting the result as `lean/audit/lean_summary.json`.

The Python consolidator in `tools/lean_audit/generate_report.py`
cross-checks the emitted `axioms_used` against the ledger and fails
`--strict` if any `proved` row carries a non-empty list.
-/

import Lean
import Mistaber
import Mistaber.Report.Emit

open Lean

open Mistaber.Claims (ProofStatus)
open Mistaber.Report

/-- One ledger-to-Lean seed: `(claim_id, formal_target, status)`.
`formal_target` is the fully-qualified Lean declaration name; an
empty string means the ledger row has no Lean side yet. -/
structure Seed where
  claimId      : String
  formalTarget : String
  status       : ProofStatus

def seeds : List Seed :=
  [ -- `model.worldGraph.finite` retired (review 2026-04-21 step 4):
    -- abstract finiteness is a `List`-tautology; real content relocated
    -- to `bridge.worldgraph.bounded_by_snapshot` below.
    ⟨"model.worldGraph.acyclic_for_supported_fragment",
      "Mistaber.Model.WorldGraph.worldGraph_acyclic_for_supported_fragment",
      .«proved»⟩
  , ⟨"model.worldGraph.acyclic_of_level_witness",
      "Mistaber.Model.WorldGraph.acyclic_of_level_witness",
      .«proved»⟩
  , ⟨"model.worldGraph.reachable_level_monotone",
      "Mistaber.Model.WorldGraph.reachable_level_monotone",
      .«proved»⟩
  , ⟨"model.worldGraph.reachable.transitive",
      "Mistaber.Model.WorldGraph.reachable_trans",
      .«proved»⟩
  , ⟨"model.kripke.holds.reflexivity_at_asserting_world",
      "Mistaber.Model.KripkeLayer.holds_of_asserted",
      .«proved»⟩
  , ⟨"model.kripke.holds.inheritance_monotone",
      "Mistaber.Model.KripkeLayer.holds_inherited_mono",
      .«proved»⟩
  , ⟨"paper.sec5.soundness.holds_traces_to_assertion_or_endorsement",
      "Mistaber.Model.KripkeLayer.holds_traces_to_assertion_or_endorsement",
      .«proved»⟩
  , ⟨"paper.sec5.completeness",
      "Mistaber.Bridge.paper_sec5_completeness",
      .«proved»⟩
  , ⟨"paper.sec5.confluence.no_duplicate_reflected_holds",
      "Mistaber.Bridge.paper_sec5_confluence_no_duplicate_reflected_holds",
      .«proved»⟩
  , ⟨"paper.sec5.confluence.world_local_consistency",
      "Mistaber.Bridge.paper_sec5_confluence_world_local_consistency",
      .«proved»⟩
  , ⟨"paper.sec5.confluence.path_insensitive_inheritance",
      "Mistaber.Bridge.paper_sec5_confluence_path_insensitive_inheritance",
      .«proved»⟩
  , ⟨"model.rules.activation.disjoint_from_holds",
      "Mistaber.Model.RuleLayer.activation_is_not_holds",
      .«proved»⟩
  , ⟨"model.derives.distinct_from_holds",
      "Mistaber.Model.DerivLayer.derives_codomain_differs",
      .«proved»⟩
  , ⟨"model.safek.integrity.no_permission_under_unresolved",
      "Mistaber.Bridge.safek_no_permission_under_unresolved",
      .«proved»⟩
  -- `model.provenance.three_layers_separation` retired (review
  -- 2026-04-21 step 5). The trivial `True`-body theorem was removed;
  -- the layer-split content is type-level (three distinct Lean types
  -- exist), not a theorem. Ledger row carries status `refuted` with
  -- no formal target.
  , ⟨"bridge.worldgraph.acyclic_at_snapshot",
      "Mistaber.Bridge.snapshot_yields_acyclic_graph",
      .«proved»⟩
  , ⟨"bridge.worldgraph.descent_holds_imp",
      "Mistaber.Bridge.descentHolds_imp",
      .«proved»⟩
  -- `bridge.kripke.evaluator_agrees` retired (review 2026-04-22 M4 Phase D
  -- rebaseline, ledger F1 split). Replaced by the directional row
  -- `bridge.kripke.holds.reflected_implies_abstract` below and a separate
  -- `bridge.kripke.holds.abstract_implies_reflected` row (Phase F).
  , ⟨"bridge.kripke.holds.reflected_implies_abstract",
      "Mistaber.Bridge.reflected_implies_abstract",
      .«proved»⟩
  , ⟨"bridge.kripke.holds.reflected_implies_abstract_inherited",
      "Mistaber.Bridge.reflected_implies_abstract_inherited",
      .«proved»⟩
  , ⟨"bridge.kripke.holds.abstract_implies_reflected_ancestor",
      "Mistaber.Bridge.abstract_implies_reflected_ancestor",
      .«proved»⟩
  , ⟨"bridge.kripke.holds.abstract_implies_reflected",
      "Mistaber.Bridge.abstract_implies_reflected",
      .«proved»⟩
  , ⟨"bridge.derives.witness_rule_scoped_in_snapshot",
      "Mistaber.Bridge.derives_witness_rule_scoped_in_snapshot",
      .«proved»⟩
  , ⟨"bridge.derives.witness_rule_head_matches_snapshot",
      "Mistaber.Bridge.derives_witness_rule_head_matches_snapshot",
      .«proved»⟩
  , ⟨"bridge.derives.witness_rule_body_satisfied_supported",
      "Mistaber.Bridge.derives_witness_rule_body_satisfied_supported",
      .«proved»⟩
  , ⟨"bridge.derives.witness_rule_active_in_world",
      "Mistaber.Bridge.derives_witness_rule_active_in_world",
      .«proved»⟩
  , ⟨"bridge.derives.support_composition",
      "Mistaber.Bridge.support_composition",
      .«proved»⟩
  , ⟨"paper.sec5.soundness.derives_has_active_rule_supported_fragment",
      "Mistaber.Bridge.support_composition",
      .«proved»⟩
  , ⟨"paper.sec5.soundness.derives_has_active_rule",
      "Mistaber.Bridge.paper_derives_has_active_rule",
      .«proved»⟩
  , ⟨"bridge.safek.doraita_body_witness_concludes_forbidden",
      "Mistaber.Bridge.safek_doraita_body_witness_concludes_forbidden",
      .«proved»⟩
  -- `bridge.rules.activation_decidable` retired (review 2026-04-23 M6
  -- closeout). The row pointed at a placeholder `True` target
  -- (`activation_decidable_on_reflected : True := trivial`) carried
  -- forward from milestone 3. Decidability of activation on the
  -- reflected layer is NOT a substantive theorem — the content the
  -- paper cares about is already delivered by
  -- `bridge.rules.activation_pointwise_implies_reflected` + its
  -- converse (milestone 4) and `bridge.derives.witness_rule_active_in_world`
  -- (milestone 6 Phase B). Retaining a True-target row as
  -- `blocked-by-bridge` was dishonest; the row is retired per ledger
  -- header convention (status: refuted, formal_target: "",
  -- repair_note names the successor support rows). No replacement
  -- row added — the activation content is fully discharged elsewhere.
  , ⟨"model.rules.pointwise_implies_reachable_activation",
      "Mistaber.Model.RuleLayer.activeInWorldPointwise_implies_activeInWorld",
      .«proved»⟩
  , ⟨"bridge.rules.activation_pointwise_implies_reflected",
      "Mistaber.Bridge.activeInWorldPointwise_rulesOfGrounded_forward",
      .«proved»⟩
  , ⟨"bridge.rules.activation_reflected_implies_pointwise",
      "Mistaber.Bridge.activeInWorldPointwise_rulesOfGrounded_backward",
      .«proved»⟩
  , ⟨"bridge.rules.activation_reachable_completeness",
      "Mistaber.Bridge.activation_reachable_extensional_completeness",
      .«proved»⟩
  , ⟨"bridge.rules.activation_reachable_universal_converse",
      "Mistaber.Bridge.activation_reachable_universal_converse",
      .«proved»⟩
  , ⟨"bridge.scenarios.every_ok_scenario_status_ok",
      "Mistaber.Bridge.every_ok_scenario_status_ok",
      .«proved»⟩
  , ⟨"bridge.scenarios.typed_atom_count_preserved",
      "Mistaber.Reflected.typed_atom_count_preserved",
      .«proved»⟩
  , ⟨"paper.sec5.soundness_reflected_scenarios",
      "Mistaber.Bridge.reflected_scenarios_soundness",
      .«proved»⟩
  , ⟨"paper.sec5.completeness_reflected_scenarios",
      "Mistaber.Bridge.reflected_scenarios_completeness",
      .«proved»⟩
  , ⟨"paper.sec5.completeness_reflected_scenarios.abstract_implies_reflected",
      "Mistaber.Bridge.reflected_scenarios_completeness_abstract_implies_reflected",
      .«proved»⟩
  , ⟨"bridge.safek.no_permission_under_unresolved_reflected",
      "Mistaber.Bridge.safek_no_permission_under_unresolved",
      .«proved»⟩
  , ⟨"bridge.grounded.accessible_lift_definitional",
      "Mistaber.Bridge.grounded_edges_lift_definitional",
      .«proved»⟩
  , ⟨"bridge.grounded.accessible_agrees_with_edges",
      "Mistaber.Bridge.grounded_accessible_agrees_with_edges",
      .«proved»⟩
  , ⟨"bridge.grounded.active_in_world_iff_preimage",
      "Mistaber.Bridge.grounded_active_member_iff",
      .«proved»⟩
  , ⟨"bridge.grounded.unavailable_acknowledged",
      "Mistaber.Bridge.grounded_unavailable_lists_empty",
      .«proved»⟩
  , ⟨"bridge.worldgraph.bounded_by_snapshot",
      "Mistaber.Bridge.worldgraph_bounded_by_snapshot",
      .«proved»⟩
  , ⟨"model.provenance.rule_source_completeness_decidable",
      "Mistaber.Model.ProvLayer.decEveryRuleHasMakor",
      .«proved»⟩
  -- M7 Phase 7C: provenance bridge (2026-04-22).
  , ⟨"paper.sec5.provenance.inheritance_preserves_source",
      "Mistaber.Bridge.inheritance_preserves_source",
      .«proved»⟩
  , ⟨"paper.sec5.provenance.derivation_preserves_source",
      "Mistaber.Bridge.derivation_preserves_source",
      .«proved»⟩
  , ⟨"paper.sec5.provenance.inheritance_preserves_rule_source_chain",
      "Mistaber.Bridge.paper_sec5_provenance_inheritance_preserves_rule_source_chain",
      .«proved»⟩
  -- M11 Phase 11B.0: derivation source-chain completeness (2026-04-24).
  , ⟨"paper.sec5.provenance.derivation_source_chain_complete",
      "Mistaber.Bridge.paper_sec5_provenance_derivation_source_chain_complete",
      .«proved»⟩
  -- M12 Phase 12C: dual-field inheritance rule attribution (2026-04-24).
  , ⟨"paper.sec5.provenance.inheritance_immediate_rule_sound",
      "Mistaber.Bridge.paper_sec5_provenance_inheritance_immediate_rule_sound",
      .«proved»⟩
  , ⟨"paper.sec5.provenance.inheritance_source_rule_preserved",
      "Mistaber.Bridge.paper_sec5_provenance_inheritance_source_rule_preserved",
      .«proved»⟩
  -- M13 Phase 13C: supported-fragment complexity metatheory (2026-04-24).
  , ⟨"paper.sec5.termination",
      "Mistaber.Bridge.paper_sec5_termination",
      .«proved»⟩
  , ⟨"paper.sec5.decidability",
      "Mistaber.Bridge.paper_sec5_decidability",
      .«proved»⟩
  , ⟨"paper.sec5.decidability.polynomial_ground_fragment",
      "Mistaber.Bridge.paper_sec5_decidability_polynomial_ground_fragment",
      .«proved»⟩ ]

/-- The set of "trusted kernel axioms" that even a zero-axiom proof
may depend on. Today we enforce the strictest interpretation: no
axioms at all for `proved` rows. Anything listed here would be
*tolerated*, but for now the tolerated set is empty and we rely on
Lean 4's kernel-proper rules (Eq.refl, Quot constructors, and
pattern-matcher compilation) which are not surfaced by
`CollectAxioms`. -/
def trustedKernelAxioms : List Name := []

/-- Build a Row for one seed by looking up its target in the current
`CoreM` environment. -/
def rowOfSeed (s : Seed) : CoreM Row := do
  if s.formalTarget.isEmpty then
    return { claimId       := s.claimId
             formalTarget  := ""
             status        := s.status
             axiomsUsed    := []
             sorryReached  := false }
  let targetName := s.formalTarget.toName
  let env ← getEnv
  if !env.contains targetName then
    return { claimId       := s.claimId
             formalTarget  := s.formalTarget
             status        := s.status
             axiomsUsed    := ["<target-not-found>"]
             sorryReached  := true }
  let axs ← Lean.collectAxioms targetName
  let axNames := axs.toList.map fun n => n.toString
  -- `sorry` shows up in the axiom list as `sorryAx`.
  let sorryReached := axNames.any fun s => s = "sorryAx"
  return { claimId       := s.claimId
           formalTarget  := s.formalTarget
           status        := s.status
           axiomsUsed    := axNames
           sorryReached  := sorryReached }

/-- Run the full seed walk inside CoreM. -/
def collectRows : CoreM (List Row) :=
  seeds.mapM rowOfSeed

def main : IO Unit := do
  -- Import the compiled Mistaber library and set up a CoreM context
  -- so `collectAxioms` can walk the environment. Standard pattern for
  -- introspection binaries.
  Lean.initSearchPath (← Lean.findSysroot)
  let env ← Lean.importModules #[{ module := `Mistaber }] (opts := {}) (trustLevel := 1024)
  let ctx : Core.Context := { fileName := "<audit>", fileMap := default }
  let coreState : Core.State := { env := env }
  let (rows, _) ← collectRows.toIO ctx coreState
  let outPath : System.FilePath := "audit/lean_summary.json"
  IO.FS.createDirAll (outPath.parent.getD ".")
  emit outPath rows
  IO.println s!"wrote {outPath} with {rows.length} rows"
  -- Summary block so the runner logs tell you at a glance whether
  -- anything is wrong before the Python side even runs.
  let proved := rows.filter fun r => r.status.toString = "proved"
  let bad := proved.filter fun r => !r.axiomsUsed.isEmpty
  IO.println s!"proved rows: {proved.length}, with non-empty axiomsUsed: {bad.length}"
  for r in bad do
    IO.println s!"  ! {r.claimId} ({r.formalTarget}) — axioms: {r.axiomsUsed}"
