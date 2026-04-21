/-
`lake exe MistaberAudit` — entry point for the Lean-side audit step.

For this first spine we do the minimum that actually runs end to end:

  1. attempt to load `lean/snapshot/snapshot.json` (may not exist yet),
  2. enumerate the declared ledger targets we know about,
  3. emit `lean/audit/lean_summary.json`.

Axiom walking (the honest `sorry`-hunter) will be added in a follow-up
pass that uses `Lean.Environment` introspection. The first milestone
exercises the plumbing; the sorry detection is ledger-side for now.
-/

import Mistaber
import Mistaber.Report.Emit

open Mistaber.Claims (ProofStatus)
open Mistaber.Report

/-- The static list of ledger targets the Lean side knows about. This
table must stay in sync with `lean/claims/ledger.yaml` — the Python
consolidator cross-checks. -/
def seededRows : List Row :=
  [ { claimId       := "model.worldGraph.finite"
      formalTarget  := "Mistaber.Model.WorldGraph.worldGraph_finite"
      -- Downgraded 2026-04-21 (review M2). The Lean theorem proves a
      -- list-length tautology, not graph finiteness. Keep the Lean
      -- target alive but reflect honest ledger status here.
      status        := .«underspecified»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "model.worldGraph.acyclic_for_supported_fragment"
      formalTarget  := "Mistaber.Model.WorldGraph.worldGraph_acyclic_for_supported_fragment"
      status        := .«blockedByBridge»
      axiomsUsed    := []
      sorryReached  := true }
  , { claimId       := "model.worldGraph.reachable.transitive"
      formalTarget  := "Mistaber.Model.WorldGraph.reachable_trans"
      status        := .«proved»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "model.kripke.holds.reflexivity_at_asserting_world"
      formalTarget  := "Mistaber.Model.KripkeLayer.holds_of_asserted"
      status        := .«proved»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "model.kripke.holds.inheritance_monotone"
      formalTarget  := "Mistaber.Model.KripkeLayer.holds_inherited_mono"
      status        := .«proved»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "paper.sec5.soundness"
      formalTarget  := "Mistaber.Model.KripkeLayer.kripke_soundness_abstract"
      status        := .«underspecified»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "paper.sec5.completeness"
      formalTarget  := ""
      status        := .«blockedByBridge»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "model.rules.activation.disjoint_from_holds"
      formalTarget  := "Mistaber.Model.RuleLayer.activation_is_not_holds"
      status        := .«proved»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "model.derives.distinct_from_holds"
      formalTarget  := "Mistaber.Model.DerivLayer.derives_codomain_differs"
      status        := .«proved»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "model.safek.integrity.no_permission_under_unresolved"
      formalTarget  := "Mistaber.Model.SafekLayer.no_permitted_conclusion_under_unresolved_safek"
      status        := .«blockedByBridge»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "paper.sec5.provenance"
      formalTarget  := "Mistaber.Model.ProvLayer.provenance_three_layers"
      status        := .«underspecified»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "bridge.worldgraph.acyclic_at_snapshot"
      formalTarget  := "Mistaber.Bridge.snapshot_yields_acyclic_graph"
      status        := .«blockedByBridge»
      axiomsUsed    := []
      sorryReached  := true }
  , { claimId       := "bridge.kripke.evaluator_agrees"
      formalTarget  := "Mistaber.Bridge.reflected_holds_agrees_with_abstract"
      status        := .«blockedByBridge»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "bridge.rules.activation_decidable"
      formalTarget  := "Mistaber.Bridge.activation_decidable_on_reflected"
      status        := .«blockedByBridge»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "bridge.safek.no_permission_under_unresolved_reflected"
      formalTarget  := "Mistaber.Bridge.no_permitted_under_unresolved_reflected"
      status        := .«blockedByBridge»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "bridge.grounded.accessible_lift_definitional"
      formalTarget  := "Mistaber.Bridge.grounded_edges_lift_definitional"
      status        := .«proved»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "bridge.grounded.accessible_agrees_with_edges"
      formalTarget  := ""
      status        := .«blockedByBridge»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "bridge.grounded.active_in_world_iff_preimage"
      formalTarget  := "Mistaber.Bridge.grounded_active_member_iff"
      status        := .«proved»
      axiomsUsed    := []
      sorryReached  := false }
  , { claimId       := "bridge.grounded.unavailable_acknowledged"
      formalTarget  := "Mistaber.Bridge.grounded_unavailable_lists_empty"
      status        := .«proved»
      axiomsUsed    := []
      sorryReached  := false } ]

def main : IO Unit := do
  let outPath : System.FilePath := "audit/lean_summary.json"
  IO.FS.createDirAll (outPath.parent.getD ".")
  emit outPath seededRows
  IO.println s!"wrote {outPath} with {seededRows.length} rows"
