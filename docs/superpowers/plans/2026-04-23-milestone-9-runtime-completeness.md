# Milestone 9 Runtime Completeness and Solver Correspondence — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the runtime/grounded completeness gap remaining after M8 — prove `bridge.rules.activation_reachable_universal_converse` honestly by introducing a decidable, no-new-axiom runtime-boundary predicate `runtimeActivationCompletePinned` that bundles the clingo-completeness contract the current audit snapshot already witnesses, then compose it with the existing bridge family to promote `paper.sec5.completeness`. Preserve `trustedKernelAxioms := []`; never admit an `axiom` declaration; never silently weaken from universal to scenario/extensional form.

**Architecture:** Task 0 is an inline read-only runtime inventory + circuit-breaker check. Phase 9A introduces the pinned runtime-boundary predicate and its Decidable instance in `Bridge/Grounded.lean`, proves the universal converse by routing through existing M4/M7 identifiers, seed-time-discharges the hypothesis against the current snapshot, verifies zero axioms, and promotes the ledger row. Phase 9B composes 9A's universal converse with the existing four-row completeness-side bridge family to promote `paper.sec5.completeness`, rewrites stale repair_notes, and updates the README Current-state block + Milestone-Roadmap references. Final closeout is inline: evidence doc, spec status flip, push-authorization checkpoint.

**Tech Stack:** Lean 4 / Lake, Python 3.10, pytest, YAML ledger, deterministic JSON snapshot, `tools/lean_audit` extractor/report pipeline, pinned `clingo` engine (`clingo.Control(["--warn=none"])` at `mistaber/engine/engine.py:67`).

---

## Preconditions

- Work from a clean tree on `main` at or after `1cde0b2` (M8 closeout on `origin/main`).
- Do not push without explicit user authorization at the milestone-closeout checkpoint.
- Preserve `trustedKernelAxioms := []`; every new `proved` row must be axiom-free (empty `axiomsUsed`).
- **No new `axiom` declarations.** Per spec §4.3 + §7: `runtimeActivationCompletePinned s` MUST be introduced as a Lean-decidable `Prop` with a `Decidable` instance, discharged at seed-time via `decide` (or `decide %`) on the current snapshot. Any `axiom`-bearing route is rejected by both the `#print axioms` gate and the review flow.
- Never use `simp_all`, auto-generated `.mk.injEq`, or wildcard `| _ => ...` matches over payload-carrying inductives.
- Prefer direct `cases` / `rfl` / `subst` / `congrArg` / structural induction / `List.decidableBAll` + `List.decidableBEx` + `String.decEq` chains. Reference: `lean/Mistaber/Bridge/Grounded.lean:246-273` (scope lift helpers), `lean/Mistaber/Bridge/Grounded.lean:392-413` (`Decidable` via list predicates), `lean/Mistaber/Bridge/Kripke.lean:46-59` (axiom-hygiene convention block).
- Per spec §4.6 default: `runtimeActivationCompletePinned` is a Lean-side contract discharged on the pinned snapshot and introduces NO new Python strict gate. The conditional in §5B.3 only fires if Task 0 or 9A.0 discovers that the contract's obligations must be re-checked on every future snapshot (i.e., it is a genuine snapshot-side invariant, not a pure Lean-bundling device).
- Honest-split fallback always on. Per spec §9.2: if Phase 9A itself cannot close under the pinned boundary, OR if 9A closes but `paper.sec5.completeness` cannot compose honestly in 9B, keep the affected rows blocked under refined diagnosis, rewrite their repair_notes precisely, and stop + re-plan. Do not perform ad hoc proof surgery. Do not downgrade the universal statement to a scenario-only theorem.
- **M10/M11/M12 territory forbidden during this milestone.** Do NOT touch: `paper.sec5.confluence`, `paper.sec5.provenance.inheritance_preserves_rule_source_chain`, `paper.sec5.provenance.derivation_source_chain_complete`, `bridge.scenarios.typed_atoms_roundtrip_faithful`, `artifact.kripke_rules.rule_shape_not_fact`, `artifact.priorities.scope_override_not_ground`, `artifact.safek.rule_shape_not_fact`, `paper.sec5.termination`, `paper.sec5.decidability`. Each subagent brief must carry this guardrail verbatim. If spec §9.3 prerequisite-exception triggers (most likely on `bridge.scenarios.typed_atoms_roundtrip_faithful`), the implementer MUST halt for inline user authorization before any edit to an M11-owned row.
- Closure work posture per spec §4.8: no speculative pre-staging for M10/M11. Helper lemmas are allowed only when they directly serve one of the two in-scope rows. Push back on any task whose rationale starts "this helps M11 later" — that rationale is out of scope.

---

## Baseline on `main` (verify before Task 0)

- `cd lean && lake build` → `Build completed successfully (24 jobs).`
- `cd lean && lake exe MistaberAudit` → `proved rows: 42, with non-empty axiomsUsed: 0`
- `python3 -m tools.lean_audit.generate_report --strict` → `proved 43 / refuted 7 / blocked-by-bridge 5 / artifact-mismatch 4 / deferred 2 / underspecified 0`
- `python3 -m pytest tools/lean_audit/tests -q` → `143 passed`

If any of these numbers differ, **stop and surface the mismatch** before starting Task 0. Karpathy discipline: do not silently adapt.

---

## Reference Patterns (read before starting any Lean task)

- **Axiom-hygiene convention:** `lean/Mistaber/Bridge/Kripke.lean:46-59` (module docstring).
- **Decidable-by-list-predicate pattern (load-bearing for 9A.0):** `lean/Mistaber/Bridge/Grounded.lean:392-413` — `groundedAccessibleCoveredByEdges` + `edgesCoveredByGroundedAccessible` + `groundedEdgesAgree` with decidable instances via `List.decidableBAll` / `List.decidableBEx` / `inferInstance`.
- **Existing extensional direction (the theorem 9A.2 INVERTS):** `lean/Mistaber/Bridge/Grounded.lean:483-488` — `activation_reachable_extensional_completeness` is a one-liner composition `activeInWorldPointwise_implies_activeInWorld ∘ activeInWorldPointwise_rulesOfGrounded_backward`. The M9 universal converse goes the other way: `activeInWorld → activeInWorldPointwise` (discharged by the pinned predicate) → `activeInWorldPointwise → activeInWorldReflected` (via the existing `_forward` theorem).
- **The "reachable vs pointwise" gap (load-bearing concept):** `lean/Mistaber/Model/Rules.lean:52-71` — `activeInWorld` requires `reachable layer.graph w s.world`; `activeInWorldPointwise` requires `s.world = w` exactly. The universal converse closes the gap by asserting the clingo-grounded snapshot has already materialized every reachable-closed (r, w) as a pointwise atom.
- **`rulesOfGrounded` construction:** `lean/Mistaber/Bridge/Grounded.lean:198-206`. Scopes are in 1-to-1 correspondence with `s.grounded.activeInWorld` atoms; overrides likewise from `s.grounded.override_`. This 1-to-1 shape is what makes the pinned predicate decidable via finite list traversal.
- **`activeInWorldReflected` + its Decidable instance:** `lean/Mistaber/Bridge/Grounded.lean:214-239`. Shows the `List.decidableBEx` + `decidable_of_iff` pattern for reflected list-membership predicates — reuse directly in 9A.0.
- **Existing pointwise ↔ reflected bridges:** `lean/Mistaber/Bridge/Grounded.lean:321-346` (`activeInWorldPointwise_rulesOfGrounded_forward`) and `lean/Mistaber/Bridge/Grounded.lean:352-364` (`activeInWorldPointwise_rulesOfGrounded_backward`). 9A.2 routes through `_forward`.
- **Completeness-side bridge family (feeds 9B.1):** `lean/Mistaber/Bridge/Scenarios.lean:199-223` (`reflected_scenarios_completeness`, M7 Phase 7D.3), `lean/Mistaber/Bridge/Scenarios.lean:252-265` (`reflected_scenarios_completeness_abstract_implies_reflected`, M8 Phase 8B.2), plus `Mistaber.Bridge.reflected_implies_abstract` / `Mistaber.Bridge.abstract_implies_reflected` on `lean/Mistaber/Bridge/Kripke.lean`.
- **Pinned clingo invocation:** `mistaber/engine/engine.py:67` — `clingo.Control(["--warn=none"])` is the engine path. `mistaber/engine/engine.py:44-67` shows the `_build_control` method. This engine-side runtime is what M9 pins as the trusted runtime boundary. The four audit-side files (`tools/lean_audit/generate_report.py`, `extract_snapshot.py`, `scenario_ground.py`, `clingo_ground.py`) use `subprocess.run` for CLI shelling out; those are separate concerns from the engine boundary.
- **Ledger honest-split precedents:** M6 Phase A `bridge.kripke.holds.abstract_implies_reflected` blocked / `_ancestor` proved; M7 Phase 7D.2 `bridge.rules.activation_reachable_completeness` split from universal converse. 9A follows the M8 pattern: if the theorem composes cleanly against the pinned boundary, promote; otherwise §9.2 fallback.

---

## File Structure

### New / modified Lean files

- `lean/Mistaber/Bridge/Grounded.lean` — ADD `runtimeActivationCompletePinned` + Decidable instance + helper lemmas + `activation_reachable_universal_converse` theorem. All additions go at the END of the `namespace Mistaber.Bridge` block (after `activation_reachable_extensional_completeness`, before `end Mistaber.Bridge`). Keep existing theorems untouched (read-only cascade check at 9A.3).

- `lean/Mistaber/Bridge/Scenarios.lean` — ADD `paper_sec5_completeness` theorem at 9B.1 ONLY IF the composition through the existing four-row bridge family closes under the pinned boundary. Placement: at the END of `namespace Mistaber.Bridge` block. If composition does not close honestly, the file stays untouched and §9.2 fallback triggers.

- `lean/Audit.lean` — wire seed for `bridge.rules.activation_reachable_universal_converse` (current row at lines 149-151 with empty `formal_target` and status `blockedByBridge`) → populate `formal_target` with `Mistaber.Bridge.activation_reachable_universal_converse` and flip status to `.«proved»`. If 9B.1 lands, add seed for `paper.sec5.completeness` (new row targeting `Mistaber.Bridge.paper_sec5_completeness` with status `.«proved»`). If 9B.1 does not land, leave the `paper.sec5.completeness` seed slot empty (spec §9.2).

### Ledger

- `lean/claims/ledger.yaml` — on 9A close: row `bridge.rules.activation_reachable_universal_converse` at lines 1481-1502 flips `status: blocked-by-bridge → proved`, populates `formal_target: Mistaber.Bridge.activation_reachable_universal_converse`, rewrites `repair_note` to narrate the pinned-boundary discharge. On 9B close (if row promotes): row `paper.sec5.completeness` at lines 562-612 flips `status: blocked-by-bridge → proved`, populates `formal_target: Mistaber.Bridge.paper_sec5_completeness`, rewrites `repair_note` to remove stale runtime-gap language and name the routing through M7 Phase 7D.3 + M8 Phase 8B.2 + 9A universal converse. On 9B non-close (spec §9.2 fallback): row stays blocked, `repair_note` rewritten to name the precise post-9A residual blocker (most likely one of the M10 confluence-adjacent sub-claims currently noted in the repair_note at lines 606-609).

### Python — strict-gate mirror ONLY IF

Task 0 or 9A.0 determines that `runtimeActivationCompletePinned` is not pure Lean-side bundling but a genuine snapshot invariant that must be re-checked on every future snapshot. **Default: no new strict gate.** If the conditional triggers, add `_check_runtime_activation_complete_pinned` to `tools/lean_audit/generate_report.py` (mirror existing `_check_grounded_accessible_agrees_with_edges` — pattern at `tools/lean_audit/generate_report.py` following M7 Phase 7D.1), wire into the `--strict` pipeline, and add a pytest regression at `tools/lean_audit/tests/test_run_audit.py` or equivalent.

### Docs (inline, Final Task)

- `docs/superpowers/specs/2026-04-23-milestone-9-evidence.md` — NEW closeout evidence doc.
- `docs/superpowers/specs/2026-04-23-milestone-9-runtime-completeness.md` — status flip from `Draft for review` to `Landed on main (YYYY-MM-DD). All N acceptance criteria met; zero-axiom contract preserved.`
- `lean/README.md` — update "Current state" block at lines 17-26 to post-M9 numbers (currently stale post-M6). No rewrite of the Milestone-Roadmap block at lines 108+ unless 9B lands and §8.12 mandates it — in that case, update the "Milestone 9" retrospective block to note that `paper.sec5.completeness` is no longer blocked, matching the roadmap language used for shipped milestones (see the Milestone 1-6 prose style).

---

## Task 0 — Runtime inventory + solver-semantics boundary sketch + circuit-breaker (inline)

This is an inline read-only task. It shapes the rest of the plan and its output is reviewed before Phase 9A dispatches. If any circuit-breaker threshold is exceeded, halt and escalate to the user for inline replan.

### Task 0 Files

No file creation in Task 0; outputs are a narrative report in the chat + optional commit of a memo file if the inventory is non-trivial.

### Task 0 Steps

- [ ] **Step 0.1: Verify baseline numbers on current `main`**

Run (all four in one batch):

```bash
cd /home/dev/projects/mistaber/lean && lake build
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests -q
```

Expected verbatim:
- `lake build`: `Build completed successfully (24 jobs).`
- `lake exe MistaberAudit`: `proved rows: 42, with non-empty axiomsUsed: 0`
- `generate_report --strict` status tally: `proved 43 / refuted 7 / blocked-by-bridge 5 / artifact-mismatch 4 / deferred 2 / underspecified 0`
- `pytest`: `143 passed`

If any number differs, **STOP** and surface the discrepancy. Do not proceed to 0.2.

- [ ] **Step 0.2: Run the five prescribed inventory greps (spec §5.1)**

Run all five in parallel:

```bash
grep -rn "analyze(\|clingo\.Control" mistaber/engine mistaber/cli --include='*.py'
grep -rn "subprocess.run" tools/lean_audit --include='*.py'
grep -rn "active_in_world\|accessible\|scope\|override\|holds\|holds_via" mistaber/ontology tools/lean_audit --include='*.lp' --include='*.py'
grep -rn "activation_reachable_universal_converse\|paper\.sec5\.completeness" lean/ --include='*.lean'
grep -rn "id: \(paper\.sec5\.completeness\|bridge\.rules\.activation_reachable_universal_converse\)" lean/claims/ledger.yaml
```

Record verbatim output. Expected key hits (for sanity-check against drift):
- Grep 1: `mistaber/engine/engine.py:67` (`clingo.Control(["--warn=none"])`), plus any `.analyze(` call sites in `engine.py` / `cli/main.py`.
- Grep 2: 4 files — `generate_report.py`, `extract_snapshot.py`, `scenario_ground.py`, `clingo_ground.py`.
- Grep 4: `lean/Audit.lean:149` (universal-converse seed, currently empty `formal_target`), `lean/Mistaber/Bridge/Grounded.lean:458` / `:479` (doc references inside `activation_reachable_extensional_completeness`), `lean/claims/ledger.yaml` row-body references.
- Grep 5: `lean/claims/ledger.yaml:562` (`paper.sec5.completeness`), `lean/claims/ledger.yaml:1481` (universal converse).

- [ ] **Step 0.3: Document the pinned runtime contract**

In the chat report, enumerate:
1. **Engine path:** `mistaber/engine/engine.py` → `MistaberEngine.analyze(scenario, world, policy)` → `_build_control` → `clingo.Control(["--warn=none"])`. CLI wrapper at `mistaber/cli/main.py analyze`.
2. **`clingo` invocation flags:** `["--warn=none"]` (single flag, default stable-model semantics).
3. **`clingo` version:** run `python3 -c "import clingo; print(clingo.__version__)"` and record the exact version string. This version is the trusted-runtime-boundary version.
4. **Loaded file set for grounding:** enumerate files added via `ctl.load(...)` / `ctl.add(...)` in `_build_control` (sketch from `mistaber/engine/engine.py` body); document whether the load order is deterministic.
5. **Extractor surface:** `tools/lean_audit/clingo_ground.py` + `scenario_ground.py` + `extract_snapshot.py` — which one(s) emit the atoms that end up in `s.grounded.activeInWorld` and `s.grounded.override_`? (This is what `rulesOfGrounded s` lifts; it is the load-bearing channel for 9A.)
6. **Compatibility shims semantically relevant:** grep for any normalization of atom names / world names in `tools/lean_audit/*.py` that could affect what ends up in the snapshot (e.g. `.hll → .lp` compilation artifacts, XClingo stripping).

- [ ] **Step 0.4: Sketch the pinned-predicate shape**

In the chat report, propose the shape of `runtimeActivationCompletePinned s`. The concrete shape is decided by the 9A.0 subagent, but Task 0 must identify WHICH of the following plausible shapes is load-bearing for the 9A.2 theorem:

**Shape A (pointwise closure on the reflected grounded layer):**
```
def runtimeActivationCompletePinned (s : Snapshot) : Prop :=
  ∀ r w,
    RuleLayer.activeInWorld (rulesOfGrounded s) r w →
    RuleLayer.activeInWorldPointwise (rulesOfGrounded s) r w
```
Pro: exactly fills the gap between existing `activeInWorld` and `activeInWorldPointwise`. Con: decidability requires universal quantification over `RuleId × World`, which is not directly finite without reducing to the `s.grounded.activeInWorld` list.

**Shape B (reachable closure materialized on grounded atoms):**
```
def runtimeActivationCompletePinned (s : Snapshot) : Prop :=
  ∀ a ∈ s.grounded.activeInWorld, ∀ w' : World,
    WorldGraph.reachable (ofSnapshot s) w' ⟨a.world⟩ →
    ∃ a' ∈ s.grounded.activeInWorld, a'.rule = a.rule ∧ a'.world = w'.name
```
Pro: quantifies over finite list + finite reachability graph; decidable directly if `WorldGraph.reachable` is decidable (M3 theorem — verify).

**Shape C (scope-level contract on `rulesOfGrounded s`):**
```
def runtimeActivationCompletePinned (s : Snapshot) : Prop :=
  ∀ sc ∈ (rulesOfGrounded s).scopes, ∀ w : World,
    WorldGraph.reachable (rulesOfGrounded s).graph w sc.world →
    ∃ sc' ∈ (rulesOfGrounded s).scopes, sc'.rule = sc.rule ∧ sc'.world = w
```
Pro: stays entirely inside `RuleLayer` vocabulary; closes the `activeInWorld`-to-`activeInWorldPointwise` step directly. Con: needs the decidability of `reachable` on a finite graph.

The Task 0 output identifies which shape (or a near-variant) the 9A.0 subagent should try FIRST. The subagent may deviate if implementation reveals a cleaner form; divergence must be documented in the 9A close-review. Karpathy discipline: if reality rejects the chosen shape, surface that as a diagnosis, do not silently retarget.

- [ ] **Step 0.5: Verify the six routed Lean identifiers still exist at the named file paths**

Run (verification grep):

```bash
grep -En "^(theorem|def|lemma|instance) (grounded_accessible_agrees_with_edges|grounded_active_member_iff|activeInWorldReflected|activeInWorldPointwise_rulesOfGrounded_forward|activeInWorldPointwise_rulesOfGrounded_backward|activeInWorldPointwise_implies_activeInWorld)\b" lean/Mistaber/Bridge/Grounded.lean lean/Mistaber/Model/Rules.lean
```

Expected: 6 matches, one per identifier, at:
- `Model/Rules.lean:77` → `activeInWorldPointwise_implies_activeInWorld`
- `Bridge/Grounded.lean:125` → `grounded_active_member_iff`
- `Bridge/Grounded.lean:214` → `activeInWorldReflected` (def, not theorem)
- `Bridge/Grounded.lean:321` → `activeInWorldPointwise_rulesOfGrounded_forward`
- `Bridge/Grounded.lean:352` → `activeInWorldPointwise_rulesOfGrounded_backward`
- `Bridge/Grounded.lean:435` → `grounded_accessible_agrees_with_edges`

If any identifier fails to resolve, **STOP** — the spec §4.5 routing needs correction before Phase 9A can dispatch.

- [ ] **Step 0.6: Enumerate the expected 9A cascade surface for the circuit-breaker**

Count the files that 9A is expected to modify with non-trivial semantic edits. The three baseline expected additions:
- `lean/Mistaber/Bridge/Grounded.lean` — new predicate + instance + helpers + theorem (ADDITIONS ONLY, no existing-theorem edits).
- `lean/Audit.lean` — one seed line flip (trivial per the circuit-breaker's own "behavior-changing" clause — seed wiring doesn't count).
- `lean/claims/ledger.yaml` — two row updates (status flip + repair_note rewrite on the universal converse row; separately, the 9B paper-completeness repair_note rewrite is part of 9B, not 9A).

Expected 9A non-trivial count: **1** (Grounded.lean). Well under the spec §5.1 threshold of `>3 modules requiring non-trivial semantic edits, or simultaneous non-trivial edits across both runtime engine code and more than 2 audit/extractor modules.`

- [ ] **Step 0.7: Circuit-breaker check**

Apply the measurable criteria from spec §5.1:
- "non-trivial" means any of: (a) ≥1 new helper definition, (b) ≥1 signature change on an existing public symbol, (c) ≥1 behavior-changing edit to `mistaber/engine/engine.py` or an audit/extractor module.
- Split if **either** `>3 modules requiring non-trivial semantic edits` **OR** `simultaneous non-trivial edits across both runtime engine code and more than 2 audit/extractor modules`.

Expected baseline: 9A touches 1 module (`Bridge/Grounded.lean`) with new helpers + predicate + theorem. 9B touches at most 1 more Lean module (`Bridge/Scenarios.lean`) plus the ledger + README. Total non-trivial modules across M9: **≤2**. Circuit-breaker PASSES by default.

If Task 0 has identified engine-side or extractor-side runtime bugs requiring semantic fixes, the non-trivial count rises. If the circuit-breaker TRIPS:
1. Halt plan execution.
2. Report the non-trivial file list to the user inline.
3. Propose a phase split (e.g., 9A.pre to fix the runtime bug before the theorem work begins, 9A proper to do the theorem, 9B for paper completeness).
4. Wait for user approval before re-dispatching subagents.

- [ ] **Step 0.8: Decide the strict-gate question (spec §4.6 conditional)**

Default decision: `runtimeActivationCompletePinned s` is a Lean-side bundling device discharged at seed time via `decide`. **NO new Python strict gate.** No mirror in `generate_report.py`, no new pytest.

Trigger to override the default: Task 0 discovers that the predicate's obligations would need to be re-checked on every future snapshot extracted by `tools/lean_audit/extract_snapshot.py` to preserve the proved status (i.e., the predicate is NOT auto-discharged by the current snapshot's atom set + engine). In that case, the strict-gate mirror pattern applies (M7 Phase 7D.1 / M6 Task 11).

Record the decision in the Task 0 output. The default expectation is NO strict gate; if the decision is YES, the 9A.0 subagent brief MUST include the strict-gate task at 9A.0.5 (new step).

- [ ] **Step 0.9: Write the Task 0 memo and commit (optional)**

If the inventory was non-trivial (e.g., the circuit-breaker fired, or Task 0 identified a runtime semantics mismatch), write a short memo at `.m9-task-0-memo.md` (local to the worktree, not committed to main) capturing the pinned-contract details, the decidability shape choice, and the strict-gate decision. Skip the commit if the inventory revealed nothing surprising; the chat-report content is sufficient.

- [ ] **Step 0.10: Close-review gate**

Present to the user:
- the inventory results + verbatim grep output,
- the pinned-runtime-contract narrative,
- the predicate-shape recommendation,
- the circuit-breaker verdict (default: PASS),
- the strict-gate decision (default: no new gate),
- the Phase 9A + 9B plan confirmation (no inline rewrites).

User either approves to dispatch Phase 9A subagent, or flags an issue and Task 0 reconvenes.

---

## Phase 9A — Universal converse + decidable pinned predicate (batched subagent)

**Phase 9A batched subagent brief:** Implement tasks 9A.0 through 9A.4 in order in a single dispatch. Complete each task's success criteria before moving to the next. No speculative work beyond the named tasks. Tasks 9A.0 through 9A.2 are load-bearing; 9A.3 and 9A.4 are hygiene / wiring. Surface any plan-vs-reality mismatch (e.g. if the chosen predicate shape doesn't close the theorem; if `#print axioms` reveals a non-empty dependency; if the circuit-breaker trips mid-phase) BEFORE continuing with speculative workarounds.

**Subagent guardrail (verbatim):** Do NOT touch `paper.sec5.confluence`, provenance rows, `bridge.scenarios.typed_atoms_roundtrip_faithful`, `artifact.kripke_rules.rule_shape_not_fact`, `artifact.priorities.scope_override_not_ground`, `artifact.safek.rule_shape_not_fact`, `paper.sec5.termination`, `paper.sec5.decidability`. These are M10/M11/M12 territory. Do NOT touch `paper.sec5.completeness` — that is Phase 9B.

---

### Task 9A.0 — Define `runtimeActivationCompletePinned` + Decidable instance

**Rationale:** Establish the decidable runtime-boundary predicate the universal converse will consume. The predicate must be:
1. Decidable in Lean via a typeclass instance (no `Classical.dec*`, no kernel axiom).
2. Dischargeable at seed time on the current snapshot via `decide` or a `by decide`-equivalent tactic.
3. Load-bearing for the gap between `RuleLayer.activeInWorld` and `RuleLayer.activeInWorldPointwise` on `rulesOfGrounded s`.

**Files:**
- Modify: `lean/Mistaber/Bridge/Grounded.lean` — ADD definition + instance after `activation_reachable_extensional_completeness` (around line 490, before `end Mistaber.Bridge`).

**Target theorem identifiers to consume/emit:**
- Consumes: `rulesOfGrounded s`, `RuleLayer.activeInWorld`, `RuleLayer.activeInWorldPointwise` (see Task 0 Step 0.5 for file:line refs).
- Emits: `runtimeActivationCompletePinned : Snapshot → Prop` (new def), `Decidable (runtimeActivationCompletePinned s)` (new instance).

**Steps:**

- [ ] **Step 9A.0.1: Pick the predicate shape identified in Task 0 Step 0.4**

Start with the shape Task 0 recommended (Shape A, B, or C). If Task 0 was ambiguous, start with Shape B (reachable closure materialized on grounded atoms) because it directly tracks the clingo-completeness claim and composes with the existing `WorldGraph.reachable` decidable instance (M3).

State the definition explicitly in the chat before writing code. Karpathy: state assumptions.

- [ ] **Step 9A.0.2: Write the definition**

Open `lean/Mistaber/Bridge/Grounded.lean`. Immediately before `end Mistaber.Bridge` (currently at line 490), add the section block:

```
/-!
### M9 Phase 9A — runtime completeness / solver correspondence

Pinned runtime-boundary predicate for the clingo-completeness converse to
`activation_reachable_extensional_completeness`. Discharged on the current
snapshot at seed time via a `Decidable` instance — NO new axiom.
-/
```

Then add the definition. Exact shape to be decided by the subagent based on Task 0's recommendation; example (Shape B):

```lean
/-- The clingo-completeness contract: every reachable-closed (rule, world)
pair on the grounded layer already has a pointwise atom in
`s.grounded.activeInWorld`. Universal-converse side of the clingo
stratified-fixpoint correspondence.

Decidable because all quantifiers are bounded by finite lists
(`s.grounded.activeInWorld`) and by `WorldGraph.reachable`'s finite-graph
decidability. Discharged at seed time on the pinned snapshot. -/
def runtimeActivationCompletePinned (s : Snapshot) : Prop := ...
```

- [ ] **Step 9A.0.3: Write the Decidable instance**

Decidability must be constructed WITHOUT `Classical.dec*` and WITHOUT `propext`-dragging tactics. Use the `List.decidableBAll` / `List.decidableBEx` / `decidable_of_iff` pattern as in `activeInWorldReflected`'s instance at `Bridge/Grounded.lean:221-239`.

If the predicate depends on `WorldGraph.reachable` decidability (likely for Shape B / Shape C): confirm that `Decidable (WorldGraph.reachable g w1 w2)` is either (a) already available from M3's bridge, or (b) constructible via finite-graph BFS. If (b), write that instance first as a helper in the same file. No new axioms; all termination arguments must go through a structural-recursion or well-founded-recursion argument already in the codebase.

- [ ] **Step 9A.0.4: Verify `lake build` passes with only the def + instance added**

Run:
```bash
cd /home/dev/projects/mistaber/lean && lake build
```
Expected: `Build completed successfully (24 jobs).`

If it fails, the def + instance are broken. Fix before moving on. Do NOT mask type errors with `sorry` or `decide` fallthroughs.

- [ ] **Step 9A.0.5: Verify the Decidable instance itself does not admit axioms**

Run a temporary inspection (inside the file or via a scratch theorem):
```lean
example (s : Snapshot) : Decidable (runtimeActivationCompletePinned s) :=
  inferInstance
#print axioms @runtimeActivationCompletePinned
```

Expected: `'runtimeActivationCompletePinned' does not depend on any axioms`.

Remove the `#print axioms` line from the final committed file — it was a check, not content. The real axiom-free verification happens in 9A.3 against the `activation_reachable_universal_converse` theorem.

- [ ] **Step 9A.0.6: Commit**

```bash
git add lean/Mistaber/Bridge/Grounded.lean
git commit -m "feat(lean-audit): M9 Phase 9A.0 — runtimeActivationCompletePinned decidable predicate"
```

---

### Task 9A.1 — Helper lemmas bridging pinned predicate to `activeInWorld → activeInWorldPointwise`

**Rationale:** The universal converse in 9A.2 needs a one-step lemma: "under `runtimeActivationCompletePinned s`, any `RuleLayer.activeInWorld (rulesOfGrounded s) r w` witness yields a `RuleLayer.activeInWorldPointwise (rulesOfGrounded s) r w` witness." This lemma is the only new semantic content in 9A (beyond the predicate definition itself); the rest is composition of existing theorems.

**Files:**
- Modify: `lean/Mistaber/Bridge/Grounded.lean` — ADD helper lemma(s) between the `runtimeActivationCompletePinned` block (from 9A.0) and where 9A.2 will add the converse theorem.

**Target identifiers:**
- Consumes: `rulesOfGrounded`, `RuleLayer.activeInWorld`, `RuleLayer.activeInWorldPointwise`, `runtimeActivationCompletePinned` (from 9A.0).
- Emits: helper lemma(s) like `runtime_pinned_activeInWorld_to_pointwise` (name at implementer's discretion; prefix with `runtime_pinned_` for grep-ability).

**Steps:**

- [ ] **Step 9A.1.1: State the helper lemma**

In chat, write the exact statement shape you'll prove. Example (assuming Shape B for the predicate):

```lean
lemma runtime_pinned_activeInWorld_to_pointwise
    {s : Snapshot} (hPinned : runtimeActivationCompletePinned s)
    {r : RuleId} {w : World}
    (h : RuleLayer.activeInWorld (rulesOfGrounded s) r w) :
    RuleLayer.activeInWorldPointwise (rulesOfGrounded s) r w
```

The conclusion explicitly goes through `rulesOfGrounded s` (not an abstract `layer`) because `runtimeActivationCompletePinned` is only stated for the grounded layer.

- [ ] **Step 9A.1.2: Unfold `activeInWorld` hypothesis; extract scope + reachable witness**

The hypothesis `h` gives:
- `∃ s' : Scope, s' ∈ (rulesOfGrounded s).scopes ∧ s'.rule = r ∧ WorldGraph.reachable (rulesOfGrounded s).graph w s'.world`
- `¬ (∃ o : Override, o ∈ (rulesOfGrounded s).overrides ∧ o.loser = r ∧ o.world = w)`

Destructure to get the scope entry `s'`, its membership, and the reachable chain from `w` to `s'.world`.

- [ ] **Step 9A.1.3: Use `rulesOfGrounded`'s 1-to-1 construction to pull a grounded atom**

Since `(rulesOfGrounded s).scopes = s.grounded.activeInWorld.map (...)`, membership of `s'` there gives a pre-image atom `a ∈ s.grounded.activeInWorld` with `a.rule = r.name` and `a.world = s'.world.name` (cf. existing `scope_mem_of_mapped` at `Bridge/Grounded.lean:246-259`).

- [ ] **Step 9A.1.4: Invoke `runtimeActivationCompletePinned` to close the reachable gap**

Now the hypothesis fires: `a ∈ s.grounded.activeInWorld` + `reachable ... w a.world` (obtained via the `s'.world` identification) yields (per Shape B) a pointwise witness `a' ∈ s.grounded.activeInWorld` with `a'.rule = a.rule = r.name` and `a'.world = w.name`.

- [ ] **Step 9A.1.5: Construct the `activeInWorldPointwise` conclusion**

Lift `a'` back to a scope entry via `scope_mapped_of_mem` (at `Bridge/Grounded.lean:263-273`), obtaining a scope `⟨⟨a'.rule⟩, ⟨a'.world⟩⟩` in `(rulesOfGrounded s).scopes`. Identify `⟨a'.rule⟩ = r` and `⟨a'.world⟩ = w` via the `r.name = a'.rule` and `w.name = a'.world` equalities. Carry through the no-override clause from `h`'s second conjunct (it is definitionally the same clause for both `activeInWorld` and `activeInWorldPointwise`, both stated on `(rulesOfGrounded s).overrides`).

- [ ] **Step 9A.1.6: Verify lake build passes**

```bash
cd /home/dev/projects/mistaber/lean && lake build
```
Expected: `Build completed successfully (24 jobs).`

If the composition does not close (e.g., Task 0's predicate shape is subtly wrong for this step): **STOP** and surface the mismatch. Do not introduce auxiliary axioms or classical logic. Report to the user what the gap is and propose an adjusted shape. This is the spec §9.2 fallback trigger for 9A — if no adjusted shape closes the lemma, the milestone stays blocked.

- [ ] **Step 9A.1.7: Verify the helper lemma is axiom-free**

Temporary inspection:
```lean
#print axioms @runtime_pinned_activeInWorld_to_pointwise
```
Expected: `... does not depend on any axioms`.

Remove the `#print axioms` line before commit.

- [ ] **Step 9A.1.8: Commit**

```bash
git add lean/Mistaber/Bridge/Grounded.lean
git commit -m "feat(lean-audit): M9 Phase 9A.1 — reachable-to-pointwise helper under pinned runtime predicate"
```

---

### Task 9A.2 — Theorem `activation_reachable_universal_converse`

**Rationale:** Compose 9A.1's helper with the existing `activeInWorldPointwise_rulesOfGrounded_forward` (at `Bridge/Grounded.lean:321-346`, spec §4.5 identifier) to close the universal converse exactly at the shape pinned in spec §5.2.

**Files:**
- Modify: `lean/Mistaber/Bridge/Grounded.lean` — ADD the theorem after 9A.1's helper, before `end Mistaber.Bridge`.

**Pinned statement shape (from spec §5.2):**

```lean
theorem activation_reachable_universal_converse
    (s : Snapshot)
    (hRuntime : runtimeActivationCompletePinned s)
    {r : RuleId} {w : World}
    (h : RuleLayer.activeInWorld (rulesOfGrounded s) r w) :
    activeInWorldReflected s r w
```

**Routing through the six existing identifiers (spec §4.5):**
- `rulesOfGrounded` (def at `Bridge/Grounded.lean:198`): structure of the grounded rule layer; referenced through `h`'s type.
- `activeInWorld` / `activeInWorldPointwise` (def at `Model/Rules.lean:52` / `:68`): hypothesis + intermediate conclusion.
- `runtime_pinned_activeInWorld_to_pointwise` (from 9A.1): hypothesis → pointwise.
- `activeInWorldPointwise_rulesOfGrounded_forward` (theorem at `Bridge/Grounded.lean:321`): pointwise → reflected.
- `activeInWorldReflected` (def at `Bridge/Grounded.lean:214`): conclusion.

Note: `grounded_accessible_agrees_with_edges` and `grounded_active_member_iff` are NOT directly in this composition — they belong to the decidable-snapshot-channel-agreement surface that 9A.0 consumes transitively via `rulesOfGrounded`'s 1-to-1 construction. If 9A.1 ends up needing a direct citation to either, add it in 9A.1 (not 9A.2).

`activeInWorldPointwise_implies_activeInWorld` (at `Model/Rules.lean:77`) is the REVERSE direction to 9A.2 — the forward direction of `pointwise → activeInWorld` that the extensional completeness theorem uses. It is NOT in 9A.2's composition path. It is named in spec §4.5 because M7's extensional completeness depends on it, which 9A.2 does not regress.

**Steps:**

- [ ] **Step 9A.2.1: State the theorem**

Paste the pinned statement shape above into `lean/Mistaber/Bridge/Grounded.lean`, placed after 9A.1's helper. The symbol name MUST be `activation_reachable_universal_converse` (matches the ledger row fragment per spec §5.2; avoids seed/row reconciliation).

- [ ] **Step 9A.2.2: Write the proof body as a one-to-three-line composition**

The proof should be short — ideally one line, at most three:

```lean
theorem activation_reachable_universal_converse
    (s : Snapshot)
    (hRuntime : runtimeActivationCompletePinned s)
    {r : RuleId} {w : World}
    (h : RuleLayer.activeInWorld (rulesOfGrounded s) r w) :
    activeInWorldReflected s r w :=
  activeInWorldPointwise_rulesOfGrounded_forward s r w
    (runtime_pinned_activeInWorld_to_pointwise hRuntime h)
```

If the composition doesn't typecheck, diagnose BEFORE adding scaffolding:
- arity/argument order of `activeInWorldPointwise_rulesOfGrounded_forward` at its declaration site;
- exactly which variables `_forward` takes as explicit vs implicit.

Karpathy: no speculative generalization. If the composition fails, narrow the diagnosis.

- [ ] **Step 9A.2.3: Verify `lake build` passes**

```bash
cd /home/dev/projects/mistaber/lean && lake build
```
Expected: `Build completed successfully (24 jobs).`

- [ ] **Step 9A.2.4: Verify the theorem is axiom-free via `#print axioms`**

Add temporarily at the top of Bridge/Grounded.lean's last section:
```lean
#print axioms @activation_reachable_universal_converse
```

Run:
```bash
cd /home/dev/projects/mistaber/lean && lake build 2>&1 | grep -E "(activation_reachable_universal_converse|axiom)"
```

Expected: `'Mistaber.Bridge.activation_reachable_universal_converse' does not depend on any axioms`.

If the output shows ANY axiom (including `propext`, `Classical.choice`, `Quot.sound`): **STOP**. Remove the offending proof tactic (likely `simp_all`, `decide` on a non-decidable predicate, or a `Classical.dec*` instance imported transitively). Re-diagnose. Do not commit with non-empty axioms.

Remove the `#print axioms` line before commit.

- [ ] **Step 9A.2.5: Commit**

```bash
git add lean/Mistaber/Bridge/Grounded.lean
git commit -m "feat(lean-audit): M9 Phase 9A.2 — activation_reachable_universal_converse theorem"
```

---

### Task 9A.3 — Zero-axiom regression sweep

**Rationale:** Every prior-milestone proved row must still be axiom-free after the 9A additions. Since 9A only ADDS new declarations (no edits to existing `Bridge/Grounded.lean` theorems), the regression is structural — but verify explicitly to catch any accidental import or instance-resolution leak. Eleven M5–M8 representative theorems (per M8 evidence block pattern).

**Files:**
- Modify: none (read-only verification).

**Steps:**

- [ ] **Step 9A.3.1: Run `lake exe MistaberAudit` and confirm baseline**

```bash
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
```
Expected (PRE-SEED WIRING — seed for universal converse is still empty):
`proved rows: 42, with non-empty axiomsUsed: 0`

Note: the new theorem exists in the codebase but has no seed in `Audit.lean` yet; it will not appear in the `proved rows` count until 9A.4.

- [ ] **Step 9A.3.2: Regression-sweep 11 representative proved theorems via `#print axioms`**

Add a temporary scratch file `lean/_m9_axiom_sweep.lean` (or append to an existing scratch area; delete before commit):

```lean
import Mistaber

#print axioms @Mistaber.Bridge.paper_derives_has_active_rule
#print axioms @Mistaber.Bridge.reflected_scenarios_soundness
#print axioms @Mistaber.Bridge.reflected_scenarios_completeness
#print axioms @Mistaber.Bridge.reflected_scenarios_completeness_abstract_implies_reflected
#print axioms @Mistaber.Bridge.abstract_implies_reflected
#print axioms @Mistaber.Bridge.abstract_implies_reflected_ancestor
#print axioms @Mistaber.Bridge.reflected_implies_abstract
#print axioms @Mistaber.Bridge.activation_reachable_extensional_completeness
#print axioms @Mistaber.Bridge.activeInWorldPointwise_rulesOfGrounded_forward
#print axioms @Mistaber.Bridge.activeInWorldPointwise_rulesOfGrounded_backward
#print axioms @Mistaber.Bridge.grounded_accessible_agrees_with_edges
#print axioms @Mistaber.Bridge.activation_reachable_universal_converse
```

Run:
```bash
cd /home/dev/projects/mistaber/lean && lake build 2>&1 | grep -E "(does not depend|axioms)"
```

Expected: each theorem reports `... does not depend on any axioms`.

If ANY theorem reports a non-empty axiom dependency: **STOP**. Diagnose the regression. The most likely culprit is a transitive import pulling `Classical.dec*` via the new Decidable instance in 9A.0 — in that case, 9A.0's decidability construction needs to be redone without `Classical`. Do not proceed to 9A.4 until the sweep is clean.

- [ ] **Step 9A.3.3: Delete the scratch sweep file**

```bash
rm /home/dev/projects/mistaber/lean/_m9_axiom_sweep.lean
```

- [ ] **Step 9A.3.4: Confirm `lake build` still green after sweep removal**

```bash
cd /home/dev/projects/mistaber/lean && lake build
```
Expected: `Build completed successfully (24 jobs).`

- [ ] **Step 9A.3.5: No commit for this task**

9A.3 is a read-only regression check. The scratch file was transient. If the sweep passed, move to 9A.4. If it failed, fix 9A.0 / 9A.1 / 9A.2 before proceeding — the commits may be amended (keeping 3 commits for 9A) or a follow-up fix commit added (ending up with 4+ commits for 9A). Implementer's call.

---

### Task 9A.4 — Audit.lean seed wiring + ledger row promotion + strict-mode green

**Rationale:** Flip the universal-converse seed from blocked to proved, update the ledger row accordingly, and confirm the consolidator sees the promotion under strict mode.

**Files:**
- Modify: `lean/Audit.lean:149-151` — flip the seed.
- Modify: `lean/claims/ledger.yaml:1481-1502` — flip the row.

**Steps:**

- [ ] **Step 9A.4.1: Update `lean/Audit.lean:149-151`**

Current:
```lean
  , ⟨"bridge.rules.activation_reachable_universal_converse",
      "",
      .«blockedByBridge»⟩
```

Edit to:
```lean
  , ⟨"bridge.rules.activation_reachable_universal_converse",
      "Mistaber.Bridge.activation_reachable_universal_converse",
      .«proved»⟩
```

- [ ] **Step 9A.4.2: Update `lean/claims/ledger.yaml:1481-1502`**

Locate the row:
```yaml
  - id: bridge.rules.activation_reachable_universal_converse
    source_form: >-
      "For every abstract `RuleLayer.activeInWorld (rulesOfGrounded s)
      r w` witness (in particular, those through a non-trivial
      `reachable` chain), the clingo-grounded `active_in_world(r, w)`
      atom is present in `s.grounded.activeInWorld`."
    source_ref: mistaber/ontology/engine/priorities.lp
    formal_target: ""
    classes: [bridge-obligation]
    status: blocked-by-bridge
    repair_note: >-
      ADDED 2026-04-22 (M7 Phase 7D.2 split sibling). [existing text...]
```

Edit to:
```yaml
  - id: bridge.rules.activation_reachable_universal_converse
    source_form: >-
      "For every abstract `RuleLayer.activeInWorld (rulesOfGrounded s)
      r w` witness (in particular, those through a non-trivial
      `reachable` chain), the clingo-grounded `active_in_world(r, w)`
      atom is present in `s.grounded.activeInWorld`."
    source_ref: mistaber/ontology/engine/priorities.lp
    formal_target: Mistaber.Bridge.activation_reachable_universal_converse
    classes: [bridge-obligation]
    status: proved
    repair_note: >-
      PROMOTED <YYYY-MM-DD> (M9 Phase 9A.2). The universal converse
      closes under a new decidable runtime-boundary predicate
      `Mistaber.Bridge.runtimeActivationCompletePinned s` that bundles
      the clingo-completeness contract: every reachable-closed
      `(rule, world)` on `(rulesOfGrounded s).scopes` already has a
      pointwise atom materialized in `s.grounded.activeInWorld`.
      The predicate is Lean-decidable (no `Classical.dec*`, no new
      axioms; discharged at seed time via `Decidable` instance
      reducing to finite-list predicates on `s.grounded.activeInWorld`
      and `WorldGraph.reachable`) and enters the trusted runtime
      boundary as a pinned-engine assumption for the current `clingo`
      engine/config (spec §4.3). The proof composes the new helper
      `runtime_pinned_activeInWorld_to_pointwise` (pinned → pointwise
      on `rulesOfGrounded s`) with the existing M4/M7 theorem
      `activeInWorldPointwise_rulesOfGrounded_forward` (pointwise →
      reflected). Axiom-free; `#print axioms
      @activation_reachable_universal_converse` reports the theorem
      does not depend on any axioms.
```

Replace `<YYYY-MM-DD>` with the real date at commit time.

- [ ] **Step 9A.4.3: Rebuild + re-run audit + strict report**

Run all three in sequence:

```bash
cd /home/dev/projects/mistaber/lean && lake build
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
```

Expected:
- `lake build`: `Build completed successfully (24 jobs).`
- `lake exe MistaberAudit`: `proved rows: 43, with non-empty axiomsUsed: 0` (incremented by 1 vs baseline).
- `generate_report --strict`: status tally should move by `+1 proved / −1 blocked-by-bridge` → `proved 44 / refuted 7 / blocked-by-bridge 4 / artifact-mismatch 4 / deferred 2 / underspecified 0`.

If the strict report fails (e.g., the consolidator rejects the promotion because the row's `formal_target` doesn't resolve): diagnose — the most likely cause is a namespace mismatch between `Audit.lean`'s seed string and the ledger's `formal_target` (both must be `Mistaber.Bridge.activation_reachable_universal_converse`).

- [ ] **Step 9A.4.4: Run pytest regression**

```bash
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests -q
```
Expected: `143 passed` (no test regressions; the promotion flipping status in `report.json` may affect snapshot-based tests — if a test fails with a status-field diff, update the expected fixture to reflect the new status and re-run).

- [ ] **Step 9A.4.5: Commit**

```bash
git add lean/Audit.lean lean/claims/ledger.yaml
git commit -m "feat(lean-audit): M9 Phase 9A.4 — promote activation_reachable_universal_converse to proved"
```

---

### Phase 9A close-review (inline, between 9A and 9B)

After 9A.4 commits, the main thread runs an inline close-review before dispatching 9B's subagent. Standard two-stage review pattern:

1. **Spec-compliance reviewer (inline):** Does the 9A landing match spec §5.2's theorem shape? Is the pinned predicate Lean-decidable with no new axiom? Did the six-identifier routing succeed as named in §4.5? Are the ledger updates aligned with §5.3 hygiene? Did the zero-axiom sweep across 11 representative theorems remain clean?

2. **Code-quality reviewer (inline):** Are the new Lean proofs axiom-hygienic (no `simp_all`, no `.mk.injEq`, no wildcards on payload-carrying inductives)? Does the Decidable instance avoid `Classical`? Is the ledger repair_note precise (no stale language referring to 9A as a future milestone)? Are the commit messages aligned with the shipped-pattern prefixes?

If either reviewer flags issues, dispatch a fix subagent with specific instructions. Re-review until both stages approve. Only then dispatch 9B.

Close-review outcomes are logged inline; no separate commit.

---

## Phase 9B — Paper completeness promotion + ledger hygiene + README closeout (batched subagent)

**Phase 9B batched subagent brief:** Implement tasks 9B.1 through 9B.4 in order in a single dispatch. Tasks depend on 9A being landed + close-reviewed. 9B.1 is load-bearing; 9B.2 through 9B.4 are hygiene + wiring. Surface any composition failure in 9B.1 BEFORE continuing — the §9.2 fallback applies if `paper.sec5.completeness` cannot close honestly even after 9A.

**Subagent guardrail (verbatim):** Do NOT touch `paper.sec5.confluence`, provenance rows, `bridge.scenarios.typed_atoms_roundtrip_faithful`, `artifact.kripke_rules.rule_shape_not_fact`, `artifact.priorities.scope_override_not_ground`, `artifact.safek.rule_shape_not_fact`, `paper.sec5.termination`, `paper.sec5.decidability`. These are M10/M11/M12 territory.

---

### Task 9B.1 — Theorem `paper_sec5_completeness`

**Rationale:** Compose 9A's universal converse with the existing four-row completeness-side bridge family to promote `paper.sec5.completeness`. The four rows (per spec §4.5, verified at repo state):
- `Mistaber.Bridge.reflected_scenarios_completeness` (at `Bridge/Scenarios.lean:199`).
- `Mistaber.Bridge.reflected_scenarios_completeness_abstract_implies_reflected` (at `Bridge/Scenarios.lean:252`).
- `Mistaber.Bridge.reflected_implies_abstract` (at `Bridge/Kripke.lean`).
- `Mistaber.Bridge.abstract_implies_reflected` (at `Bridge/Kripke.lean`, post-M8 promoted).

Plus: 9A.2's `activation_reachable_universal_converse` for the runtime-side witness.

**Files:**
- Modify: `lean/Mistaber/Bridge/Scenarios.lean` — ADD `paper_sec5_completeness` theorem at the END of the namespace block (after `reflected_scenarios_completeness_abstract_implies_reflected`, before `end Mistaber.Bridge`).

**Statement shape:** Subagent drafts based on composing 9A's universal converse (ruling over `RuleLayer.activeInWorld (rulesOfGrounded s) r w → activeInWorldReflected s r w`) with the existing Kripke-holds completeness bridges (ruling over `(kripkeOfScenario s sc).holds p w` ↔ scenario `holds` / `holdsVia` atoms) so the resulting statement matches the paper's §5 completeness claim. The statement must be:
- Universal: quantifying over all snapshots / scenarios / rules / worlds in the pinned catalog, NOT a single scenario.
- Axiom-free when composed through the four bridge theorems + 9A.2.
- Named `paper_sec5_completeness` to match the ledger row fragment.

The subagent MUST present the exact statement to the user via close-review before proceeding if there is any ambiguity about how to unify the activation-side converse with the holds-side completeness-scenarios bridge. Silent re-interpretation is not allowed (Karpathy).

**Steps:**

- [ ] **Step 9B.1.1: State the intended theorem in chat**

Before writing Lean code, articulate in chat:
- What exactly is "the paper's §5 completeness claim" in this formalization?
- What does a "conclusion" mean at the paper level (a `holds p w` claim? a `derives r w` judgment? a reflected-snapshot atom?)?
- Which existing reflected objects (`RHoldsAtom`, `RHoldsViaAtom`, `(kripkeOfScenario s sc).holds`) does the statement bridge?
- How does 9A's universal converse appear in the composition (LHS hypothesis or intermediate step)?

If the answer is NOT immediately composable from the four bridge theorems + 9A.2 (e.g., the paper's claim quantifies over a structure not present in the snapshot, or requires confluence-adjacent sub-claims that are M10 territory): **STOP** and invoke spec §9.2 fallback for 9B. Do not force a weaker statement.

- [ ] **Step 9B.1.2: Write the theorem (or invoke §9.2 fallback)**

Write the theorem body as a composition using ONLY: the four bridge theorems listed above, 9A.2's universal converse, and pass-through structural reasoning (`cases`, `rfl`, `congrArg`, destructuring). No `simp_all`, no `.mk.injEq`, no new semantic lemmas beyond simple structural glue. If the composition doesn't close:
1. Identify exactly which gap is missing.
2. Check whether the gap is an M10 confluence-adjacent sub-claim (path-insensitive inheritance, non-duplication, world-local consistency — per `paper.sec5.confluence`'s repair_note at `ledger.yaml:629-638`). If yes, the row stays blocked — §9.2 fallback triggers, proceed to 9B.2 with the non-promotion narrative.
3. Check whether the gap is an M11 reflection-fidelity issue (roundtrip-faithful atoms, rule-shape fidelity). If yes, §9.2 fallback triggers AND spec §9.3 prerequisite-exception may apply. HALT for inline user authorization before touching any M11 row.

- [ ] **Step 9B.1.3: Verify lake build passes**

```bash
cd /home/dev/projects/mistaber/lean && lake build
```
Expected: `Build completed successfully (24 jobs).`

- [ ] **Step 9B.1.4: Verify theorem is axiom-free**

Temporarily add:
```lean
#print axioms @paper_sec5_completeness
```
Expected: `'Mistaber.Bridge.paper_sec5_completeness' does not depend on any axioms`.

Remove the `#print axioms` line before commit. If non-empty, diagnose + fix before continuing.

- [ ] **Step 9B.1.5: Commit (if theorem landed) OR document fallback**

If theorem landed:
```bash
git add lean/Mistaber/Bridge/Scenarios.lean
git commit -m "feat(lean-audit): M9 Phase 9B.1 — paper_sec5_completeness theorem"
```

If §9.2 fallback triggered: no Lean file changed. Skip to 9B.2 with the non-promotion narrative (ledger row stays blocked; repair_note rewritten to name the precise post-9A residual blocker).

---

### Task 9B.2 — Ledger row promotion OR non-promotion rewrite + seed wiring

**Rationale:** Reflect the 9B.1 outcome in the ledger and `Audit.lean`. Either promotes the paper row to proved (if 9B.1 landed) or rewrites the repair_note with the refined post-9A diagnosis (if §9.2 fallback triggered).

**Files:**
- Modify: `lean/claims/ledger.yaml:562-612` (the `paper.sec5.completeness` row).
- Modify: `lean/Audit.lean` — seed wiring (new entry if row promotes; no change if row stays blocked).

**Steps:**

- [ ] **Step 9B.2.1: Update the ledger row**

**Case A: 9B.1 landed → promotion rewrite.**

Edit the row at `ledger.yaml:562-612`:

```yaml
  - id: paper.sec5.completeness
    source_form: >-
      "For every intended conclusion, there exists a derivation in the
      system (completeness)."
    source_ref: paper/sections/05-formal-properties.tex
    formal_target: Mistaber.Bridge.paper_sec5_completeness
    classes: [theorem]
    status: proved
    repair_note: >-
      PROMOTED <YYYY-MM-DD> (M9 Phase 9B.1). Closure routes through:
      (i) M7 Phase 7D.3 `reflected_scenarios_completeness` (reflected
      → abstract) + M8 Phase 8B.2
      `reflected_scenarios_completeness_abstract_implies_reflected`
      (abstract → reflected) pinning every SCENARIO-level atom;
      (ii) M6 Phase A `reflected_implies_abstract` + M8 Phase 8B.1
      `abstract_implies_reflected` (exact-world Kripke converse);
      (iii) M9 Phase 9A.2 `activation_reachable_universal_converse`
      (runtime-completeness / solver-correspondence converse) under
      the decidable runtime-boundary predicate
      `runtimeActivationCompletePinned s` (spec §4.3 pinned-engine
      assumption, zero new axioms).
      The composition discharges the whole-snapshot universal
      quantifier: every intended conclusion on the abstract Kripke
      model of the pinned runtime program is realized by a clingo-
      emitted atom in the snapshot. Axiom-free.
```

**Case B: §9.2 fallback triggered → non-promotion rewrite.**

Keep `status: blocked-by-bridge`, keep `formal_target: ""`, rewrite the `repair_note` to remove stale M8/M9-anticipation language and name the precise post-9A residual blocker. Example (exact text depends on the gap identified in 9B.1.2):

```yaml
    repair_note: >-
      PARTIALLY UPDATED <YYYY-MM-DD> (M9 Phase 9B fallback, spec §9.2).
      M9 Phase 9A promoted
      `bridge.rules.activation_reachable_universal_converse` via a
      decidable runtime-boundary predicate
      `runtimeActivationCompletePinned s` (zero new axioms; spec
      §4.3 pinned-engine assumption). The residual blocker is
      <PRECISE NAMED GAP — e.g., "M10 path-insensitive inheritance
      sub-claim under `paper.sec5.confluence`'s repair_note";
      "M11 roundtrip-faithfulness of typed atoms at
      `bridge.scenarios.typed_atoms_roundtrip_faithful`">.
      This row stays `blocked-by-bridge` until that blocker closes.
```

Replace `<YYYY-MM-DD>` with the real date. Replace `<PRECISE NAMED GAP — ...>` with the specific gap identified in 9B.1.2.

- [ ] **Step 9B.2.2: Update `lean/Audit.lean` (Case A only)**

In Case A (promotion): find the row in the seed list (near `paper.sec5.completeness_reflected_scenarios.abstract_implies_reflected` at line 164) and ADD a new entry BEFORE it (or at the natural position preserving ledger ordering):

```lean
  , ⟨"paper.sec5.completeness",
      "Mistaber.Bridge.paper_sec5_completeness",
      .«proved»⟩
```

Place immediately after the `paper.sec5.soundness_reflected_scenarios` row (around line 160) and before `paper.sec5.completeness_reflected_scenarios`.

In Case B (fallback): no seed change; the row has no `formal_target` so there is nothing to wire.

- [ ] **Step 9B.2.3: Rebuild + re-run audit + strict report**

```bash
cd /home/dev/projects/mistaber/lean && lake build
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
```

Expected for Case A:
- `lake exe MistaberAudit`: `proved rows: 44, with non-empty axiomsUsed: 0` (incremented by 1 vs post-9A; net +2 vs pre-M9).
- `generate_report --strict` tally: `proved 45 / refuted 7 / blocked-by-bridge 3 / artifact-mismatch 4 / deferred 2 / underspecified 0` (matching spec §6 expected minimum honest close).

Expected for Case B:
- `lake exe MistaberAudit`: `proved rows: 43, with non-empty axiomsUsed: 0` (unchanged from post-9A).
- `generate_report --strict` tally: `proved 44 / refuted 7 / blocked-by-bridge 4 / artifact-mismatch 4 / deferred 2 / underspecified 0` (matching spec §6 expected mixed non-close case).

- [ ] **Step 9B.2.4: Commit**

**Case A:**
```bash
git add lean/Audit.lean lean/claims/ledger.yaml
git commit -m "feat(lean-audit): M9 Phase 9B.2 — promote paper.sec5.completeness to proved"
```

**Case B:**
```bash
git add lean/claims/ledger.yaml
git commit -m "docs(lean-audit): M9 Phase 9B.2 — paper.sec5.completeness repair_note refined (spec §9.2 fallback)"
```

---

### Task 9B.3 — README update (Current state + Milestone Roadmap)

**Rationale:** Per spec §5.3 + §8.12: if 9B.1 lands, `lean/README.md` must reflect the post-M9 blocked set. The `Current state` block at lines 17-26 is stale (still post-M6) regardless — update it unconditionally. The `Milestone Roadmap` block's Milestone 9 retrospective (lines 191-197) should reflect the actual outcome.

**Files:**
- Modify: `lean/README.md:17-26` (Current state block) — always.
- Modify: `lean/README.md:191-197` (Milestone 9 block) — if 9B.1 landed (Case A), add a one-line "Outcome" entry following the M1–M6 retrospective style. If §9.2 fallback (Case B), document the honest partial outcome.

**Steps:**

- [ ] **Step 9B.3.1: Rewrite the "Current state" block (always)**

Replace lines 17-26 to match the post-M9 tally. Use the post-9B.2 numbers from Step 9B.2.3.

**Case A (9B.1 landed):**
```markdown
## Current state

Post-milestone-9, the live audit on `main` reports:

- `proved = 45`
- `refuted = 7`
- `blocked-by-bridge = 3`
- `artifact-mismatch = 4`
- `deferred = 2`
- `underspecified = 0`
- Lean-seeded proved rows = `44`
- proved rows with non-empty `axiomsUsed` = `0`

These numbers come from generated artifacts under `lean/audit/`, not
from hand-maintained README prose. The milestone-9 closeout is
documented in
[`docs/superpowers/specs/2026-04-23-milestone-9-evidence.md`](../docs/superpowers/specs/2026-04-23-milestone-9-evidence.md).
```

**Case B (§9.2 fallback):**
```markdown
## Current state

Post-milestone-9, the live audit on `main` reports:

- `proved = 44`
- `refuted = 7`
- `blocked-by-bridge = 4`
- `artifact-mismatch = 4`
- `deferred = 2`
- `underspecified = 0`
- Lean-seeded proved rows = `43`
- proved rows with non-empty `axiomsUsed` = `0`

These numbers come from generated artifacts under `lean/audit/`, not
from hand-maintained README prose. The milestone-9 closeout is
documented in
[`docs/superpowers/specs/2026-04-23-milestone-9-evidence.md`](../docs/superpowers/specs/2026-04-23-milestone-9-evidence.md).
```

- [ ] **Step 9B.3.2: Update the Milestone 9 roadmap block (lines 191-197)**

Rewrite to follow the M1–M6 retrospective style (Goal / Scope / Outcome bulleted).

**Case A (9B.1 landed):**
```markdown
**Milestone 9 — Runtime completeness and solver correspondence**
- Goal: prove the runtime/grounded layer is complete enough to close
  the remaining completeness-side blocker after M8 by pinning the real
  `mistaber analyze` / `clingo` execution path as the theorem subject.
- Scope: new decidable runtime-boundary predicate
  `runtimeActivationCompletePinned`, universal activation-reachable
  converse, paper §5 completeness promotion, zero-new-axiom discharge.
- Outcome: `bridge.rules.activation_reachable_universal_converse` and
  `paper.sec5.completeness` moved to `proved` via composition of the
  M4/M7 activation bridge family + the M6/M8 Kripke-converse bridges +
  the new M9 runtime-completeness predicate. `trustedKernelAxioms := []`
  preserved.
- Spec: [2026-04-23-milestone-9-runtime-completeness.md](../docs/superpowers/specs/2026-04-23-milestone-9-runtime-completeness.md)
```

**Case B (§9.2 fallback):**
```markdown
**Milestone 9 — Runtime completeness and solver correspondence (partial)**
- Goal: prove the runtime/grounded layer is complete enough to close
  the remaining completeness-side blocker after M8 by pinning the real
  `mistaber analyze` / `clingo` execution path as the theorem subject.
- Scope: new decidable runtime-boundary predicate
  `runtimeActivationCompletePinned`, universal activation-reachable
  converse, paper §5 completeness assessment.
- Outcome: `bridge.rules.activation_reachable_universal_converse` moved
  to `proved` via the new M9 runtime-completeness predicate composed
  with existing M4/M7 bridges; `paper.sec5.completeness` remains
  `blocked-by-bridge` under a refined post-M9 diagnosis naming
  <PRECISE NAMED GAP — from 9B.2.1 Case B>. `trustedKernelAxioms := []`
  preserved.
- Spec: [2026-04-23-milestone-9-runtime-completeness.md](../docs/superpowers/specs/2026-04-23-milestone-9-runtime-completeness.md)
```

- [ ] **Step 9B.3.3: Commit**

```bash
git add lean/README.md
git commit -m "docs(lean-audit): M9 Phase 9B.3 — README current-state + roadmap update"
```

---

### Task 9B.4 — Full gate sweep

**Rationale:** Confirm all four gates green after 9B.1–9B.3 + any fallback handling. This is the final verification before close-review + final-task closeout.

**Files:**
- None (read-only verification).

**Steps:**

- [ ] **Step 9B.4.1: Run all four gates**

```bash
cd /home/dev/projects/mistaber/lean && lake build
cd /home/dev/projects/mistaber/lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
cd /home/dev/projects/mistaber && python3 -m pytest tools/lean_audit/tests -q
```

**Case A expected:**
- `lake build`: `Build completed successfully (24 jobs).`
- `lake exe MistaberAudit`: `proved rows: 44, with non-empty axiomsUsed: 0`
- `generate_report --strict` tally: `proved 45 / refuted 7 / blocked-by-bridge 3 / artifact-mismatch 4 / deferred 2 / underspecified 0`
- `pytest`: `143 passed` (or `N passed` where N is the updated test count if a fixture regression required a test update at 9A.4.4 or 9B.2.3).

**Case B expected:**
- `lake build`: `Build completed successfully (24 jobs).`
- `lake exe MistaberAudit`: `proved rows: 43, with non-empty axiomsUsed: 0`
- `generate_report --strict` tally: `proved 44 / refuted 7 / blocked-by-bridge 4 / artifact-mismatch 4 / deferred 2 / underspecified 0`
- `pytest`: `143 passed` (or updated count).

Any gate failing: STOP. Diagnose + fix before closing. No gate may be yellow or suppressed.

- [ ] **Step 9B.4.2: No commit for this task**

9B.4 is verification only. If every gate is green, phase 9B is complete and close-review triggers.

---

### Phase 9B close-review (inline, between 9B and Final Task)

Standard two-stage review:

1. **Spec-compliance reviewer (inline):** Is the composition for `paper_sec5_completeness` routed through the four named bridge theorems per spec §4.5? Are the ledger repair_notes precise + free of stale language? Was the README update done (Case A) or the fallback properly documented (Case B)? Are all four gates green in the post-9B state?

2. **Code-quality reviewer (inline):** Is the new theorem (Case A) axiom-hygienic? Does the ledger language match the shipped-pattern style (no `// TODO` residue, no missing attribution)? Is the `Current state` block numerically correct? Are the commit messages aligned?

Fix loops until both reviewers approve. Then dispatch Final Task.

---

## Final Task — Evidence doc + spec status flip + push authorization (inline)

**Rationale:** Finalize the milestone as per the M5–M8 shipped pattern: one combined closeout commit, reported local-commit count to user, explicit push-authorization checkpoint.

**Files:**
- Create: `docs/superpowers/specs/2026-04-23-milestone-9-evidence.md`.
- Modify: `docs/superpowers/specs/2026-04-23-milestone-9-runtime-completeness.md` — status line flip.

**Steps:**

- [ ] **Step F.1: Collect the M9 commit sequence**

```bash
git log --oneline 1cde0b2..HEAD | tac
```

Expected (Case A, typical):
```
<SHA> docs(lean-audit): milestone 9 umbrella spec (post-review revisions folded)  # spec commit from earlier session
<SHA> docs(lean-audit): milestone 9 implementation plan                           # this plan
<SHA> feat(lean-audit): M9 Phase 9A.0 — runtimeActivationCompletePinned ...
<SHA> feat(lean-audit): M9 Phase 9A.1 — reachable-to-pointwise helper ...
<SHA> feat(lean-audit): M9 Phase 9A.2 — activation_reachable_universal_converse theorem
<SHA> feat(lean-audit): M9 Phase 9A.4 — promote activation_reachable_universal_converse to proved
<SHA> feat(lean-audit): M9 Phase 9B.1 — paper_sec5_completeness theorem        (Case A only)
<SHA> feat(lean-audit): M9 Phase 9B.2 — promote paper.sec5.completeness to proved   (Case A)
     OR: docs(lean-audit): M9 Phase 9B.2 — paper.sec5.completeness repair_note refined (Case B)
<SHA> docs(lean-audit): M9 Phase 9B.3 — README current-state + roadmap update
```

- [ ] **Step F.2: Write the evidence doc**

Create `docs/superpowers/specs/2026-04-23-milestone-9-evidence.md` following the M5–M8 template. Required sections:

1. **Header:** Completed date, plan SHA, spec SHA, execution-commit list on `main`.
2. **Summary paragraph:** What M9 did (runtime-completeness predicate + universal converse + paper completeness promotion OR partial closeout per §9.2 fallback).
3. **Gate Evidence block:** verbatim outputs of the four gates from Step 9B.4.1.
4. **Final Ledger Tally table:** status count + delta vs M8 close.
5. **What Moved to `proved` (1 or 2 rows):** named rows + Lean targets + routing narrative.
6. **What Was Unblocked:** net deltas.
7. **What Remains Blocked:** full blocked-set enumeration with per-row future-milestone attribution.
8. **What Remains Deferred:** termination + decidability.
9. **Design Decisions Held:** zero-axiom contract, decidable predicate no-new-axiom discharge, pinned-engine trust boundary, closure-work posture (no speculative pre-staging), theorem-routing through spec §4.5 identifiers.
10. **Reconciliations (if any):** inline close-review fixes.
11. **Commit Sequence table:** chronological SHA + subject list.
12. **Acceptance Criteria Checklist (per spec §8):** 12 criteria, each checked ✓ or ✗.
13. **Post-M9 Exit State (per spec §10 or equivalent):** status flags.
14. **Post-M9 Roadmap:** remaining blocked/deferred surface, target milestones.

If Case B fallback: section 5 lists 1 row instead of 2; section 12 acceptance criteria #2 is ✗ with explanation; section 13 marks completeness-side work as "honest partial close per §9.2 fallback."

- [ ] **Step F.3: Flip spec status**

In `docs/superpowers/specs/2026-04-23-milestone-9-runtime-completeness.md` at line 3, change:
```
**Status:** Draft for review
```

to (Case A):
```
**Status:** Landed on `main` (YYYY-MM-DD). All 12 acceptance criteria met; zero-axiom contract preserved. Evidence: [2026-04-23-milestone-9-evidence.md](./2026-04-23-milestone-9-evidence.md).
```

or (Case B):
```
**Status:** Partially landed on `main` (YYYY-MM-DD). 9A fully closed; 9B honest-fallback per §9.2 with paper completeness remaining blocked under refined diagnosis. Evidence: [2026-04-23-milestone-9-evidence.md](./2026-04-23-milestone-9-evidence.md).
```

Replace `YYYY-MM-DD` with today's date.

- [ ] **Step F.4: Commit the closeout**

```bash
git add docs/superpowers/specs/2026-04-23-milestone-9-evidence.md docs/superpowers/specs/2026-04-23-milestone-9-runtime-completeness.md
git commit -m "docs(lean-audit): milestone 9 closeout — evidence doc + spec status"
```

- [ ] **Step F.5: Count local commits ahead of origin/main**

```bash
git log --oneline origin/main..HEAD | wc -l
git log --oneline origin/main..HEAD
```

Record the count for the user-facing report.

- [ ] **Step F.6: Check for stray Claude signatures in outgoing commits (M8 pattern)**

```bash
git log origin/main..HEAD --format="%B" | grep -c "Co-Authored-By: Claude" || true
```

If count is >0: strip trailers via `git filter-branch --msg-filter` (follow the M8 signature-strip protocol, including re-running all four gates after the filter-branch rewrites local SHAs).

- [ ] **Step F.7: Report to user + await push authorization**

Report to the user:
- Number of local commits ahead of origin/main.
- Commit list (full OID + subject).
- Final tally post-M9.
- Gate outputs from Step 9B.4.1 rerun on the post-closeout HEAD.
- Whether signature-strip was needed + rewrite implications.
- Case A or Case B outcome.

Then: **wait for explicit push authorization from the user.** Per the standing "every push needs its own authorization" directive (see auto-memory `feedback_push_authorization.md`). Do not chain from previous "push" authorizations. Do not `git push` without the user saying so in this session.

- [ ] **Step F.8: On user approval, push to origin/main**

```bash
git push origin main
```

Report the remote-ref update. Done.

---

## Self-Review

Reviewed this plan against spec §1-§9 with fresh eyes:

**1. Spec coverage (each spec section → plan task):**
- §1 Problem → preconditions + Task 0 context.
- §2 Goals → 9A.2 (universal converse), 9B.1 (paper completeness), 9A.4 + 9B.2 (ledger hygiene), Task 0 (pinned contract), 9A.0 + 9A.3 (zero-axiom contract).
- §3 Baseline → Task 0.1.
- §4.1-4.2 Program-semantics + pinned runtime contract → Task 0 narrative + 9A.0 predicate definition.
- §4.3 Runtime trust boundary (pinned engine, no generic solver verification) → 9A.0 Decidable instance + preconditions "No new axiom declarations" rule + 9A.3 zero-axiom sweep.
- §4.4 Runtime bugs in scope → Task 0 Step 0.3-0.4 + circuit-breaker escalation path.
- §4.5 Existing theorem routing → 9A.1 + 9A.2 (six identifiers) + 9B.1 (four-row completeness-side family).
- §4.6 No new strict gate unless needed → Task 0 Step 0.8 decision + preconditions + 9A.0 discharge via Decidable.
- §4.7 M9 does not rewrite the roadmap → preconditions guardrail + 9B subagent brief.
- §4.8 Closure work, no speculative pre-staging → preconditions closure-work posture.
- §5.1 Task 0 inline inventory + circuit-breaker → Task 0 in full.
- §5.2 Phase 9A with pinned statement shape → Task 9A.2 Step 9A.2.1-9A.2.2.
- §5.3 Phase 9B paper completeness + ledger hygiene + README closeout → Tasks 9B.1 + 9B.2 + 9B.3.
- §6 Ledger delta (min/max/mixed cases) → 9A.4.3 expected / 9B.2.3 expected / §9.2 fallback at 9B.1.2 + 9B.2.1 Case B.
- §7 Zero-axiom contract + proof discipline → preconditions + 9A.3 sweep + executable-checks-as-witness-not-theorem rule in preconditions.
- §8 Acceptance criteria (all 12) → final-task evidence doc Section 12.
- §9.1 Runtime mismatch risk → Task 0 Step 0.3 identifies; circuit-breaker escalates.
- §9.2 Honest fallback (9A-fails + 9B-fails) → preconditions + 9B.1.2 + 9B.2.1 Case B + final-task evidence doc Case B variant.
- §9.3 Prerequisite exception (M11 row) → preconditions guardrail + 9B.1.2 HALT instruction.

All spec sections mapped to plan tasks. No gaps.

**2. Placeholder scan:** Fixed before commit. Remaining intentional placeholders are `<YYYY-MM-DD>` (date stamps filled at commit time) and `<PRECISE NAMED GAP — ...>` (Case B specifier that only exists post-9B.1 diagnosis). Both are documented as implementer-fills-at-step, not skipped work.

**3. Type consistency:** The universal-converse theorem `activation_reachable_universal_converse` is referenced consistently across 9A.2, 9A.4 (seed + ledger `formal_target`), 9B.1 (citation in composition), F.2 evidence, and F.3 spec status flip. `runtimeActivationCompletePinned` appears as `def` in 9A.0 and is cited without renaming in 9A.1, 9A.2, 9A.4, 9B.2. `runtime_pinned_activeInWorld_to_pointwise` helper name is used in 9A.1 + 9A.2 + ledger repair_note. No name drift detected.

---

