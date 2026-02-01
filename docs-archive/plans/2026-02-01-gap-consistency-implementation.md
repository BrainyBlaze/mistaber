# Gap And Consistency Resolution Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use `superpowers:executing-plans` to implement this plan task-by-task.

**Goal:** Make Mistaber internally consistent and extensible by aligning ontology, engine semantics, CLI, dashboard, docs, and the predicate registry (breaking changes allowed).

**Architecture:** Fix correctness blockers first (ASP parses/grounds; engine queries match true model atoms), then make interfaces stable (`psak/3`, consistent CLI `--facts`), then migrate vocabulary/ontology in a controlled, test-backed way.

**Tech Stack:** Python (click, pytest), ASP (clingo/asprin/xclingo), MkDocs, dashboard (FastAPI + TS frontend).

## Completed (Already On gap-consistency)

1) Archived old plan docs to `docs-archive/plans/` and added the approved design doc.
2) Fixed a load-bearing ASP syntax error (`mistaber/ontology/base/issur_types.lp`).
3) Added a non-clingo sanity test to catch the known-bad `):- .` pattern (`tests/ontology/test_grounding.py`).
4) Made `mistaber.engine.engine` importable without clingo installed (raise on engine init).
5) Added a dependency-free ASP term parser/unifier + a clingo-free evaluator (`mistaber/engine/asp_pattern.py`, `mistaber/engine/query_eval.py`) and refactored `HsrsEngine.query/compare` to use `atoms=True` and unification.

## Phase 1: Engine + Dashboard Correctness

### Task 1: Add `HsrsEngine.atoms()` and stop using `query(\"_\")` in the dashboard

**Files:**
- Modify: `mistaber/engine/engine.py`
- Modify: `dashboard/api/services/engine_service.py`
- Test: `tests/engine/test_imports.py` (imports still work without clingo)

**Step 1 (RED):** Add a small unit test that `EngineService.get_atom_count()` calls `engine.atoms()` (mock engine).

**Step 2:** Run test to verify it fails.

**Step 3 (GREEN):** Implement `HsrsEngine.atoms()`:
- Solve once, return `[str(a) for a in model.symbols(atoms=True)]`.

**Step 4:** Update `EngineService.get_atom_count()` to use `engine.atoms()` and `len(...)`.

**Step 5:** Run tests; commit.

### Task 2: Implement CLI `--facts` for `query` and `compare`

**Files:**
- Modify: `mistaber/cli/main.py`
- Modify: `mistaber/engine/engine.py` (add helper to build a temp control for facts-injected queries)
- Test: `tests/cli/test_cli.py`

**Step 1 (RED):** Add CLI tests:
- `mistaber query \"world(X)\" --facts \"world(extra).\"` includes `extra`.
- `mistaber compare \"issur(achiila,m1,sakana)\" --facts \"holds(issur(achiila,m1,sakana),base).\"` returns a base hit.

**Step 2:** Run tests; confirm failure (option missing / facts ignored).

**Step 3 (GREEN):** Implement `--facts` on `query` and `compare`:
- Accept inline facts or `@file`.
- Build a temporary clingo control, load ontology + engine LP modules + injected facts, ground, solve, and evaluate with `query_eval`.

**Step 4:** Run tests; commit.

## Phase 2: Runtime Config / Policy Wiring

### Task 3: Inject `EngineConfig.to_asp_facts()` into the solver and load `policy.lp`

**Files:**
- Modify: `mistaber/engine/config.py`
- Modify: `mistaber/engine/engine.py`
- Test: `tests/engine/test_engine_config.py`
- Test (clingo-gated): `tests/engine/test_policy_param.py`

**Step 1 (RED):** Add tests for config facts formatting:
- Expect `config_world(base).` (no quotes).
- Expect `config_policy(shiur_system,chazon_ish).` (no quotes).

**Step 2:** Run tests; confirm failure.

**Step 3 (GREEN):** Update `EngineConfig.to_asp_facts()` to emit atom-valued facts (no string quotes).

**Step 4:** Update engine loading:
- Load `mistaber/engine/policy.lp`.
- Add config facts to the control via `ctl.add(\"base\", [], facts)` before grounding.
- Make `configure()` rebuild/reground.

**Step 5:** Run tests; commit.

## Phase 3: Vocabulary + Ontology Migration (Breaking Changes)

### Task 4: Align registry to ontology reality (then migrate ontology to new canonical vocabulary)

**Files:**
- Modify: `mistaber/dsl/vocabulary/base.yaml`
- Modify: `mistaber/dsl/compiler/normalizer.py`
- Modify: `mistaber/dsl/compiler/type_checker.py`
- Modify: `mistaber/ontology/base/*.lp`
- Modify: `mistaber/ontology/worlds/*.lp`
- Test: `tests/dsl/test_registry.py`

**Steps (high level):**
1) Make registry match what exists today (so validation works), then introduce canonical predicates (`issur/3`, `heter/3`, `psak/3`, `normative_basis`) with a controlled deprecation path.
2) Update ontology/world assertions from `heter/2` to `heter/3` (add explicit basis or default).
3) Remove legacy `forbidden/*` / `permitted/*` from ontology and docs; derive any compatibility synonyms in one place.
4) Add extension merge protocol for `vocabulary/extensions/*.yaml`.

## Phase 4: Priority / Diamond Inheritance

### Task 5: Make diamond conflicts explicit and extensible

**Files:**
- Modify: `mistaber/engine/priorities.lp` (rewrite to match actual rule/holds model)
- Modify: `mistaber/ontology/worlds/kripke_rules.lp` if needed
- Test: `tests/engine/test_inheritance.py` (add new cases)

**Goal behavior:**
- Explicit `priority(parentA,parentB,child)` required.
- If missing, derive `conflict(child,topic(...))` and `psak(..., safek(machloket))`.

## Execution Notes

- All work must happen on branch `gap-consistency` inside `.worktrees/gap-consistency/`.
- Prefer small commits per task with tests.
- If clingo is not available in this environment, focus on clingo-free tests and keep clingo-gated tests in place for CI/users with clingo installed.

