# Policy Derivation + Bitul Threshold Unification Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Make `policy/3` a derived, deterministic, world-complete predicate (with override + default-fill semantics) and unify `bitul_threshold/1` to a single policy-driven source of truth.

**Architecture:** Add a stratified policy input layer (`config_policy/2` + `policy_override/3`) and derive effective `policy/3` with fail-fast constraints. Treat `shiur_system` as a global-in-solve policy (uniform across all worlds) to match current ontology consumers.

**Tech Stack:** Python (pytest), clingo ASP, Click CLI, Git worktrees.

---

### Task 0: Worktree Setup (Isolation)

**Files:**
- None

**Step 1: Create worktree**

Run:
```bash
git check-ignore -q .worktrees
git worktree add .worktrees/policy-derivation -b feature/policy-derivation
```

Expected: worktree created at `.worktrees/policy-derivation`.

**Step 2: Verify clean baseline**

Run:
```bash
cd .worktrees/policy-derivation
git status --porcelain=v1
```

Expected: empty output.

---

### Task 1: Restore `docs/plans/` + Write Approved Design

**Files:**
- Create: `docs/plans/2026-02-02-policy-derivation-design.md`

**Step 1: Ensure `docs/plans/` exists**

Run:
```bash
mkdir -p docs/plans
```

**Step 2: Write the approved design**

Create the design doc capturing:
- `policy_override/3` input layer
- effective `policy/3` derivation (override-first, default-fill from `config_policy/2`)
- `shiur_system` is global-in-solve; forbid overrides; enforce uniformity
- determinism constraints + bypass prevention
- `bitul_threshold/1` single-source-of-truth + uniqueness
- testing changes

**Step 3: Commit the design doc**

Run:
```bash
git add docs/plans/2026-02-02-policy-derivation-design.md
git commit -m "docs: add policy derivation design"
```

---

### Task 1b: Write This Implementation Plan File

**Files:**
- Create: `docs/plans/2026-02-02-policy-derivation.md`

**Step 1: Commit the plan**

Run:
```bash
git add docs/plans/2026-02-02-policy-derivation.md
git commit -m "docs: add policy derivation implementation plan"
```

---

### Task 2: Fix `asprin` Dev Dependency Spec (So "Install Everything" Works)

**Files:**
- Modify: `pyproject.toml`

**Step 1: Reproduce the failure**

Run:
```bash
python3 -m pip install -e '.[dev]'
```

Expected: FAIL complaining that `asprin>=3.1.2b0` has no matching distribution.

**Step 2: Update `asprin` requirement to an actually published version**

Edit `[project.optional-dependencies].dev`:
- Change `asprin>=3.1.2b0` to `asprin>=3.1.0`

**Step 3: Re-run install**

Run:
```bash
python3 -m pip install -e '.[dev]'
```

Expected: SUCCESS and `asprin` + `xclingo` installed as console scripts.

**Step 4: Commit**

Run:
```bash
git add pyproject.toml
git commit -m "build: fix asprin dev dependency spec"
```

---

### Task 3: Implement Policy Derivation + Guardrails (TDD)

**Files:**
- Modify: `mistaber/engine/policy.lp`
- Modify: `mistaber/ontology/base/shiur.lp`
- Create: `tests/engine/test_policy_asp.py`

**Step 1: Write focused failing tests**

Create: `tests/engine/test_policy_asp.py` with clingo-level tests that:
- Default-fill: `config_policy(safek_issur, strict)` derives `policy(W, safek_issur, strict)` for *every* `world(W)`.
- Override precedence: `policy_override(base, safek_issur, lenient)` overrides the default for `base`.
- Global-type override forbidden: any `policy_override(_, shiur_system, _)` makes the program UNSAT.
- Bypass prevention: asserting `policy(base, safek_issur, strict).` directly makes the program UNSAT.
- `bitul_threshold/1` derived from `policy(_, shiur_system, ...)` and is unique.

**Step 2: Run the new tests to see failures**

Run:
```bash
pytest -q tests/engine/test_policy_asp.py -q
```

Expected: FAIL (policy layer not implemented yet).

**Step 3: Implement policy layer in `mistaber/engine/policy.lp`**

Replace the module with:
```prolog
% Policy derivation and guardrails

% Global-in-solve policy types (uniform across all worlds)
policy_global_type(shiur_system).

% Validate config_policy/2
:- config_policy(P, _), not policy_type(P).
:- config_policy(P, V), not policy_value(P, V).
:- config_policy(P, V1), config_policy(P, V2), V1 != V2.

% Validate policy_override/3 (input layer)
:- policy_override(W, _, _), not world(W).
:- policy_override(_, P, _), not policy_type(P).
:- policy_override(_, P, V), not policy_value(P, V).
:- policy_override(_, P, _), policy_global_type(P).

has_policy_override(W, P) :- policy_override(W, P, _).

% Derived/effective policy: overrides first, then runtime defaults for every world
policy_derived(W, P, V) :- policy_override(W, P, V).
policy_derived(W, P, V) :- world(W), config_policy(P, V), not has_policy_override(W, P).

policy(W, P, V) :- policy_derived(W, P, V).

% Disallow injecting policy/3 directly (must be derived)
:- policy(W, P, V), not policy_derived(W, P, V).

% Functional uniqueness: one value per (W,P)
:- policy(W, P, V1), policy(W, P, V2), V1 != V2.

% Global-in-solve policies must exist for every world and be uniform across worlds
:- policy_global_type(P), world(W), not policy(W, P, _).
:- policy_global_type(P), policy(W1, P, V1), policy(W2, P, V2), V1 != V2.

% Bitul threshold derived from effective policy (single source of truth)
bitul_threshold(57) :- policy(_, shiur_system, chazon_ish).
bitul_threshold(60) :- policy(_, shiur_system, rav_chaim_naeh).
:- bitul_threshold(T1), bitul_threshold(T2), T1 != T2.
```

**Step 4: Remove unconditional bitul threshold from ontology**

In `mistaber/ontology/base/shiur.lp`, remove:
```prolog
bitul_threshold(60).  % Standard 1:60 ratio
```

**Step 5: Run focused tests**

Run:
```bash
pytest -q tests/engine/test_policy_asp.py -q
```

Expected: PASS.

**Step 6: Commit**

Run:
```bash
git add mistaber/engine/policy.lp mistaber/ontology/base/shiur.lp tests/engine/test_policy_asp.py
git commit -m "feat(asp): derive policy/3 and unify bitul_threshold"
```

---

### Task 4: Update ASP-Level Safek Tests (No Policy Bypass)

**Files:**
- Modify: `tests/engine/test_safek_asp.py`

**Step 1: Update `create_control_with_safek()` to load policy module**

Add:
- load `mistaber/engine/policy.lp`
- ensure a global policy exists:
  - inject `config_policy(shiur_system, chazon_ish).`

**Step 2: Replace direct `policy/3` injections**

For tests that currently add:
```prolog
policy(base, safek_issur, strict).
```
replace with:
```prolog
config_policy(safek_issur, strict).
```

Similarly for `lenient`.

**Step 3: Run safek tests**

Run:
```bash
pytest -q tests/engine/test_safek_asp.py -q
```

Expected: PASS.

**Step 4: Commit**

Run:
```bash
git add tests/engine/test_safek_asp.py
git commit -m "test(asp): route safek tests through policy layer"
```

---

### Task 5: Docs Alignment (Config Facts Examples)

**Files:**
- Modify: `docs/explanation/architecture/engine-internals.md`

**Step 1: Update quoted config facts to unquoted identifiers**

Example change:
- from: `config_policy("shiur_system", "chazon_ish").`
- to:   `config_policy(shiur_system, chazon_ish).`

**Step 2: Run quick doc grep to ensure consistency**

Run:
```bash
rg -n 'config_policy\\(\"' docs
```

Expected: no matches (or only intentional historical quotes in archived docs).

**Step 3: Commit**

Run:
```bash
git add docs/explanation/architecture/engine-internals.md
git commit -m "docs: align config_policy examples with runtime facts"
```

---

### Task 6: Full Verification (No Regressions)

**Files:**
- None

**Step 1: Run full tests**

Run:
```bash
pytest -q
```

Expected: PASS (0 failures).

**Step 2: Scan for forbidden markers**

Run:
```bash
rg -n "\\b(TODO|FIXME|HACK|XXX|STUB|NotImplemented)\\b" mistaber tests || true
```

Expected: no matches.

---

### Task 7: Merge + Cleanup

**Files:**
- None

**Step 1: Merge worktree branch to main**

Run:
```bash
git checkout main
git merge --no-ff feature/policy-derivation
```

**Step 2: Remove worktree**

Run:
```bash
git worktree remove .worktrees/policy-derivation
git branch -d feature/policy-derivation
```
