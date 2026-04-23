# Milestone 8 Kripke Model Repair and Exact Converse — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Repair the abstract Kripke model by strengthening `KripkeLayer.holds.inherited` to require `end_ ∈ layer.endorsements`, re-verify the cascade through direct consumers, and promote `bridge.kripke.holds.abstract_implies_reflected` to `proved` — without admitting kernel axioms, without silent-weakening the exact-converse row (no second M6-style ancestor split), and without scope-creeping into the M9-reserved runtime completeness work or the M10-reserved confluence/full-paper-completeness rows.

**Architecture:** Phase 8A strengthens the inductive constructor with endorsement-membership, then repairs direct consumers of `KripkeLayer.holds` across Model/Kripke + Bridge/Kripke + Bridge/Scenarios. The cascade surface is deliberately narrow (4 direct Lean files per spec §3, commit 133fb42) but `holds` is a central judgment — 8A.0 runs an explicit inventory before constructor edits to detect cascade blowup. Phase 8B uses the repaired model to prove the exact-world abstract→reflected converse, assesses whether a scenario-level sibling composes honestly (with a conditional strict-gate mirror only if a snapshot invariant emerges), reassesses `paper.sec5.completeness` (default: stays blocked), and rewrites its repair_note to name the post-M8 gap.

**Tech Stack:** Lean 4 / Lake, Python 3.10, pytest, YAML ledger, deterministic JSON snapshot, `tools/lean_audit` extractor/report pipeline.

---

## Preconditions

- Work from a clean tree on `main` at or after `133fb42` (M7 closeout on `origin/main`).
- Do not push without explicit user authorization at the milestone-closeout checkpoint.
- Preserve `trustedKernelAxioms := []`; every new `proved` row must be axiom-free.
- Never use `simp_all`, auto-generated `.mk.injEq`, or wildcard `| _ => ...` matches over payload-carrying inductives.
- Prefer direct `cases` / `rfl` / `subst` / `congrArg` / structural induction. Reference patterns: `lean/Mistaber/Bridge/Grounded.lean:246-273`, `lean/Mistaber/Bridge/Rules.lean:46-61`, `lean/Mistaber/Bridge/Kripke.lean:46-59` (axiom-hygiene convention block).
- Per spec §4.6 default: the constructor repair introduces NO new Python strict-gate. If a scenario-level wrapper turns out to be a genuine snapshot-side invariant (spec §5B.3 conditional), it must get the standard Python strict-gate mirror before any row promotion. This is the only carve-out.
- Per spec §4.4: `bridge.kripke.holds.abstract_implies_reflected_ancestor` (M6 Phase A) stays proved unless it becomes actively misleading. Default: keep.
- Honest-split rule always on. Per spec §5B.2: if the exact converse doesn't close under the strengthened constructor, the row STAYS blocked under a refined diagnosis — no second silent weakening.
- **M9/M10 territory forbidden during this milestone.** Do NOT touch: `Bridge/Grounded.lean` runtime theorems, `Bridge/Rules.lean` reachable-completeness work, `bridge.rules.activation_reachable_universal_converse`, `paper.sec5.completeness`, `paper.sec5.confluence`. These are reserved for M9/M10.
- The three M7 honest-split blocked siblings stay untouched: `paper.sec5.provenance.inheritance_preserves_rule_source_chain`, `paper.sec5.provenance.derivation_source_chain_complete`, `bridge.rules.activation_reachable_universal_converse`.

---

## Reference Patterns (read before starting any Lean task)

- **Axiom-hygiene convention (definitive):** `lean/Mistaber/Bridge/Kripke.lean:46-59` module docstring.
- **Current `holds.inherited` constructor:** `lean/Mistaber/Model/Kripke.lean:74-98` — the `inductive holds` block with the three arms; the `inherited` arm (lines 78-88) is the one this milestone strengthens.
- **Existing pass-through hypothesis:** `holds_inherited_mono` at `Model/Kripke.lean:121-130` already takes `hend : end_ ∈ layer.endorsements` but discards it (line 129 comment notes membership "currently unused"). Post-8A.1, this becomes a natural pass-through.
- **Induction-over-`holds` proof shape:** `holds_traces_to_assertion_or_endorsement` at `Model/Kripke.lean:164+` has an `inherited` case that will gain a new binder post-8A.1; existing proof likely needs only an underscored pattern addition.
- **M5 Phase 1 PropTerm migration (cascade reference):** that migration touched Model/Kripke + Reflected/Atom + Bridge/Kripke + one or two small extras. Per spec §9.1, if the M8 cascade looks larger than that, 8A must split further.
- **M6 Phase A infrastructure (feeds 8A.3):** `inheritedParentSupport` decidable relation; `endorsementsOfHoldsVia` already produces `endorse_inherit`-mode endorsements for `.inherited`-origin atoms; `inherit_endorsement_membership_implies_holdsVia` at `Bridge/Kripke.lean:357+` inverts endorsement membership. These are the building blocks for constructing the new membership witness in `reflected_implies_abstract_inherited`.
- **M7 Phase 7D scenario completeness pattern (feeds 8B.2):** `holdsCoveredByHoldsVia sc` decidable predicate at `Bridge/Scenarios.lean:158+`. The M8 scenario sibling (if added) mirrors it in the opposite direction.
- **Ledger honest-split pattern:** M6 Phase A's `abstract_implies_reflected` blocked / `abstract_implies_reflected_ancestor` proved (rows at `lean/claims/ledger.yaml`), M7 Phase 7C inheritance split, M7 Phase 7D activation split. Blocked rows carry refined repair_notes; proved successor rows carry honest narrowed source_forms.

---

## File Structure

### Direct Lean files touched (per spec §3, commit 133fb42)

- `lean/Mistaber/Model/Kripke.lean` — constructor strengthened (8A.1); model lemmas re-proved (8A.2).
- `lean/Mistaber/Bridge/Kripke.lean` — `reflected_implies_abstract_inherited` must provide new endorsement-membership witness (8A.3).
- `lean/Mistaber/Bridge/Scenarios.lean` — `reflected_scenarios_soundness` + `reflected_scenarios_completeness` re-verified via induction on `holds` (8A.3).
- `lean/Audit.lean` — seed list re-verified; if cascade forces any theorem rename/retirement, seeds update (8A.4).

### Lean files for Phase 8B

- `lean/Mistaber/Bridge/Kripke.lean` OR a new `lean/Mistaber/Bridge/Completeness.lean` — exact-world converse theorem (8B.1). Implementer chooses whichever keeps diffs reviewable.
- `lean/Mistaber/Bridge/Scenarios.lean` — optional scenario-level abstract→reflected converse sibling (8B.2).

### Ledger (all phases)

- `lean/claims/ledger.yaml` — row promotions, new sibling rows (if 8B.2 lands), repair_note rewrites on related blocked rows. Phase 8B.4 mandates a `paper.sec5.completeness` repair_note rewrite regardless of promotion decision.

### Python — strict-gate mirror ONLY IF

- `tools/lean_audit/generate_report.py` + `tests/test_generate_report.py` — ONLY if 8B.2 introduces `abstractHoldsCoveredByHoldsVia` as a genuine snapshot-side invariant (spec §5B.3 conditional). Default expectation: no Python changes.

### Files that MUST NOT change

- `lean/Mistaber/Bridge/Grounded.lean` runtime theorems (M9-reserved).
- `lean/Mistaber/Bridge/Rules.lean` reachable-completeness territory (M9-reserved).
- `lean/Mistaber/Model/Policy.lean`, `lean/Mistaber/Model/Safek.lean` — no model-level changes expected; touch ONLY if cascade forces it and the implementer flags explicitly.
- `trustedKernelAxioms := []` at `lean/Audit.lean:150` (unchanged).

### New files (optional)

- `lean/Mistaber/Bridge/Completeness.lean` — if the exact converse + scenario sibling cluster apart from existing Bridge modules for clarity. Default preference: inline in `Bridge/Kripke.lean` / `Bridge/Scenarios.lean`.
- `docs/superpowers/specs/2026-04-23-milestone-8-evidence.md` — closeout evidence document.

---

## Task 0: Baseline and Inventory

**Files:** None modified. Inline inventory only.

- [ ] **Step 0.1: Confirm clean tree**

Run:
```bash
git status --short
```

Expected: no output.

- [ ] **Step 0.2: Re-run baseline gates**

Run from repo root:
```bash
cd lean && lake build
cd lean && lake exe MistaberAudit
python3 -m tools.lean_audit.generate_report --strict
python3 -m pytest tools/lean_audit/tests/ -q
```

Expected exactly (per spec §3, baseline at commit 133fb42):
- `lake build`: `Build completed successfully (24 jobs).`
- `MistaberAudit`: `proved rows: 40, with non-empty axiomsUsed: 0`
- strict consolidator: `proved 41 / refuted 7 / underspecified 0 / artifact-mismatch 4 / blocked-by-bridge 6 / deferred 2`
- pytest: `143 passed`

If any count differs, STOP and surface the drift.

- [ ] **Step 0.3: Spec §5A.2 inventory greps**

Run:
```bash
grep -rn "\.inherited\b" lean/ --include='*.lean'
grep -rn "induction.*holds\|holds\.inherited" lean/ --include='*.lean'
grep -n "formal_target:" lean/claims/ledger.yaml
```

Expected:
- First grep lists every `.inherited` constructor mention (origin tags in `Reflected.Atom`, `KripkeLayer.holds.inherited` constructions, inductions, case patterns).
- Second grep narrows to `holds`-specific induction and constructor sites.
- Third grep emits the full `formal_target:` list for the later ledger-row cross-reference.

Record the output; compress to a file-by-file index showing which ledger rows have `formal_target`s in the four direct-consumer files named in spec §3. This becomes Phase 8A's working document (not committed).

- [ ] **Step 0.4: Cascade-size circuit-breaker pre-check**

Count distinct theorem/lemma declarations whose bodies or statements cite `KripkeLayer.holds.inherited` or perform induction over `KripkeLayer.holds`. Expected (from a repo scan on 133fb42):
- Model/Kripke.lean: 3-5 declarations (`holds`, `holds_inherited_mono`, `holds_traces_to_assertion_or_endorsement`, possibly 1-2 more).
- Bridge/Kripke.lean: 3-6 declarations (`reflected_implies_abstract_inherited`, `abstract_implies_reflected_ancestor`, helper lemmas around the inherited arm).
- Bridge/Scenarios.lean: 2 declarations (`reflected_scenarios_soundness`, `reflected_scenarios_completeness`).
- Audit.lean: 0 proof declarations (seeds only; identity-level affected).

If the count materially exceeds this (say >20 direct consumers across the four files, or consumers appear in non-cited files), **STOP** per spec §9.1 — the cascade may be larger than M5 Phase 1's PropTerm migration and 8A must split further. Report to the user before dispatching Phase 8A.

- [ ] **Step 0.5: No commit**

Baseline-only work; no staged changes.

---

## Phase 8A: Model Repair and Cascade Re-verification

**Goal:** Strengthen `KripkeLayer.holds.inherited` to require `end_ ∈ layer.endorsements`, re-verify every direct consumer, and confirm zero-axiom preservation across the cascade.

**Scope guardrail (per spec §5A.1):** DO NOT touch `Bridge/Grounded.lean` runtime theorems, `Bridge/Rules.lean` reachable-completeness work, `activation_reachable_universal_converse`, `paper.sec5.completeness`, `paper.sec5.confluence`. These are M9/M10 territory.

### Task 8A.0: Cascade inventory

**Files:** None modified. Subagent-side inventory using Task 0's greps as input.

- [ ] **Step 8A.0.1: Re-run the spec §5A.2 grep bundle**

Same commands as Task 0.3, but the subagent records the output into a structured inventory:

```
Model/Kripke.lean:
  - <line>: <decl name> : <role: induction / constructor / destructor>
Bridge/Kripke.lean:
  - ...
Bridge/Scenarios.lean:
  - ...
Audit.lean:
  - <seeds affected indirectly by theorem renames>
```

- [ ] **Step 8A.0.2: Success criterion — cascade stays bounded**

If inventory confirms the direct 4-file surface with <20 distinct consumer declarations, proceed to 8A.1.

If inventory reveals:
- consumers in files not named in spec §3, OR
- >20 consumers across the surface, OR
- induction over `holds` in files outside the named 4,

**STOP** per spec §9.1 circuit-breaker and surface to coordinator. Plan re-chunking required before 8A.1 dispatches.

- [ ] **Step 8A.0.3: No commit**

Inventory only.

### Task 8A.1: Strengthen the `holds.inherited` constructor

**Files:**
- Modify: `lean/Mistaber/Model/Kripke.lean:78-88` (the `inherited` arm of the `inductive holds` declaration)

- [ ] **Step 8A.1.1: Add the endorsement-membership hypothesis**

Edit `lean/Mistaber/Model/Kripke.lean`. The `inherited` arm currently reads:

```lean
  | inherited : ∀ (layer : KripkeLayer) (p : PropTerm)
                  (child parent : World) (e : AccEdge) (end_ : Endorsement),
                e ∈ layer.graph.edges → e.child = child → e.parent = parent →
                end_.world = child → end_.prop = p →
                end_.mode = "endorse_inherit" →
                holds layer p parent →
                holds layer p child
```

Add `end_ ∈ layer.endorsements →` between the edge-membership line and the child-equality line:

```lean
  | inherited : ∀ (layer : KripkeLayer) (p : PropTerm)
                  (child parent : World) (e : AccEdge) (end_ : Endorsement),
                e ∈ layer.graph.edges →
                end_ ∈ layer.endorsements →
                e.child = child → e.parent = parent →
                end_.world = child → end_.prop = p →
                end_.mode = "endorse_inherit" →
                holds layer p parent →
                holds layer p child
```

Update the inline comment on the constructor docstring (lines 78-81) to note that endorsement-membership is now required, removing the milestone-4 "abstracts that into 'some inherit-compatible endorsement exists'" language that suggested no membership check.

- [ ] **Step 8A.1.2: Run lake build — expect cascade failures**

Run: `cd lean && lake build 2>&1 | tail -30`

Expected: compile errors at every `holds.inherited ...` construction site (missing hypothesis) and possibly at induction sites (pattern arity mismatch). Record the error list; this is the cascade fix-list for tasks 8A.2 + 8A.3.

- [ ] **Step 8A.1.3: No commit yet**

Tree is broken; commit after the cascade is repaired.

### Task 8A.2: Re-prove direct model lemmas in Model/Kripke.lean

**Files:**
- Modify: `lean/Mistaber/Model/Kripke.lean` (the `holds_inherited_mono` + `holds_traces_to_assertion_or_endorsement` theorems and any other consumer flagged by 8A.0)

- [ ] **Step 8A.2.1: Repair `holds_inherited_mono`**

Current body at `Model/Kripke.lean:121-130`:

```lean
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
```

The lemma already takes `hend`. Remove the `have _ := hend` line and pass `hend` through to the strengthened constructor:

```lean
  exact holds.inherited layer p e.child e.parent e end_ he hend rfl rfl hew hep hem hp
```

Delete the obsolete "membership currently unused" comment.

- [ ] **Step 8A.2.2: Repair `holds_traces_to_assertion_or_endorsement`**

The proof does `induction h with` over `holds`. The `inherited` case gains a new binder for the endorsement-membership hypothesis. Existing pattern likely reads something like:

```lean
  | inherited p' child parent e end_ he hc hp _ _ _ _ ih =>
```

Add the new binder in the right position (after `he`):

```lean
  | inherited p' child parent e end_ he _hend hc hp _ _ _ _ ih =>
```

The new `_hend` is NOT consumed by the existing proof body (which uses `reachable.step` + IH). Underscored to acknowledge and discard. Verify the body still closes unchanged.

- [ ] **Step 8A.2.3: Build Model.Kripke**

Run: `cd lean && lake build Mistaber.Model.Kripke 2>&1 | tail -5`
Expected: clean.

- [ ] **Step 8A.2.4: Axiom spot-check**

Run:
```bash
cat > /tmp/m8_8a2_axcheck.lean << 'EOF'
import Mistaber.Model.Kripke
#print axioms Mistaber.Model.KripkeLayer.holds_inherited_mono
#print axioms Mistaber.Model.KripkeLayer.holds_traces_to_assertion_or_endorsement
#print axioms Mistaber.Model.KripkeLayer.holds_of_asserted
EOF
cd lean && lake env lean /tmp/m8_8a2_axcheck.lean 2>&1 | tail -5
```

Expected: all three "does not depend on any axioms".

### Task 8A.3: Re-prove bridge consumers in Bridge/Kripke.lean and Bridge/Scenarios.lean

**Files:**
- Modify: `lean/Mistaber/Bridge/Kripke.lean` (every `holds.inherited` construction + every `cases` / induction on `KripkeLayer.holds`)
- Modify: `lean/Mistaber/Bridge/Scenarios.lean` (`reflected_scenarios_soundness`, `reflected_scenarios_completeness`)

- [ ] **Step 8A.3.1: Repair `reflected_implies_abstract_inherited` in Bridge/Kripke.lean**

This theorem constructs an inherited-mode `holds` witness from a reflected inherited-origin atom. It must now provide `end_ ∈ layer.endorsements` at the construction site.

On the `kripkeOfScenario s sc` layer, `layer.endorsements = endorsementsOfHoldsVia sc.holdsVia`. M6 Phase A extended `endorsementsOfHoldsVia` to emit `endorse_inherit`-mode records for `.inherited`-origin atoms. So the membership witness is provided by `inherited_atom_lifts_to_endorsement_membership` (the helper at `Bridge/Kripke.lean:~200` — locate via `grep -n "inherited_atom_lifts" lean/Mistaber/Bridge/Kripke.lean`).

Add the witness construction BEFORE the `holds.inherited` call and pass it as the new hypothesis. Keep the proof axiom-free: no `simp_all`, no `.mk.injEq`, no wildcards.

- [ ] **Step 8A.3.2: Repair `abstract_implies_reflected_ancestor` in Bridge/Kripke.lean**

This theorem does induction over `KripkeLayer.holds`. Same binder update as Task 8A.2.2 — add an underscored `_hend` binder in the `inherited` case.

The PROOF SHAPE of the ancestor theorem does not use endorsement-membership today (it builds a reachable-ancestor witness via `reachable.step`). The new binder is available but may stay unused. This is fine; the ancestor row remains proved as a weaker helper per spec §4.4.

- [ ] **Step 8A.3.3: Repair any other `holds` induction / case-splits in Bridge/Kripke.lean**

Per 8A.0 inventory, locate remaining induction/case sites over `KripkeLayer.holds`. Each gains an underscored `_hend` binder in the `inherited` arm. Proofs that don't consume endorsement-membership (reachable-ancestor reasoning, etc.) close unchanged.

- [ ] **Step 8A.3.4: Repair Bridge/Scenarios.lean consumers**

`reflected_scenarios_soundness` (M5 Phase 6) composes `reflected_implies_abstract` under the scenario quantifier. Its M6 sibling `reflected_scenarios_completeness` (if it does `induction` over `holds`) needs the same underscored `_hend` binder in the `inherited` arm.

If `reflected_scenarios_soundness` is pure pass-through composition (M5 Phase 6 pattern), no change needed beyond cascading through whatever `reflected_implies_abstract` needs.

- [ ] **Step 8A.3.5: Build Bridge.Kripke and Bridge.Scenarios**

Run:
```bash
cd lean && lake build Mistaber.Bridge.Kripke Mistaber.Bridge.Scenarios 2>&1 | tail -10
```

Expected: clean.

- [ ] **Step 8A.3.6: Axiom spot-check on Bridge consumers**

Run:
```bash
cat > /tmp/m8_8a3_axcheck.lean << 'EOF'
import Mistaber.Bridge.Kripke
import Mistaber.Bridge.Scenarios
#print axioms Mistaber.Bridge.reflected_implies_abstract
#print axioms Mistaber.Bridge.reflected_implies_abstract_inherited
#print axioms Mistaber.Bridge.abstract_implies_reflected_ancestor
#print axioms Mistaber.Bridge.reflected_scenarios_soundness
#print axioms Mistaber.Bridge.reflected_scenarios_completeness
EOF
cd lean && lake env lean /tmp/m8_8a3_axcheck.lean 2>&1 | tail -8
```

Expected: every line reports "does not depend on any axioms".

### Task 8A.4: Full-gate sweep + Audit.lean seed re-verification

**Files:** None modified (unless cascade forces a seed rename, in which case modify `lean/Audit.lean`).

- [ ] **Step 8A.4.1: Full Lean build**

Run: `cd lean && lake build 2>&1 | tail -3`
Expected: `Build completed successfully (24 jobs).`

- [ ] **Step 8A.4.2: MistaberAudit re-run**

Run: `cd lean && lake exe MistaberAudit 2>&1 | tail -3`
Expected: `proved rows: 40, with non-empty axiomsUsed: 0`. Count unchanged from baseline because no ledger rows have been promoted yet.

If `proved rows` drops below 40 OR any row reports non-empty `axiomsUsed`, the cascade introduced a regression — surface and halt.

- [ ] **Step 8A.4.3: Full axiom-regression sweep across prior-phase rows**

Run:
```bash
cat > /tmp/m8_8a4_axcheck.lean << 'EOF'
import Mistaber.Bridge.Provenance
import Mistaber.Bridge.Safek
import Mistaber.Bridge.Derivation
import Mistaber.Bridge.Kripke
import Mistaber.Bridge.Scenarios
#print axioms Mistaber.Bridge.paper_derives_has_active_rule
#print axioms Mistaber.Bridge.safek_no_permission_under_unresolved
#print axioms Mistaber.Bridge.inheritance_preserves_source
#print axioms Mistaber.Bridge.derivation_preserves_source
#print axioms Mistaber.Bridge.grounded_accessible_agrees_with_edges
#print axioms Mistaber.Bridge.activation_reachable_extensional_completeness
#print axioms Mistaber.Bridge.reflected_scenarios_completeness
#print axioms Mistaber.Bridge.support_composition
#print axioms Mistaber.Bridge.reflected_implies_abstract
#print axioms Mistaber.Bridge.reflected_implies_abstract_inherited
#print axioms Mistaber.Bridge.abstract_implies_reflected_ancestor
EOF
cd lean && lake env lean /tmp/m8_8a4_axcheck.lean 2>&1 | tail -15
```

Expected: every single line reports "does not depend on any axioms". If ANY proved row regresses to depending on an axiom, surface immediately.

- [ ] **Step 8A.4.4: Strict consolidator + pytest**

Run:
```bash
python3 -m tools.lean_audit.generate_report --strict 2>&1 | tail -10
python3 -m pytest tools/lean_audit/tests/ -q 2>&1 | tail -2
```

Expected:
- Consolidator tally unchanged: `proved 41 / refuted 7 / underspecified 0 / artifact-mismatch 4 / blocked-by-bridge 6 / deferred 2`.
- pytest: `143 passed`.

If consolidator errors (e.g., seed drift, snapshot-hash change from model edit), investigate — the model-level constructor edit should not affect the consolidator.

- [ ] **Step 8A.4.5: Commit Phase 8A (batched)**

```bash
cd /home/dev/projects/mistaber
git add lean/Mistaber/Model/Kripke.lean lean/Mistaber/Bridge/Kripke.lean lean/Mistaber/Bridge/Scenarios.lean
git status  # confirm only these files staged
git commit -m "$(cat <<'EOF'
feat(lean-audit): M8 Phase 8A — KripkeLayer.holds.inherited gains endorsement-membership

Strengthens the abstract Kripke model at the constructor, not in
downstream wrappers (spec §4.1). `holds.inherited` now requires
`end_ ∈ layer.endorsements` alongside the existing edge membership.

Cascade re-verified across the four direct-consumer files per
spec §3 (commit 133fb42 baseline):

- Model/Kripke.lean: holds_inherited_mono passes through its
  pre-existing hend hypothesis (old comment "membership currently
  unused" was a placeholder for exactly this milestone).
  holds_traces_to_assertion_or_endorsement's induction gained an
  underscored binder for the new hypothesis; proof body unchanged.
- Bridge/Kripke.lean: reflected_implies_abstract_inherited now
  constructs the endorsement-membership witness via M6 Phase A's
  inherited_atom_lifts_to_endorsement_membership helper.
  abstract_implies_reflected_ancestor's induction gained the
  underscored binder; proof unchanged.
- Bridge/Scenarios.lean: scenario-level consumers pass through.
- Audit.lean: seeds unchanged (no theorem renames).

Zero-axiom contract preserved: every previously-proved row
verified axiom-free post-cascade via `#print axioms` sweep across
11 M5/M6/M7 theorems. trustedKernelAxioms := [] unchanged.

No scope drift into M9/M10 territory: Bridge/Grounded.lean,
Bridge/Rules.lean runtime theorems, paper.sec5.completeness,
paper.sec5.confluence all unchanged.

Gates: lake build 24 jobs / MistaberAudit 40 proved / 0 non-empty
axiomsUsed / consolidator 41 proved / pytest 143/143. Unchanged
from baseline because no ledger rows promote in this phase; that
is Phase 8B's work.
EOF
)"
```

### Task 8A.5: Phase 8A close review

**Files:** None modified. Inline pause for coordinator review.

- [ ] **Step 8A.5.1: Summarize Phase 8A landing**

Report to user: commits landed, cascade size observed vs expected, final gate outputs, full axiom-check summary, any plan-vs-reality mismatches per Karpathy #1.

- [ ] **Step 8A.5.2: Wait for user approval**

Phase 8B depends on 8A landing honestly; pause at phase boundary.

---

## Phase 8B: Exact Converse Promotion + Scenario Sibling + Ledger Hygiene

**Goal:** Use the repaired Kripke model to promote `bridge.kripke.holds.abstract_implies_reflected` honestly, assess scenario-level abstract→reflected composition, reassess `paper.sec5.completeness` (default: keep blocked), and mandatory-rewrite its repair_note.

### Task 8B.1: Promote `bridge.kripke.holds.abstract_implies_reflected`

**Files:**
- Modify: `lean/Mistaber/Bridge/Kripke.lean` (new theorem)
- Modify: `lean/Audit.lean` (seed)
- Modify: `lean/claims/ledger.yaml` (row promotion)

**Target row:** `bridge.kripke.holds.abstract_implies_reflected` (currently blocked-by-bridge per M6 Phase A's refined diagnosis)

**Statement shape (spec §5B.2):** every abstract `KripkeLayer.holds` judgment on `kripkeOfScenario s sc` corresponds to a typed `holds_via` atom in `sc.holdsVia` at the exact witness world:

```lean
theorem abstract_implies_reflected
    (s : Snapshot) (sc : RScenario) (_hsc : sc ∈ s.scenarios)
    (hSupport : inheritedParentSupport s sc)
    (p : PropTerm) (w : World)
    (h : (kripkeOfScenario s sc).holds p w) :
    ∃ hv ∈ sc.holdsVia,
      propTermOf hv.term = p ∧ ⟨hv.world⟩ = w
```

**Proof design hint (not prescription):** induction over `(kripkeOfScenario s sc).holds`, three arms:
- `asserted` → recover via `asserted_atom_lifts_to_membership` inverse (M6 has `assertion_membership_implies_holdsVia`)
- `endorsed` → recover via `direct_endorsement_membership_implies_holdsVia` (M6 Phase A Task 4 helper)
- `inherited` → NEW arm now has `end_ ∈ layer.endorsements` hypothesis; recover via M6's `inherit_endorsement_membership_implies_holdsVia` to get the inherited atom WITH ITS SOURCE WORLD; combine with the IH on `holds layer p parent` under `hSupport` to recover exact-world attribution.

If the proof body can't close cleanly and a second blocker emerges beyond the free-floating endorsement, HONOR SPEC §5B.2: leave the row blocked under a refined diagnosis. No second silent weakening.

- [ ] **Step 8B.1.1: Add the theorem in Bridge/Kripke.lean**

Append after the existing Phase-D / M6 Phase A theorems. Reference the statement shape above; implementer designs the proof body. Axiom-hygiene rules apply (no `simp_all`, no wildcards, direct cases/rfl).

- [ ] **Step 8B.1.2: Axiom check on the new theorem**

```bash
cat > /tmp/m8_8b1_axcheck.lean << 'EOF'
import Mistaber.Bridge.Kripke
#print axioms Mistaber.Bridge.abstract_implies_reflected
EOF
cd lean && lake env lean /tmp/m8_8b1_axcheck.lean 2>&1 | tail -3
```

Expected: "does not depend on any axioms".

- [ ] **Step 8B.1.3: Update Audit.lean seed**

Find the existing blocked seed for `bridge.kripke.holds.abstract_implies_reflected` in `lean/Audit.lean`. Change:

```lean
  , ⟨"bridge.kripke.holds.abstract_implies_reflected",
      "",
      .«blockedByBridge»⟩
```

to:

```lean
  , ⟨"bridge.kripke.holds.abstract_implies_reflected",
      "Mistaber.Bridge.abstract_implies_reflected",
      .«proved»⟩
```

- [ ] **Step 8B.1.4: Update ledger row**

Edit `lean/claims/ledger.yaml`. Locate the `bridge.kripke.holds.abstract_implies_reflected` row (grep for it). Change `status: blocked-by-bridge` → `status: proved`; set `formal_target: Mistaber.Bridge.abstract_implies_reflected`; rewrite the repair_note as a "PROMOTED 2026-04-23 (M8 Phase 8A+8B)" entry that:
- acknowledges the M6 Phase A honest split's weaker ancestor form stayed proved alongside
- names the M8 Phase 8A model repair (`holds.inherited` gained endorsement-membership) as the unblocker
- states the proof routes through the three inherited-arm helpers + the strengthened constructor
- notes axiom-free under `#print axioms`

- [ ] **Step 8B.1.5: Full gate sweep**

```bash
cd lean && lake build && lake exe MistaberAudit 2>&1 | tail -5
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict 2>&1 | tail -10
```

Expected: `proved rows: 41` (40+1), consolidator `proved 42 / blocked-by-bridge 5` (per spec §6 minimum case).

- [ ] **Step 8B.1.6: Honest-split fallback**

If the proof body cannot close and the implementer's analysis identifies a second structural obstruction beyond free-floating endorsement: leave the row blocked. Rewrite the ledger repair_note to name the NEW blocker precisely. Do NOT promote, do NOT rename to a weaker sibling (M6 Phase A already covers the weaker form). Proceed to Task 8B.2 under the "exact converse blocked" branch.

### Task 8B.2: Assess scenario-level abstract→reflected completeness sibling

**Files:**
- Modify: `lean/Mistaber/Bridge/Scenarios.lean` (optional new theorem + optional decidable wrapper)
- Modify: `lean/Audit.lean` (optional new seed)
- Modify: `lean/claims/ledger.yaml` (optional new row)
- Modify: `tools/lean_audit/generate_report.py` + `tests/test_generate_report.py` (ONLY IF wrapper turns out to be genuine snapshot invariant per spec §5B.3)

**Target statement shape (spec §5B.3):**

```lean
theorem reflected_scenarios_completeness_abstract_implies_reflected
    (s : Snapshot) (sc : RScenario) (_hsc : sc ∈ s.scenarios)
    (hSupport : inheritedParentSupport s sc)
    (p : PropTerm) (w : World)
    (h : (kripkeOfScenario s sc).holds p w) :
    ∃ hv ∈ sc.holdsVia,
      propTermOf hv.term = p ∧ hv.world = w.name
```

Preferred closure: pure composition from 8B.1's `abstract_implies_reflected` under scenario membership. No new runtime hypothesis.

- [ ] **Step 8B.2.1: Attempt pure composition**

Write the theorem as direct composition of 8B.1. Expected proof body: extract the universal-world statement from 8B.1 and thread `sc ∈ s.scenarios`. Should close without a scenario-level wrapper.

- [ ] **Step 8B.2.2: If pure composition doesn't close cleanly**

Introduce a scenario-level decidable wrapper:

```lean
def abstractHoldsCoveredByHoldsVia (s : Snapshot) (sc : RScenario) : Prop :=
  ∀ (p : PropTerm) (w : World),
    (kripkeOfScenario s sc).holds p w →
    ∃ hv ∈ sc.holdsVia, propTermOf hv.term = p ∧ hv.world = w.name
```

This is a pure Lean bundling device (per spec §4.6 default expectation).

- [ ] **Step 8B.2.3: Decide if the wrapper is a snapshot invariant**

Inspect the wrapper's content. If it's reducible to pure Lean structural reasoning from 8B.1, it's a Lean-side bundling device — NO Python strict gate needed.

If the wrapper asserts something that requires inspecting actual snapshot atom lists to verify (e.g., a decidable emptiness check, membership count), it's a genuine snapshot-side invariant per spec §5B.3 — ADD a Python strict-gate mirror (`_check_abstract_holds_covered_by_holds_via`) + 3 regression tests (hypothesis holds on pinned catalog; regression fails when violating fixture inserted; empty-catalog edge case). Pattern: M6 Task 11 / M7 Phase 7A closeout.

- [ ] **Step 8B.2.4: If scenario composition doesn't close honestly**

Per spec §5B.3: leave the sibling row absent. Do NOT add a row that documents absence as a stub. The closeout evidence doc explicitly records "scenario-level converse not added" with the reason.

- [ ] **Step 8B.2.5: If promoted, update Audit.lean + ledger**

Add the seed (proved) and a new row `paper.sec5.completeness_reflected_scenarios.abstract_implies_reflected` (or similar name; honor spec §4.3's explicit guidance that M7's `paper.sec5.completeness_reflected_scenarios` row stays as the reflected→abstract direction).

- [ ] **Step 8B.2.6: Axiom check on the sibling (if added)**

```bash
cat > /tmp/m8_8b2_axcheck.lean << 'EOF'
import Mistaber.Bridge.Scenarios
#print axioms Mistaber.Bridge.reflected_scenarios_completeness_abstract_implies_reflected
EOF
cd lean && lake env lean /tmp/m8_8b2_axcheck.lean 2>&1 | tail -3
```

Expected (if added): "does not depend on any axioms".

### Task 8B.3: Reassess `paper.sec5.completeness`

**Files:** None modified in this step (ledger repair_note rewrite happens in 8B.4 regardless).

- [ ] **Step 8B.3.1: Enumerate remaining blockers post-8A+8B.1**

List the obligations `paper.sec5.completeness` still depends on after Phase 8A's model repair + 8B.1's exact converse:
- runtime completeness on `bridge.grounded.accessible_agrees_with_edges` → already proved by M7 ✓
- runtime completeness on `bridge.rules.activation_reachable_completeness` → M7 extensional direction proved; universal converse is M9-reserved `activation_reachable_universal_converse`
- clingo stratified-fixpoint correctness (M9)
- possibly confluence-adjacent reasoning about atom-set uniqueness (M10)

- [ ] **Step 8B.3.2: Default outcome — row stays blocked**

Per spec §5B.4 + §6: `paper.sec5.completeness` remains `blocked-by-bridge`. No promotion.

If the implementer concludes the row could be promoted (i.e., every remaining blocker has a cited proved row), halt and surface for coordinator review — this is a scope change that must be documented line-by-line before any promotion per spec §5B.4.

### Task 8B.4: Ledger hygiene — mandatory `paper.sec5.completeness` repair_note rewrite

**Files:**
- Modify: `lean/claims/ledger.yaml` (the `paper.sec5.completeness` row's repair_note)

**Spec §5B.5:** MANDATORY regardless of promotion decision. The existing repair_note cites the Kripke model defect as a contributing blocker; after 8A that's no longer the gap.

- [ ] **Step 8B.4.1: Locate the current repair_note**

Run: `cd /home/dev/projects/mistaber && grep -n "id: paper.sec5.completeness$" lean/claims/ledger.yaml`. Read the existing repair_note.

- [ ] **Step 8B.4.2: Rewrite to name the post-M8 remaining gap**

Target content:
- "PARTIALLY UPDATED 2026-04-23 (M8 Phase 8B.4). The Kripke model defect (free-floating endorsement in `holds.inherited`) that previously contributed to this row's blocker is resolved by M8 Phase 8A. The remaining gap is runtime completeness / solver correspondence (clingo stratified-fixpoint correctness for the universal direction + the M7-blocked `bridge.rules.activation_reachable_universal_converse` sibling) reserved to milestone 9."
- Explicitly note that `bridge.kripke.holds.abstract_implies_reflected` (M8 Phase 8B.1) may or may not have promoted — reference whichever outcome landed.
- Note `bridge.kripke.holds.abstract_implies_reflected_ancestor` (M6 Phase A) stays proved alongside.

- [ ] **Step 8B.4.3: Re-run strict consolidator**

Expected: tally unchanged from 8B.1+2 outcome; the repair_note rewrite doesn't move rows.

### Task 8B.5: Full-phase commit + gate sweep

**Files:** Commit staged from 8B.1-4.

- [ ] **Step 8B.5.1: Full gate sweep**

```bash
cd lean && lake build && lake exe MistaberAudit 2>&1 | tail -5
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict 2>&1 | tail -10
python3 -m pytest tools/lean_audit/tests/ -q 2>&1 | tail -2
```

Expected (if 8B.1 lands + no 8B.2 sibling, spec §6 minimum case):
- `proved rows: 41` / `axiomsUsed: 0`
- consolidator `proved 42 / refuted 7 / blocked-by-bridge 5 / artifact 4 / deferred 2 / underspecified 0`
- pytest: 143/143 (no new tests in this branch)

Expected (if 8B.1 + 8B.2 both land, spec §6 maximum case):
- `proved rows: 42` / `axiomsUsed: 0`
- consolidator `proved 43 / blocked-by-bridge 5` (sibling is new row, doesn't decrement blocked further per spec §6)
- pytest: 143 + 3 if a strict-gate was added in 8B.2.3, else 143 unchanged

Expected (if 8B.1 blocks under refined diagnosis):
- baseline consolidator tally unchanged: `proved 41 / blocked-by-bridge 6 / ...`
- paper.sec5.completeness repair_note still rewritten per 8B.4 (ledger-only change)

- [ ] **Step 8B.5.2: Commit Phase 8B**

```bash
cd /home/dev/projects/mistaber
git add lean/Mistaber/Bridge/Kripke.lean lean/Mistaber/Bridge/Scenarios.lean lean/Audit.lean lean/claims/ledger.yaml
# Also tools/ files IF 8B.2.3 added a strict gate
git commit -m "feat(lean-audit): M8 Phase 8B — exact Kripke converse + scenario sibling + paper completeness hygiene"
```

Fill the commit body with whichever outcome branch landed (8B.1 promoted / 8B.2 sibling added or absent / 8B.4 repair_note rewrite). Do not batch if the phase spans multiple independent changes; optionally split into `8B.1`, `8B.2`, `8B.4` commits if reviews are cleaner.

### Task 8B.6: Phase 8B close review

**Files:** None modified. Inline pause.

- [ ] **Step 8B.6.1: Summarize Phase 8B landing**

Report:
- 8B.1 outcome: promoted / blocked with refined diagnosis (which?)
- 8B.2 outcome: sibling added / sibling absent with documented reason
- 8B.3 outcome: paper.sec5.completeness stays blocked (expected) / promoted (unexpected; requires coordinator sign-off)
- 8B.4 confirmation: paper.sec5.completeness repair_note rewritten regardless of promotion
- Final gate outputs + axiom-regression summary

- [ ] **Step 8B.6.2: Wait for user approval before Final task**

---

## Final Task: Evidence Doc + Spec Status Flip + Push Authorization

**Files:**
- Create: `docs/superpowers/specs/2026-04-23-milestone-8-evidence.md`
- Modify: `docs/superpowers/specs/2026-04-23-milestone-8-kripke-model-repair-and-exact-converse.md` (status line)

- [ ] **Step F.1: Final gate sweep (re-run for evidence doc)**

```bash
cd lean && lake build
cd lean && lake exe MistaberAudit
cd /home/dev/projects/mistaber && python3 -m tools.lean_audit.generate_report --strict
python3 -m pytest tools/lean_audit/tests/ -q
```

Copy the exact output into the evidence doc gate-evidence block.

- [ ] **Step F.2: Write evidence doc**

Follow M5/M6/M7 evidence-doc structure (see `docs/superpowers/specs/2026-04-23-milestone-7-evidence.md` as template):
- Kickoff commit + plan commit + phase commits
- Gate evidence block (verbatim from F.1)
- Final ledger tally (with delta vs M7 close)
- What moved to proved (8B.1 outcome + optional 8B.2 sibling)
- What was split (if any honest-split events during execution)
- What remains blocked + what remains deferred
- Design decisions held: `trustedKernelAxioms := []` unchanged; no runtime completeness drift; no confluence scope creep; no `paper.sec5.completeness` promotion; M7 honest-split siblings untouched
- Reconciliations (close-review fixups landed inline)
- Commit sequence
- Acceptance-criteria checklist (all 13 per spec §8)

- [ ] **Step F.3: Flip spec status**

Change the Status line in `docs/superpowers/specs/2026-04-23-milestone-8-kripke-model-repair-and-exact-converse.md`:

```markdown
**Status:** Landed on `main` (2026-04-DD). All 13 acceptance criteria met; zero-axiom contract preserved. Evidence: [2026-04-23-milestone-8-evidence.md](./2026-04-23-milestone-8-evidence.md).
```

- [ ] **Step F.4: Commit evidence + status flip**

```bash
cd /home/dev/projects/mistaber
git add docs/superpowers/specs/2026-04-23-milestone-8-evidence.md docs/superpowers/specs/2026-04-23-milestone-8-kripke-model-repair-and-exact-converse.md
git commit -m "docs(lean-audit): milestone 8 closeout — evidence doc + spec status"
```

- [ ] **Step F.5: Push authorization checkpoint**

Report commit count + final tally; wait for user's explicit push approval. Per feedback memory: every push to `origin/main` needs its own authorization. Do NOT push without explicit approval.

- [ ] **Step F.6: Signature strip (if needed, per standing directive)**

Per user's standing directive, M7 precedent: if any outgoing commits carry `Co-Authored-By: Claude` lines (from subagent dispatches), strip them via `git filter-branch --msg-filter 'sed "/Co-Authored-By: Claude/d"'` BEFORE push. Procedure reference: post-M7 `git log origin/main..HEAD --grep=...` check, then filter-branch if needed. The push itself is a normal fast-forward if the strip happens before the first push (no ruleset bypass required).

- [ ] **Step F.7: Push**

After explicit user authorization and optional signature strip:
```bash
git push origin main
```

Verify: `git status` reports `Your branch is up to date with 'origin/main'.`

---

## Self-Review

**Spec coverage check:**
- §1 problem decomposition → addressed by two-phase structure + Task 0 inventory + 8A.0 circuit-breaker
- §2 goals 1-5 → covered: 1 (strengthen constructor) in 8A.1, 2 (cascade re-verify) in 8A.2-8A.4, 3 (promote exact converse) in 8B.1, 4 (scenario sibling assess) in 8B.2, 5 (leave repo in runtime-only-blocker state) in 8B.3 + 8B.4
- §2 non-goals → explicit in Preconditions + 8A guardrail + 8B.3 default
- §3 baseline on `main` → pinned in Task 0 expected output + 8A.4 regression check
- §4 design decisions → §4.1 (constructor repair) in 8A.1; §4.2 (cascade is the milestone) in 8A.2-8A.4; §4.3 (no silent reuse) in 8B.2 sibling-row naming; §4.4 (ancestor stays proved) in 8B.1 repair_note + 8A.4 axiom-regression; §4.5 (zero-axiom hard) in every axiom-check step; §4.6 (no new runtime hypothesis default) in 8B.2.3 decision point
- §5A scope + 8A.0 through 8A.6 exit criteria → covered by Tasks 8A.0-8A.5
- §5B exact converse + scenario sibling + paper.sec5.completeness reassess + ledger hygiene → covered by Tasks 8B.1-8B.4
- §6 numerical ledger delta → pinned in 8B.1.5 + 8B.5.1 expected outputs (min/max cases + blocked-stays branch)
- §7 zero-axiom + proof discipline → in Preconditions + every axiom-check step
- §8 acceptance criteria 1-13 → covered by task-level expected outputs + Final Task F.1
- §9 risks → §9.1 (cascade size) in 8A.0.2 circuit-breaker; §9.2 (second split possible) in 8B.1.6; §9.3 (scenario deserves own row) in 8B.2.5; §9.4 (runtime still separate) in 8B.3.1

No gap identified.

**Placeholder scan:** no "TBD" / "implement later" / "handle edge cases". Statement shapes prescribed; proof bodies deliberately left to subagents per user's direction. Commit cadence explicit. Dates as `2026-04-DD` in evidence template are intentional (plan-writer can't know landing date).

**Type consistency:**
- `holds.inherited` new hypothesis signature `end_ ∈ layer.endorsements` consistent across 8A.1, 8A.2.1, 8A.3.1.
- `hSupport : inheritedParentSupport s sc` used identically in 8B.1 + 8B.2 (M6 Phase A definition).
- `abstractHoldsCoveredByHoldsVia` defined once in 8B.2.2, referenced once in 8B.2.3. Mirrors M7's `holdsCoveredByHoldsVia`.
- `reflected_scenarios_completeness_abstract_implies_reflected` (theorem name) / `paper.sec5.completeness_reflected_scenarios.abstract_implies_reflected` (ledger row id) — consistent across 8B.2.

No inconsistencies.

**Plan complete and saved to `docs/superpowers/plans/2026-04-23-milestone-8-kripke-model-repair-and-exact-converse.md`.**
