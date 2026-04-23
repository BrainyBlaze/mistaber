# Milestone 6 Kripke Closure and Reflected Derivation Bridge Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Close the remaining Kripke bridge gap, then build a supported reflected derivation bridge strong enough to resolve the paper derives-soundness claim honestly while preserving the zero-axiom audit contract.

**Architecture:** Phase A adds inherited-origin support and the Kripke converse over reconstructed scenario rows. Phase B repairs the derivation model where needed, adds typed reflected derivation witnesses, proves activation/body support rows, and resolves the paper derives row by either full promotion or an explicit supported-fragment split. Safek closure is conditional on the reflected witness surface becoming strong enough.

**Tech Stack:** Lean 4 / Lake, Python 3.10, pytest, YAML ledger, deterministic JSON snapshot, `tools/lean_audit` extractor/report pipeline.

---

## Preconditions

- Work from a clean tree.
- Do not push without explicit user authorization.
- Preserve `trustedKernelAxioms := []`; every new `proved` row must be axiom-free.
- Avoid `simp_all`, auto-generated `.mk.injEq`, and wildcard `| _ => ...` matches over payload-carrying inductives.
- Prefer direct `cases` / `rfl` / `subst` / structural induction.

---

## File Structure

### Existing files to modify

- `tools/lean_audit/generate_report.py`
  - Add strict gates for inherited `holds_via` support and any new reflected derivation witness invariants.
- `tools/lean_audit/tests/test_generate_report.py`
  - Regression tests for strict-gate failures and clean mirrors.
- `tools/lean_audit/atom_normalize.py`
  - Extend derives normalization with body/witness payloads if the witness data is attached during normalization.
- `tools/lean_audit/scenario_ground.py`
  - Capture additional scenario atoms needed for body witnesses, such as `policy/3`, `madrega_of_safek/5`, `unresolved_safek/4`, or supported witness facts.
- `tools/lean_audit/tests/test_atom_normalize.py`
  - Tests for derives witness payload acceptance/rejection.
- `tools/lean_audit/tests/test_scenario_ground.py`
  - Tests that scenario grounding captures any new predicate classes deterministically.
- `lean/Mistaber/Model/Derivation.lean`
  - Repair `Conclusion` / head modeling if `headOf : RuleId → Conclusion` is too narrow.
- `lean/Mistaber/Bridge/Kripke.lean`
  - Add inherited-origin reconstruction and converse theorems.
- `lean/Mistaber/Bridge/Rules.lean`
  - Add witness-rule active-in-world theorem if it naturally belongs with rule bridges.
- `lean/Mistaber/Bridge/Safek.lean`
  - Replace placeholder derivation/safek bridge only if the reflected witness surface is sufficient.
- `lean/Mistaber/Reflected/Atom.lean`
  - Add typed reflected derivation witness structures.
- `lean/Mistaber/Reflected/Snapshot.lean`
  - Add fields to `RScenario` or `Snapshot` for witness payloads.
- `lean/Mistaber/Reflected/Loader.lean`
  - Decode new JSON fields.
- `lean/Audit.lean`
  - Add/remove audit seeds for new/rebaselined rows.
- `lean/claims/ledger.yaml`
  - Add new rows, promote proved rows, retire/split stale rows.

### New files to consider

- `lean/Mistaber/Bridge/Derivation.lean`
  - Preferred home for `derivOfScenario`, derives activation/body support theorems, and the paper-level composition theorem.
- `tools/lean_audit/kripke_closure.py`
  - Optional helper if inherited support / closure checks grow too large for `generate_report.py`.

---

## Task 0: Baseline And Inventory

**Files:**
- Read: `docs/superpowers/specs/2026-04-23-milestone-6-kripke-closure-and-reflected-derivation-bridge.md`
- Read: `lean/Mistaber/Bridge/Kripke.lean`
- Read: `lean/Mistaber/Model/Derivation.lean`
- Read: `lean/claims/ledger.yaml`

- [ ] **Step 0.1: Confirm clean tree**

Run:

```bash
git status --short
```

Expected: no output.

- [ ] **Step 0.2: Re-run baseline gates**

Run:

```bash
cd lean && lake build
cd lean && lake exe MistaberAudit
python3 -m tools.lean_audit.generate_report --strict
python3 -m pytest tools/lean_audit/tests/ -q
```

Expected:

- `lake build`: `Build completed successfully (22 jobs).`
- `MistaberAudit`: proved rows with non-empty `axiomsUsed: 0`
- strict report: `proved 26 / refuted 6 / artifact-mismatch 4 / blocked-by-bridge 12 / deferred 2 / underspecified 0`
- pytest: `85 passed`

- [ ] **Step 0.3: Inventory derivation model assumptions**

Run:

```bash
rg -n "Conclusion|headOf|DerivLayer|derives" lean/Mistaber tools/lean_audit/tests -g '*.lean' -g '*.py'
```

Expected: confirm `DerivLayer.headOf : RuleId → Conclusion` is still the current model and list all callers before changing it.

- [ ] **Step 0.4: Commit nothing**

No commit for baseline-only work.

---

## Task 1: Phase A Strict Gates For Inherited `holds_via`

**Files:**
- Modify: `tools/lean_audit/generate_report.py`
- Test: `tools/lean_audit/tests/test_generate_report.py`

- [ ] **Step 1.1: Write failing tests for missing inherited parent support**

Add tests that build a minimal snapshot with one scenario containing:

```python
{
    "holds_via_typed": [
        {
            "origin": {"kind": "inherited", "world": "mechaber"},
            "predicate": "issur",
            "args": ["achiila", "m1", "d_oraita"],
            "world": "rema",
        }
    ]
}
```

but no parent `holds_via` at `world = "mechaber"` with the same predicate/args.

Run:

```bash
python3 -m pytest tools/lean_audit/tests/test_generate_report.py::test_m6_inherited_holds_via_missing_parent_trips_strict_gate -q
```

Expected: FAIL because the strict gate does not exist yet.

- [ ] **Step 1.2: Write passing-shape test for inherited parent support**

Add a clean mirror containing both:

```python
{"origin": {"kind": "asserted"}, "predicate": "issur", "args": ["achiila"], "world": "mechaber"}
{"origin": {"kind": "inherited", "world": "mechaber"}, "predicate": "issur", "args": ["achiila"], "world": "rema"}
```

Run the new test.

Expected: FAIL until implementation.

- [ ] **Step 1.3: Implement `_check_inherited_holds_via_parent_support`**

In `generate_report.py`, add a pure helper:

```python
def _check_inherited_holds_via_parent_support(snapshot: dict[str, Any]) -> list[str]:
    errs: list[str] = []
    for sc in snapshot.get("scenarios") or []:
        sid = sc.get("id", "")
        rows = sc.get("holds_via_typed") or []
        index = {
            (r.get("world"), r.get("predicate"), tuple(r.get("args") or []))
            for r in rows
        }
        for r in rows:
            origin = r.get("origin") or {}
            if origin.get("kind") != "inherited":
                continue
            parent_key = (origin.get("world"), r.get("predicate"), tuple(r.get("args") or []))
            if parent_key not in index:
                errs.append(
                    f"inherited holds_via support violation on scenario '{sid}': "
                    f"{r!r} has no parent support row {parent_key!r}"
                )
    return errs
```

Wire it into `_check_cross_reference` under `if snapshot is not None`.

- [ ] **Step 1.4: Run focused tests**

Run:

```bash
python3 -m pytest tools/lean_audit/tests/test_generate_report.py -q
```

Expected: all `test_generate_report.py` tests pass.

- [ ] **Step 1.5: Run strict report on real snapshot**

Run:

```bash
python3 -m tools.lean_audit.generate_report --strict
```

Expected: exit 0. If it fails on the real snapshot, stop and inspect whether the runtime emits inherited atoms without parent rows; do not weaken the gate without user review.

- [ ] **Step 1.6: Commit**

```bash
git add tools/lean_audit/generate_report.py tools/lean_audit/tests/test_generate_report.py
git commit -m "test(lean-audit): gate inherited holds_via parent support"
```

---

## Task 2: Phase A Kripke Construction Includes Inherited Endorsements

**Files:**
- Modify: `lean/Mistaber/Bridge/Kripke.lean`

- [ ] **Step 2.1: Add a Lean check that inherited atoms can produce inherit-mode endorsements**

Add a small theorem or example near `endorsementsOfHoldsVia` that will only compile once `.inherited sourceWorld` contributes an endorsement:

```lean
example (t : RPropTerm) (child parent : String) :
    ({ world := ⟨child⟩, prop := propTermOf t, mode := "endorse_inherit" } : Endorsement)
      ∈ endorsementsOfHoldsVia
        [{ origin := .inherited parent, term := t, world := child }] := by
  exact List.Mem.head _
```

Run:

```bash
cd lean && lake build
```

Expected: FAIL before implementation.

- [ ] **Step 2.2: Extend `endorsementsOfHoldsVia`**

Change the `.inherited _` arm from dropping the atom to emitting:

```lean
{ world := ⟨a.world⟩, prop := propTermOf a.term, mode := "endorse_inherit" }
```

Keep explicit constructor arms. Do not use wildcard matching.

- [ ] **Step 2.3: Add membership helper for inherited endorsements**

Add a theorem analogous to `endorsed_atom_lifts_to_membership`:

```lean
theorem inherited_atom_lifts_to_endorsement_membership
    (l : List RHoldsViaAtom) (hv : RHoldsViaAtom) (src : String)
    (hin : hv ∈ l) (hinh : hv.origin = .inherited src) :
    ({ world := ⟨hv.world⟩, prop := propTermOf hv.term,
       mode := "endorse_inherit" } : Endorsement) ∈
      endorsementsOfHoldsVia l := by
  -- direct list induction; enumerate origin cases
```

- [ ] **Step 2.4: Verify axiom-free helpers**

Run:

```bash
cd lean && lake build
cd lean && lake env lean --run /tmp/check_axioms.lean
```

If using a scratch file, include:

```lean
import Mistaber.Bridge.Kripke
#print axioms Mistaber.Bridge.inherited_atom_lifts_to_endorsement_membership
```

Expected: `does not depend on any axioms`.

- [ ] **Step 2.5: Commit**

```bash
git add lean/Mistaber/Bridge/Kripke.lean
git commit -m "feat(lean-audit): lift inherited holds_via endorsements"
```

---

## Task 3: Phase A Inherited Soundness Theorem

**Files:**
- Modify: `lean/Mistaber/Bridge/Kripke.lean`
- Modify: `lean/Audit.lean`
- Modify: `lean/claims/ledger.yaml`

- [ ] **Step 3.1: Define a parent-support relation over scenario rows**

Add a Lean relation that mirrors the Python strict gate:

```lean
def inheritedParentSupport (sc : RScenario) : Prop :=
  ∀ hv src,
    hv ∈ sc.holdsVia →
    hv.origin = .inherited src →
    ∃ parentHv ∈ sc.holdsVia,
      parentHv.world = src ∧
      parentHv.term = hv.term
```

If deriving `DecidableEq` on `RPropTerm` is needed, add it structurally and check axiom output.

- [ ] **Step 3.2: State inherited soundness with an explicit support hypothesis**

Add:

```lean
theorem reflected_implies_abstract_inherited
    (s : Snapshot) (sc : RScenario)
    (hSupport : inheritedParentSupport sc)
    (hv : RHoldsViaAtom) (hin : hv ∈ sc.holdsVia)
    (src : String) (hinh : hv.origin = .inherited src) :
    (kripkeOfScenario s sc).holds (propTermOf hv.term) ⟨hv.world⟩ := by
  -- use parent support + recursion / induction on support chain
```

If direct recursion over arbitrary parent chains is not structurally accepted, introduce a fuel bounded by `sc.holdsVia.length` and prove the finite-chain version. Do not use an axiom.

- [ ] **Step 3.3: Add a regression theorem for direct origins still compiling**

Run:

```bash
cd lean && lake build
```

Expected: direct `reflected_implies_abstract` still compiles.

- [ ] **Step 3.4: Add ledger and audit seed**

Add ledger row:

- `bridge.kripke.holds.reflected_implies_abstract_inherited`
- status: `proved`
- formal target: `Mistaber.Bridge.reflected_implies_abstract_inherited`

Add matching `Audit.lean` seed.

- [ ] **Step 3.5: Verify strict audit**

Run:

```bash
cd lean && lake build
cd lean && lake exe MistaberAudit
python3 -m tools.lean_audit.generate_report --strict
```

Expected: proved count increases by 1; no non-empty `axiomsUsed`.

- [ ] **Step 3.6: Commit**

```bash
git add lean/Mistaber/Bridge/Kripke.lean lean/Audit.lean lean/claims/ledger.yaml
git commit -m "feat(lean-audit): prove inherited Kripke reflected soundness"
```

---

## Task 4: Phase A Abstract-Implied-Reflected Converse

> **Reconciliation note (2026-04-23, post-Phase-A landing).** The original Task 4 target
> (exact-world converse `(kripkeOfScenario s sc).holds p w → ∃ hv ∈ sc.holdsVia, propTermOf hv.term
> = p ∧ ⟨hv.world⟩ = w`) is **not provable under the current abstract model**:
> `Mistaber.Model.KripkeLayer.holds.inherited` takes `(end_ : Endorsement)` as a free-floating
> record without `end_ ∈ layer.endorsements`, so the `inherited` case of an induction on `holds`
> cannot invert the child-mode endorsement back to a reflected atom.
>
> Per spec §4.1's acceptance-criterion (b) branch: Phase A landed the honest weakened variant
> instead:
>
> - `bridge.kripke.holds.abstract_implies_reflected` **stays blocked-by-bridge** with a refined
>   repair_note pinpointing the `holds.inherited` model gap.
> - `bridge.kripke.holds.abstract_implies_reflected_ancestor` landed **proved** —
>   reachable-ancestor existential with direct-origin witness, threaded under
>   `inheritedParentSupport` (the single-hop Python-enforced hypothesis).
>
> Strengthening `holds.inherited` to require endorsement-list membership is deliberately **out of
> milestone 6 scope** (cascading model change touching every `holds` consumer); it is the trigger
> for a dedicated future milestone on the abstract Kripke model. The steps below describe the
> exact-world form preserved for reference; the actually-landed proved shape is the ancestor
> variant. Phase B proceeds against the reconciled acceptance criteria in the spec.

**Files:**
- Modify: `lean/Mistaber/Bridge/Kripke.lean`
- Modify: `lean/Audit.lean`
- Modify: `lean/claims/ledger.yaml`

- [ ] **Step 4.1: Add inverse membership helpers**

Add helpers that invert how `kripkeOfScenario` builds its lists:

```lean
theorem assertion_membership_implies_holdsVia
    (sc : RScenario) (a : Assertion)
    (ha : a ∈ assertionsOfHoldsVia sc.holdsVia) :
    ∃ hv ∈ sc.holdsVia,
      hv.origin = .asserted ∧ propTermOf hv.term = a.prop ∧ ⟨hv.world⟩ = a.world := by
  -- direct list induction
```

Add equivalent helpers for:

- direct endorsements (`mode = "endorse_direct"`)
- inherited endorsements (`mode = "endorse_inherit"`)

- [ ] **Step 4.2: Prove existential converse by induction on `KripkeLayer.holds`**

Target:

```lean
theorem abstract_implies_reflected
    (s : Snapshot) (sc : RScenario)
    (h : (kripkeOfScenario s sc).holds p w) :
    ∃ hv ∈ sc.holdsVia,
      propTermOf hv.term = p ∧ ⟨hv.world⟩ = w := by
  induction h with
  | asserted ... => ...
  | endorsed ... => ...
  | inherited ... => ...
```

In the inherited case, recover the child inherited `hv` from the inherit-mode endorsement argument, not from uniqueness of the parent proof.

- [ ] **Step 4.3: Promote ledger row**

Update:

- `bridge.kripke.holds.abstract_implies_reflected`
- status: `proved`
- formal target: `Mistaber.Bridge.abstract_implies_reflected`

Make sure repair note states:

- existential witness only
- no origin uniqueness
- no solver correctness

- [ ] **Step 4.4: Verify axioms**

Run:

```bash
cd lean && lake build
cd lean && lake exe MistaberAudit
python3 -m tools.lean_audit.generate_report --strict
```

Expected: proved count increases by 1; zero non-empty `axiomsUsed`.

- [ ] **Step 4.5: Commit Phase A**

```bash
git add lean/Mistaber/Bridge/Kripke.lean lean/Audit.lean lean/claims/ledger.yaml
git commit -m "feat(lean-audit): prove Kripke abstract-to-reflected converse"
```

---

## Task 5: Phase B Repair The Abstract Derivation Model

**Files:**
- Modify: `lean/Mistaber/Model/Derivation.lean`
- Modify: `lean/Mistaber/Model/Policy.lean`
- Modify: `lean/Mistaber/Bridge/Safek.lean`
- Possibly create: `lean/Mistaber/Bridge/Derivation.lean`

- [ ] **Step 5.1: Write down the failing model case in a Lean comment**

In `Model/Derivation.lean`, document:

- `headOf : RuleId → Conclusion` assumes one conclusion per rule id.
- `r_safek_doraita_chumra_derives` has variable head `forbidden(Act,F,Ctx)`.
- A single rule id can produce multiple ground conclusions.

- [ ] **Step 5.2: Replace `Conclusion.repr : String` with structured conclusion**

Use the same structural shape as `PropTerm`:

```lean
structure Conclusion where
  predicate : String
  args      : List String
deriving BEq, Hashable, Repr, DecidableEq
```

Do not route through `RPropTerm.canonicalRepr`.

- [ ] **Step 5.3: Replace `headOf` function with concrete head instances**

Change:

```lean
headOf : RuleId → Conclusion
```

to:

```lean
structure HeadInstance where
  rule       : RuleId
  world      : World
  conclusion : Conclusion
deriving Repr

structure DerivLayer where
  rules : RuleLayer
  kripke : KripkeLayer
  heads : List HeadInstance
  body  : List BodySatisfied
```

Then update:

```lean
def derives (layer : DerivLayer) (c : Conclusion) (w : World) : Prop :=
  ∃ h : HeadInstance,
    h ∈ layer.heads ∧
    h.conclusion = c ∧
    h.world = w ∧
    layer.rules.activeInWorld h.rule w ∧
    ∃ b : BodySatisfied, b ∈ layer.body ∧ b.rule = h.rule ∧ b.world = w
```

- [ ] **Step 5.4: Fix compile fallout**

Update affected imports / constructors in:

- `Model/Policy.lean`
- `Bridge/Safek.lean`
- any `Audit.lean` targets that mention derivation

Run:

```bash
cd lean && lake build
```

Expected: build passes.

- [ ] **Step 5.5: Confirm no axiom regression on existing proved derivation target**

Run a scratch axiom check for:

```lean
#print axioms Mistaber.Model.DerivLayer.derives_codomain_differs
```

Expected: no axioms.

- [ ] **Step 5.6: Commit**

```bash
git add lean/Mistaber/Model/Derivation.lean lean/Mistaber/Model/Policy.lean lean/Mistaber/Bridge/Safek.lean lean/Mistaber/Bridge/Derivation.lean
git commit -m "feat(lean-audit): repair derivation head model for ground conclusions"
```

---

## Task 6: Phase B Python Derive Body Witness Surface

**Files:**
- Modify: `tools/lean_audit/scenario_ground.py`
- Modify: `tools/lean_audit/atom_normalize.py`
- Test: `tools/lean_audit/tests/test_scenario_ground.py`
- Test: `tools/lean_audit/tests/test_atom_normalize.py`

- [ ] **Step 6.1: Add failing tests for safek-derived body witness**

In `test_atom_normalize.py`, build a derives atom:

```python
derives(mechaber,forbidden(achiila,mystery_food,ctx_normal))
```

with supporting raw facts:

```python
safek(forbidden,mechaber,achiila,mystery_food,ctx_normal)
policy(mechaber,safek_issur,strict)
madrega_of_safek(mechaber,achiila,mystery_food,ctx_normal,d_oraita)
```

Expected normalized derives row includes a body witness like:

```python
{
    "kind": "safek_doraita_chumra",
    "world": "mechaber",
    "action": "achiila",
    "subject": "mystery_food",
    "context": "ctx_normal",
    "madrega": "d_oraita",
}
```

Run focused test.

Expected: FAIL before implementation.

- [ ] **Step 6.2: Add rejection test for missing body witness**

Remove one antecedent, e.g. `policy(..., strict)`.

Expected: derives atom routes to unsupported or carries an explicit body-witness failure reason; do not accept a derives row with empty witness.

- [ ] **Step 6.3: Extend scenario grounding raw capture**

In `scenario_ground.py`, capture the extra predicate classes needed by the witness:

- `policy/3`
- `madrega_of_safek/5`
- optionally `unresolved_safek/4` for later safek work

Keep deterministic ordering.

- [ ] **Step 6.4: Extend `normalize_scenario` signature**

Add optional raw inputs:

```python
raw_policy: Iterable[str] = ()
raw_madrega_of_safek: Iterable[str] = ()
raw_unresolved_safek: Iterable[str] = ()
```

Update tests and call sites.

- [ ] **Step 6.5: Attach body witness to accepted derives rows**

For `r_safek_doraita_chumra_derives`, require the three antecedents from Step 6.1.

If missing, route to `normalization_unsupported` with a precise reason such as:

```text
missing-safek-doraita-body-witness
```

- [ ] **Step 6.6: Run Python tests**

Run:

```bash
python3 -m pytest tools/lean_audit/tests/test_atom_normalize.py tools/lean_audit/tests/test_scenario_ground.py -q
```

Expected: all pass.

- [ ] **Step 6.7: Regenerate snapshot and run strict report**

Run:

```bash
python3 tools/lean_audit/extract_snapshot.py --verify-deterministic
python3 -m tools.lean_audit.generate_report --strict
```

Expected: deterministic extraction passes; strict report passes.

- [ ] **Step 6.8: Commit**

```bash
git add tools/lean_audit/scenario_ground.py tools/lean_audit/atom_normalize.py tools/lean_audit/tests/test_scenario_ground.py tools/lean_audit/tests/test_atom_normalize.py
git commit -m "feat(lean-audit): reflect derives body witnesses"
```

---

## Task 7: Phase B Lean Schema And Loader For Body Witnesses

**Files:**
- Modify: `lean/Mistaber/Reflected/Atom.lean`
- Modify: `lean/Mistaber/Reflected/Snapshot.lean`
- Modify: `lean/Mistaber/Reflected/Loader.lean`

- [ ] **Step 7.1: Add reflected body witness structures**

In `Atom.lean`, add:

```lean
structure RSafekDoraitaBodyWitness where
  world   : String
  action  : String
  subject : String
  context : String
  madrega : String
deriving Repr

inductive RDeriveBodyWitness
  | safekDoraitaChumra : RSafekDoraitaBodyWitness → RDeriveBodyWitness
deriving Repr
```

Avoid wildcard matches over this inductive later.

- [ ] **Step 7.2: Extend `RDerivesAtom`**

Add:

```lean
bodyWitness : RDeriveBodyWitness
```

or, if the Python schema attaches witnesses as a side table, add a separate `RDeriveWitness` structure in `Snapshot.lean`.

Default recommendation: put the body witness directly on `RDerivesAtom`; it is mandatory for accepted derives rows under milestone 6.

- [ ] **Step 7.3: Update JSON loader**

In `Loader.lean`, decode:

- `"kind": "safek_doraita_chumra"`
- its fields
- fail closed to an empty/default rejected shape only if the Python strict gate guarantees such rows never appear in accepted data

Prefer explicit decode failure during `lake exe MistaberAudit` over silently defaulting.

- [ ] **Step 7.4: Build**

Run:

```bash
cd lean && lake build
```

Expected: build passes.

- [ ] **Step 7.5: Commit**

```bash
git add lean/Mistaber/Reflected/Atom.lean lean/Mistaber/Reflected/Snapshot.lean lean/Mistaber/Reflected/Loader.lean
git commit -m "feat(lean-audit): decode reflected derives body witnesses"
```

---

## Task 8: Phase B Derivation Bridge Theorems

**Files:**
- Create: `lean/Mistaber/Bridge/Derivation.lean`
- Modify: `lean/Mistaber/Bridge/Safek.lean`
- Modify: `lean/Mistaber.lean`

- [ ] **Step 8.1: Create `Bridge/Derivation.lean`**

Add imports:

```lean
import Mistaber.Bridge.Grounded
import Mistaber.Bridge.Rules
import Mistaber.Model.Derivation
import Mistaber.Reflected.Snapshot
```

- [ ] **Step 8.2: Define `conclusionOf` and `bodyOfScenario`**

Use field-copy, not string serialization:

```lean
def conclusionOf (t : RPropTerm) : Conclusion :=
  { predicate := t.predicate, args := t.args }

def bodyOfDerives (sc : RScenario) : List BodySatisfied :=
  sc.derives.map (fun d => { rule := ⟨d.witnessRule⟩, world := ⟨d.world⟩ })
```

- [ ] **Step 8.3: Define concrete head instances**

```lean
def headsOfDerives (sc : RScenario) : List HeadInstance :=
  sc.derives.map
    (fun d => { rule := ⟨d.witnessRule⟩
              , world := ⟨d.world⟩
              , conclusion := conclusionOf d.term })
```

- [ ] **Step 8.4: Define `derivOfScenario`**

Use a `RuleLayer` whose activation theorem can be proved. Start with `rulesOfGrounded s` if using grounded activation.

```lean
def derivOfScenario (s : Snapshot) (sc : RScenario) : DerivLayer :=
  { rules := rulesOfGrounded s
    kripke := kripkeOfScenario s sc
    heads := headsOfDerives sc
    body := bodyOfDerives sc }
```

If `rulesOfGrounded` does not carry enough rule ids for all witnesses, stop and repair the construction explicitly rather than switching to a mismatched layer silently.

- [ ] **Step 8.5: Prove body witness membership**

Add:

```lean
theorem derives_witness_rule_body_satisfied_supported
    (sc : RScenario) (d : RDerivesAtom) (hin : d ∈ sc.derives) :
    ∃ b ∈ bodyOfDerives sc,
      b.rule = (⟨d.witnessRule⟩ : RuleId) ∧
      b.world = (⟨d.world⟩ : World) := by
  -- direct list induction; no List.mem_map
```

- [ ] **Step 8.6: Prove active-in-world witness theorem**

Target:

```lean
theorem derives_witness_rule_active_in_world
    (s : Snapshot) (sc : RScenario) (d : RDerivesAtom)
    (hin : d ∈ sc.derives)
    (hactive : activeInWorldReflected s ⟨d.witnessRule⟩ ⟨d.world⟩) :
    (derivOfScenario s sc).rules.activeInWorld ⟨d.witnessRule⟩ ⟨d.world⟩ := by
  -- compose reflected/pointwise + pointwise_implies_reachable_activation
```

If the existing grounded bridge gives the opposite direction only, add the minimal missing support theorem and seed it separately.

- [ ] **Step 8.7: Prove derives support composition theorem**

Add a theorem that combines:

- head instance membership
- active-in-world
- body satisfaction

and concludes `DerivLayer.derives (derivOfScenario s sc) (conclusionOf d.term) ⟨d.world⟩`.

- [ ] **Step 8.8: Import new bridge module**

Update `lean/Mistaber.lean` to import `Mistaber.Bridge.Derivation`.

- [ ] **Step 8.9: Verify**

Run:

```bash
cd lean && lake build
```

Then scratch-check axioms for:

```lean
#print axioms Mistaber.Bridge.derives_witness_rule_body_satisfied_supported
#print axioms Mistaber.Bridge.derives_witness_rule_active_in_world
```

Expected: no axioms.

- [ ] **Step 8.10: Commit**

```bash
git add lean/Mistaber/Bridge/Derivation.lean lean/Mistaber/Bridge/Safek.lean lean/Mistaber.lean
git commit -m "feat(lean-audit): prove reflected derivation support rows"
```

---

## Task 9: Ledger Resolution For Derives Soundness And Activation Placeholder

**Files:**
- Modify: `lean/Audit.lean`
- Modify: `lean/claims/ledger.yaml`

- [ ] **Step 9.1: Add support rows**

Add rows:

- `bridge.derives.witness_rule_active_in_world`
- `bridge.derives.witness_rule_body_satisfied_supported`

Set status `proved` and formal targets to the new Lean theorem names.

- [ ] **Step 9.2: Resolve `paper.sec5.soundness.derives_has_active_rule` honestly**

Pick exactly one route:

1. **Full promotion route**
   If the witness schema covers every reflected derives atom class now accepted by the extractor, set the existing paper row to `proved` and point it at the composition theorem.

2. **Split route**
   If the witness schema is supported-fragment only, add:
   - `paper.sec5.soundness.derives_has_active_rule.supported_fragment`
   - status `proved`
   - target = the composition theorem

   Then keep the original paper row `blocked-by-bridge` or retire it with a successor pointer.

Default expectation: split route, unless implementation proves full reflected coverage.

- [ ] **Step 9.3: Retire or replace `bridge.rules.activation_decidable`**

Default route:

- retire `bridge.rules.activation_decidable`
- formal target `""`
- status `refuted` or `blocked-by-bridge` with repair note saying the placeholder was split into concrete activation rows

If replacing with a real decidability theorem, add the theorem and audit seed instead.

- [ ] **Step 9.4: Run audit gates**

Run:

```bash
cd lean && lake build
cd lean && lake exe MistaberAudit
python3 -m tools.lean_audit.generate_report --strict
```

Expected:

- new support rows in audit
- no non-empty `axiomsUsed`
- no seed/ledger drift

- [ ] **Step 9.5: Commit**

```bash
git add lean/Audit.lean lean/claims/ledger.yaml
git commit -m "docs(lean-audit): resolve derives soundness ledger rows"
```

---

## Task 10: Conditional Safek Bridge

**Files:**
- Modify: `tools/lean_audit/scenario_ground.py`
- Modify: `lean/Mistaber/Bridge/Safek.lean`
- Modify: `lean/Audit.lean`
- Modify: `lean/claims/ledger.yaml`
- Test: `tools/lean_audit/tests/test_scenario_ground.py`

- [ ] **Step 10.1: Probe current reflected surface**

Run or inspect scenario output for:

- `unresolved_safek/4`
- `derives(W, permitted(...))`
- `permitted/3` if emitted separately

Use:

```bash
python3 tools/lean_audit/extract_snapshot.py --verify-deterministic
python3 - <<'PY'
import json
snap=json.load(open("lean/snapshot/snapshot.json"))
for sc in snap["scenarios"]:
    if "safek" in sc["id"]:
        print(sc["id"], sc.keys())
        print(sc.get("raw", {}) if "raw" in sc else "no raw field")
PY
```

Expected: determine whether the current snapshot exposes enough facts. If not, do not promote safek.

- [ ] **Step 10.2: If sufficient, add typed safek witness rows**

Only if Step 10.1 confirms enough evidence, add typed rows for unresolved safek and permitted conclusions.

Write tests first.

- [ ] **Step 10.3: If insufficient, update repair notes only**

If the witness surface is not sufficient, update:

- `bridge.safek.no_permission_under_unresolved_reflected`
- `model.safek.integrity.no_permission_under_unresolved`

Keep status `blocked-by-bridge` and name the exact missing predicate/witness boundary.

- [ ] **Step 10.4: If sufficient, replace placeholder theorem**

Replace `no_permitted_under_unresolved_reflected : True := trivial` with a real theorem over the typed witness surface.

Run axiom checks. Expected: no axioms.

- [ ] **Step 10.5: Verify and commit**

Run:

```bash
cd lean && lake build
cd lean && lake exe MistaberAudit
python3 -m tools.lean_audit.generate_report --strict
python3 -m pytest tools/lean_audit/tests/ -q
```

Commit message:

```bash
git add tools/lean_audit lean/Mistaber/Bridge/Safek.lean lean/Audit.lean lean/claims/ledger.yaml
git commit -m "feat(lean-audit): reconcile safek reflected bridge"
```

---

## Task 11: Final Evidence And Status Docs

**Files:**
- Create: `docs/superpowers/specs/2026-04-23-milestone-6-evidence.md`
- Modify: `docs/superpowers/specs/2026-04-23-milestone-6-kripke-closure-and-reflected-derivation-bridge.md`

- [ ] **Step 11.1: Run final gates**

Run:

```bash
cd lean && lake build
cd lean && lake exe MistaberAudit
python3 -m tools.lean_audit.generate_report --strict
python3 -m pytest tools/lean_audit/tests/ -q
ruff check tools/lean_audit
ruff format --check tools/lean_audit
```

Expected:

- Lean build clean
- audit has zero proved rows with non-empty `axiomsUsed`
- strict report exits 0
- pytest green
- ruff clean

- [ ] **Step 11.2: Record final tally**

Capture:

```bash
python3 -m tools.lean_audit.generate_report --strict
git log --oneline --decorate -n 20
```

Record final status counts and commit range in the evidence doc.

- [ ] **Step 11.3: Update milestone-6 spec status**

Change status line from `Draft for user review` to landed status only after all gates pass.

- [ ] **Step 11.4: Commit closeout docs**

```bash
git add docs/superpowers/specs/2026-04-23-milestone-6-evidence.md docs/superpowers/specs/2026-04-23-milestone-6-kripke-closure-and-reflected-derivation-bridge.md
git commit -m "docs(lean-audit): milestone 6 evidence and closeout"
```

---

## Final Verification Checklist

- [ ] `git status --short` is clean.
- [ ] `cd lean && lake build` passes.
- [ ] `cd lean && lake exe MistaberAudit` reports zero proved rows with non-empty `axiomsUsed`.
- [ ] `python3 -m tools.lean_audit.generate_report --strict` passes.
- [ ] `python3 -m pytest tools/lean_audit/tests/ -q` passes.
- [ ] `ruff check tools/lean_audit` passes.
- [ ] `ruff format --check tools/lean_audit` passes.
- [ ] Every new proved row has an explicit axiom check recorded in the evidence doc.
- [ ] No push is performed without explicit user authorization.
