# Milestone 10: Confluence Successors and Bounded Paper-Claim Cleanup

**Status:** Landed on `main` (2026-04-24). All 15 acceptance criteria met; three successors proved; composite retired; zero-axiom contract preserved. Evidence: [2026-04-24-milestone-10-evidence.md](./2026-04-24-milestone-10-evidence.md).

**Depends on:** milestone 9 closeout on `main`
- Evidence: [2026-04-23-milestone-9-evidence.md](./2026-04-23-milestone-9-evidence.md)
- Prior umbrella spec: [2026-04-23-milestone-9-runtime-completeness.md](./2026-04-23-milestone-9-runtime-completeness.md)

**Purpose:** Close the last pure-semantic blocked row on the post-M9 audit —
`paper.sec5.confluence` — by retiring the composite paper claim (wrong theorem
shape: an ASP-evaluation-order claim, not a snapshot-semantic invariant) and
promoting three proved bridge-layer successor rows that together capture the
formalization's actual confluence-adjacent content. Plus a bounded Sweep-2 audit
of `paper.sec5.*` source_forms, rewriting only the rows still materially
overstated relative to the proved theorem family. No paper source-file rewrite
yet — that stays reserved for M13.

This milestone follows the roadmap in [lean/README.md](../../../lean/README.md):

- milestone 10 owns confluence + ledger-level paper-claim cleanup
- milestone 11 keeps reflection-fidelity / artifact-mismatch elimination (provenance rows + four artifact rows)
- milestone 12 keeps termination / decidability
- milestone 13 keeps final paper source-file reconciliation

M10 may touch the ledger's `paper.sec5.*` source_form / repair_note text if a
row is still materially overstated relative to its proved/split target, but it
does NOT absorb M11 / M12 / M13 territory as a grab-bag umbrella.

---

## 1. Problem

### 1.1 Post-M9, the last pure-semantic blocker is paper.sec5.confluence

M9 promoted `bridge.rules.activation_reachable_universal_converse` and
`paper.sec5.completeness`. The post-M9 tally on `origin/main` at `4d5b66c`:

- `proved = 45`
- `refuted = 7`
- `blocked-by-bridge = 3`
- `artifact-mismatch = 4`
- `deferred = 2`
- `underspecified = 0`
- Lean-seeded proved rows = `44`
- proved rows with non-empty `axiomsUsed` = `0`

The three still-blocked rows are:

- `paper.sec5.confluence` (ledger:589-613) — in scope for M10.
- `paper.sec5.provenance.inheritance_preserves_rule_source_chain` — M11-reserved.
- `paper.sec5.provenance.derivation_source_chain_complete` — M11-reserved.

M10 closes the confluence row. The two provenance rows stay where the roadmap
puts them.

### 1.2 paper.sec5.confluence is the wrong theorem shape

The paper's claim reads: "The system is confluent: any two derivation orders
reach the same holds-set, with at most one truth value per proposition per
world." That is a claim about the ASP solver's evaluation order — a
solver-correctness claim, not a snapshot-semantic invariant.

Proving it abstractly as "Prop is proof-irrelevant" (via `rfl` on two `holds`
proofs) would rename a Lean kernel rule rather than prove what the paper
claims. That's the exact dishonesty mode `paper.sec5.provenance` was retired
for on 2026-04-21 step 4: a paper composite that is formally incoherent at
the formalization layer must be retired, not force-fit into a Lean conjunction.

The ledger's existing repair_note at `:597-613` already names the three
bridge-layer sub-claims the formalization can honestly prove:

- (i) path-insensitive inheritance — reflected `holds` atom set is invariant under clingo solve order.
- (ii) non-duplication / idempotence — reflected `holds` list carries no duplicates on pinned-catalog scenarios.
- (iii) world-local consistency — `asserts(W, issur)` and `asserts(W, heter)` never coexist modulo safek resolution.

M10's job is to turn those three bridge-layer sub-claims into first-class
proved rows and retire the composite with an honest successor-naming
repair_note.

### 1.3 Bounded paper-claim cleanup is a second in-scope concern

The roadmap entry for M10 read "confluence + whole-paper theorem rewrite."
Scoped honestly for a single milestone, that means: inspect every
`paper.sec5.*` row, touch only those whose `source_form` or `repair_note`
framing is now materially overstated relative to the proved/split theorem
family. Any row already honest is left alone.

Notable candidates to audit (not pre-named as must-fix):
- `paper.sec5.soundness` (composite at :190).
- `paper.sec5.provenance` (retired at :641; does its preserved composite
  source_form still make sense given the retirement narrative is load-bearing?).
- Any scenario-level successor whose source_form drifted during M7/M8/M9.

No paper source file (`paper/sections/05-formal-properties.tex`) is edited
in M10. That stays reserved for M13.

---

## 2. Goals and non-goals

### Goals

1. Retire `paper.sec5.confluence` with repair_note naming the three successors and the solver-vs-semantic distinction.
2. Prove the three successor rows honestly as independent first-class targets.
3. Add a Python strict-gate mirror for each of the three hypotheses, per the M9-corrected audit architecture.
4. Rewrite `paper.sec5.*` source_form / repair_note text on any row where the claim is still materially overstated relative to the proved target. Leave honest rows alone.
5. Preserve `trustedKernelAxioms := []`.

### Non-goals

- No promotion of `paper.sec5.provenance.inheritance_preserves_rule_source_chain` or `_derivation_source_chain_complete` (M11).
- No promotion of `bridge.scenarios.typed_atoms_roundtrip_faithful` or any `artifact.*` row (M11).
- No promotion of `paper.sec5.termination` / `paper.sec5.decidability` (M12).
- No edits to `paper/sections/05-formal-properties.tex` (M13).
- No abstract-model "confluence" theorem (would rename Lean proof-irrelevance as confluence).
- No silent weakening of any successor from universal to scenario-only or extensional form.
- No forced composite conjunction to promote `paper.sec5.confluence` itself.

---

## 3. Baseline on `main` (post-M9)

Starting tally at commit `4d5b66c`:

- status tally: `proved 45 / refuted 7 / blocked-by-bridge 3 / artifact-mismatch 4 / deferred 2 / underspecified 0`
- Lean-seeded proved rows: `44`
- proved rows with non-empty `axiomsUsed`: `0`
- `lake build` 24 jobs; `lake exe MistaberAudit` 44 / 0; `pytest tools/lean_audit/tests -q` 148 passed.

Row directly in M10 scope:

- `paper.sec5.confluence` (composite, retired in 10B).

Rows added in M10 (as new ledger rows):

- `paper.sec5.confluence.path_insensitive_inheritance` (new, 10A).
- `paper.sec5.confluence.no_duplicate_reflected_holds` (new, 10A).
- `paper.sec5.confluence.world_local_consistency` (new, 10A).

Rows that M10 builds on directly:

- `holdsCoveredByHoldsVia` decidable predicate (M7 Phase 7D.3) for sub-claim (i) path-insensitive inheritance.
- `safekHonestAll` decidable hypothesis (M6) for sub-claim (iii) world-local consistency.
- `Mistaber.Bridge.reflected_scenarios_soundness` / `reflected_scenarios_completeness` + their abstract_implies_reflected sibling (M7/M8) for sub-claim (i).
- `Mistaber.Bridge.safek_no_permission_under_unresolved` (M6 safek surface) for sub-claim (iii).
- `RHoldsAtom` / `RScenario` snapshot shape (M4) for sub-claim (ii) `List.Nodup` check.

Rows explicitly out of scope except as §9.3 prerequisite exceptions:

- `paper.sec5.provenance.inheritance_preserves_rule_source_chain`
- `paper.sec5.provenance.derivation_source_chain_complete`
- `bridge.scenarios.typed_atoms_roundtrip_faithful`
- `artifact.kripke_rules.rule_shape_not_fact`
- `artifact.priorities.scope_override_not_ground`
- `artifact.safek.rule_shape_not_fact`
- `paper.sec5.termination`
- `paper.sec5.decidability`

---

## 4. Design decisions

### 4.1 Retire composite, add three successors (do not force composite conjunction)

The `paper.sec5.confluence` composite claim is an ASP-evaluation-order claim;
the three sub-claims are snapshot-semantic invariants. Forcing them back into a
Lean conjunction would repeat the exact mistake already corrected for
`paper.sec5.provenance` on 2026-04-21 step 4.

M10 retires the composite (status `refuted`, empty `formal_target`) with a
repair_note that:

1. Lists the three successor row IDs.
2. Explains the solver-vs-semantic distinction.
3. Records the retirement date and phase (M10 Phase 10B).

Lean Audit seed for `paper.sec5.confluence` flips to `.«refuted»` with empty
`formalTarget`, matching the `paper.sec5.provenance` retirement precedent
(Audit.lean seed shape: `⟨name, "", .«refuted»⟩` — the audit framework allows
composite-retirement rows to carry empty target).

### 4.2 Canonical row IDs + Lean symbol pins (Scheme A — child-of-retired-composite prefix)

Ledger row IDs + Lean symbols:

| Ledger row ID | Lean symbol |
|---|---|
| `paper.sec5.confluence.path_insensitive_inheritance` | `Mistaber.Bridge.paper_sec5_confluence_path_insensitive_inheritance` |
| `paper.sec5.confluence.no_duplicate_reflected_holds` | `Mistaber.Bridge.paper_sec5_confluence_no_duplicate_reflected_holds` |
| `paper.sec5.confluence.world_local_consistency` | `Mistaber.Bridge.paper_sec5_confluence_world_local_consistency` |

Row ID last segment matches Lean symbol last segment exactly. No M9-style seed/
theorem reconciliation pass.

Python strict-gate mirror naming:

| Row ID | Python gate |
|---|---|
| `paper.sec5.confluence.path_insensitive_inheritance` | `_check_path_insensitive_inheritance` |
| `paper.sec5.confluence.no_duplicate_reflected_holds` | `_check_no_duplicate_reflected_holds` |
| `paper.sec5.confluence.world_local_consistency` | `_check_world_local_consistency` |

File placement: Task 0 decides — each Lean symbol lives in `namespace
Mistaber.Bridge` inside the file that matches its layer (Scenarios.lean most
likely for (i) and (ii); Safek.lean or Scenarios.lean for (iii)).

### 4.3 Natural theorem shape per successor (Posture A)

Each sub-claim uses the theorem shape that matches its actual content:

- **(ii) no_duplicate_reflected_holds — Pure-Decidable.** Stated as "every scenario in `s.scenarios` has `List.Nodup sc.holds`" (with appropriate comparison — `RHoldsAtom`-level equality, constructible from the M4 structured typed-atom shape). Theorem consumes the decidable hypothesis as a pass-through (same shape as M7 Phase 7D.1 `grounded_accessible_agrees_with_edges`). Python gate checks `List.Nodup` on live snapshot.

- **(iii) world_local_consistency — Hypothesis-bearing.** Stated as "under `safekHonestAll s` (M6 hypothesis) and a new decidable `worldLocalIssurHeterDisjoint s` predicate covering the non-overlap clause modulo safek resolution, no world has both `asserts(W, issur(...))` and `asserts(W, heter(...))` active at the same subject modulo safek resolution." Theorem body does semantic work: destructure the Kripke-layer `holds` or the reflected `holdsVia` cover to show the disjointness clause.

- **(i) path_insensitive_inheritance — Hypothesis-bearing.** Stated as "under `holdsCoveredByHoldsVia sc` (M7 Phase 7D.3) and `inheritedParentSupport s sc` (M6 Phase A), the reflected `sc.holds` atom set equals the set computed by reflected inheritance along any equivalent clingo solve order." Exact statement shape decided at Task 0 / 10A.2; the theorem must quantify universally over scenarios and rule out path-dependent atom emission.

Strict-gate mirror mandatory for all three (audit architecture per M9 9A
correction). Gates follow the M7 Phase 7A / 7D.1 pattern: function in
`tools/lean_audit/generate_report.py`, wired into strict-mode dispatch, covered
by pytest regressions.

### 4.4 Zero-axiom contract preserved, no new axioms

All three successors axiom-free via `#print axioms`. `trustedKernelAxioms :=
[]` unchanged. No `axiom` declarations introduced anywhere. Decidable
instances constructed without `Classical.dec*`; proof bodies avoid `simp_all`
on structure equalities, `.mk.injEq`, and wildcard match arms on
payload-carrying inductives.

### 4.5 Bounded Sweep-2 ledger cleanup

In 10B, inspect every `paper.sec5.*` row (approx 13 rows on the ledger). Touch
only those whose `source_form` or `repair_note` is still materially overstated
relative to the proved / split / retired target. Honest rows — including the
vast majority — are left alone.

Sweep-2 is ledger-prose-only: no status changes, no `formal_target` changes,
no row additions or deletions. Change reviewed at 10B close-review for false
positives (prose rewrites for drift-for-drift's-sake are rejected).

### 4.6 No new strict gate for Sweep-2

Sweep-2 only touches narrative text in the ledger. No Lean changes, no Python
gate additions. Strict-gate mirrors are required only for the three new
hypothesis-bearing / decidable successor rows (10A, not 10B).

### 4.7 Honest-split fallback always on

Per spec §9 (Risks): each of the three successors has independent §9.2
fallback authorization. Sub-claim (i) additionally has an explicit §9.3
stop-and-escalate clause for M11 prerequisite-exception risk. Composite
retirement proceeds regardless of how many successors land (retirement is
about composite-shape honesty, not proof progress).

### 4.8 No abstract-model confluence theorem

A Lean theorem of the form "any two `holds` proofs at the same proposition
are equal" would hold trivially by proof-irrelevance and would NOT prove
anything about the paper's claim. Such a theorem is explicitly out of scope.

### 4.9 No speculative pre-staging

M10 is closure work for confluence. No speculative scaffolding for
M11/M12/M13. Helper lemmas are allowed only when they directly serve one of
the three in-scope successor rows or the retirement repair_note.

---

## 5. Execution shape

### 5.1 Task 0 — inline baseline + Sweep-2 inventory + per-sub-claim shape sketches

Inline read-only task. Shapes the rest of the plan. Outputs presented in a
close-review gate before Phase 10A dispatches.

Purpose:

- verify baseline numbers on post-M9 HEAD
- enumerate the Sweep-2 inspection set (every `paper.sec5.*` row) with a
  pass/fail-needs-rewrite judgment per row
- sketch the decidable predicate shape for each of the three successors
- pin the Lean file placement for each successor's theorem
- circuit-breaker check before dispatching Phase 10A

Required outputs:

- baseline verification (lake build, MistaberAudit, generate_report --strict, pytest all at expected tally)
- 13-ish-row `paper.sec5.*` inspection pass with one-line verdict per row
- per-successor predicate shape recommendation (Pure-Decidable vs Hypothesis-bearing; exact quantifier structure)
- per-successor Lean file placement decision (Scenarios.lean / Safek.lean / new file)
- per-successor strict-gate sketch (snapshot field access, gate error message shape)
- circuit-breaker verdict (default: PASS — non-trivial modules ≤ 3)

Hard rule:

- if Task 0 finds a material mismatch between intended sub-claim shape and
  what the snapshot actually carries (e.g., `RHoldsAtom` does not have the
  equality needed for `List.Nodup`), M10 stops and re-plans before subagent
  dispatch. No silent retargeting.

Required inventory commands:

```
grep -En "^  - id: paper\.sec5\." lean/claims/ledger.yaml
grep -rnE "^(theorem|def|lemma|instance) (holdsCoveredByHoldsVia|(Snapshot\.)?safekHonestAll|inheritedParentSupport)\b" lean/ --include='*.lean'
grep -rn "List\.Nodup\|decidableBAll\|decidableBEx" lean/Mistaber/Bridge --include='*.lean'
grep -rn "safek_no_permission_under_unresolved\|RHoldsAtom\|RHoldsViaAtom" lean/Mistaber/Reflected lean/Mistaber/Bridge --include='*.lean'
```

Circuit-breaker (per M8/M9 precedent):

- non-trivial means any of:
  - ≥1 new helper definition
  - ≥1 signature change on an existing public symbol
  - ≥1 behavior-changing edit to `mistaber/engine/engine.py` or an audit/extractor module
- split Phase 10A further if >3 modules require non-trivial semantic edits,
  or if 10A's cascade touches both runtime engine code and more than 2
  audit/extractor modules simultaneously.

Expected default: 2 modules touched (Bridge/Scenarios.lean + possibly Bridge/
Safek.lean) + 1 audit module (generate_report.py). Well under threshold.

### 5.2 Phase 10A — three successor theorems + strict gates + pytest (batched subagent)

Purpose:

- land the three proved successor rows with Posture A per-claim shapes
- add three Python strict-gate mirrors + pytest regressions (≥3 per gate)
- add seed wiring + ledger row additions
- preserve zero-axiom contract (verified by 12-theorem regression sweep)

Required outcomes:

- `paper.sec5.confluence.no_duplicate_reflected_holds` → `proved` (sub-claim (ii), simplest; land first)
- `paper.sec5.confluence.world_local_consistency` → `proved` (sub-claim (iii), hypothesis-bearing via safek surface)
- `paper.sec5.confluence.path_insensitive_inheritance` → `proved` (sub-claim (i), hypothesis-bearing; highest §9.3 risk; land last)

Task ordering (ii → iii → i) is deliberate: land the lowest-risk warm-up
first, carry the highest-risk §9.3-exception candidate last so the phase
can honest-stop cleanly if (i) trips the M11 prerequisite clause.

Tasks inside Phase 10A:

- 10A.0: sub-claim (ii) — definition + Decidable instance + theorem + strict gate + tests + ledger row + Audit.lean seed.
- 10A.1: sub-claim (iii) — definition + Decidable instance + theorem + strict gate + tests + ledger row + Audit.lean seed.
- 10A.2: sub-claim (i) — definition + Decidable instance + theorem + strict gate + tests + ledger row + Audit.lean seed.
- 10A.3: zero-axiom regression sweep across 12+ representative theorems (11 M5-M9 + the three new successors).
- 10A.4: post-phase gate sweep (lake build, MistaberAudit, generate_report --strict, pytest).

Close-review pause at phase boundary. If any sub-claim triggers §9.2 fallback
or §9.3 exception, close-review decides whether to proceed to 10B with
partial successor set or halt.

Not allowed:

- silent weakening of any successor from universal to scenario-only form
- introducing a new `axiom` declaration
- touching M11/M12 rows without explicit user authorization (§9.3)
- confluence as abstract `Prop`-irrelevance theorem
- absorbing paper source-file edits (M13 territory)

### 5.3 Phase 10B — composite retirement + Sweep-2 + README + closeout (batched subagent)

Purpose:

- retire `paper.sec5.confluence` with honest successor-naming repair_note
- run Sweep-2 audit, rewrite `paper.sec5.*` rows that are still overstated
- update README Current-state + Milestone 10 roadmap block
- update composite retirement list with partial-successor-status narrative if 10A fallback fired

Required outcomes:

- `paper.sec5.confluence` row: `status: refuted`, empty `formal_target`, repair_note rewritten per §4.1.
- Audit.lean seed for `paper.sec5.confluence` flipped to `.«refuted»` with empty target.
- Sweep-2: 0-2 rows touched (narrative-only edits); rest left alone.
- README:
  - `Current state` block updated to post-M10 tally (one of the four rows in §6).
  - `Milestone 10` block rewritten with Goal/Scope/Outcome retrospective style.

Tasks inside Phase 10B:

- 10B.1: retire composite row + Audit.lean seed flip.
- 10B.2: Sweep-2 audit + targeted source_form / repair_note rewrites.
- 10B.3: README `Current state` block update + Milestone 10 block rewrite.
- 10B.4: post-phase gate sweep (lake build, MistaberAudit, generate_report --strict, pytest).

Close-review pause at phase boundary. Final-task closeout follows.

---

## 6. Expected ledger delta

Starting state (post-M9, `4d5b66c`):

- `proved 45 / refuted 7 / blocked 3 / artifact 4 / deferred 2 / underspecified 0`
- Total rows: 61

`paper.sec5.confluence` retired in 10B regardless (refuted +1). Three
successor rows seeded; each either proved or blocked-by-bridge.

Per successor-count outcome:

| Successors landed | proved | refuted | blocked | artifact | deferred | Total rows |
|---|---|---|---|---|---|---|
| 0 | 45 | 8 | 5 | 4 | 2 | 64 |
| 1 | 46 | 8 | 4 | 4 | 2 | 64 |
| 2 | 47 | 8 | 3 | 4 | 2 | 64 |
| 3 (milestone success) | 48 | 8 | 2 | 4 | 2 | 64 |

§9.3 M11-prerequisite-exception on sub-claim (i) produces the 2-successors
row (if (ii) and (iii) close, (i) blocked under named M11 dependency).

Sweep-2 touches 0-2 additional `paper.sec5.*` rows with `source_form` or
`repair_note` text edits only — no status changes, tally unaffected.

Rows expected to remain blocked after M10 (minimum):

- `paper.sec5.provenance.inheritance_preserves_rule_source_chain` (M11)
- `paper.sec5.provenance.derivation_source_chain_complete` (M11)

Rows expected to remain artifact-mismatch after M10:

- `bridge.scenarios.typed_atoms_roundtrip_faithful` (M11)
- `artifact.kripke_rules.rule_shape_not_fact` (M11)
- `artifact.priorities.scope_override_not_ground` (M11)
- `artifact.safek.rule_shape_not_fact` (M11)

Any change to those expectations must be treated as an explicit §9.3
prerequisite exception, not milestone drift.

---

## 7. Zero-axiom contract and proof discipline

M10 preserves the current policy unchanged:

- `trustedKernelAxioms := []`
- every newly proved row must have empty `axiomsUsed`
- no new `axiom` declarations

Carry-forward proof discipline:

- avoid `simp_all` and structure-injectivity paths that pull `propext`
- avoid `.mk.injEq`
- avoid wildcard `| _ => ...` matches over payload-carrying inductives
- prefer direct `cases`, `rfl`, `subst`, explicit helper lemmas,
  list-induction / explicit-arm proofs, `List.decidableBAll` /
  `List.decidableBEx` / `String.decEq` chains

Additional M10 rule:

- decidable predicates for successor (ii) and any helper in (i) / (iii) must
  be constructed without `Classical.dec*`
- strict-gate mirrors are Python-side enforcement of hypotheses; they are not
  the theorem itself — the Lean theorem still quantifies universally

Post-phase regression:

- 12-theorem `#print axioms` sweep in 10A.3 covers 11 M5-M9 representative
  proved theorems + the three new successors. All must report `... does not
  depend on any axioms`.

---

## 8. Acceptance criteria

M10 is complete only if all of these are true:

1. `paper.sec5.confluence` is `refuted` (composite retired) with repair_note naming successors + solver-vs-semantic distinction.
2. At least one successor row in `{path_insensitive_inheritance, no_duplicate_reflected_holds, world_local_consistency}` is `proved` (see §9.4 for the partial-close / milestone-blocker exit rules; §9.1–§9.3 cover per-sub-claim risks).
3. Every newly proved successor row has empty `axiomsUsed`.
4. Each successor that is `proved` has a Lean theorem at the exact symbol name listed in §4.2.
5. Every successor row (proved OR blocked-by-bridge under fallback) has a Python strict-gate mirror at the exact name listed in §4.2, wired into `generate_report.py --strict`. Rationale: the gate is what makes the predicate decidable on the live snapshot and is the load-bearing evidence behind ANY status — for proved rows, it enforces the hypothesis; for blocked-under-diagnosis rows, it documents and re-checks whether the invariant holds on the current snapshot (distinguishing "can't prove theoretically" from "false on live snapshot"). Gate-absence would mean the invariant wasn't even checked.
6. Every strict gate (whether its row landed proved or blocked) has ≥3 pytest regressions (pass / fail / vacuous or edge cases).
7. No theorem silently weakened from universal to scenario/extensional form.
8. No M11 / M12 work absorbed without explicit §9.3 declaration and user authorization.
9. No edits to `paper/sections/05-formal-properties.tex`.
10. `lake build` passes (24 jobs).
11. `lake exe MistaberAudit` passes with non-empty axiomsUsed = 0.
12. `python3 -m tools.lean_audit.generate_report --strict` passes.
13. `pytest tools/lean_audit/tests -q` passes (148 baseline + 9 or more new cases).
14. Sweep-2 narrative edits (if any) are reviewed at 10B close-review and judged non-drift by the reviewer.
15. `lean/README.md` `Current state` and `Milestone 10` blocks updated to post-M10 state.

---

## 9. Risks and open questions

### 9.1 Sub-claim (ii) non-duplication may fail on live snapshot

If the live snapshot's `sc.holds` lists actually contain duplicates for some
scenario (clingo emission order, extractor behavior), the strict gate flags a
real runtime / extractor issue — not a theorem issue. Per spec §9.2 honest
fallback: keep the (ii) row `blocked-by-bridge` under a refined diagnosis
(naming which scenarios duplicate and what the duplicate atoms are), rewrite
the repair_note, proceed with (i) and (iii) and the composite retirement.

Do NOT weaken the theorem to "no duplicates up to equivalence" — that would
be silent weakening.

### 9.2 Sub-claim (iii) world-local consistency may need safek surface extension

M6's `safekHonestAll` + `safek_no_permission_under_unresolved` may not quite
cover "never coexist modulo safek resolution." If (iii)'s theorem needs a
modest extension of the safek surface (new decidable predicate on
`s.scenarios` characterizing the disjointness clause), it is in scope for
10A.1.

If the required extension appears to touch the existing `safek_*` proved
theorems (not just add new predicates), the close-review decides whether
that's an M10 scope extension or an honest-fallback stop. Default: stop and
keep (iii) blocked under refined diagnosis; do not rewrite M6 proofs during M10.

### 9.3 Sub-claim (i) path-insensitive inheritance may require M11 prerequisite exception

The most likely exception class: the theorem's universal quantifier needs
`bridge.scenarios.typed_atoms_roundtrip_faithful` (currently M11
artifact-mismatch territory) to establish atom-set equality across
clingo solve orders.

If 10A.2 reveals this dependency:

- HALT the task
- Report BLOCKED with the exact M11 row the composition would require touching
- Do NOT touch the M11 row
- Wait for inline user authorization before absorbing the M11 work (with explicit prerequisite-exception declaration in spec / plan / evidence)
- If authorization denied, keep (i) blocked under a refined post-10A diagnosis naming the exact M11 dependency; proceed with (ii) + (iii) + retirement

This is the spec §9.3 M9 precedent extended to M10 sub-claim (i).

### 9.4 Honest fallback for all sub-claims is pre-authorized (with milestone-acceptance floor)

Per §9.1 and §9.2 and §9.3: any sub-claim that cannot close honestly stays
`blocked-by-bridge` under a refined diagnosis. The milestone does NOT force
promotion. The composite retirement proceeds regardless of how many
successors land — retirement is about composite-shape honesty.

Milestone acceptance (per §8.2) requires at least 1 successor `proved`.
Possible outcomes:

- 3 successors proved = milestone success (full close).
- 2 successors proved = milestone success (partial close); evidence doc records which row stayed blocked and why.
- 1 successor proved = milestone success (partial close); evidence doc records the two blocked rows and their diagnoses.
- 0 successors proved = milestone BLOCKER — NOT a closeout state. The composite retirement is still honest, but the milestone's §2 Goal #2 ("prove the three successor rows honestly") is not met. Halt phase 10B before closeout; report to user with all three refined diagnoses; re-plan or re-scope before attempting closeout. This is strictly a stop-and-escalate outcome, distinct from partial-close.

### 9.5 Sweep-2 judgment calls must be reviewed

Sweep-2 is a judgment call per row: "is the source_form or repair_note
materially overstated?" Close-review at 10B phase boundary specifically
catches drift-for-drift's-sake edits. Rejected Sweep-2 edits are reverted in
the same 10B close-review pass.

Sweep-2 never changes status or `formal_target`. Those are theorem-family
changes, not narrative cleanup, and they require new ledger rows or phase
scoping.
