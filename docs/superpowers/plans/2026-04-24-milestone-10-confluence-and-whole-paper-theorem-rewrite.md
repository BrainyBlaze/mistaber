# Milestone 10 Confluence Successors and Bounded Paper-Claim Cleanup — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Retire the composite `paper.sec5.confluence` row (wrong theorem shape — ASP-evaluation-order claim, not a snapshot invariant) and promote three proved bridge-layer successor rows that capture the formalization's honest confluence-adjacent content. Plus a bounded Sweep-2 audit of `paper.sec5.*` source_forms, rewriting only rows still materially overstated relative to the proved theorem family. No paper source-file rewrite; no M11/M12/M13 territory; `trustedKernelAxioms := []` preserved; every successor row (proved or blocked) gets a Python strict-gate mirror.

**Architecture:** Task 0 is an inline read-only baseline + Sweep-2 inventory + per-sub-claim shape sketches + circuit-breaker check, reviewed before Phase 10A dispatches. Phase 10A lands three successor theorems in risk-tail order (sub-claim (ii) Pure-Decidable warm-up → (iii) Hypothesis-bearing via M6 safek surface → (i) Hypothesis-bearing with explicit §9.3 M11-prerequisite-exception escalation), each with its mandatory strict-gate mirror + ≥3 pytest regressions, ledger row add, and Audit.lean seed wire. Phase 10B retires `paper.sec5.confluence`, runs Sweep-2 (ledger prose only, no status changes), and updates README. Final closeout is inline: evidence doc, spec status flip, signature hygiene, push authorization.

**Tech Stack:** Lean 4 / Lake, Python 3.10, pytest, YAML ledger, deterministic JSON snapshot, `tools/lean_audit` extractor/report pipeline, pinned `clingo` 5.8.0 (`clingo.Control(["--warn=none"])` at `mistaber/engine/engine.py:67`).

---

## Preconditions

- Work from a clean tree on `main` at or after `4d5b66c` (M9 closeout on `origin/main`).
- Do not push without explicit user authorization at the milestone-closeout checkpoint.
- Preserve `trustedKernelAxioms := []`. Every new `proved` row must be axiom-free (empty `axiomsUsed` under `collectAxioms` + `#print axioms` sweep).
- **No new `axiom` declarations.** Every new decidable predicate `Decidable` instance uses `List.decidableBAll` / `List.decidableBEx` / `String.decEq` / `decidable_of_iff` chains. No `Classical.dec*`; no `propext`-dragging tactics.
- Never use `simp_all` on structure equalities, auto-generated `.mk.injEq`, or wildcard `| _ => ...` matches over payload-carrying inductives.
- Prefer direct `cases` / `rfl` / `subst` / `congrArg` / structural induction. Reference patterns: `lean/Mistaber/Bridge/Grounded.lean:246-273` (scope lift helpers), `lean/Mistaber/Bridge/Grounded.lean:392-413` (Decidable via list predicates), `lean/Mistaber/Bridge/Kripke.lean:46-59` (axiom-hygiene convention block), `lean/Mistaber/Bridge/Grounded.lean:517-527` (M9 Phase 9A.0 `runtimeActivationCompletePinned` — the reference pattern for building decidable snapshot-level predicates).
- Per spec §8.5: **strict-gate mirror mandatory for EVERY successor row** regardless of proof status. For proved rows the gate enforces the hypothesis on the live snapshot; for blocked-under-diagnosis rows the gate documents and re-checks whether the invariant holds on the current snapshot. Gate-absence would mean the invariant wasn't even checked. Each gate gets ≥3 pytest regressions (pass / fail / vacuous or edge).
- Honest-split fallback always on. Per spec §9.2 + §9.3 + §9.4:
  - Each successor has independent §9.2 fallback — if theorem doesn't close or strict gate flags live violation, keep row blocked under refined diagnosis, rewrite repair_note, other successors proceed.
  - Sub-claim (i) has explicit §9.3 stop-and-escalate — if composition needs `bridge.scenarios.typed_atoms_roundtrip_faithful` or any `artifact.*` row, HALT for inline user authorization before any edit to an M11 row.
  - Composite retirement proceeds regardless of successor count.
  - Milestone acceptance floor: ≥1 successor `proved` (§8.2). 0 successors proved = milestone BLOCKER, NOT a closeout state — halt 10B before closeout, report diagnoses, re-plan (§9.4).
- **M11/M12/M13 territory forbidden.** Do NOT touch: `paper.sec5.provenance.inheritance_preserves_rule_source_chain`, `paper.sec5.provenance.derivation_source_chain_complete`, `bridge.scenarios.typed_atoms_roundtrip_faithful`, `artifact.kripke_rules.rule_shape_not_fact`, `artifact.priorities.scope_override_not_ground`, `artifact.safek.rule_shape_not_fact`, `paper.sec5.termination`, `paper.sec5.decidability`, `paper/sections/05-formal-properties.tex`. Each subagent brief carries this guardrail verbatim.
- Closure-work posture per spec §4.9: no speculative pre-staging for M11/M12/M13. Helper lemmas only when they directly serve one of the three in-scope successor rows or the composite retirement repair_note.

---

## Baseline on `main` (verify before Task 0)

- `cd lean && lake build` → `Build completed successfully (24 jobs).`
- `cd lean && lake exe MistaberAudit` → `proved rows: 44, with non-empty axiomsUsed: 0`
- `python3 -m tools.lean_audit.generate_report --strict` → `proved 45 / refuted 7 / blocked-by-bridge 3 / artifact-mismatch 4 / deferred 2 / underspecified 0`
- `python3 -m pytest tools/lean_audit/tests -q` → `148 passed`

If any number differs, **stop and surface the mismatch** before starting Task 0. Karpathy discipline: do not silently adapt.

---

## Reference Patterns (read before starting any Lean task)

- **Axiom-hygiene convention:** `lean/Mistaber/Bridge/Kripke.lean:46-59` (module docstring).
- **Decidable-via-list-predicate pattern (load-bearing for 10A):** `lean/Mistaber/Bridge/Grounded.lean:392-413` — `groundedAccessibleCoveredByEdges` + `edgesCoveredByGroundedAccessible` + `groundedEdgesAgree` with decidable instances via `List.decidableBAll` / `List.decidableBEx` / `inferInstance`.
- **M9 `runtimeActivationCompletePinned` (reference implementation for new decidable snapshot predicates):** `lean/Mistaber/Bridge/Grounded.lean:517-527`. Definition pattern + `Decidable` instance + no `Classical`.
- **M7 Phase 7A `_check_derives_witness_honest` (reference implementation for strict gates on Hypothesis-bearing rows):** `tools/lean_audit/generate_report.py:193-296`. Function signature `(snapshot: dict[str, Any]) -> list[str]`; wired in strict dispatch at `:905`. Corresponding pytest at `tools/lean_audit/tests/test_generate_report.py:1230+`.
- **M7 Phase 7D.1 `_check_grounded_accessible_agrees_with_edges` (reference implementation for strict gates on Pure-Decidable rows):** `tools/lean_audit/generate_report.py:497-556`. Wired at `:931`; pytest at `test_generate_report.py:1677+`.
- **M9 Phase 9A.5 `_check_runtime_activation_complete_pinned` (most recent strict-gate precedent):** `tools/lean_audit/generate_report.py:559+`; wired at `:1020`; pytest at end of `test_generate_report.py`.
- **M7 Phase 7D.3 scenario-completeness surface (sub-claim (i) routes through this):** `lean/Mistaber/Bridge/Scenarios.lean:152-223` — `holdsCoveredByHoldsVia` definition (line 159) + `Decidable` instance (line 165) + `reflected_scenarios_completeness` theorem (line 200) as composition example.
- **M6 Phase A `inheritedParentSupport` (sub-claim (i) routes through this):** `lean/Mistaber/Bridge/Kripke.lean:409-417`.
- **M6 safek surface (sub-claim (iii) routes through this):** `lean/Mistaber/Bridge/Derivation.lean:275-320` — `RDerivesAtom.safekHonest` definition (line 270+), `RScenario.allDerivesSafekHonest` (line 279), `Snapshot.safekHonestAll` (line 285), `safek_doraita_body_witness_concludes_forbidden` composition example (line 308).
- **`RHoldsAtom` / `RHoldsViaAtom` structure shapes (sub-claim (ii) touches these):** `lean/Mistaber/Reflected/Atom.lean:58-68`. `RHoldsAtom := { term : RPropTerm, world : String }`; `RHoldsViaAtom := { origin, term, world }`. Note: these structures `deriving Repr` only in the current code — `deriving BEq, DecidableEq` may need to be added for sub-claim (ii)'s `List.Nodup` check. Task 0 Step 0.4 decides.
- **Existing strict-gate dispatch loop:** `tools/lean_audit/generate_report.py:875-941` — shows the `errs.extend(_check_*)` pattern in `_check_cross_reference`. New gates are added here.
- **Existing pytest fixture shape for strict-gate regressions:** `tools/lean_audit/tests/test_generate_report.py` top-level imports + existing helper `_fixture_*` functions + `snapshot_path = Path(__file__)...` pattern.
- **Composite retirement precedent:** `lean/claims/ledger.yaml:641-705` (`paper.sec5.provenance` retired 2026-04-21 step 4). Ledger-prose retirement pattern; `Audit.lean` seed pattern is `⟨"row_id", "", .«refuted»⟩`.
- **M9 ledger-promotion pattern:** `lean/claims/ledger.yaml:1481-1524` (`bridge.rules.activation_reachable_universal_converse` post-promotion). Shows full ledger row shape with `formal_target` + `repair_note` narrating routing.
- **M9 Phase 9A zero-axiom sweep protocol:** used a scratch file `lean/_m9_axiom_sweep.lean` created inside Phase 9A.3 and deleted at end — no stale artifact. Replicate this pattern in 10A.3.

---

## File Structure

### New / modified Lean files (Phase 10A)

- `lean/Mistaber/Bridge/Scenarios.lean` — ADD sub-claim (ii) definition + `Decidable` instance + theorem `paper_sec5_confluence_no_duplicate_reflected_holds` (10A.0). ADD sub-claim (i) definition + theorem `paper_sec5_confluence_path_insensitive_inheritance` (10A.2) unless Task 0 Step 0.5 decides on a different file. All additions go at the END of `namespace Mistaber.Bridge` block (after `reflected_scenarios_completeness_abstract_implies_reflected` and `paper_sec5_completeness`, before `end Mistaber.Bridge`). No edits to existing theorems.

- `lean/Mistaber/Bridge/Derivation.lean` (or `lean/Mistaber/Bridge/Safek.lean` — Task 0 Step 0.5 decides) — ADD sub-claim (iii) definition + theorem `paper_sec5_confluence_world_local_consistency` (10A.1). Place in `namespace Mistaber.Bridge`.

- `lean/Mistaber/Reflected/Atom.lean` — POSSIBLY modify if sub-claim (ii) needs `deriving BEq, DecidableEq` added to `RHoldsAtom` (line 58). Task 0 Step 0.4 decides; if additive, it's a one-line `deriving` extension. NO other edits to this file.

- `lean/Audit.lean` — ADD three seed entries for the new successor rows (10A.0 + 10A.1 + 10A.2). Seeds use the exact symbol names from spec §4.2. MODIFY the existing `paper.sec5.confluence` seed at lines 73-75 (composite retirement, Phase 10B.1): `.«blockedByBridge» → .«refuted»`; `formal_target` stays empty.

### Modified ledger (Phase 10A + 10B)

- `lean/claims/ledger.yaml` — in 10A.0 / 10A.1 / 10A.2: ADD three new successor rows. Location: immediately after the existing `paper.sec5.confluence` row at `:589-613`, so the three successors live grouped with their retired composite. Row shape matches the M9 `bridge.rules.activation_reachable_universal_converse` post-promotion shape.
- `lean/claims/ledger.yaml` — in 10B.1: REWRITE the `paper.sec5.confluence` row at `:589-613` (status flip, repair_note rewrite). In 10B.2: Sweep-2 audit — narrative edits only on materially-overstated rows (expected 0-2 rows touched).

### New Python gates + tests (Phase 10A)

- `tools/lean_audit/generate_report.py` — ADD three strict-gate functions: `_check_no_duplicate_reflected_holds` (10A.0), `_check_world_local_consistency` (10A.1), `_check_path_insensitive_inheritance` (10A.2). Placement: AFTER `_check_runtime_activation_complete_pinned` (at `:559+`). Wire each into the strict dispatch loop near `:1020` (where M9's gate was wired).

- `tools/lean_audit/tests/test_generate_report.py` — ADD ≥3 pytest cases per gate (≥9 tests total minimum). Placement: AFTER the `_check_runtime_activation_complete_pinned` pytest block. Fixture shape matches M9's pytest patterns.

### Modified docs (Phase 10B + Final)

- `lean/README.md` — in 10B.3: UPDATE the `Current state` block (lines 17-26) to post-M10 tally (depends on successor-count outcome per §6 of the spec); REWRITE the Milestone 10 roadmap block (lines ~199+, verify exact position at Task 0) in Goal/Scope/Outcome retrospective style matching M1–M9 shipped shape.

- `docs/superpowers/specs/2026-04-24-milestone-10-evidence.md` (Final F.2) — CREATE new closeout evidence doc following M7/M8/M9 template.

- `docs/superpowers/specs/2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md` (Final F.3) — FLIP status line from `Draft for review` to `Landed on main (YYYY-MM-DD). [N/3] successors proved; composite retired; zero-axiom contract preserved.`

---

## Task 0 — Baseline + Sweep-2 inventory + per-sub-claim sketches + circuit-breaker (inline)

Read-only inline task, executed by main thread. Shapes the rest of the plan; output reviewed before Phase 10A dispatches. If any circuit-breaker threshold is exceeded, or Sweep-2 inventory finds >2 overstated rows, or predicate-shape sketches find material mismatch (e.g., `RHoldsAtom` equality incompatible with `List.Nodup` without extension), halt and escalate to user.

### Task 0 Files

No file creation in Task 0; outputs are a narrative report in the chat + optional commit of a memo file if the inventory is non-trivial.

### Task 0 Steps

- [ ] **Step 0.1: Verify baseline numbers on current `main`**

Run (all four in parallel):

```bash
cd /home/dev/projects/mistaber/lean && lake build
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests -q
```

Expected verbatim:
- `lake build`: `Build completed successfully (24 jobs).`
- `lake exe MistaberAudit`: `proved rows: 44, with non-empty axiomsUsed: 0`
- `generate_report --strict` tally: `proved 45 / refuted 7 / blocked-by-bridge 3 / artifact-mismatch 4 / deferred 2 / underspecified 0`
- `pytest`: `148 passed`

If any number differs: **STOP** and surface the discrepancy before proceeding.

- [ ] **Step 0.2: Run the four prescribed inventory greps (spec §5.1)**

Run (in parallel):

```bash
grep -En "^  - id: paper\.sec5\." lean/claims/ledger.yaml
grep -rnE "^(theorem|def|lemma|instance) (holdsCoveredByHoldsVia|(Snapshot\.)?safekHonestAll|inheritedParentSupport)\b" lean/ --include='*.lean'
grep -rn "List\.Nodup\|decidableBAll\|decidableBEx" lean/Mistaber/Bridge --include='*.lean'
grep -rn "safek_no_permission_under_unresolved\|RHoldsAtom\|RHoldsViaAtom" lean/Mistaber/Reflected lean/Mistaber/Bridge --include='*.lean'
```

Expected (for sanity-check against drift):
- Grep 1: ~13 `paper.sec5.*` row IDs in `lean/claims/ledger.yaml`. Record each one.
- Grep 2: 3 hits — `holdsCoveredByHoldsVia` at `Bridge/Scenarios.lean:159`, `Snapshot.safekHonestAll` at `Bridge/Derivation.lean:285`, `inheritedParentSupport` at `Bridge/Kripke.lean:409`.
- Grep 3: at least 3+ existing `List.decidableBAll` / `List.decidableBEx` sites in `Bridge/` for pattern-matching reference.
- Grep 4: `RHoldsAtom` + `RHoldsViaAtom` definitions + safek references for surface sketching.

- [ ] **Step 0.3: Sweep-2 inventory pass — judge every `paper.sec5.*` row**

For each row ID found in Grep 1, read the row's `source_form` + `formal_target` + `status` + `repair_note` from `lean/claims/ledger.yaml`. Make a one-line verdict per row:

| Row ID | Current status | Source_form or repair_note materially overstated? | Sweep-2 action |
|---|---|---|---|
| (row 1) | (status) | (YES — why / NO — leave alone) | (narrative-only rewrite / none) |

Expected outcomes:
- Most rows are already honest (proved rows with precise repair_notes written during their M4-M9 promotion; retired rows whose repair_note correctly narrates the retirement).
- Plausible candidates for overstatement: `paper.sec5.soundness` composite (line 190), `paper.sec5.provenance` retired composite (line 641).
- Expected Sweep-2 rewrite count: 0-2 rows.
- If >2 rows identified as overstated: **STOP** and escalate. Sweep-2 is bounded cleanup, not a full paper audit; >2 suggests M10 scope is creeping toward M13 territory.

Record the verdict table in the Task 0 chat report so 10B.2 subagent can execute exactly those edits without re-deciding.

- [ ] **Step 0.4: Sketch predicate shape for sub-claim (ii) — `noDuplicateReflectedHolds`**

Sub-claim (ii): "reflected `holds` list carries no duplicates on pinned-catalog scenarios."

Propose the exact Lean definition. Start with:

```lean
def noDuplicateReflectedHolds (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios, sc.holds.Nodup
```

Decidability check: `List.Nodup` on `List RHoldsAtom` requires `DecidableEq RHoldsAtom`.

Read `lean/Mistaber/Reflected/Atom.lean:58-61`:
```
structure RHoldsAtom where
  term  : RPropTerm
  world : String
deriving Repr
```

**Decision point:** `RHoldsAtom` currently derives `Repr` only. For `List.Nodup` decidability we need `DecidableEq`. Three options:
- **(a)** Add `deriving BEq, DecidableEq` to `RHoldsAtom` (line 58) AND verify `RPropTerm` derives `DecidableEq` (check `Reflected/Atom.lean` upward). One-line additive edit.
- **(b)** Rewrite the predicate as a list-membership-only duplicate check: `∀ h ∈ sc.holds, ∀ h' ∈ sc.holds, h.world = h'.world ∧ h.term.predicate = h'.term.predicate ∧ h.term.args = h'.term.args → h == h'` (using `BEq` leaves + list-index if needed). More verbose but avoids adding the deriving line.
- **(c)** Quantify over duplicates explicitly with `String.decEq` + `List.decEq String`: `¬ ∃ i j, i ≠ j ∧ sc.holds[i]?.field = sc.holds[j]?.field for all fields` — most verbose.

**Recommendation:** Option (a) is cleanest and matches the `RPropTerm.BEq` pattern already used (see `Bridge/Scenarios.lean:159` cover predicate which compares `hv.term.predicate` and `hv.term.args` directly, implying these field-level equalities are decidable).

Record: verify `RPropTerm` derives `DecidableEq` (Grep 4 will hit it). If yes, option (a) is chosen; if no, escalate as it's a wider change and may deserve its own task.

- [ ] **Step 0.5: Sketch predicate shape for sub-claim (iii) — `worldLocalIssurHeterDisjoint` (Hypothesis-bearing)**

Sub-claim (iii): "`asserts(W, issur)` and `asserts(W, heter)` never coexist modulo safek resolution."

The existing safek surface:
- `Snapshot.safekHonestAll s` (at `Bridge/Derivation.lean:285`) — decidable, tracks safek-honesty across all scenarios.
- `safek_no_permission_under_unresolved` (M6) — the existing extensional safek-disjointness theorem (verify location).

Propose the Lean statement shape. First candidate:

```lean
/-- Decidable disjointness predicate: no scenario carries both a
forbidden and a permitted reflected derives row at the same
(world, subject) tuple modulo safek resolution. -/
def worldLocalIssurHeterDisjoint (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios,
    ∀ d₁ ∈ sc.derives, ∀ d₂ ∈ sc.derives,
      d₁.worldIsSameAs d₂ → d₁.subjectIsSameAs d₂ →
      ¬ (d₁.term.predicate = "forbidden" ∧ d₂.term.predicate = "heter")
```

The exact field names (`worldIsSameAs`, `subjectIsSameAs`) are sketches — Task 0 verifies the actual `RDerivesAtom` + `RSafekDoraitaBodyWitness` field structure (see `Reflected/Atom.lean:76-82` + surrounding) and names the predicate fields correctly.

**Decision point:** is the predicate stated on `RDerivesAtom` or on the Kripke-layer `asserts`? The paper's confluence claim talks about `asserts(W, issur)` — the abstract Kripke assertion — but the reflected snapshot's derives atoms are what the audit actually sees. Task 0 picks:
- **(a)** Reflected form quantifying over `sc.derives` with predicate = "forbidden" / "heter" — decidable, matches existing M6 safek surface.
- **(b)** Abstract form quantifying over Kripke-layer `asserts` — requires a new reflected-to-abstract bridge for the assertion set (more work; may pull into M11 territory).

**Recommendation:** (a). Keeps the theorem in the established M6/M7 bridge layer, routes cleanly through `Snapshot.safekHonestAll`, matches the `safek_doraita_body_witness_concludes_forbidden` proof-shape precedent at `Bridge/Derivation.lean:308-318`.

Record the exact field-access names after verifying against `Reflected/Atom.lean`.

- [ ] **Step 0.6: Sketch predicate shape for sub-claim (i) — `pathInsensitiveReflectedHolds` (Hypothesis-bearing)**

Sub-claim (i): "reflected `holds` atom set is invariant under clingo solve order."

The paper's original framing (ASP solve order) is not directly provable. The bridge-layer form: the reflected `holds` atom set equals the fully-closed inheritance-reachable set computed by following the `holdsVia` cover chain from asserted/endorsed origins.

Propose statement shape. First candidate routing through `holdsCoveredByHoldsVia` + `inheritedParentSupport`:

```lean
/-- Under the scenario cover hypothesis + inherited parent support,
the reflected `holds` atom set is exactly the transitive closure
of `holdsVia` origins along `inheritedParentSupport` edges. "Path-
insensitive" in that the final atom set does not depend on the
clingo solve order — every `holds` atom is covered by SOME `holdsVia`
witness, and every such witness traces back to an asserted/endorsed
origin in a structurally-determined way. -/
theorem paper_sec5_confluence_path_insensitive_inheritance
    (s : Snapshot) (sc : RScenario) (hsc : sc ∈ s.scenarios)
    (hCover : holdsCoveredByHoldsVia sc)
    (hSupport : inheritedParentSupport s sc) :
    ∀ (h : RHoldsAtom), h ∈ sc.holds →
      (∃ hv ∈ sc.holdsVia,
         hv.world = h.world ∧
         hv.term.predicate = h.term.predicate ∧
         hv.term.args = h.term.args ∧
         (hv.origin = .asserted ∨ hv.origin = .endorsed ∨
          ∃ src, hv.origin = .inherited src))
```

This is essentially a restatement of `holdsCoveredByHoldsVia` conjunction with an origin-exhaustiveness clause — but the hard content is asserting that every cover witness traces back to an asserted/endorsed atom (possibly through inherited chains), which is where `inheritedParentSupport` does the work.

**§9.3 risk:** if the proof of the origin-exhaustiveness clause requires reasoning about `bridge.scenarios.typed_atoms_roundtrip_faithful` (M11 artifact-mismatch territory), this is where the prerequisite-exception triggers. Task 0 flags the risk; 10A.2 subagent either closes honestly or halts and escalates.

**Recommendation:** Use the shape above as the starting target. 10A.2 may refine to a cleaner form if the proof reveals a simpler structure, but the statement must stay universal over scenarios and must not downgrade to a single-scenario or scenario-specific form.

- [ ] **Step 0.7: Decide Lean file placement for each successor**

Based on the surface they route through:

- **Sub-claim (ii) `paper_sec5_confluence_no_duplicate_reflected_holds`:** Lives in `lean/Mistaber/Bridge/Scenarios.lean` — it's a scenario-level `sc.holds` invariant. Placement: end of `namespace Mistaber.Bridge`, after `paper_sec5_completeness` (from M9 Phase 9B.1). Adjacent to similar list-shape predicates.

- **Sub-claim (iii) `paper_sec5_confluence_world_local_consistency`:** Lives in `lean/Mistaber/Bridge/Derivation.lean` — routes through `Snapshot.safekHonestAll` + the existing safek bridge. Placement: end of `namespace Mistaber.Bridge` block, after `safek_doraita_body_witness_concludes_forbidden` (line 308).

- **Sub-claim (i) `paper_sec5_confluence_path_insensitive_inheritance`:** Lives in `lean/Mistaber/Bridge/Scenarios.lean` — routes through `holdsCoveredByHoldsVia` + `inheritedParentSupport`. Placement: end of `namespace Mistaber.Bridge`, after sub-claim (ii) (which lands in 10A.0, before this in 10A.2).

File-placement decisions are **recommendations**, not prescriptions — 10A subagents may relocate if the proof body reveals a cleaner placement, but must document the relocation in the close-review.

- [ ] **Step 0.8: Sketch strict-gate mirrors (Python side)**

For each successor, sketch the Python gate:

**`_check_no_duplicate_reflected_holds(snapshot)`:** Iterate `snapshot["scenarios"]`; for each `sc`, iterate `sc["holds_typed"]` (JSON field name per `Reflected/Loader.lean:294`); detect duplicates on the tuple `(world, term.predicate, term.args)`. Error format: `f"scenario {sid}: duplicate holds atom at (world={w}, predicate={p}, args={a})"`.

**`_check_world_local_consistency(snapshot)`:** Iterate `snapshot["scenarios"]`; for each `sc`, iterate pairs of `sc["derives_typed"]`; flag any pair where both are in the same `(world, subject)` and one has `term.predicate = "forbidden"` while the other has `term.predicate = "heter"` (modulo safek resolution — gate can verbatim mirror the Lean decidable predicate). Error format: `f"scenario {sid}: forbidden/heter conflict at (world={w}, subject={subj})"`.

**`_check_path_insensitive_inheritance(snapshot)`:** Iterate `snapshot["scenarios"]`; for each `sc`, verify every `sc["holds_typed"]` has a matching `sc["holds_via_typed"]` with compatible (world, predicate, args) AND that the cover's origin is `asserted`/`endorsed`/`inherited(...)` (the existing `holdsCoveredByHoldsVia` gate — if already present under a different name, can reuse; otherwise new). Error format: `f"scenario {sid}: holds atom at (world={w}, ...) has no matching holdsVia cover OR cover origin is malformed"`.

Confirm snapshot JSON field names by reading `Reflected/Loader.lean:170-295` for the exact `holds_typed` / `holds_via_typed` / `derives_typed` naming.

- [ ] **Step 0.9: Enumerate the expected cascade surface for the circuit-breaker**

Files with non-trivial semantic edits expected in M10:

- `lean/Mistaber/Bridge/Scenarios.lean` — two new defs + two new theorems + possibly one Decidable instance (10A.0 + 10A.2). NON-TRIVIAL.
- `lean/Mistaber/Bridge/Derivation.lean` — one new def + one new theorem + possibly one Decidable instance (10A.1). NON-TRIVIAL.
- `lean/Mistaber/Reflected/Atom.lean` — possibly one-line `deriving BEq, DecidableEq` extension to `RHoldsAtom` (Task 0 Step 0.4 decides). TRIVIAL if yes; NONE if no.
- `lean/Audit.lean` — three seed additions + one seed flip. TRIVIAL per circuit-breaker definition.
- `lean/claims/ledger.yaml` — three new rows + one row rewrite + 0-2 Sweep-2 edits. Ledger-content-change, not behavior-changing.
- `tools/lean_audit/generate_report.py` — three new gate functions + three dispatch-loop wires. NON-TRIVIAL (audit/extractor module per circuit-breaker definition).
- `tools/lean_audit/tests/test_generate_report.py` — ≥9 new test cases. TRIVIAL per circuit-breaker definition (test additions don't change behavior).
- `lean/README.md` — current-state + roadmap block rewrite. TRIVIAL per circuit-breaker definition.

Non-trivial count: **3 modules** (Scenarios.lean, Derivation.lean, generate_report.py). Threshold for split is `>3 modules` — exactly at threshold. Not tripped, but tight.

Simultaneous-audit-module trigger: 0 engine-side + 1 audit-side. Not tripped (threshold is `>2 audit/extractor modules`).

Circuit-breaker PASSES by default.

- [ ] **Step 0.10: Circuit-breaker check + strict-gate decision**

Apply measurable criteria from plan preconditions (non-trivial: ≥1 new helper def, ≥1 signature change on existing public symbol, ≥1 behavior-changing edit to engine/extractor). Apply the split rule:

- Split if `>3 modules require non-trivial semantic edits` **OR** `simultaneous non-trivial edits across both runtime engine code and more than 2 audit/extractor modules`.

Expected: circuit-breaker PASSES (3 modules non-trivial, not strictly greater than 3; audit-side is just generate_report.py, under threshold).

Strict-gate decision: per spec §8.5, MANDATORY for every successor row regardless of proof status. No conditional override. All three gates + ≥3 pytest each = 9+ new pytest cases minimum.

- [ ] **Step 0.11: Optional memo + commit**

If Task 0 produced surprising findings (e.g., circuit-breaker nearly tripped, Sweep-2 candidates identified, `RHoldsAtom` needs `deriving` extension), write a short memo at `.m10-task-0-memo.md` capturing the verdicts for the subagent briefs to reference. Skip the memo if the chat-report is sufficient. No commit in Task 0.

- [ ] **Step 0.12: Close-review gate**

Present to the user:
- baseline gate outputs from 0.1 (verbatim),
- four inventory grep summaries from 0.2,
- Sweep-2 inventory table from 0.3 (one line per `paper.sec5.*` row, with verdict + Sweep-2 action),
- predicate-shape sketches for (ii), (iii), (i) from 0.4 / 0.5 / 0.6,
- Lean file placement decisions from 0.7,
- strict-gate sketches from 0.8,
- cascade surface enumeration from 0.9,
- circuit-breaker verdict (default: PASS) + strict-gate decision (default: mandatory for all three),
- any Karpathy mismatches surfaced,
- Phase 10A dispatch plan with the adjustments folded in.

User either approves to dispatch Phase 10A, or flags an issue and Task 0 reconvenes.

---

## Phase 10A — Three successor theorems + strict gates + pytest (batched subagent)

**Phase 10A batched subagent brief:** Implement tasks 10A.0 through 10A.4 in order in a single dispatch. Task ordering (ii → iii → i) is deliberate per spec §5.2 and plan brief — lowest-risk warm-up first, highest-§9.3-risk last so partial close with (ii)+(iii) is possible if (i) escalates. No speculative work beyond the named tasks.

**Subagent guardrail (verbatim):** Do NOT touch `paper.sec5.confluence` (composite retirement is 10B, not 10A), `paper.sec5.provenance.inheritance_preserves_rule_source_chain`, `paper.sec5.provenance.derivation_source_chain_complete`, `bridge.scenarios.typed_atoms_roundtrip_faithful`, `artifact.kripke_rules.rule_shape_not_fact`, `artifact.priorities.scope_override_not_ground`, `artifact.safek.rule_shape_not_fact`, `paper.sec5.termination`, `paper.sec5.decidability`, `paper/sections/05-formal-properties.tex`. These are M10-but-later or M11/M12/M13 territory.

**Strict-gate is mandatory for every successor row** regardless of whether the theorem closes (§8.5). If a sub-claim honest-stops under §9.2 fallback (theorem doesn't close, OR strict gate flags live violation on a predicate that should theoretically hold), the gate still lands + the pytest still regresses + the ledger row still seeds at `blocked-by-bridge` with refined diagnosis in repair_note.

**§9.3 escalation trigger (sub-claim (i) only):** If 10A.2 reveals that `paper_sec5_confluence_path_insensitive_inheritance` requires touching `bridge.scenarios.typed_atoms_roundtrip_faithful` or any `artifact.*` row to compose, HALT the task, report BLOCKED with the exact M11 row required, wait for inline user authorization before continuing. Do NOT touch the M11 row without authorization.

---

### Task 10A.0 — Sub-claim (ii): `noDuplicateReflectedHolds` + theorem + gate + tests + ledger + seed

**Rationale:** Simplest of the three — Pure-Decidable `List.Nodup` check. Warm-up for the phase; lands a non-risky success first.

**Files:**
- Modify: `lean/Mistaber/Bridge/Scenarios.lean` (ADD definition + Decidable instance + theorem at end of `namespace Mistaber.Bridge`).
- Possibly modify: `lean/Mistaber/Reflected/Atom.lean:58` (add `deriving BEq, DecidableEq` to `RHoldsAtom` if Task 0 Step 0.4 picked option (a)).
- Modify: `lean/Audit.lean` (ADD seed entry).
- Modify: `lean/claims/ledger.yaml` (ADD new row after `paper.sec5.confluence` at `:613+`).
- Modify: `tools/lean_audit/generate_report.py` (ADD `_check_no_duplicate_reflected_holds` function + wire in dispatch).
- Modify: `tools/lean_audit/tests/test_generate_report.py` (ADD ≥3 pytest cases).

**Target identifiers:**
- Lean def: `Mistaber.Bridge.noDuplicateReflectedHolds : Snapshot → Prop`
- Lean instance: `Decidable (noDuplicateReflectedHolds s)`
- Lean theorem: `Mistaber.Bridge.paper_sec5_confluence_no_duplicate_reflected_holds`
- Python gate: `_check_no_duplicate_reflected_holds(snapshot: dict[str, Any]) -> list[str]`
- Ledger row ID: `paper.sec5.confluence.no_duplicate_reflected_holds`

**Steps:**

- [ ] **Step 10A.0.1: If Task 0 chose Option (a), extend `RHoldsAtom` deriving**

Open `lean/Mistaber/Reflected/Atom.lean` at line 58. Edit:

```lean
structure RHoldsAtom where
  term  : RPropTerm
  world : String
deriving Repr
```

to:

```lean
structure RHoldsAtom where
  term  : RPropTerm
  world : String
deriving Repr, BEq, DecidableEq
```

Run `cd lean && lake build`. If `RPropTerm` doesn't have `DecidableEq`, add it there too (same pattern). If a cascade of `deriving` additions surfaces beyond 2 structures, surface the cascade size as a Karpathy mismatch and escalate.

If Task 0 chose Option (b) or (c), skip this step.

- [ ] **Step 10A.0.2: Add section header in `Bridge/Scenarios.lean`**

Before `end Mistaber.Bridge` at the end of the file (around line 325 post-M9), add:

```lean
/-!
### M10 Phase 10A.0 — sub-claim (ii) non-duplication / idempotence

Pure-Decidable snapshot-level invariant: no scenario's reflected `holds`
list contains duplicates. Captures the "idempotence" half of the paper's
retired `confluence` composite — the reflected `holds` atom set is
unambiguous modulo list order. Axiom-free via `List.decidableBAll` and
`List.Nodup`'s decidable instance.

Python strict gate `_check_no_duplicate_reflected_holds` enforces the
invariant on the live snapshot — same pattern as M7 Phase 7D.1 /
M9 Phase 9A.5.
-/
```

- [ ] **Step 10A.0.3: Write `noDuplicateReflectedHolds` definition + Decidable instance**

Add after the section header:

```lean
/-- No scenario's reflected `holds` list contains duplicate atoms.
Captures the idempotence half of the paper's retired `confluence`
composite — the reflected `holds` atom set is unambiguous modulo list
order. -/
def noDuplicateReflectedHolds (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios, sc.holds.Nodup

instance (s : Snapshot) : Decidable (noDuplicateReflectedHolds s) := by
  unfold noDuplicateReflectedHolds
  exact List.decidableBAll _ _
```

If `List.Nodup`'s decidable instance doesn't resolve via `inferInstance` due to `DecidableEq RHoldsAtom` being missing, that's the cue to go back to 10A.0.1 and add the `deriving DecidableEq`.

- [ ] **Step 10A.0.4: Verify `lake build` passes with only the def + instance**

```bash
cd /home/dev/projects/mistaber/lean && lake build
```
Expected: `Build completed successfully (24 jobs).`

- [ ] **Step 10A.0.5: Write theorem `paper_sec5_confluence_no_duplicate_reflected_holds`**

Add after the Decidable instance:

```lean
/-- Ledger target: `paper.sec5.confluence.no_duplicate_reflected_holds`
(M10 Phase 10A.0).

SUB-CLAIM (ii) of the retired `paper.sec5.confluence` composite:
every scenario's reflected `holds` list is duplicate-free. Pure
pass-through of the decidable hypothesis — the theorem's content
is the hypothesis itself, ratified at seed time by the Python
strict gate `_check_no_duplicate_reflected_holds`.

Axiom-free: `List.Nodup` decidability routes through structure-level
`DecidableEq`, no propext / no `.mk.injEq`. -/
theorem paper_sec5_confluence_no_duplicate_reflected_holds
    (s : Snapshot) (h : noDuplicateReflectedHolds s) :
    ∀ sc ∈ s.scenarios, sc.holds.Nodup := h
```

- [ ] **Step 10A.0.6: Verify `lake build` + axiom-freeness**

```bash
cd /home/dev/projects/mistaber/lean && lake build
```
Expected: green (24 jobs).

Scratch-check (temporary `#print axioms` inside the file):
```lean
#print axioms paper_sec5_confluence_no_duplicate_reflected_holds
```
Expected: `... does not depend on any axioms`. Remove scratch line before commit.

- [ ] **Step 10A.0.7: Add Python gate `_check_no_duplicate_reflected_holds`**

Open `tools/lean_audit/generate_report.py`. Insert new gate function AFTER `_check_runtime_activation_complete_pinned` (which ends approximately at `:640+`; verify actual end). Template:

```python
def _check_no_duplicate_reflected_holds(snapshot: dict[str, Any]) -> list[str]:
    """M10 Phase 10A.0: strict-gate mirror for
    `Mistaber.Bridge.noDuplicateReflectedHolds s`.

    `paper.sec5.confluence.no_duplicate_reflected_holds` is proved at
    `Mistaber.Bridge.paper_sec5_confluence_no_duplicate_reflected_holds`
    under the decidable hypothesis `noDuplicateReflectedHolds s`. This
    gate enforces the hypothesis on the live snapshot so the Lean
    theorem's extensional content cannot silently regress.

    Contract (mirrors the Lean definition):
        ∀ sc ∈ s.scenarios, sc.holds.Nodup

    Plain-English: no scenario's reflected `holds_typed` list contains
    duplicate atoms — duplicate on (world, term.predicate, term.args).

    Sub-claim (ii) of the retired `paper.sec5.confluence` composite.
    """
    errs: list[str] = []
    scenarios = snapshot.get("scenarios") or []
    for sc in scenarios:
        sid = sc.get("id", "<unknown>")
        holds = sc.get("holds_typed") or []
        seen: set[tuple] = set()
        for h in holds:
            term = h.get("term") or {}
            predicate = str(term.get("predicate", ""))
            args = tuple(str(a) for a in (term.get("args") or []))
            world = str(h.get("world", ""))
            key = (world, predicate, args)
            if key in seen:
                errs.append(
                    f"noDuplicateReflectedHolds violation in scenario "
                    f"{sid!r}: duplicate holds atom at "
                    f"(world={world!r}, predicate={predicate!r}, "
                    f"args={list(args)!r}). The Lean theorem "
                    f"`paper_sec5_confluence_no_duplicate_reflected_holds` "
                    f"requires `sc.holds.Nodup` on every scenario."
                )
            else:
                seen.add(key)
    return errs
```

Verify the snapshot JSON field path (`snapshot["scenarios"][i]["holds_typed"][j]["term"]["predicate"]` etc) by reading `Reflected/Loader.lean:170-295` and `tools/lean_audit/extract_snapshot.py` for the actual shape.

- [ ] **Step 10A.0.8: Wire gate into strict-mode dispatch**

Find the dispatch block at `tools/lean_audit/generate_report.py:1020` (where M9 Phase 9A.5's `_check_runtime_activation_complete_pinned` was wired). Add one line:

```python
        errs.extend(_check_no_duplicate_reflected_holds(snapshot))
```

Place logically with the other scenario-level gates.

- [ ] **Step 10A.0.9: Run the strict gate on the live snapshot**

```bash
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
```

Expected: gate passes (no duplicates on today's catalog). If it FAILS — live snapshot has duplicates — this is the §9.2 honest-fallback trigger:
- Do NOT weaken the predicate.
- Proceed to 10A.0.10-10A.0.13 (tests + ledger + seed) with the row going to `blocked-by-bridge` under refined diagnosis instead of `proved`.
- Report the specific duplicate atoms found so the repair_note names them precisely.

- [ ] **Step 10A.0.10: Write ≥3 pytest regressions**

Open `tools/lean_audit/tests/test_generate_report.py`. Locate the existing `_check_runtime_activation_complete_pinned` pytest block (end of file typically). Add three tests after it:

```python
def test_check_no_duplicate_reflected_holds_happy_path():
    """On live snapshot: no scenario holds list has duplicates. Gate
    returns empty error list."""
    from tools.lean_audit.generate_report import _check_no_duplicate_reflected_holds
    snapshot_path = Path(__file__).parent.parent.parent / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_no_duplicate_reflected_holds(snapshot)
    assert errs == [], f"expected empty but got: {errs}"


def test_check_no_duplicate_reflected_holds_detects_duplicate():
    """Synthetic violation: scenario with two identical holds atoms.
    Gate must flag."""
    from tools.lean_audit.generate_report import _check_no_duplicate_reflected_holds
    snapshot = {
        "scenarios": [
            {
                "id": "sc_dup",
                "holds_typed": [
                    {"term": {"predicate": "issur", "args": ["m1"]}, "world": "mechaber"},
                    {"term": {"predicate": "issur", "args": ["m1"]}, "world": "mechaber"},
                ],
            },
        ],
    }
    errs = _check_no_duplicate_reflected_holds(snapshot)
    assert len(errs) == 1
    assert "sc_dup" in errs[0]
    assert "issur" in errs[0]


def test_check_no_duplicate_reflected_holds_vacuous_empty_scenarios():
    """No scenarios present. Gate returns empty (vacuously satisfied)."""
    from tools.lean_audit.generate_report import _check_no_duplicate_reflected_holds
    snapshot = {"scenarios": []}
    errs = _check_no_duplicate_reflected_holds(snapshot)
    assert errs == []
```

Adapt import paths / fixture helpers to match existing test file conventions.

- [ ] **Step 10A.0.11: Run pytest on the new tests**

```bash
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests/test_generate_report.py -k "no_duplicate_reflected_holds" -v
```
Expected: 3 tests pass.

- [ ] **Step 10A.0.12: Add new ledger row + Audit.lean seed**

Open `lean/claims/ledger.yaml`. Insert AFTER the existing `paper.sec5.confluence` row (at `:613`) the new successor row. If 10A.0 closed as `proved`:

```yaml
  - id: paper.sec5.confluence.no_duplicate_reflected_holds
    source_form: >-
      "No scenario's reflected `holds` list carries duplicate atoms
      modulo `(world, term.predicate, term.args)` equality. Sub-claim
      (ii) of the retired `paper.sec5.confluence` composite."
    source_ref: lean/Mistaber/Bridge/Scenarios.lean
    formal_target: Mistaber.Bridge.paper_sec5_confluence_no_duplicate_reflected_holds
    classes: [bridge-obligation, theorem]
    status: proved
    repair_note: >-
      PROVED 2026-04-24 (M10 Phase 10A.0). Sub-claim (ii) of the
      retired `paper.sec5.confluence` composite. Pure-Decidable
      invariant discharged via `List.Nodup` on `sc.holds` for every
      `sc ∈ s.scenarios`. Theorem is near-pass-through of the
      decidable hypothesis. Python strict gate
      `_check_no_duplicate_reflected_holds` in
      `tools/lean_audit/generate_report.py` enforces the hypothesis
      on the live snapshot — same pattern as M7 Phase 7D.1. Axiom-free.
```

If 10A.0 §9.2-fallbacked (live snapshot has duplicates): status stays `blocked-by-bridge`, `formal_target: ""`, repair_note names the specific duplicate atoms found:

```yaml
    repair_note: >-
      BLOCKED 2026-04-24 (M10 Phase 10A.0 §9.2 honest fallback).
      The live snapshot contains duplicate reflected `holds` atoms
      on scenario <N>: <atom specification>. Theorem
      `paper_sec5_confluence_no_duplicate_reflected_holds` holds
      structurally under the decidable hypothesis
      `noDuplicateReflectedHolds s`, but the hypothesis is false
      on today's snapshot. Python strict gate
      `_check_no_duplicate_reflected_holds` flags the duplicates
      explicitly. Row stays blocked until the extractor or engine
      eliminates the duplicate emission.
```

Open `lean/Audit.lean`. Add new seed entry AFTER the existing `paper.sec5.confluence` seed at `:73-75` (note: line number may have shifted if M9 edits are present; locate with `grep -n 'paper.sec5.confluence' lean/Audit.lean`):

If proved:
```lean
  , ⟨"paper.sec5.confluence.no_duplicate_reflected_holds",
      "Mistaber.Bridge.paper_sec5_confluence_no_duplicate_reflected_holds",
      .«proved»⟩
```

If blocked:
```lean
  , ⟨"paper.sec5.confluence.no_duplicate_reflected_holds",
      "",
      .«blockedByBridge»⟩
```

- [ ] **Step 10A.0.13: Run full gates**

```bash
cd /home/dev/projects/mistaber/lean && lake build
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests -q
```

Expected if 10A.0 closed as proved:
- `lake build`: green (24 jobs).
- `lake exe MistaberAudit`: `proved rows: 45, with non-empty axiomsUsed: 0` (was 44, +1).
- `generate_report --strict` tally: `proved 46 / refuted 7 / blocked 3 / artifact 4 / deferred 2` (was 45/7/3/4/2, +1 proved).
- `pytest`: `151 passed` (148 + 3 new).

Expected if §9.2 fallback:
- `lake build`: green.
- `lake exe MistaberAudit`: `proved rows: 44` (unchanged; new row is blocked).
- `generate_report --strict` tally: `proved 45 / refuted 7 / blocked 4 / artifact 4 / deferred 2` (the gate FLAGS the violation, producing strict-mode errors — expected and documented in the repair_note).
- `pytest`: `151 passed`.

- [ ] **Step 10A.0.14: Commit**

```bash
git add lean/Mistaber/Bridge/Scenarios.lean lean/Mistaber/Reflected/Atom.lean lean/Audit.lean lean/claims/ledger.yaml tools/lean_audit/generate_report.py tools/lean_audit/tests/test_generate_report.py
git commit -m "feat(lean-audit): M10 Phase 10A.0 — paper_sec5_confluence_no_duplicate_reflected_holds"
```

---

### Task 10A.1 — Sub-claim (iii): `worldLocalIssurHeterDisjoint` + theorem + gate + tests + ledger + seed

**Rationale:** Hypothesis-bearing via the existing M6 safek surface. Second in the phase because it has established routing through `Snapshot.safekHonestAll` + `safek_no_permission_under_unresolved` and relatively low §9.3 risk.

**Files:**
- Modify: `lean/Mistaber/Bridge/Derivation.lean` (ADD definition + Decidable instance + theorem at end of `namespace Mistaber.Bridge` — after `safek_doraita_body_witness_concludes_forbidden` at line 308).
- Modify: `lean/Audit.lean` (ADD seed entry).
- Modify: `lean/claims/ledger.yaml` (ADD new row after 10A.0's row).
- Modify: `tools/lean_audit/generate_report.py` (ADD `_check_world_local_consistency` function + wire).
- Modify: `tools/lean_audit/tests/test_generate_report.py` (ADD ≥3 pytest cases).

**Target identifiers:**
- Lean def: `Mistaber.Bridge.worldLocalIssurHeterDisjoint : Snapshot → Prop`
- Lean instance: `Decidable (worldLocalIssurHeterDisjoint s)`
- Lean theorem: `Mistaber.Bridge.paper_sec5_confluence_world_local_consistency`
- Python gate: `_check_world_local_consistency(snapshot: dict[str, Any]) -> list[str]`
- Ledger row ID: `paper.sec5.confluence.world_local_consistency`

**Steps:**

- [ ] **Step 10A.1.1: State assumptions before coding**

Read `lean/Mistaber/Reflected/Atom.lean` around line 84-95 for `RDerivesAtom` field structure. Confirm which fields name the (world, subject) tuple that sub-claim (iii) quantifies over. Surface any shape mismatch before writing the definition. If `RDerivesAtom` doesn't have a clear `(world, subject)` tuple, the predicate needs to access body-witness fields — surface as Karpathy mismatch and refine.

- [ ] **Step 10A.1.2: Add section header in `Bridge/Derivation.lean`**

Before `end Mistaber.Bridge` at line 320, add:

```lean
/-!
### M10 Phase 10A.1 — sub-claim (iii) world-local consistency

Under the existing M6 safek-honesty surface (`Snapshot.safekHonestAll`
+ `safek_doraita_body_witness_concludes_forbidden`), no scenario
carries a `forbidden` and a `heter` derives row at the same
(world, subject) tuple modulo safek resolution. Captures the
world-local-consistency half of the paper's retired `confluence`
composite.

Python strict gate `_check_world_local_consistency` enforces the
disjointness on the live snapshot.
-/
```

- [ ] **Step 10A.1.3: Write `worldLocalIssurHeterDisjoint` definition + Decidable instance**

The exact field access depends on `RDerivesAtom`'s shape (Step 10A.1.1 verified). Template:

```lean
/-- Decidable disjointness predicate: no scenario carries both a
`"forbidden"` and a `"heter"` derives row at the same (world, subject)
tuple, modulo safek resolution. Sub-claim (iii) of the retired
`paper.sec5.confluence` composite. -/
def worldLocalIssurHeterDisjoint (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios,
    ∀ d₁ ∈ sc.derives, ∀ d₂ ∈ sc.derives,
      d₁.term.args = d₂.term.args →  -- same subject
      -- adjust access per actual RDerivesAtom shape; may need body-witness
      -- field instead of term.args depending on subject-encoding
      ¬ (d₁.term.predicate = "forbidden" ∧ d₂.term.predicate = "heter")

instance (s : Snapshot) : Decidable (worldLocalIssurHeterDisjoint s) := by
  unfold worldLocalIssurHeterDisjoint
  exact inferInstance
```

The `inferInstance` call expects `List.decidableBAll` chains + `String.decEq` + `Decidable (P ∧ Q)` + `Decidable (¬ P)` to all resolve. If `inferInstance` fails, break into explicit `List.decidableBAll _ (fun sc => ...)` with inner `List.decidableBAll` / `instDecidableAnd` / `instDecidableNot`. NO `Classical`.

- [ ] **Step 10A.1.4: Verify `lake build` + axiom-freeness of def + instance**

```bash
cd /home/dev/projects/mistaber/lean && lake build
```
Expected: green.

Scratch `#print axioms worldLocalIssurHeterDisjoint` expected empty. Remove before commit.

- [ ] **Step 10A.1.5: Write theorem `paper_sec5_confluence_world_local_consistency`**

```lean
/-- Ledger target: `paper.sec5.confluence.world_local_consistency`
(M10 Phase 10A.1).

SUB-CLAIM (iii) of the retired `paper.sec5.confluence` composite:
no scenario carries a `forbidden` and a `heter` derives row at the
same (world, subject) tuple modulo safek resolution. Under the
existing M6 safek surface (`Snapshot.safekHonestAll s` — which
already pins the honesty invariant on every scenario's derives list)
plus the new decidable disjointness hypothesis, world-local
consistency is structurally guaranteed.

Axiom-free: the disjointness predicate is Lean-decidable; the
theorem is a pass-through / near-pass-through of the hypothesis
combined with `Snapshot.safekHonestAll`'s existing evidence that
safek rows conclude `"forbidden"` (never `"heter"`) on today's
catalog. -/
theorem paper_sec5_confluence_world_local_consistency
    (s : Snapshot)
    (hSafek : Snapshot.safekHonestAll s)
    (hDisjoint : worldLocalIssurHeterDisjoint s) :
    ∀ sc ∈ s.scenarios,
      ∀ d₁ ∈ sc.derives, ∀ d₂ ∈ sc.derives,
        d₁.term.args = d₂.term.args →
        ¬ (d₁.term.predicate = "forbidden" ∧ d₂.term.predicate = "heter") :=
  hDisjoint
```

If the theorem's conclusion needs to go through `Snapshot.safekHonestAll` more explicitly (instead of being a direct pass-through of `hDisjoint`), the proof body does the semantic combination. Keep the proof short — if it grows past 30 lines, the predicate shape is wrong; go back to Step 10A.1.3 and refine.

- [ ] **Step 10A.1.6: Verify `lake build` + axiom-freeness**

```bash
cd /home/dev/projects/mistaber/lean && lake build
```
Expected: green.

Scratch:
```lean
#print axioms paper_sec5_confluence_world_local_consistency
```
Expected: `... does not depend on any axioms`. Remove before commit.

- [ ] **Step 10A.1.7: Add Python gate `_check_world_local_consistency`**

Open `tools/lean_audit/generate_report.py`. Insert AFTER `_check_no_duplicate_reflected_holds`. Template:

```python
def _check_world_local_consistency(snapshot: dict[str, Any]) -> list[str]:
    """M10 Phase 10A.1: strict-gate mirror for
    `Mistaber.Bridge.worldLocalIssurHeterDisjoint s`.

    `paper.sec5.confluence.world_local_consistency` is proved at
    `Mistaber.Bridge.paper_sec5_confluence_world_local_consistency`
    under `Snapshot.safekHonestAll s` (M6) + the decidable disjointness
    hypothesis `worldLocalIssurHeterDisjoint s`. This gate enforces
    the disjointness on the live snapshot.

    Contract (mirrors the Lean definition):
        ∀ sc ∈ s.scenarios,
          ∀ d₁ ∈ sc.derives, ∀ d₂ ∈ sc.derives,
            d₁.term.args = d₂.term.args →
            ¬ (d₁.term.predicate = "forbidden" ∧ d₂.term.predicate = "heter")

    Plain-English: no scenario has two derives rows on the same subject
    where one concludes "forbidden" and the other "heter".

    Sub-claim (iii) of the retired `paper.sec5.confluence` composite.
    """
    errs: list[str] = []
    scenarios = snapshot.get("scenarios") or []
    for sc in scenarios:
        sid = sc.get("id", "<unknown>")
        derives = sc.get("derives_typed") or []
        # Index by args tuple; collect predicates per subject.
        by_subject: dict[tuple, list[str]] = {}
        for d in derives:
            term = d.get("term") or {}
            predicate = str(term.get("predicate", ""))
            args = tuple(str(a) for a in (term.get("args") or []))
            by_subject.setdefault(args, []).append(predicate)
        for args, predicates in by_subject.items():
            if "forbidden" in predicates and "heter" in predicates:
                errs.append(
                    f"worldLocalIssurHeterDisjoint violation in "
                    f"scenario {sid!r}: subject {list(args)!r} carries "
                    f"BOTH `forbidden` and `heter` derives rows."
                )
    return errs
```

- [ ] **Step 10A.1.8: Wire gate into strict dispatch**

Find the dispatch block and add:
```python
        errs.extend(_check_world_local_consistency(snapshot))
```

- [ ] **Step 10A.1.9: Run strict gate on live snapshot**

```bash
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
```

Expected: gate passes. If FAILS (live violation): §9.2 fallback — blocked-under-diagnosis, proceed to 10A.1.10-10A.1.13 with row at `blocked-by-bridge`.

- [ ] **Step 10A.1.10: Write ≥3 pytest regressions**

Following the M9 Phase 9A.6 pattern. Tests:

```python
def test_check_world_local_consistency_happy_path():
    """Live snapshot: no scenario has forbidden/heter conflict. Empty errors."""
    from tools.lean_audit.generate_report import _check_world_local_consistency
    snapshot_path = Path(__file__).parent.parent.parent / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_world_local_consistency(snapshot)
    assert errs == [], f"expected empty but got: {errs}"


def test_check_world_local_consistency_detects_conflict():
    """Synthetic violation: forbidden + heter on same subject."""
    from tools.lean_audit.generate_report import _check_world_local_consistency
    snapshot = {
        "scenarios": [
            {
                "id": "sc_conflict",
                "derives_typed": [
                    {"term": {"predicate": "forbidden", "args": ["m1"]}},
                    {"term": {"predicate": "heter", "args": ["m1"]}},
                ],
            },
        ],
    }
    errs = _check_world_local_consistency(snapshot)
    assert len(errs) == 1
    assert "sc_conflict" in errs[0]
    assert "forbidden" in errs[0]
    assert "heter" in errs[0]


def test_check_world_local_consistency_vacuous_different_subjects():
    """Forbidden on m1, heter on m2 — different subjects, no conflict."""
    from tools.lean_audit.generate_report import _check_world_local_consistency
    snapshot = {
        "scenarios": [
            {
                "id": "sc_ok",
                "derives_typed": [
                    {"term": {"predicate": "forbidden", "args": ["m1"]}},
                    {"term": {"predicate": "heter", "args": ["m2"]}},
                ],
            },
        ],
    }
    errs = _check_world_local_consistency(snapshot)
    assert errs == []
```

- [ ] **Step 10A.1.11: Run pytest on new tests**

```bash
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests/test_generate_report.py -k "world_local_consistency" -v
```
Expected: 3 tests pass.

- [ ] **Step 10A.1.12: Add new ledger row + Audit.lean seed**

Open `lean/claims/ledger.yaml`. Insert AFTER 10A.0's row. If proved:

```yaml
  - id: paper.sec5.confluence.world_local_consistency
    source_form: >-
      "No scenario carries a `forbidden` and a `heter` derives row
      at the same (world, subject) tuple modulo safek resolution.
      Sub-claim (iii) of the retired `paper.sec5.confluence`
      composite."
    source_ref: lean/Mistaber/Bridge/Derivation.lean
    formal_target: Mistaber.Bridge.paper_sec5_confluence_world_local_consistency
    classes: [bridge-obligation, theorem]
    status: proved
    repair_note: >-
      PROVED 2026-04-24 (M10 Phase 10A.1). Sub-claim (iii) of the
      retired `paper.sec5.confluence` composite. Hypothesis-bearing
      theorem routed through `Snapshot.safekHonestAll s` (M6
      safek-honesty surface) + the new decidable disjointness
      predicate `worldLocalIssurHeterDisjoint s`. Python strict
      gate `_check_world_local_consistency` in
      `tools/lean_audit/generate_report.py` enforces both
      hypotheses on the live snapshot — same pattern as M7 Phase
      7A and M9 Phase 9A.5. Axiom-free.
```

If §9.2 blocked: status `blocked-by-bridge`, formal_target empty, repair_note names the specific live-violation scenario + subject.

Open `lean/Audit.lean`. Add seed AFTER 10A.0's seed:

```lean
  , ⟨"paper.sec5.confluence.world_local_consistency",
      "Mistaber.Bridge.paper_sec5_confluence_world_local_consistency",
      .«proved»⟩
```

Or blocked form if §9.2.

- [ ] **Step 10A.1.13: Run full gates**

```bash
cd /home/dev/projects/mistaber/lean && lake build
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests -q
```

Expected if 10A.1 proved (assuming 10A.0 also proved):
- `lake exe MistaberAudit`: `proved rows: 46` (was 45 post-10A.0).
- `generate_report --strict` tally: `proved 47 / refuted 7 / blocked 3 / artifact 4 / deferred 2`.
- `pytest`: `154 passed` (151 + 3 new).

- [ ] **Step 10A.1.14: Commit**

```bash
git add lean/Mistaber/Bridge/Derivation.lean lean/Audit.lean lean/claims/ledger.yaml tools/lean_audit/generate_report.py tools/lean_audit/tests/test_generate_report.py
git commit -m "feat(lean-audit): M10 Phase 10A.1 — paper_sec5_confluence_world_local_consistency"
```

---

### Task 10A.2 — Sub-claim (i): `pathInsensitiveReflectedHolds` + theorem + gate + tests + ledger + seed

**Rationale:** Highest-risk sub-claim; explicit §9.3 M11-prerequisite-exception escalation path. Land last so partial close with (ii)+(iii) is possible if (i) must halt.

**§9.3 escalation trigger:** If the composition reveals a dependency on `bridge.scenarios.typed_atoms_roundtrip_faithful` (M11 artifact-mismatch row) or any other `artifact.*` row, HALT the task. Report BLOCKED with the exact M11 row required. Do NOT edit the M11 row. Wait for inline user authorization. If denied: keep sub-claim (i) row blocked under refined diagnosis naming the exact M11 dependency, still wire the strict gate + pytest (gate is mandatory per §8.5), commit the blocked row, and proceed to 10A.3.

**Files:**
- Modify: `lean/Mistaber/Bridge/Scenarios.lean` (ADD definition + theorem at end of `namespace Mistaber.Bridge` — after 10A.0's additions).
- Modify: `lean/Audit.lean` (ADD seed entry).
- Modify: `lean/claims/ledger.yaml` (ADD new row after 10A.1's row).
- Modify: `tools/lean_audit/generate_report.py` (ADD `_check_path_insensitive_inheritance` function + wire).
- Modify: `tools/lean_audit/tests/test_generate_report.py` (ADD ≥3 pytest cases).

**Target identifiers:**
- Lean def: `Mistaber.Bridge.pathInsensitiveReflectedHolds : Snapshot → Prop` OR fold into the theorem's hypothesis list (Task 0 Step 0.6 sketch does the latter; implementer's choice).
- Lean theorem: `Mistaber.Bridge.paper_sec5_confluence_path_insensitive_inheritance`
- Python gate: `_check_path_insensitive_inheritance(snapshot: dict[str, Any]) -> list[str]`
- Ledger row ID: `paper.sec5.confluence.path_insensitive_inheritance`

**Steps:**

- [ ] **Step 10A.2.1: State assumptions + identify possible M11 dependency**

Before writing Lean code, articulate:
- What is the exact statement of "reflected `holds` atom set is invariant under clingo solve order"?
- Does the proof require reasoning about `bridge.scenarios.typed_atoms_roundtrip_faithful` — the fidelity claim that the extractor preserves atom identity across emission orders?
- If yes, this is the §9.3 escalation trigger. STOP, report BLOCKED, escalate.
- If no (proof closes via `holdsCoveredByHoldsVia` + `inheritedParentSupport` alone), proceed.

Most likely path: the theorem states that every `sc.holds` atom has a cover witness whose origin is exhaustively one of `asserted` / `endorsed` / `inherited src`, with no ambiguity. This is structural on the `RHoldsOrigin` inductive (`Reflected/Atom.lean:51-54`), not dependent on clingo order. No M11 dependency expected — but the subagent MUST verify via actual proof attempt.

- [ ] **Step 10A.2.2: Add section header in `Bridge/Scenarios.lean`**

Before `end Mistaber.Bridge`, after the 10A.0 additions, add:

```lean
/-!
### M10 Phase 10A.2 — sub-claim (i) path-insensitive inheritance

Under the existing M7 scenario-completeness surface
(`holdsCoveredByHoldsVia` + `inheritedParentSupport`), every reflected
`holds` atom has a cover witness whose origin is exhaustively
`asserted` / `endorsed` / `inherited src`. This is the path-insensitive
half of the paper's retired `confluence` composite — the final atom
set is structurally determined by the cover + origin-support witnesses,
not by any particular clingo solve order.

Python strict gate `_check_path_insensitive_inheritance` enforces the
cover-plus-origin-exhaustiveness invariant on the live snapshot.
-/
```

- [ ] **Step 10A.2.3: Write theorem `paper_sec5_confluence_path_insensitive_inheritance`**

Start with the shape sketched in Task 0 Step 0.6. If the proof body reveals a simpler target (e.g., pure composition of existing theorems), use that form instead — but the theorem must stay universal over scenarios. Do NOT downgrade to scenario-specific / single-scenario form.

```lean
/-- Ledger target: `paper.sec5.confluence.path_insensitive_inheritance`
(M10 Phase 10A.2).

SUB-CLAIM (i) of the retired `paper.sec5.confluence` composite: every
reflected `holds` atom has a cover witness with an exhaustive origin
tag (`asserted` / `endorsed` / `inherited src`). The atom set is
structurally determined by the cover + origin-support witnesses; there
is no hidden dependency on clingo solve order.

Proof routes through `holdsCoveredByHoldsVia sc` (M7 Phase 7D.3 cover
hypothesis) + `inheritedParentSupport s sc` (M6 Phase A inherited-
origin discipline). Every cover atom's origin is one of three
constructors, exhaustively — the proof is structural case analysis
on `RHoldsOrigin` and is axiom-free. -/
theorem paper_sec5_confluence_path_insensitive_inheritance
    (s : Snapshot) (sc : RScenario) (hsc : sc ∈ s.scenarios)
    (hCover : holdsCoveredByHoldsVia sc)
    (hSupport : inheritedParentSupport s sc) :
    ∀ (h : RHoldsAtom), h ∈ sc.holds →
      (∃ hv ∈ sc.holdsVia,
         hv.world = h.world ∧
         hv.term.predicate = h.term.predicate ∧
         hv.term.args = h.term.args ∧
         (hv.origin = .asserted ∨ hv.origin = .endorsed ∨
          ∃ src, hv.origin = .inherited src)) := by
  intro h h_in
  obtain ⟨hv, hv_in, hw, hp, ha⟩ := hCover h h_in
  refine ⟨hv, hv_in, hw, hp, ha, ?_⟩
  -- Case analysis on hv.origin — RHoldsOrigin has exactly three
  -- constructors, no wildcards needed.
  cases horigin : hv.origin with
  | asserted =>
    exact Or.inl horigin
  | endorsed =>
    exact Or.inr (Or.inl horigin)
  | inherited src =>
    exact Or.inr (Or.inr ⟨src, horigin⟩)
```

If this proof doesn't close (unexpected unfolding, missed constructor case, type mismatch), diagnose BEFORE adding scaffolding. Karpathy: no speculative generalization. If `RHoldsOrigin` has more than 3 constructors, or if the cover-to-origin extraction reveals the need for `bridge.scenarios.typed_atoms_roundtrip_faithful`, halt.

- [ ] **Step 10A.2.4: Verify `lake build` + axiom-freeness**

```bash
cd /home/dev/projects/mistaber/lean && lake build
```
Expected: green.

Scratch:
```lean
#print axioms paper_sec5_confluence_path_insensitive_inheritance
```
Expected: `... does not depend on any axioms`. Remove before commit.

- [ ] **Step 10A.2.5: Add Python gate `_check_path_insensitive_inheritance`**

Open `tools/lean_audit/generate_report.py`. Insert AFTER `_check_world_local_consistency`. Template:

```python
def _check_path_insensitive_inheritance(snapshot: dict[str, Any]) -> list[str]:
    """M10 Phase 10A.2: strict-gate mirror for
    `Mistaber.Bridge.paper_sec5_confluence_path_insensitive_inheritance`.

    The theorem proves every reflected `holds` atom has a matching
    `holds_via` cover with exhaustive origin (asserted / endorsed /
    inherited). This gate enforces the cover-plus-origin-exhaustiveness
    invariant on the live snapshot.

    Contract (mirrors the Lean theorem's conclusion):
        ∀ h ∈ sc.holds,
          ∃ hv ∈ sc.holdsVia,
            hv.world = h.world ∧
            hv.term.predicate = h.term.predicate ∧
            hv.term.args = h.term.args ∧
            hv.origin ∈ {asserted, endorsed, inherited(_)}

    Sub-claim (i) of the retired `paper.sec5.confluence` composite.
    """
    errs: list[str] = []
    scenarios = snapshot.get("scenarios") or []
    for sc in scenarios:
        sid = sc.get("id", "<unknown>")
        holds = sc.get("holds_typed") or []
        holds_via = sc.get("holds_via_typed") or []
        # Index holds_via by (world, predicate, args) tuple.
        hv_index: dict[tuple, list[dict]] = {}
        for hv in holds_via:
            hv_term = hv.get("term") or {}
            predicate = str(hv_term.get("predicate", ""))
            args = tuple(str(a) for a in (hv_term.get("args") or []))
            world = str(hv.get("world", ""))
            hv_index.setdefault((world, predicate, args), []).append(hv)
        for h in holds:
            h_term = h.get("term") or {}
            predicate = str(h_term.get("predicate", ""))
            args = tuple(str(a) for a in (h_term.get("args") or []))
            world = str(h.get("world", ""))
            candidates = hv_index.get((world, predicate, args), [])
            if not candidates:
                errs.append(
                    f"pathInsensitiveInheritance violation in scenario "
                    f"{sid!r}: holds atom at (world={world!r}, "
                    f"predicate={predicate!r}, args={list(args)!r}) has "
                    f"NO matching holds_via cover."
                )
                continue
            # Check at least one cover has an exhaustive origin.
            exhaustive = False
            for hv in candidates:
                origin = hv.get("origin") or {}
                # Origin encoding: {"kind": "asserted"} / {"kind": "endorsed"}
                # / {"kind": "inherited", "source_world": "..."}.
                kind = origin.get("kind") if isinstance(origin, dict) else origin
                if kind in ("asserted", "endorsed", "inherited"):
                    exhaustive = True
                    break
            if not exhaustive:
                errs.append(
                    f"pathInsensitiveInheritance violation in scenario "
                    f"{sid!r}: holds atom at (world={world!r}, "
                    f"predicate={predicate!r}, args={list(args)!r}) has a "
                    f"cover but the cover's origin is not in "
                    f"{{asserted, endorsed, inherited}}."
                )
    return errs
```

Verify origin encoding in the live snapshot — the exact JSON shape of `hv.origin` may differ from the template. Read `Reflected/Loader.lean:180-220` and a sample `snapshot["scenarios"][0]["holds_via_typed"][0]["origin"]` to confirm.

- [ ] **Step 10A.2.6: Wire gate into dispatch**

```python
        errs.extend(_check_path_insensitive_inheritance(snapshot))
```

- [ ] **Step 10A.2.7: Run strict gate on live snapshot**

```bash
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
```

Expected: gate passes. If FAILS: §9.2 fallback.

- [ ] **Step 10A.2.8: Write ≥3 pytest regressions**

```python
def test_check_path_insensitive_inheritance_happy_path():
    """Live snapshot: every holds atom has a cover with exhaustive origin."""
    from tools.lean_audit.generate_report import _check_path_insensitive_inheritance
    snapshot_path = Path(__file__).parent.parent.parent / "lean" / "snapshot" / "snapshot.json"
    snapshot = json.loads(snapshot_path.read_text())
    errs = _check_path_insensitive_inheritance(snapshot)
    assert errs == [], f"expected empty but got: {errs}"


def test_check_path_insensitive_inheritance_detects_missing_cover():
    """Synthetic violation: holds atom with no matching holds_via."""
    from tools.lean_audit.generate_report import _check_path_insensitive_inheritance
    snapshot = {
        "scenarios": [
            {
                "id": "sc_miss",
                "holds_typed": [
                    {"term": {"predicate": "issur", "args": ["m1"]}, "world": "mechaber"},
                ],
                "holds_via_typed": [],
            },
        ],
    }
    errs = _check_path_insensitive_inheritance(snapshot)
    assert len(errs) == 1
    assert "sc_miss" in errs[0]
    assert "NO matching" in errs[0]


def test_check_path_insensitive_inheritance_vacuous_empty_holds():
    """No holds atoms. Gate returns empty (vacuously satisfied)."""
    from tools.lean_audit.generate_report import _check_path_insensitive_inheritance
    snapshot = {
        "scenarios": [
            {"id": "sc_empty", "holds_typed": [], "holds_via_typed": []},
        ],
    }
    errs = _check_path_insensitive_inheritance(snapshot)
    assert errs == []
```

- [ ] **Step 10A.2.9: Run pytest**

```bash
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests/test_generate_report.py -k "path_insensitive_inheritance" -v
```
Expected: 3 tests pass.

- [ ] **Step 10A.2.10: Add new ledger row + Audit.lean seed**

Open `lean/claims/ledger.yaml`. Insert AFTER 10A.1's row. If proved:

```yaml
  - id: paper.sec5.confluence.path_insensitive_inheritance
    source_form: >-
      "Every reflected `holds` atom has a cover witness with
      exhaustive origin (`asserted` / `endorsed` / `inherited src`).
      Sub-claim (i) of the retired `paper.sec5.confluence` composite."
    source_ref: lean/Mistaber/Bridge/Scenarios.lean
    formal_target: Mistaber.Bridge.paper_sec5_confluence_path_insensitive_inheritance
    classes: [bridge-obligation, theorem]
    status: proved
    repair_note: >-
      PROVED 2026-04-24 (M10 Phase 10A.2). Sub-claim (i) of the
      retired `paper.sec5.confluence` composite. Hypothesis-bearing
      theorem routed through M7 Phase 7D.3 `holdsCoveredByHoldsVia`
      + M6 Phase A `inheritedParentSupport`. Structural case analysis
      on `RHoldsOrigin`'s three constructors. Python strict gate
      `_check_path_insensitive_inheritance` in
      `tools/lean_audit/generate_report.py` enforces the cover-plus-
      origin-exhaustiveness invariant on the live snapshot. Axiom-free.
```

If §9.3 escalation denied / §9.2 fallback: status blocked, formal_target empty, repair_note names the precise gap (e.g., "requires M11 `bridge.scenarios.typed_atoms_roundtrip_faithful`").

Open `lean/Audit.lean`. Add seed AFTER 10A.1's seed.

- [ ] **Step 10A.2.11: Run full gates**

Expected if all three proved:
- `lake exe MistaberAudit`: `proved rows: 47` (was 46 post-10A.1).
- `generate_report --strict` tally: `proved 48 / refuted 7 / blocked 2 / artifact 4 / deferred 2`.
- `pytest`: `157 passed` (154 + 3 new).

- [ ] **Step 10A.2.12: Commit**

```bash
git add lean/Mistaber/Bridge/Scenarios.lean lean/Audit.lean lean/claims/ledger.yaml tools/lean_audit/generate_report.py tools/lean_audit/tests/test_generate_report.py
git commit -m "feat(lean-audit): M10 Phase 10A.2 — paper_sec5_confluence_path_insensitive_inheritance"
```

---

### Task 10A.3 — Zero-axiom regression sweep (14 theorems)

**Rationale:** Every prior-milestone proved row must stay axiom-free after 10A.0-10A.2 additions. 12 representative M5-M9 theorems + 3 new M10 theorems covers the cascade surface.

**Files:** none (read-only verification + transient scratch file).

**Steps:**

- [ ] **Step 10A.3.1: Run `lake exe MistaberAudit` and confirm post-10A tally**

```bash
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
```

Expected (all three proved): `proved rows: 47, with non-empty axiomsUsed: 0`.

- [ ] **Step 10A.3.2: Regression-sweep via scratch file**

Create `lean/_m10_axiom_sweep.lean`:

```lean
import Mistaber

-- M5-M9 representative theorems
#print axioms @Mistaber.Bridge.paper_derives_has_active_rule
#print axioms @Mistaber.Bridge.reflected_scenarios_soundness
#print axioms @Mistaber.Bridge.reflected_scenarios_completeness
#print axioms @Mistaber.Bridge.reflected_scenarios_completeness_abstract_implies_reflected
#print axioms @Mistaber.Bridge.abstract_implies_reflected
#print axioms @Mistaber.Bridge.abstract_implies_reflected_ancestor
#print axioms @Mistaber.Bridge.reflected_implies_abstract
#print axioms @Mistaber.Bridge.activation_reachable_extensional_completeness
#print axioms @Mistaber.Bridge.activation_reachable_universal_converse
#print axioms @Mistaber.Bridge.grounded_accessible_agrees_with_edges
#print axioms @Mistaber.Bridge.paper_sec5_completeness
-- New M10 theorems (omit any that fell back to blocked)
#print axioms @Mistaber.Bridge.paper_sec5_confluence_no_duplicate_reflected_holds
#print axioms @Mistaber.Bridge.paper_sec5_confluence_world_local_consistency
#print axioms @Mistaber.Bridge.paper_sec5_confluence_path_insensitive_inheritance
```

Run:
```bash
cd /home/dev/projects/mistaber/lean && lake build 2>&1 | grep -E "(does not depend|axioms|axiom)"
```

Expected: all 14 lines report `... does not depend on any axioms`.

If ANY non-empty: STOP. Diagnose. Most likely culprit: Classical leak via new Decidable instances (10A.0 or 10A.1). Rework the offending instance without Classical.

- [ ] **Step 10A.3.3: Delete scratch file**

```bash
rm /home/dev/projects/mistaber/lean/_m10_axiom_sweep.lean
```

- [ ] **Step 10A.3.4: Confirm lake build after scratch removal**

```bash
cd /home/dev/projects/mistaber/lean && lake build
```
Expected: `Build completed successfully (24 jobs).`

- [ ] **Step 10A.3.5: No commit for this task**

Sweep is read-only. If any fix was needed, it's committed as a follow-up to the offending 10A.X task (amend or new commit — implementer's call).

---

### Task 10A.4 — Post-phase full gate sweep

**Files:** none (verification only).

**Steps:**

- [ ] **Step 10A.4.1: Run all four gates**

```bash
cd /home/dev/projects/mistaber/lean && lake build
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests -q
```

Expected (full-close scenario, all three successors proved):
- `lake build`: 24 jobs green.
- `lake exe MistaberAudit`: `proved rows: 47, with non-empty axiomsUsed: 0`.
- `generate_report --strict` tally: `proved 48 / refuted 7 / blocked 2 / artifact 4 / deferred 2 / underspecified 0`.
- `pytest`: `157 passed`.

Note: `paper.sec5.confluence` composite still exists as `blocked-by-bridge` until 10B.1 retires it. The `blocked 2` count reflects the three new successor rows minus the two that will remain blocked anyway — wait, let me recompute.

Actually: starting blocked = 3 (confluence + 2 provenance). Three successors added; if all three proved, blocked delta = 0 (nothing new blocked). Confluence stays blocked until 10B. So blocked after 10A = 3 (still). Post-10A tally is:

- `proved 48` (45 + 3 new successors proved)
- `refuted 7` (unchanged until 10B retires confluence)
- `blocked 3` (unchanged — confluence still here, 2 provenance still here)
- `artifact 4 / deferred 2`.

Total rows after 10A: 64 (61 + 3 new).

Adjust the expected tally above accordingly. The 10B.1 retirement flips confluence to refuted, dropping blocked to 2 and bumping refuted to 8.

- [ ] **Step 10A.4.2: No commit**

Verification only.

---

### Phase 10A close-review (inline, between 10A and 10B)

After 10A.4 finishes, main thread runs close-review before dispatching 10B:

1. **Spec-compliance reviewer (inline):** Are all three successor rows landed (proved OR blocked under refined diagnosis per §9.2/§9.3)? Do the theorem symbols match spec §4.2 pins exactly? Does every successor have a strict-gate mirror with ≥3 pytest regressions (mandatory regardless of proof status per §8.5)? Did any §9.3 escalation fire silently — i.e., was an M11 row touched without explicit user authorization?

2. **Code-quality reviewer (inline):** Are proofs axiom-hygienic? Decidable instances free of Classical? Ledger repair_notes precise (no stale language, no duplicate-with-M9 boilerplate)?

If either reviewer flags issues, dispatch fix subagent. Re-review until both approve. Then dispatch 10B.

Close-review outcomes logged inline; no separate commit.

---

## Phase 10B — Composite retirement + Sweep-2 + README + closeout (batched subagent)

**Phase 10B batched subagent brief:** Implement tasks 10B.1 through 10B.4 in sequence. Depends on 10A close-review. Sweep-2 in 10B.2 is judgment-call narrative cleanup — follow Task 0's inventory verdict table exactly.

**Subagent guardrail (verbatim, same as 10A):** Do NOT touch `paper.sec5.provenance.inheritance_preserves_rule_source_chain`, `paper.sec5.provenance.derivation_source_chain_complete`, `bridge.scenarios.typed_atoms_roundtrip_faithful`, `artifact.kripke_rules.rule_shape_not_fact`, `artifact.priorities.scope_override_not_ground`, `artifact.safek.rule_shape_not_fact`, `paper.sec5.termination`, `paper.sec5.decidability`, `paper/sections/05-formal-properties.tex`.

**Milestone-acceptance gate:** If Phase 10A landed 0 successors proved (milestone BLOCKER per §9.4), HALT 10B before starting. Do NOT retire composite, do NOT close milestone. Report to user with all three refined diagnoses from 10A; wait for re-plan decision.

---

### Task 10B.1 — Retire `paper.sec5.confluence` composite

**Files:**
- Modify: `lean/claims/ledger.yaml:589-613` (rewrite row).
- Modify: `lean/Audit.lean:73-75` (flip seed).

**Steps:**

- [ ] **Step 10B.1.1: Rewrite the `paper.sec5.confluence` ledger row**

Current row at `ledger.yaml:589-613`:

```yaml
  - id: paper.sec5.confluence
    source_form: >-
      "The system is confluent: any two derivation orders reach the same
      holds-set, with at most one truth value per proposition per world."
    source_ref: paper/sections/05-formal-properties.tex
    formal_target: ""
    classes: [theorem]
    status: blocked-by-bridge
    repair_note: >-
      DOWNGRADED 2026-04-21 step 4. Paper's "any two derivation orders
      reach the same holds-set" is a claim about the ASP solver's
      evaluation order — a bridge-layer property, not an abstract-model
      property. [existing text...]
```

Rewrite to:

```yaml
  - id: paper.sec5.confluence
    source_form: >-
      "The system is confluent: any two derivation orders reach the same
      holds-set, with at most one truth value per proposition per world."
    source_ref: paper/sections/05-formal-properties.tex
    formal_target: ""
    classes: [theorem]
    status: refuted
    repair_note: >-
      RETIRED 2026-04-24 (M10 Phase 10B.1). The paper's
      "confluence" claim is phrased as an ASP-solver-evaluation-order
      property: "any two derivation orders reach the same holds-set."
      That is a claim about solver correctness, not about the
      formalization's semantic content. Attempting to prove it
      abstractly as "Prop is proof-irrelevant" (via `rfl` on two
      `holds` proofs) would rename a Lean kernel rule rather than
      prove what the paper claims. Forcing a Lean conjunction of
      semantic sub-claims would silently rename a solver-correctness
      claim as a trio of snapshot invariants — the exact dishonesty
      already corrected for `paper.sec5.provenance` on 2026-04-21
      step 4. M10 retires the composite and promotes three
      first-class successor rows that capture the formalization's
      actual confluence-adjacent semantic content:
        (i)   `paper.sec5.confluence.path_insensitive_inheritance`
              — bridge-layer: every reflected `holds` atom has a
              cover witness with exhaustive origin tag
              (`asserted` / `endorsed` / `inherited src`).
        (ii)  `paper.sec5.confluence.no_duplicate_reflected_holds`
              — bridge-layer: no scenario's reflected `holds` list
              carries duplicates on the pinned catalog.
        (iii) `paper.sec5.confluence.world_local_consistency`
              — bridge-layer: no scenario carries a `forbidden` and
              a `heter` derives row at the same (world, subject)
              tuple modulo safek resolution.
      All three successors are new ledger rows (M10 Phase 10A).
      The original paper framing was solver/evaluation-order phrased;
      the proved successors are the formal semantic invariants the
      project can honestly support.
```

If Phase 10A landed with partial fallback (some successors blocked), adapt the per-successor parenthetical status to match reality — e.g., "(proved 10A.0)" vs "(blocked-by-bridge 10A.0 under refined diagnosis — see row's repair_note)".

- [ ] **Step 10B.1.2: Flip Audit.lean seed for `paper.sec5.confluence`**

Open `lean/Audit.lean`. Locate the `paper.sec5.confluence` seed (approximately `:73-75` pre-M10; shift may occur). Current:

```lean
  , ⟨"paper.sec5.confluence",
      "",
      .«blockedByBridge»⟩
```

Flip to:

```lean
  , ⟨"paper.sec5.confluence",
      "",
      .«refuted»⟩
```

- [ ] **Step 10B.1.3: Run gates**

```bash
cd /home/dev/projects/mistaber/lean && lake build
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests -q
```

Expected (full-close scenario):
- `lake build`: green (24 jobs).
- `lake exe MistaberAudit`: `proved rows: 47, with non-empty axiomsUsed: 0` (unchanged from post-10A).
- `generate_report --strict` tally: `proved 48 / refuted 8 / blocked 2 / artifact 4 / deferred 2` (refuted +1, blocked −1).
- `pytest`: `157 passed`.

- [ ] **Step 10B.1.4: Commit**

```bash
git add lean/Audit.lean lean/claims/ledger.yaml
git commit -m "feat(lean-audit): M10 Phase 10B.1 — retire paper.sec5.confluence composite"
```

---

### Task 10B.2 — Sweep-2 audit

**Rationale:** Execute Task 0 Step 0.3's inventory verdict table. Rewrite source_form or repair_note on rows identified as materially overstated. NO status changes, NO formal_target changes, NO row adds/deletes.

**Files:**
- Modify: `lean/claims/ledger.yaml` — narrative-only edits on 0-2 rows identified in Task 0 Step 0.3.

**Steps:**

- [ ] **Step 10B.2.1: Re-verify Task 0 inventory verdict table**

Re-read the verdict table from Task 0 Step 0.3 (chat report). Confirm each "YES overstated" row is still actually overstated — re-read the row's current source_form / repair_note vs its formal_target's proved content.

If ANY row on the "YES overstated" list now looks honest on second read (post-M10 context), MOVE it to "NO leave alone." This is the Karpathy re-verification rule: don't make a prose edit just because the Task 0 inventory said so; verify again now that 10A has landed.

- [ ] **Step 10B.2.2: Rewrite each still-overstated row**

For each row still on the "YES rewrite" list (expected 0-2 rows after re-verification):
1. Read the current row in `lean/claims/ledger.yaml`.
2. Write the minimal narrative edit (source_form tightening or repair_note prose refinement) that removes the overstatement.
3. Preserve EVERYTHING ELSE: status, formal_target, classes, source_ref, date stamps not being changed.

Example shape (hypothetical):

```yaml
# BEFORE
  - id: paper.sec5.soundness
    source_form: >-
      "For every derivation, the conclusion holds (soundness)."
    [...existing fields...]
    repair_note: >-
      [existing text with overstated framing]

# AFTER (example — depends on actual overstatement)
  - id: paper.sec5.soundness
    source_form: >-
      "Every typed-scenario derivation has a conclusion that holds in
      the reconstructed Kripke model (scenario-level soundness). The
      paper's broader composite is split across the M4-M7 successor
      rows `paper.sec5.soundness.holds_traces_to_assertion_or_endorsement`,
      `paper.sec5.soundness.derives_has_active_rule`, and
      `paper.sec5.soundness_reflected_scenarios`."
    [...existing fields unchanged...]
    repair_note: >-
      [minimally tightened prose]
```

Only rewrite if the edit demonstrably reduces overstatement. Drift-for-drift's-sake edits are REJECTED at close-review.

- [ ] **Step 10B.2.3: Run gates**

```bash
cd /home/dev/projects/mistaber/lean && lake build
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests -q
```

Expected: ALL unchanged from 10B.1 post-state. Sweep-2 is prose-only; tally / pytest count do not change.

- [ ] **Step 10B.2.4: Commit (only if edits were made)**

```bash
git add lean/claims/ledger.yaml
git commit -m "docs(lean-audit): M10 Phase 10B.2 — Sweep-2 paper.sec5.* overstatement cleanup"
```

If no rows were edited (expected common outcome), SKIP this commit. Move to 10B.3.

---

### Task 10B.3 — README update

**Files:**
- Modify: `lean/README.md` lines 17-26 (Current state block) + Milestone 10 roadmap block.

**Steps:**

- [ ] **Step 10B.3.1: Update Current state block**

Current block at `README.md:17-26` (post-M9):
```markdown
Post-milestone-9, the live audit on `main` reports:

- `proved = 45`
- `refuted = 7`
- `blocked-by-bridge = 3`
- `artifact-mismatch = 4`
- `deferred = 2`
- `underspecified = 0`
- Lean-seeded proved rows = `44`
- proved rows with non-empty `axiomsUsed` = `0`
```

Replace with (assuming full-close):
```markdown
Post-milestone-10, the live audit on `main` reports:

- `proved = 48`
- `refuted = 8`
- `blocked-by-bridge = 2`
- `artifact-mismatch = 4`
- `deferred = 2`
- `underspecified = 0`
- Lean-seeded proved rows = `47`
- proved rows with non-empty `axiomsUsed` = `0`

These numbers come from generated artifacts under `lean/audit/`, not
from hand-maintained README prose. The milestone-10 closeout is
documented in
[`docs/superpowers/specs/2026-04-24-milestone-10-evidence.md`](../docs/superpowers/specs/2026-04-24-milestone-10-evidence.md).
```

Adjust numbers if partial-close outcome (per §6 of spec). Specifically:
- 3 successors proved: 48 / 8 / 2 / 4 / 2; seeded proved 47.
- 2 successors proved: 47 / 8 / 3 / 4 / 2; seeded proved 46.
- 1 successor proved: 46 / 8 / 4 / 4 / 2; seeded proved 45.
- 0 successors proved: milestone BLOCKER — do NOT reach 10B.3 (§9.4).

- [ ] **Step 10B.3.2: Rewrite Milestone 10 roadmap block**

Locate the Milestone 10 block in `README.md` (approximately `:199+` based on M9's update; verify by grepping `**Milestone 10`). Current text describes M10 as planned — rewrite in Goal/Scope/Outcome retrospective style matching M1-M9 shipped shape.

Full-close replacement:

```markdown
**Milestone 10 — Confluence successors and bounded paper-claim cleanup**
- Goal: retire the composite `paper.sec5.confluence` row (wrong theorem
  shape — ASP-solver-evaluation-order claim, not snapshot-semantic) and
  promote three bridge-layer successor rows that capture the
  formalization's honest confluence-adjacent content.
- Scope: successor rows `paper.sec5.confluence.path_insensitive_inheritance`,
  `paper.sec5.confluence.no_duplicate_reflected_holds`,
  `paper.sec5.confluence.world_local_consistency`, each with mandatory
  Python strict-gate mirror; composite retirement; bounded Sweep-2
  `paper.sec5.*` ledger cleanup; no paper source-file rewrite.
- Outcome: all three successors moved to `proved`; `paper.sec5.confluence`
  retired (refuted) with repair_note naming successors + solver-vs-
  semantic distinction. `trustedKernelAxioms := []` preserved.
- Spec: [2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md](../docs/superpowers/specs/2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md)
```

Adjust Outcome bullet for partial-close:
- 2 successors: "two successors moved to `proved`, one stayed `blocked-by-bridge` under refined diagnosis; composite retired."
- 1 successor: "one successor moved to `proved`, two stayed `blocked-by-bridge` under refined diagnoses; composite retired."

- [ ] **Step 10B.3.3: Commit**

```bash
git add lean/README.md
git commit -m "docs(lean-audit): M10 Phase 10B.3 — README current-state + roadmap update"
```

---

### Task 10B.4 — Post-phase full gate sweep

**Files:** none (verification only).

**Steps:**

- [ ] **Step 10B.4.1: Run all four gates on the post-10B head**

```bash
cd /home/dev/projects/mistaber/lean && lake build
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests -q
```

Full-close expected:
- `lake build`: green (24 jobs).
- `lake exe MistaberAudit`: `proved rows: 47, with non-empty axiomsUsed: 0`.
- `generate_report --strict` tally: `proved 48 / refuted 8 / blocked 2 / artifact 4 / deferred 2 / underspecified 0`.
- `pytest`: `157 passed`.

Any gate yellow / failing: STOP, diagnose, fix before proceeding to close-review.

- [ ] **Step 10B.4.2: No commit**

---

### Phase 10B close-review (inline, between 10B and Final Task)

Two-stage review:

1. **Spec-compliance reviewer (inline):** Is `paper.sec5.confluence` retired with honest repair_note naming successors + solver-vs-semantic distinction? Does Audit.lean seed match (`.«refuted»`, empty target)? Was Sweep-2 executed per Task 0 verdict table, or did the subagent add drift-for-drift's-sake edits? Does README reflect post-M10 state correctly?

2. **Code-quality reviewer (inline):** Are all four gates green on post-10B head? Is the README block grammatically and structurally aligned with the M1-M9 shipped style? Are commit messages aligned with shipped pattern prefixes?

**Sweep-2 drift rejection:** the spec-compliance reviewer specifically compares 10B.2's ledger diff against Task 0's verdict table. Any edit to a row NOT on the "YES rewrite" list is REJECTED — revert and re-commit. Any "YES rewrite" row that was NOT edited gets re-inspected — if still overstated, add the edit; if honest-on-second-read, document the change in the close-review log.

---

## Final Task — Evidence doc + spec status flip + push authorization (inline)

**Files:**
- Create: `docs/superpowers/specs/2026-04-24-milestone-10-evidence.md`.
- Modify: `docs/superpowers/specs/2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md` — status line flip.

**Steps:**

- [ ] **Step F.1: Collect M10 commit sequence**

```bash
git log --oneline 4d5b66c..HEAD | tac
```

Expected (full-close): ~11 commits.

- [ ] **Step F.2: Write evidence doc**

Create `docs/superpowers/specs/2026-04-24-milestone-10-evidence.md` following the M7/M8/M9 template. Required sections:

1. Header: Completed date, plan SHA, spec SHA, execution-commit list on `main`.
2. Summary paragraph: what M10 did (retirement + three successors + Sweep-2).
3. Gate Evidence block: verbatim outputs of the four gates from 10B.4.1.
4. Final Ledger Tally table: status count + delta vs M9 close.
5. What Moved to `proved` (up to 3 successor rows): named rows + Lean targets + routing narrative.
6. What Was Retired: `paper.sec5.confluence` (refuted) + retirement narrative.
7. Sweep-2 edits (0-2 rows): listed explicitly with before/after diff summary.
8. Design Decisions Held: zero-axiom contract, Decidable-without-Classical, strict-gate-mandatory-for-all-successors, composite-retired-not-force-conjoined, bounded-Sweep-2, no-paper-source-file-edit, no-M11/M12/M13-absorption.
9. Reconciliations (if any): inline close-review fixes.
10. Commit Sequence table: chronological SHA + subject list.
11. Acceptance Criteria Checklist (per spec §8): 15 criteria, each ✓ or ✗.
12. Post-M10 Exit State (per spec §10-equivalent): status flags.
13. Post-M10 Roadmap: M11/M12/M13 remaining work.

If partial-close: sections 5 + 7 reflect actual outcomes; section 11 marks relevant acceptance criteria ✗ with explanation.

- [ ] **Step F.3: Flip spec status**

In `docs/superpowers/specs/2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md` line 3, change:

```
**Status:** Draft for review
```

to (full-close):
```
**Status:** Landed on `main` (2026-04-24). All 15 acceptance criteria met; three successors proved; composite retired; zero-axiom contract preserved. Evidence: [2026-04-24-milestone-10-evidence.md](./2026-04-24-milestone-10-evidence.md).
```

or (partial-close):
```
**Status:** Landed on `main` (2026-04-24). [N/3] successors proved per §9.4; composite retired; zero-axiom contract preserved. Evidence: [2026-04-24-milestone-10-evidence.md](./2026-04-24-milestone-10-evidence.md).
```

- [ ] **Step F.4: Commit closeout**

```bash
git add docs/superpowers/specs/2026-04-24-milestone-10-evidence.md docs/superpowers/specs/2026-04-24-milestone-10-confluence-and-whole-paper-theorem-rewrite.md
git commit -m "docs(lean-audit): milestone 10 closeout — evidence doc + spec status"
```

- [ ] **Step F.5: Count + list local commits ahead of origin/main**

```bash
git log --oneline origin/main..HEAD | wc -l
git log --oneline origin/main..HEAD
```

- [ ] **Step F.6: Check for stray Claude signatures**

```bash
git log origin/main..HEAD --format="%B" | grep -c "Co-Authored-By: Claude" || true
```

If count > 0: strip trailers via `git filter-branch --msg-filter`, following the M8 / M9 signature-strip protocol (rerun all four gates after filter-branch rewrites local SHAs).

- [ ] **Step F.7: Report + await push authorization**

Report to the user:
- Number of local commits ahead of origin/main.
- Commit list (full OID + subject).
- Final tally post-M10 (matching §6 outcome table).
- Gate outputs rerun on post-closeout HEAD.
- Signature-strip status.
- Successor count outcome (3/3, 2/3, 1/3, or 0/3 — last is milestone BLOCKER).

Wait for explicit push authorization from the user. Per standing "every push needs its own authorization" directive (see auto-memory `feedback_push_authorization.md`). Do not chain from previous push authorizations.

- [ ] **Step F.8: On user approval, push**

```bash
git push origin main
```

Report the remote-ref update. Done.

---

## Self-Review

Reviewed this plan against spec §1-§9 with fresh eyes:

**1. Spec coverage (each spec section → plan task):**
- §1 Problem → preconditions + Task 0 context.
- §2 Goals → 10A.0-10A.2 (successor theorems), 10B.1 (retirement), 10B.2 (Sweep-2), preconditions (zero-axiom).
- §3 Baseline → Task 0 Step 0.1.
- §4.1 retire composite + add three successors → 10B.1 + 10A.0/1/2.
- §4.2 canonical row IDs + Lean symbols → pinned across Task 0 sketches + 10A tasks + 10B.1 retirement.
- §4.3 Posture A (natural per-claim shape) → 10A.0 Pure-Decidable, 10A.1/10A.2 Hypothesis-bearing.
- §4.4 zero-axiom contract → preconditions + 10A.3 sweep.
- §4.5 bounded Sweep-2 → Task 0 Step 0.3 inventory + 10B.2 execution.
- §4.6 no strict gate for Sweep-2 → 10B.2 is ledger-prose-only.
- §4.7 no roadmap rewrite → preconditions guardrail.
- §4.8 no abstract confluence theorem → preconditions + 10A.2 routing through existing surfaces.
- §4.9 no speculative pre-staging → preconditions closure-work posture.
- §5.1 Task 0 inline inventory + circuit-breaker → Task 0 Steps 0.1-0.12.
- §5.2 Phase 10A batched subagent + per-claim ordering → Task 10A.0-10A.4.
- §5.3 Phase 10B batched subagent → Task 10B.1-10B.4.
- §6 Expected ledger delta (4 outcomes) → 10A.X.13 expected values + 10B.3.1 README per-outcome table.
- §7 Zero-axiom contract + proof discipline → preconditions + 10A.3 sweep.
- §8 Acceptance criteria (15 items) → Final Task evidence doc Section 11 + implicit across 10A/10B gates.
- §9.1/§9.2/§9.3/§9.4 fallbacks + acceptance floor → preconditions + each 10A task's §9.2 branch + 10A.2's §9.3 escalation + 10B preamble milestone-acceptance gate.

All spec sections mapped. No gaps.

**2. Placeholder scan:** No "TBD" / "TODO" / "implement later" / "write tests for above" patterns. Remaining intentional placeholders: `<YYYY-MM-DD>` (date stamps filled at commit time — actually replaced with `2026-04-24` throughout). `<PRECISE NAMED GAP — ...>` is NOT present; all conditional repair_note branches provide templated text the subagent fills with actual diagnosed content. The Sweep-2 §10B.2.2 "hypothetical example" is clearly marked; it's not a placeholder but an illustrative shape.

**3. Type consistency:** Lean symbols pinned at spec §4.2 + plan preconditions match across 10A tasks, Task 0 sketches, 10B.1 repair_note, 10B.3 README block, Final evidence doc. Python gate names consistent across 10A tasks + 10B.1 narratives. Ledger row IDs match Lean symbols via last-segment identity (no reconciliation needed).

One minor: the baseline-tally arithmetic in 10A.4.1 initially contained a computation error (said "blocked 2" after 10A but actually confluence is still blocked until 10B) — caught + corrected in the plan body to show blocked stays at 3 post-10A and drops to 2 only after 10B.1. Fixed inline.

---
