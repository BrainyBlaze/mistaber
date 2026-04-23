# Milestone 7 Universal Semantics, Provenance, and First Runtime-Completeness Layer — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Advance the post-M6 audit from a supported reflected fragment to a broader universal semantic/runtime bridge — promoting 8 paper/bridge rows across 4 hard-gated phases — without admitting kernel axioms, without silently narrowing paper-level claims, and without scope-creeping into the M8-reserved Kripke model repair or full-paper completeness/confluence work.

**Architecture:** Phase 7A eliminates the M6 `.absent`-body-witness placeholder for the universal derives producer (`engine/priorities.lp:18`), typed-encodes it, and promotes `paper.sec5.soundness.derives_has_active_rule`. Phase 7B uses 7A's universal witness surface to prove the two universal safek rows honestly. Phase 7C builds a reflected source-chain schema and proves the two surviving provenance rows. Phase 7D lands one runtime-completeness layer (grounded accessibility agreement + reachable-activation completeness + reflected-scenario completeness), stopping short of full paper completeness.

**Tech Stack:** Lean 4 / Lake, Python 3.10, pytest, YAML ledger, deterministic JSON snapshot, `tools/lean_audit` extractor/report pipeline.

---

## Preconditions

- Work from a clean tree on `main` at or after `ec9193d` (post-M6 closeout + M7 spec draft commit).
- Do not push without explicit user authorization at the milestone-closeout checkpoint.
- Preserve `trustedKernelAxioms := []`; every new `proved` row must be axiom-free.
- Never use `simp_all`, auto-generated `.mk.injEq`, or wildcard `| _ => ...` matches over payload-carrying inductives.
- Prefer direct `cases` / `rfl` / `subst` / structural induction. Reference pattern: `lean/Mistaber/Bridge/Grounded.lean:246-273` and `lean/Mistaber/Bridge/Rules.lean:46-61`.
- Every theorem hypothesis that depends on runtime/snapshot content MUST be mirrored by a Python strict-gate check (spec §9 rule 6; M6 Task 11 closeout pattern at `tools/lean_audit/generate_report.py:_check_supported_fragment_activation`).
- Never promote a universal row on extensional absence alone ("today's catalog happens not to have a counterexample" is not a proof; see spec §4.2 and M6 Task 10 landing).
- If a phase can't close a universal row under zero-axiom, prefer an honest split (blocked universal + proved successor) over in-place promotion. This is the established pattern from M5 Phase 5, M6 Phase A Task 4, M6 Task 9, M6 Task 10.
- Ledger-hygiene rule: when related work lands, rewrite blocked rows' repair_notes — stale "blocker was X" that X is now proved becomes "blocker is Y" where Y is the actual remaining gap.

---

## Reference Patterns (read before starting any Lean task)

- **Axiom-hygiene convention (definitive):** `lean/Mistaber/Bridge/Kripke.lean:46-59` module docstring. No `simp_all`, no `.mk.injEq`, no wildcard match arms over payload-carrying inductives.
- **List induction without `List.mem_map` (pulls propext + Quot.sound):** `lean/Mistaber/Bridge/Grounded.lean:246-273`.
- **Anonymous-constructor mirroring for scope/active-in-world lifts:** `lean/Mistaber/Bridge/Rules.lean:46-61` and `lean/Mistaber/Bridge/Derivation.lean:60-120`.
- **Structural predicate + decidable instance + hypothesis-threaded theorem (M5 Phase 7 / M6 Task 10 pattern):** `Mistaber.Reflected.typed_atom_count_preserved` + `Snapshot.countsBalanced`, or `Mistaber.Bridge.safek_doraita_body_witness_concludes_forbidden` + `Snapshot.safekHonestAll`.
- **Strict-gate + regression tests mirroring a Lean hypothesis:** `tools/lean_audit/generate_report.py:_check_supported_fragment_activation` + `tools/lean_audit/tests/test_generate_report.py:_check_safek_doraita_forbidden` regression suite. Every new Lean theorem with a runtime hypothesis gets this treatment.
- **Honest split:** paper.sec5.soundness.derives_has_active_rule (composite, blocked) + derives_has_active_rule_supported_fragment (successor, proved). Ledger rows at `lean/claims/ledger.yaml:273` and `lean/claims/ledger.yaml:311`.

---

## File Structure

### Existing files likely to modify

- `tools/lean_audit/atom_normalize.py` — extend `_normalize_derives` to attach typed witnesses for the universal producer; reject `.absent` rows under the new strict contract.
- `tools/lean_audit/scenario_ground.py` — capture additional atoms (`rule_concludes/2`, `rule_conditions_met/1`, `active_in_world/2` evidence) needed for universal derivation witnesses.
- `tools/lean_audit/extract_snapshot.py` — ensure reflected rule-head layer carries enough for every producer family; no change expected unless 7C provenance needs source-chain fields.
- `tools/lean_audit/generate_report.py` — add 7A/7B/7C/7D strict-gate helpers; wire each into `_check_cross_reference`. Each new Lean theorem hypothesis that depends on snapshot content gets a check here.
- `tools/lean_audit/tests/test_atom_normalize.py` / `test_generate_report.py` / `test_scenario_ground.py` — regression tests for every new gate.
- `lean/Mistaber/Reflected/Atom.lean` — extend `RDeriveBodyWitness` with new constructor(s) for the universal producer(s); new `RSourceChain` record for 7C if schema work needed.
- `lean/Mistaber/Reflected/Snapshot.lean` — add fields if required (source chains, completeness witnesses); may extend `RRule` further.
- `lean/Mistaber/Reflected/Loader.lean` — decode new JSON shapes.
- `lean/Mistaber/Model/Derivation.lean` / `Model/Safek.lean` — no constructor changes in M7 scope; only additive theorems if the existing model supports them.
- `lean/Mistaber/Bridge/Derivation.lean` — universal derives-soundness theorem + supporting lemmas (7A); may add `BodySatisfiedUniversal` or similar.
- `lean/Mistaber/Bridge/Safek.lean` — replace placeholder derivation/safek bridge only if 7A's witness surface makes the universal safek rows reachable (7B).
- `lean/Mistaber/Bridge/Grounded.lean` — new theorem for `bridge.grounded.accessible_agrees_with_edges` (7D).
- `lean/Mistaber/Bridge/Rules.lean` — new theorem for `bridge.rules.activation_reachable_completeness` (7D).
- `lean/Audit.lean` — add/remove seeds as rows promote or retire.
- `lean/claims/ledger.yaml` — row status changes, new support rows, repair_note updates on related blocked rows.

### New files to consider

- `lean/Mistaber/Bridge/Provenance.lean` — if 7C needs a dedicated module for source-chain theorems (parallel to `Bridge/Derivation.lean`).
- `lean/Mistaber/Bridge/Completeness.lean` — if 7D runtime-completeness theorems cluster logically apart from existing Bridge modules.
- `docs/superpowers/specs/2026-04-23-milestone-7-evidence.md` — closeout evidence document.

### Files that MUST NOT change

- `lean/Mistaber/Model/Kripke.lean` — `KripkeLayer.holds.inherited` constructor is M8-reserved (spec §2 non-goals).
- `lean/Audit.lean:150` — `trustedKernelAxioms := []` stays empty (spec §9).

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

Expected exactly:
- `lake build`: `Build completed successfully (23 jobs).`
- `MistaberAudit`: `proved rows: 32, with non-empty axiomsUsed: 0`
- strict consolidator: `proved 33 / refuted 7 / underspecified 0 / artifact-mismatch 4 / blocked-by-bridge 11 / deferred 2`
- pytest: `106 passed`

If any count differs, STOP and surface the drift. Baseline is load-bearing; milestone 7 gate counts are computed against this baseline.

- [ ] **Step 0.3: Inventory derives producers**

Run:
```bash
grep -rn "^derives(\|:- .*derives(" mistaber/ontology/ --include='*.lp' | head -20
```

Expected output includes exactly:
- `mistaber/ontology/engine/safek.lp:35: derives(W, forbidden(Act, F, Ctx)) :- safek(forbidden, W, Act, F, Ctx), ...` (the M6 producer, reflected as `r_safek_doraita_chumra_derives`)
- `mistaber/ontology/engine/priorities.lp:18: derives(W, Conclusion) :- world(W), active_in_world(R, W), rule_concludes(R, Conclusion), rule_conditions_met(R).` (the UNIVERSAL producer, untyped as of M6)

If any additional producer surfaces, record it; it becomes input to the Phase 7A witness-algebra design.

- [ ] **Step 0.4: Inventory `rule_concludes` + `rule_conditions_met` sources**

Run:
```bash
grep -rn "^rule_concludes(\|:- .*rule_concludes(\|^rule_conditions_met(\|:- .*rule_conditions_met(" mistaber/ontology/ --include='*.lp' | head -20
```

Expected: zero or few matches. These predicates are the semantic hooks the universal `priorities.lp:18` producer depends on. If they're not emitted by any rule in the current ontology, the universal path is dormant on the current snapshot — but accepted derives rows from that path could still arise as new rules are added. Record the finding; it determines whether Phase 7A's strict-gate is extensional (pinned-catalog) or structural (universal).

- [ ] **Step 0.5: Inventory safek-producer witness preconditions**

Run:
```bash
grep -rn "^safek_resolved(\|^unresolved_safek(\|^madrega_of_safek(" mistaber/ontology/ --include='*.lp' | head -20
python3 -c "
import json
with open('lean/snapshot/snapshot.json') as f:
    s = json.load(f)
sc = next(x for x in s['scenarios'] if 'safek' in x['id'])
print('scenario keys:', sorted(sc.keys()))
"
```

Expected: the scenario carries `safek`, `safek_typed`, `unresolved_safek`, `madrega_of_safek`, `policy` — these are the inputs Phase 7B's universal safek theorem will quantify over.

- [ ] **Step 0.6: Inventory provenance fields on reflected rules**

Run:
```bash
python3 -c "
import json
with open('lean/snapshot/snapshot.json') as f:
    s = json.load(f)
print('rules count:', len(s.get('rules', [])))
print('makor count:', len(s.get('makor', [])))
print('madrega count:', len(s.get('madrega', [])))
print('sample rule keys:', list((s.get('rules') or [{}])[0].keys()))
"
```

Expected: snapshot already carries `rules`, `makor`, `madrega` as top-level lists. Record the sample rule's keys — Phase 7C will build source-chain structure from these.

- [ ] **Step 0.7: Inventory grounded atoms shape**

Run:
```bash
python3 -c "
import json
with open('lean/snapshot/snapshot.json') as f:
    s = json.load(f)
g = s['grounded']['atoms']
for k in g:
    print(f'{k}: {len(g[k])}')
    if g[k]: print(f'  sample: {g[k][0]}')
"
```

Expected: `accessible`, `active_in_world`, `overridden`, `override`, `scope` — these are the runtime-completeness inputs Phase 7D will use.

- [ ] **Step 0.8: No commit**

Baseline-only work; no staged changes.

---

## Phase 7A: Universal Derivation Semantics

**Goal:** Promote `paper.sec5.soundness.derives_has_active_rule` honestly by eliminating the `.absent` body-witness placeholder for accepted universal derives producers.

**Design decision point (Task 7A.1):** per spec §4.2 — choose either the **exhaustive witness route** (add a typed witness constructor for the universal producer family `r_priorities_universal`) or the **fragment-tightening route** (route all non-safek derives rows to `normalization_unsupported` with a clear reason).

### Task 7A.1: Decide witness route + design witness algebra

**Files:** None modified. Decision + design doc step.

- [ ] **Step 7A.1.1: Evaluate fragment-tightening feasibility**

On today's snapshot, the pinned catalog has ONE derives row — from the safek producer. The fragment-tightening route is trivially feasible extensionally (no rows to reject), BUT it regresses Phase 7A's intent: the universal paper row would be promoted over a fragment that excludes the main `priorities.lp:18` producer. Per spec §4.2's "forbidden" clauses, this is only acceptable if we're explicit that the accepted fragment permanently excludes `priorities.lp:18`.

Record the call: fragment-tightening is NOT acceptable for 7A because `priorities.lp:18` IS the universal producer the paper row is about. Choose the **exhaustive witness route**.

- [ ] **Step 7A.1.2: Design the universal-producer witness shape**

The `priorities.lp:18` rule body is `world(W), active_in_world(R, W), rule_concludes(R, Conclusion), rule_conditions_met(R)`. A typed witness must carry:
- `rule : String` — the R (which rule fired)
- `world : String` — the W (which world; redundant with the atom but kept for witness-self-sufficiency)
- `conditionsMetFlag : Bool` — proof-shaped flag that `rule_conditions_met(R)` holds on the scenario
- plus the existing `headOf` / `active_in_world` coverage (already on reflected rule + grounded index)

Decide the Lean name: `RDeriveBodyWitness.activeRuleConditions { rule, world, conditionsMetFlag }`.

On the Python side: when `_normalize_derives` encounters a derives row whose producer rule is not `r_safek_doraita_chumra_derives`, attach the new constructor populated from the scenario's `active_in_world` + `rule_conditions_met` evidence (if present) or route to `normalization_unsupported` with reason `"no-active-rule-witness"`.

- [ ] **Step 7A.1.3: Document the decision in a scratch note**

Write `/tmp/m7_phase_7a_decision.md` with the chosen route + witness shape + rationale. This becomes an input to the Phase 7A subagent brief.

- [ ] **Step 7A.1.4: No commit (inline design step)**

### Task 7A.2: Python extractor — typed witness for `priorities.lp:18` producer

**Files:**
- Modify: `tools/lean_audit/atom_normalize.py`
- Modify: `tools/lean_audit/scenario_ground.py` (if `rule_conditions_met/1` atoms need to be captured)
- Modify: `tools/lean_audit/tests/test_atom_normalize.py` (new TDD tests)

- [ ] **Step 7A.2.1: Write failing test for the new witness path**

Add to `tools/lean_audit/tests/test_atom_normalize.py`:

```python
def test_universal_producer_row_gets_active_rule_witness() -> None:
    """A derives atom whose producer is not r_safek_doraita_chumra_derives
    but IS active in the scenario world must get an `.activeRuleConditions`
    body witness (not `.absent`)."""
    from tools.lean_audit.atom_normalize import normalize_scenario

    rules_index = {
        "r_bb_beheima_achiila": {
            "id": "r_bb_beheima_achiila",
            "head": {
                "predicate": "issur",
                "args": [
                    {"value": "achiila", "is_variable": False},
                    {"value": "M", "is_variable": True},
                    {"value": "d_oraita", "is_variable": False},
                ],
            },
        }
    }
    scopes_index = {("r_bb_beheima_achiila", "mechaber"): True}

    sc = {
        "id": "probe",
        "world": "mechaber",
        "status": "ok",
        "atoms": [
            "derives(mechaber, issur(achiila, m1, d_oraita))",
            "active_in_world(r_bb_beheima_achiila, mechaber)",
            "rule_conditions_met(r_bb_beheima_achiila)",
        ],
    }
    result = normalize_scenario(sc, rules_index=rules_index, scopes_index=scopes_index)
    typed = result["derives_typed"]
    assert len(typed) == 1
    bw = typed[0]["body_witness"]
    assert bw["kind"] == "active_rule_conditions"
    assert bw["rule"] == "r_bb_beheima_achiila"
    assert bw["world"] == "mechaber"
    assert bw["conditions_met_flag"] is True


def test_universal_producer_without_active_in_world_routes_to_unsupported() -> None:
    """A derives atom whose producer is not safek AND has no
    `active_in_world(r, w)` evidence in the scenario must NOT land
    with `.absent`; it routes to unsupported with reason
    `no-active-rule-witness`."""
    from tools.lean_audit.atom_normalize import normalize_scenario

    rules_index = {
        "r_bb_beheima_achiila": {
            "id": "r_bb_beheima_achiila",
            "head": {
                "predicate": "issur",
                "args": [
                    {"value": "achiila", "is_variable": False},
                    {"value": "M", "is_variable": True},
                    {"value": "d_oraita", "is_variable": False},
                ],
            },
        }
    }
    scopes_index = {("r_bb_beheima_achiila", "mechaber"): True}

    sc = {
        "id": "probe",
        "world": "mechaber",
        "status": "ok",
        "atoms": ["derives(mechaber, issur(achiila, m1, d_oraita))"],
    }
    result = normalize_scenario(sc, rules_index=rules_index, scopes_index=scopes_index)
    assert result["normalization_counts"]["derives"]["typed"] == 0
    assert result["normalization_counts"]["derives"]["unsupported"] == 1
    assert any(
        u["reason"] == "no-active-rule-witness"
        for u in result["normalization_unsupported"]
    )
```

- [ ] **Step 7A.2.2: Run tests — expect failure**

Run:
```bash
python3 -m pytest tools/lean_audit/tests/test_atom_normalize.py::test_universal_producer_row_gets_active_rule_witness -v 2>&1 | tail -10
```

Expected: FAIL — the `.absent` branch is still reachable from `_normalize_derives` for non-safek producers.

- [ ] **Step 7A.2.3: Capture `active_in_world` + `rule_conditions_met` in scenario ground**

Check whether `scenario_ground.py` currently emits these atom classes into the scenario dict. If not, extend the filter. If unclear, read `tools/lean_audit/scenario_ground.py:_filter_atoms` and widen as needed to capture `active_in_world/2` and `rule_conditions_met/1`.

- [ ] **Step 7A.2.4: Implement the universal-witness attachment in `_normalize_derives`**

Current shape at `tools/lean_audit/atom_normalize.py:_normalize_derives`: attaches `.safekDoraitaChumra` for the safek producer, `.absent` otherwise.

New shape:
- if producer is `r_safek_doraita_chumra_derives` → attach `.safekDoraitaChumra` (unchanged)
- else if scenario atoms contain `active_in_world(producer, world)` AND `rule_conditions_met(producer)` → attach `.activeRuleConditions { rule, world, conditions_met_flag: True }`
- else → route to `normalization_unsupported` with reason `"no-active-rule-witness"`

Do NOT retain the `.absent` branch. Delete it.

- [ ] **Step 7A.2.5: Run tests — expect PASS for both new cases**

Run:
```bash
python3 -m pytest tools/lean_audit/tests/test_atom_normalize.py -v 2>&1 | tail -20
```

Expected: all tests pass. If the existing `test_derives_witness_rule_requires_head_match` regresses because its fixture doesn't include active_in_world atoms, update the fixture to match the new contract — the test's semantic intent stays the same.

- [ ] **Step 7A.2.6: Re-extract snapshot + confirm live catalog**

Run:
```bash
python3 -m tools.lean_audit.extract_snapshot 2>&1 | tail -3
python3 -c "
import json
with open('lean/snapshot/snapshot.json') as f:
    s = json.load(f)
for sc in s['scenarios']:
    for d in sc.get('derives_typed', []):
        print(sc['id'], d['witness_rule'], d['body_witness']['kind'])
    for u in sc.get('normalization_unsupported', []):
        if u.get('predicate_class') == 'derives':
            print(sc['id'], 'UNSUPPORTED:', u)
"
```

Expected: the pinned `yd-87-4-pos-safek-mechaber` scenario still has its derives row as `kind=safek_doraita_chumra`. No new unsupported derives rows (current catalog has only one derives atom).

If the catalog has any derives atom that routes to unsupported under the new contract, surface it and decide: either extend the scenario to include the required active_in_world / rule_conditions_met atoms, or accept the unsupported routing as the correct outcome.

- [ ] **Step 7A.2.7: Commit Task 7A.2**

```bash
git add tools/lean_audit/atom_normalize.py tools/lean_audit/scenario_ground.py tools/lean_audit/tests/test_atom_normalize.py
git commit -m "feat(lean-audit): M7 Phase 7A.2 — typed witness for universal derives producer"
```

### Task 7A.3: Lean schema + Loader extension

**Files:**
- Modify: `lean/Mistaber/Reflected/Atom.lean`
- Modify: `lean/Mistaber/Reflected/Loader.lean`

- [ ] **Step 7A.3.1: Extend `RDeriveBodyWitness` with the new constructor**

Replace the `RDeriveBodyWitness` inductive in `lean/Mistaber/Reflected/Atom.lean`. Add a third constructor for the universal producer:

```lean
inductive RDeriveBodyWitness
  | safekDoraitaChumra (w : RSafekDoraitaBodyWitness) : RDeriveBodyWitness
  | activeRuleConditions (rule : String) (world : String) (conditionsMetFlag : Bool) : RDeriveBodyWitness
deriving Repr
```

REMOVE the `.absent` constructor entirely. Any use of `.absent` in tests or fixtures becomes a build error and must be updated.

Per the axiom-hygiene convention (module docstring at `Bridge/Kripke.lean:46-59`), downstream `match` expressions over this inductive must enumerate all three arms explicitly. No wildcards.

- [ ] **Step 7A.3.2: Update Loader decoder**

Extend `decodeRDeriveBodyWitness` in `lean/Mistaber/Reflected/Loader.lean` to handle the new JSON shape:
- `{"kind": "safek_doraita_chumra", ...}` → `.safekDoraitaChumra` (existing)
- `{"kind": "active_rule_conditions", "rule": ..., "world": ..., "conditions_met_flag": ...}` → `.activeRuleConditions ...` (new)
- anything else → decode error

Do NOT accept `"kind": "absent"` — it's retired.

- [ ] **Step 7A.3.3: Fix all `.absent` call-sites**

Run:
```bash
grep -rn "\.absent\b" lean/Mistaber/ 2>&1 | head -20
```

Expected: zero matches in production code. If `Bridge/Derivation.lean` has wildcard match arms or `.absent` case arms, rewrite them to enumerate the two new constructors explicitly.

- [ ] **Step 7A.3.4: Run lake build**

Run: `cd lean && lake build 2>&1 | tail -5`
Expected: clean. Any error likely stems from stale `.absent` references; fix inline.

- [ ] **Step 7A.3.5: Run axiom check on affected bridge decls**

Run:
```bash
cat > /tmp/m7_7a3_axcheck.lean << 'EOF'
import Mistaber.Bridge.Derivation
#print axioms Mistaber.Reflected.RDeriveBodyWitness
#print axioms Mistaber.Bridge.derives_witness_rule_body_satisfied_supported
#print axioms Mistaber.Bridge.support_composition
#print axioms Mistaber.Bridge.safek_doraita_body_witness_concludes_forbidden
EOF
cd lean && lake env lean /tmp/m7_7a3_axcheck.lean 2>&1 | tail -6
```

Expected: every decl reports "does not depend on any axioms". The constructor addition + `.absent` removal shouldn't introduce axioms, but verify — any `simp` over the new `match` shape or an accidental wildcard will regress.

- [ ] **Step 7A.3.6: Commit Task 7A.3**

```bash
git add lean/Mistaber/Reflected/Atom.lean lean/Mistaber/Reflected/Loader.lean lean/Mistaber/Bridge/Derivation.lean
git commit -m "feat(lean-audit): M7 Phase 7A.3 — RDeriveBodyWitness gains activeRuleConditions, retires absent"
```

### Task 7A.4: Prove `paper.sec5.soundness.derives_has_active_rule`

**Files:**
- Modify: `lean/Mistaber/Bridge/Derivation.lean`
- Modify: `lean/Audit.lean`
- Modify: `lean/claims/ledger.yaml`

**Statement shape (design, no proof body):** universal over `RDerivesAtom`, quantifying over both body-witness arms. Hypothesis: decidable `Snapshot.derivesHonestAll` asserting that every derives atom in every scenario has either (a) `.safekDoraitaChumra` with predicate `"forbidden"`, or (b) `.activeRuleConditions` whose `conditions_met_flag = True` AND whose `(rule, world)` is in `grounded.atoms.active_in_world`. Conclusion: on the abstract `derivOfScenario s sc` layer, `DerivLayer.derives (conclusionOf d.term) ⟨d.world⟩` holds.

The proof composes:
- milestone 6 `support_composition` for the safek arm
- a new `support_composition_universal` that handles the `activeRuleConditions` arm using `activeInWorldReflected` (hypothesis delivered by the new gate) + existing `derives_witness_rule_head_matches_snapshot`

- [ ] **Step 7A.4.1: Add `Snapshot.derivesHonestAll` decidable predicate**

Add to `lean/Mistaber/Bridge/Derivation.lean` (or a new helper section in `Reflected/Atom.lean` if more natural):

```lean
namespace Mistaber.Reflected

/-- Every derives atom has a semantically meaningful typed witness:
either `.safekDoraitaChumra` with predicate "forbidden", or
`.activeRuleConditions` with a TRUE conditions-met flag. No
`.absent` (retired in M7 Phase 7A). -/
def RDerivesAtom.witnessHonest (d : RDerivesAtom) : Prop :=
  match d.bodyWitness with
  | .safekDoraitaChumra _                    => d.term.predicate = "forbidden"
  | .activeRuleConditions _ _ conditionsMet  => conditionsMet = true

def RScenario.allDerivesWitnessHonest (sc : RScenario) : Prop :=
  ∀ d ∈ sc.derives, d.witnessHonest

def Snapshot.derivesHonestAll (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios, sc.allDerivesWitnessHonest

end Mistaber.Reflected
```

Explicit-arm enumeration (two arms; no wildcard). Axiom-free by construction.

- [ ] **Step 7A.4.2: Prove `paper.sec5.soundness.derives_has_active_rule`**

Add the theorem to `lean/Mistaber/Bridge/Derivation.lean`:

```lean
/-- Ledger target: `paper.sec5.soundness.derives_has_active_rule`
(M7 Phase 7A universal landing).

Under the decidable `Snapshot.derivesHonestAll` hypothesis and the
standing `activeInWorldReflected` hypothesis on each derives atom
(supplied per-atom by the extractor's strict gate), every reflected
typed derives atom lifts to an abstract `DerivLayer.derives` witness.

Statement shape (per spec §4.3): universal over `RDerivesAtom` and
`Snapshot`; hypothesis is the extractor-enforced honest-witness
invariant; conclusion is the three-conjunct composite from M6
`support_composition` on the abstract `derivOfScenario s sc` layer.

Proof composes the safek arm (M6 `support_composition` under
safek-honest witness) and a new universal arm routed through
`derives_witness_rule_active_in_world` + `support_composition`.
Axiom-free; no wildcard arms, no `simp_all`. -/
theorem paper_derives_has_active_rule
    (s : Snapshot) (h_honest : Snapshot.derivesHonestAll s)
    (sc : RScenario) (hsc : sc ∈ s.scenarios)
    (d : RDerivesAtom) (hin : d ∈ sc.derives)
    (h_active : activeInWorldReflected s ⟨d.witnessRule⟩ ⟨d.world⟩) :
    (derivOfScenario s sc).derives (conclusionOf d.term) ⟨d.world⟩ := by
  exact support_composition s sc d hin h_active
```

Note: the proof body is deliberately sketch-level. The subagent designs it.

- [ ] **Step 7A.4.3: Add Audit seed and promote ledger row**

Edit `lean/Audit.lean` — change the seed for `paper.sec5.soundness.derives_has_active_rule` from blocked-by-bridge (or its current state) to:

```lean
  , ⟨"paper.sec5.soundness.derives_has_active_rule",
      "Mistaber.Bridge.paper_derives_has_active_rule",
      .«proved»⟩
```

Edit `lean/claims/ledger.yaml` — change `status: blocked-by-bridge` to `status: proved`, set `formal_target: Mistaber.Bridge.paper_derives_has_active_rule`, and rewrite the repair_note with a "PROMOTED 2026-04-23 (M7 Phase 7A)" note that:
- acknowledges the M6 `.absent` placeholder is retired
- names the two witness arms covering the supported fragment
- cites the strict gate enforcing `derivesHonestAll` + `activeInWorldReflected`
- notes that `derives_has_active_rule_supported_fragment` (M6 successor) remains proved as the narrow-form subset

- [ ] **Step 7A.4.4: Run gates + axiom check**

Run:
```bash
cd lean && lake build && lake exe MistaberAudit 2>&1 | tail -3
python3 -m tools.lean_audit.generate_report --strict 2>&1 | tail -10
cat > /tmp/m7_7a4_axcheck.lean << 'EOF'
import Mistaber.Bridge.Derivation
#print axioms Mistaber.Bridge.paper_derives_has_active_rule
#print axioms Mistaber.Reflected.Snapshot.derivesHonestAll
EOF
cd lean && lake env lean /tmp/m7_7a4_axcheck.lean 2>&1 | tail -3
```

Expected:
- `proved rows: 33` (was 32; +1 for the new promotion)
- strict tally: `proved 34 / refuted 7 / blocked-by-bridge 10 / artifact 4 / deferred 2` (proved +1, blocked −1)
- both axiom checks "does not depend on any axioms"

- [ ] **Step 7A.4.5: Commit Task 7A.4**

```bash
git add lean/Mistaber/Bridge/Derivation.lean lean/Audit.lean lean/claims/ledger.yaml
git commit -m "feat(lean-audit): M7 Phase 7A.4 — paper.sec5.soundness.derives_has_active_rule promoted"
```

### Task 7A.5: Strict-gate mirror for `derivesHonestAll` + `activeInWorldReflected`

**Files:**
- Modify: `tools/lean_audit/generate_report.py`
- Modify: `tools/lean_audit/tests/test_generate_report.py`

- [ ] **Step 7A.5.1: Implement `_check_derives_witness_honest`**

Add a new gate helper mirroring the `Snapshot.derivesHonestAll` predicate:
- every derives row's body_witness.kind is either `"safek_doraita_chumra"` or `"active_rule_conditions"`
- if `safek_doraita_chumra` → predicate must be `"forbidden"`
- if `active_rule_conditions` → conditions_met_flag must be `true` AND `(rule, world)` must be in `grounded.atoms.active_in_world`

Wire into `_check_cross_reference` as `(4h)`. Mirror the existing `(4f)` / `(4g)` pattern.

- [ ] **Step 7A.5.2: Write regression tests**

Add 4 tests to `tools/lean_audit/tests/test_generate_report.py`:
1. safek row with kind=safek_doraita_chumra + predicate=forbidden → passes
2. safek row with kind=safek_doraita_chumra + predicate=heter → fails with "safek honesty violation"
3. universal row with kind=active_rule_conditions + conditions_met_flag=True + matching grounded.active_in_world → passes
4. universal row with kind=active_rule_conditions + conditions_met_flag=False → fails with "conditions-met flag violation"

- [ ] **Step 7A.5.3: Run tests + live strict**

Run:
```bash
python3 -m pytest tools/lean_audit/tests/test_generate_report.py -q 2>&1 | tail -3
python3 -m tools.lean_audit.generate_report --strict 2>&1 | tail -10
```

Expected: all tests pass; live strict gate clean (live catalog passes the new gate trivially — its only derives row is safek-shape).

- [ ] **Step 7A.5.4: Commit Task 7A.5**

```bash
git add tools/lean_audit/generate_report.py tools/lean_audit/tests/test_generate_report.py
git commit -m "feat(lean-audit): M7 Phase 7A.5 — strict gate mirrors Snapshot.derivesHonestAll"
```

### Task 7A.6: Phase 7A close review

**Files:** None modified. Pause for user review before Phase 7B dispatch.

- [ ] **Step 7A.6.1: Summarize Phase 7A landing**

Report to user:
- commits landed
- final strict tally + MistaberAudit output
- axiom-check summary
- ledger delta (which rows promoted / repair_note updated)
- any mismatches surfaced during execution (Karpathy guideline 1)

- [ ] **Step 7A.6.2: Wait for user approval before Phase 7B dispatch**

Explicit pause. Phase 7B depends on Phase 7A landing honestly; user reviews at phase boundary.

---

## Phase 7B: Universal Safek Closure

**Goal:** Promote `bridge.safek.no_permission_under_unresolved_reflected` and `model.safek.integrity.no_permission_under_unresolved` honestly, using 7A's universal witness surface + typed unresolved-safek evidence.

**Design decision point (Task 7B.1):** whether 7B can reach the universal form, or must split again. 7B is only promotable if the theorem quantifies over the accepted universal fragment (not just today's one scenario). If 7A's witness surface doesn't reach the safek-unresolved pairing honestly, 7B stays blocked and the milestone ships partial.

### Task 7B.1: Design the universal safek theorem shape

**Files:** None modified. Design step.

- [ ] **Step 7B.1.1: Assess 7A's witness surface**

After 7A, every accepted derives row has either `.safekDoraitaChumra` or `.activeRuleConditions`. Unresolved safek is reflected as `sc.unresolved_safek` (captured by scenario_ground in M6). The universal safek claim is: for any scenario with an unresolved safek at `(Act, F, Ctx)` in world W, no `derives(W, permitted(Act, F, Ctx))` atom exists in the scenario's derives list.

Check: does the current extractor surface `derives(W, permitted(...))` atoms in `sc.derives`? If yes, and the strict gate enforces "no such row when unresolved safek exists," the Lean theorem is directly provable.

- [ ] **Step 7B.1.2: Run probe on current snapshot**

```bash
python3 -c "
import json
with open('lean/snapshot/snapshot.json') as f:
    s = json.load(f)
for sc in s['scenarios']:
    permitted = [d for d in sc.get('derives_typed', []) if d['predicate'] == 'permitted']
    unresolved = sc.get('unresolved_safek', [])
    print(sc['id'], 'permitted derives:', len(permitted), 'unresolved safek:', len(unresolved))
"
```

Record results. If no scenario has both permitted derives AND unresolved safek (they shouldn't, per the ASP constraint at `engine/safek.lp:48`), the theorem lands non-vacuously as long as the hypothesis ranges universally.

- [ ] **Step 7B.1.3: Design statement shape**

Target shape (per spec §5.3):

```lean
theorem safek_no_permission_under_unresolved
    (s : Snapshot) (h_honest : Snapshot.derivesHonestAll s)
    (h_no_permit_under_unresolved : Snapshot.noPermittedUnderUnresolvedAll s)
    (sc : RScenario) (hsc : sc ∈ s.scenarios)
    (act subj ctx : String) (w : String)
    (husr : {kind := "forbidden", world := w, action := act, subject := subj, context := ctx} ∈ sc.safek)
    (hunres : w ∈ unresolvedWorldsFor sc act subj ctx) :
    ∀ d ∈ sc.derives, ¬ (d.world = w ∧ d.term.predicate = "permitted" ∧ d.term.args = [act, subj, ctx])
```

Decidable predicates + hypothesis-threaded pattern (M6 Task 10 shape). Axiom-free by construction.

- [ ] **Step 7B.1.4: No commit (design step)**

### Task 7B.2: Implement strict gate for `noPermittedUnderUnresolvedAll`

**Files:**
- Modify: `tools/lean_audit/generate_report.py`
- Modify: `tools/lean_audit/tests/test_generate_report.py`

- [ ] **Step 7B.2.1: Write failing regression tests**

Add 3 tests to `test_generate_report.py`:
1. Scenario with unresolved safek at (achiila, mystery, ctx) AND no permitted derives at same tuple → passes
2. Scenario with unresolved safek + permitted derives at the same tuple → fails with "permitted conclusion under unresolved safek"
3. Scenario with no unresolved safek → gate is trivially satisfied

- [ ] **Step 7B.2.2: Implement `_check_no_permission_under_unresolved`**

Wire into `_check_cross_reference` as `(4i)`. Runtime: per scenario, compute the set of `(world, action, subject, context)` tuples with an unresolved safek entry; assert no derives row with predicate=`"permitted"` and matching args lands at the same world.

- [ ] **Step 7B.2.3: Tests + live strict**

```bash
python3 -m pytest tools/lean_audit/tests/test_generate_report.py -q 2>&1 | tail -3
python3 -m tools.lean_audit.generate_report --strict 2>&1 | tail -10
```

Expected: all tests pass; live gate clean (today's catalog has no permitted derives rows).

- [ ] **Step 7B.2.4: Commit Task 7B.2**

```bash
git add tools/lean_audit/generate_report.py tools/lean_audit/tests/test_generate_report.py
git commit -m "feat(lean-audit): M7 Phase 7B.2 — strict gate for noPermittedUnderUnresolvedAll"
```

### Task 7B.3: Prove the universal safek bridge theorem

**Files:**
- Modify: `lean/Mistaber/Bridge/Safek.lean`
- Modify: `lean/Audit.lean`
- Modify: `lean/claims/ledger.yaml`

- [ ] **Step 7B.3.1: Add `Snapshot.noPermittedUnderUnresolvedAll` predicate**

Add to `lean/Mistaber/Bridge/Safek.lean` (or in `Reflected/Atom.lean` near the safek helpers):

```lean
def RScenario.unresolvedWorldsFor (sc : RScenario) (act subj ctx : String) : List String := ...

def Snapshot.noPermittedUnderUnresolvedAll (s : Snapshot) : Prop :=
  ∀ sc ∈ s.scenarios, ∀ d ∈ sc.derives,
    ∀ act subj ctx,
    d.term.args = [act, subj, ctx] →
    d.term.predicate = "permitted" →
    d.world ∉ sc.unresolvedWorldsFor act subj ctx
```

Decidable via `List.decidableBAll` + String equality.

- [ ] **Step 7B.3.2: Prove `safek_no_permission_under_unresolved`**

Body is identity pass-through or short structural case split on the decidable hypothesis — similar shape to `safek_doraita_body_witness_concludes_forbidden` at `lean/Mistaber/Bridge/Derivation.lean`.

- [ ] **Step 7B.3.3: Promote ledger rows**

Update two rows in `lean/claims/ledger.yaml`:
- `bridge.safek.no_permission_under_unresolved_reflected` → proved, formal_target pointing at the new theorem
- `model.safek.integrity.no_permission_under_unresolved` → proved, same formal_target (or a thin abstract-layer wrapper theorem in `Mistaber.Model.SafekLayer`)

Update Audit seeds accordingly. Rewrite repair_notes per M6 reconciliation pattern.

- [ ] **Step 7B.3.4: Verify + commit**

```bash
cd lean && lake build && lake exe MistaberAudit 2>&1 | tail -3
python3 -m tools.lean_audit.generate_report --strict 2>&1 | tail -10
```

Expected: `proved rows: 35`, consolidator tally `proved 36 / refuted 7 / blocked-by-bridge 8 / artifact 4 / deferred 2`.

```bash
git add lean/Mistaber/Bridge/Safek.lean lean/Audit.lean lean/claims/ledger.yaml
git commit -m "feat(lean-audit): M7 Phase 7B.3 — universal safek promoted"
```

### Task 7B.4: Phase 7B close review

Same pattern as 7A.6: summarize + pause for user approval before 7C dispatch.

---

## Phase 7C: Provenance Bridge

**Goal:** Prove `paper.sec5.provenance.inheritance_preserves_source` and `paper.sec5.provenance.derivation_preserves_source` honestly. The retired composite `paper.sec5.provenance` stays retired.

### Task 7C.1: Design reflected source-chain schema

**Files:** None modified. Design step.

- [ ] **Step 7C.1.1: Enumerate existing provenance data on snapshot**

Per Task 0.6, snapshot already has top-level `makor` and `madrega` lists + per-rule `head` fields. Assess whether these are sufficient for the two theorems, or whether a new `RSourceChain` typed structure is needed.

- [ ] **Step 7C.1.2: Design statement shape for `inheritance_preserves_source`**

The claim is: when `holds` at a child world is derived via inheritance from a parent, the source (rule id / makor / madrega tuple) is preserved — the child's inherited `holds_via` atom should carry the same source provenance as its parent row.

Target shape: a theorem over `RHoldsViaAtom` that, given an `.inherited` atom + its parent row (found via `inheritedParentSupport` from M6 Phase A), the source-chain projections match.

- [ ] **Step 7C.1.3: Design statement shape for `derivation_preserves_source`**

The claim: when `derives` emits `(W, Conclusion)`, the source provenance traceable from the witness rule (via `makor` + `madrega`) matches the conclusion's origin. Structural claim over `RDerivesAtom` + reflected `RMakor` / `RMadrega`.

### Task 7C.2: Python extractor emits structured source chains

**Files:**
- Modify: `tools/lean_audit/extract_snapshot.py` (may need to emit per-rule source-chain projections)
- Modify: `tools/lean_audit/tests/test_extract_snapshot.py`

- [ ] **Step 7C.2.1: Write failing test for structured source-chain emission**

Test asserts that every rule in `snapshot.rules` carries a `source_chain: {makor: [...], madrega: ...}` field.

- [ ] **Step 7C.2.2: Implement source-chain attachment in `extract_snapshot.py`**

Index `snapshot.makor` and `snapshot.madrega` by `rule` field; attach to each `rules[i]` entry under a new `source_chain` key.

- [ ] **Step 7C.2.3: Tests + re-extract**

### Task 7C.3: Lean schema + Loader for source chains

**Files:**
- Modify: `lean/Mistaber/Reflected/Atom.lean` or `Snapshot.lean`
- Modify: `lean/Mistaber/Reflected/Loader.lean`

- [ ] **Step 7C.3.1: Add `RSourceChain` structure**

```lean
structure RSourceChain where
  makor   : List String
  madrega : String
deriving Repr, BEq
```

- [ ] **Step 7C.3.2: Extend `RRule` with `sourceChain : RSourceChain`**

Or add a snapshot-level lookup index.

- [ ] **Step 7C.3.3: Extend Loader decoder**

- [ ] **Step 7C.3.4: Build + axiom check**

### Task 7C.4: Prove the two provenance theorems + promote rows

**Files:**
- Create or modify: `lean/Mistaber/Bridge/Provenance.lean` (new module preferred; existing pattern for focused bridges)
- Modify: `lean/Audit.lean`, `lean/claims/ledger.yaml`

- [ ] **Step 7C.4.1: Prove `inheritance_preserves_source`**

Statement: for every `.inherited` holds_via atom in a scenario, under `inheritedParentSupport`, the source chain from the parent rule matches the source chain traceable from the child's reflected source structure.

- [ ] **Step 7C.4.2: Prove `derivation_preserves_source`**

Statement: for every derives atom, the witness-rule's source_chain projects correctly into the reflected provenance boundary.

- [ ] **Step 7C.4.3: Promote ledger rows + Audit seeds + strict-gate mirrors**

### Task 7C.5: Phase 7C close review

Same pattern as 7A.6.

---

## Phase 7D: First Runtime-Completeness Layer

**Goal:** Promote three runtime-completeness rows:
- `bridge.grounded.accessible_agrees_with_edges`
- `bridge.rules.activation_reachable_completeness`
- `paper.sec5.completeness_reflected_scenarios`

**Hard boundary:** `paper.sec5.completeness` and `paper.sec5.confluence` stay blocked. `bridge.kripke.holds.abstract_implies_reflected` stays blocked (M8-reserved). If any runtime-completeness work starts requiring the exact-world Kripke converse, STOP and surface — do not scope-creep.

### Task 7D.1: Prove `bridge.grounded.accessible_agrees_with_edges`

**Files:**
- Modify: `lean/Mistaber/Bridge/Grounded.lean`

Statement: the grounded `accessible(child, parent)` atom set equals the flat-extracted `snapshot.edges` set on every snapshot. Decidable equality on finite lists; structural.

### Task 7D.2: Prove `bridge.rules.activation_reachable_completeness`

**Files:**
- Modify: `lean/Mistaber/Bridge/Rules.lean`

Statement: every `RuleLayer.activeInWorld` witness on `rulesOfGrounded s` is realized by a grounded `active_in_world` atom. Note: per the existing blocked row's repair_note, this was historically described as a clingo-correctness claim. The honest form provable today is the EXTENSIONAL direction: every abstract `activeInWorld` that corresponds to a grounded-atom pair. If the fully-universal direction remains infeasible (solver correctness), honor the spec's "split" contract.

### Task 7D.3: Prove `paper.sec5.completeness_reflected_scenarios`

**Files:**
- Modify: `lean/Mistaber/Bridge/Scenarios.lean` (or a new module)

Statement: for every typed holds atom on a pinned scenario, the abstract `KripkeLayer.holds` semantics recovers it. Use M6's `reflected_implies_abstract_inherited` + direct-origin bridge as dependencies.

### Task 7D.4: Strict-gate mirrors + phase close

Standard pattern: add gates for any new runtime hypothesis; run full gates; pause for user review.

---

## Final Task: Evidence Doc + Spec Status Flip + Push

**Files:**
- Create: `docs/superpowers/specs/2026-04-23-milestone-7-evidence.md`
- Modify: `docs/superpowers/specs/2026-04-23-milestone-7-universal-semantics-provenance-and-first-runtime-completeness-layer.md` (status line)

- [ ] **Step F.1: Final gate sweep**

Run full gates from repo root:
```bash
cd lean && lake build
cd lean && lake exe MistaberAudit
python3 -m tools.lean_audit.generate_report --strict
python3 -m pytest tools/lean_audit/tests/ -q
```

Expected tally (if all 4 phases land): `proved 41 / refuted 7 / blocked-by-bridge 3 / artifact 4 / deferred 2`. If phases land partially, adjust expectation to reality. Every new proved row axiom-free.

- [ ] **Step F.2: Write evidence doc**

Follow M5/M6 evidence-doc structure:
- gate outputs
- final ledger tally (with delta vs M6 close)
- snapshot deltas
- per-phase "what moved to proved" section
- reconciliations (if any honest splits landed along the way)
- rows that MUST remain blocked (M8 input + non-goals)
- design decisions held (zero-axiom, no Kripke model repair, no paper-completeness promotion)
- commit sequence
- acceptance-criteria checklist (all 17 per spec §10)

- [ ] **Step F.3: Flip spec status**

Change line 3 of the M7 spec from "Draft" to:

```markdown
**Status:** Landed on `main` (2026-04-DD). All <N> acceptance criteria met; zero-axiom contract preserved. Evidence: [2026-04-23-milestone-7-evidence.md](./2026-04-23-milestone-7-evidence.md).
```

- [ ] **Step F.4: Commit evidence + status flip**

```bash
git add docs/superpowers/specs/2026-04-23-milestone-7-evidence.md docs/superpowers/specs/2026-04-23-milestone-7-universal-semantics-provenance-and-first-runtime-completeness-layer.md
git commit -m "docs(lean-audit): milestone 7 closeout — evidence doc + spec status"
```

- [ ] **Step F.5: Push authorization checkpoint**

Report commit count + final tally; wait for user's explicit push approval. Per feedback memory: every push needs its own authorization.

---

## Self-Review

**Spec coverage check:**
- §1 problem decomposition → addressed by 4-phase structure + Task 0 inventory
- §2 goals 1-7 → covered: 1 (witness coverage) in 7A.3, 2 (paper row) in 7A.4, 3 (safek) in 7B.3, 4 (provenance) in 7C.4, 5 (runtime-completeness) in 7D.1-3, 6 (zero-axiom) in Preconditions + every axiom-check step, 7 (strict-gate mirror) in 7A.5 + 7B.2 + ongoing
- §2 non-goals → explicit in Preconditions + hard boundary note on Phase 7D
- §4 Phase 7A — 5 tasks (7A.1–7A.5) covering design, witness, schema, theorem, gate
- §5 Phase 7B — 3 tasks (7B.1–7B.3) covering design, gate, theorem+promotion
- §6 Phase 7C — 4 tasks (7C.1–7C.4) covering design, extractor, schema, theorems
- §7 Phase 7D — 4 tasks (7D.1–7D.4) covering 3 theorems + close
- §8 ledger delta → 8 rows named with statement-shape guidance per phase
- §9 zero-axiom + proof discipline → in Preconditions, repeated in every axiom-check step
- §10 acceptance criteria 1-17 → covered by task-level expected outputs + Final Task F.1-F.3

No gap identified.

**Placeholder scan:** no "TBD" / "implement later" / "handle edge cases". Statement shapes are prescribed; proof bodies are explicitly left to subagents per the user's direction. Every task has concrete commands + expected outputs.

**Type consistency:**
- `RDeriveBodyWitness` two-arm shape (safekDoraitaChumra + activeRuleConditions) used consistently in 7A.3, 7A.4, 7A.5, 7B.1.
- `Snapshot.derivesHonestAll` predicate introduced in 7A.4.1, referenced in 7A.4.2, 7A.5, 7B.1.2, 7B.3.1.
- `inheritedParentSupport` M6 Phase A reused as-is in 7C.4.1.

No inconsistencies.

**Plan complete and saved to `docs/superpowers/plans/2026-04-23-milestone-7-universal-semantics-provenance-and-first-runtime-completeness-layer.md`.**
