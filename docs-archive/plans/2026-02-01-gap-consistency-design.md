# Gap And Consistency Resolution Design

Date: 2026-02-01
Status: Approved
Scope: Resolve ALL gaps and inconsistencies across code, ontology, DSL, docs, examples, plugin, and dashboard (breaking changes allowed).

This design is optimized for:
- Accuracy: the solver must answer what the ontology actually entails (not what `#show` happens to expose).
- Precision: predicate signatures and meanings must be single-source-of-truth and mechanically checkable.
- Efficiency: fast incremental queries after `configure()`; scenario queries via temporary controls.
- Robustness: drift is prevented by tests that fail on mismatched vocabulary / schema / docs examples.
- Extensibility: new predicates, new normative bases, and new domains can be added without rewriting the engine.

## 0. Evidence: Current Gaps / Inconsistencies

Load-bearing failures found in the repo today:

- Syntax error in ASP ontology blocks correctness:
  - `mistaber/ontology/base/issur_types.lp` contains `implies_issur(achiila, hanaah) :- .`
- Query semantics are incorrect and depend on `#show`:
  - `mistaber/engine/engine.py` queries `model.symbols(shown=True)` and only does shallow matching (does not unify nested terms or enforce constants).
- Priority/override layer is not runnable as written:
  - `mistaber/engine/priorities.lp` references undefined predicates like `rule_concludes/2`, `rule_conditions_met/1`, etc.
  - `mistaber/engine/preferences.lp` assumes the same undefined rule meta-predicates.
- Predicate registry does not match ontology/corpus usage:
  - `mistaber/dsl/vocabulary/base.yaml` defines `forbidden/1`, `permitted/1`, `mutar/1`, while the ontology encodes multi-world truth via `holds/2` and uses `issur/3`, `heter/*` in world files (e.g. `mistaber/ontology/worlds/gra.lp`).
- Config/policy injection is not wired:
  - `mistaber/engine/config.py` emits quoted-string facts like `config_policy("key","value")` but the engine does not load `mistaber/engine/policy.lp`, and does not inject config facts into the solver at all.
- Context/status naming drift:
  - Ontology uses `permitted(W, A, F, C)` in `mistaber/ontology/base/context.lp`, but registry/docs/examples disagree on arity and even spelling (`sakana` vs `sakanah` / `sakanah` comments in `mistaber/ontology/base/status.lp`).
- Dashboard relies on broken engine behavior:
  - `dashboard/api/services/engine_service.py` calls `engine.query(\"_\")` to count atoms, but `_` is not a valid pattern for the current query implementation.

## 1. Canonical Vocabulary (Single Source Of Truth)

### 1.1 Canonical membership predicates

Canonical ontology-level membership predicates (CWA):
- `food/1`
- `mixture/1`
- `vessel/1`
- `world/1`

Surface/HLL aliases remain supported but are normalized to canonical:
- `is_food/1` -> `food/1`
- `is_mixture/1` -> `mixture/1`
- `is_vessel/1` -> `vessel/1`

### 1.2 Canonical normative predicates

Canonical normative assertions are world-scoped via `holds/2`:
- `holds(issur(ActionType, Entity, Basis), World)`
- `holds(heter(ActionType, Entity, Basis), World)`

Where:
- `ActionType` is an `action_type` atom (e.g. `achiila`, `bishul`, `hanaah`).
- `Entity` is an `entity` (generalization of `food/mixture/vessel`, to keep the system extensible).
- `Basis` is a `normative_basis` value (see 1.3).

Compatibility:
- `mutar/3` is an exact synonym of `heter/3` (stored canonically as `heter/3`; `mutar/3` is derived for legacy consumers).
- Remove legacy `forbidden/*` and `permitted/*` entirely (they exist today in conflicting arities/meanings across layers).

### 1.3 Extensible normative basis

Introduce `normative_basis` as an extensible sort that includes:
- obligation-level bases: `d_oraita`, `d_rabanan`, `minhag`, `chumra`
- reason-level bases: `sakana`, `no_sakana`, `safek`, `sfek_sfeika`, `machloket`, ...

The ontology must standardize spelling to `sakana` (no `sakanah` variants).

## 2. Derived User-Facing Interface: psak/3

Because the engine must compare worlds and detect disputes on outcomes, the primary derived interface is:

- `psak(ActionType, Entity, Decision)`

Where `Decision` is a structured term:
- `issur(Basis)` or `heter(Basis)` or `safek(Basis)`

Design intent:
- `psak/3` is stable for CLI, Python API, dashboard, and plugin workflows.
- Internals can evolve (e.g. new bases or additional intermediate predicates) without breaking UI consumers.

## 3. Multi-World Conflict Resolution (Diamond Inheritance)

Chosen behavior (explicit, no silent defaults):
- If a child world inherits conflicting rulings from multiple parents (diamond), resolution requires explicit priority:
  - `priority(PreferredParent, OtherParent, ChildWorld)`
- If priority is missing:
  - emit `conflict(ChildWorld, topic(...))`
  - derive `psak(..., safek(machloket))` for the affected topic(s)
  - do not silently pick a parent, and do not make the program UNSAT.

This matches the goal of correctness + debuggability: ambiguity is surfaced as `safek(machloket)`.

## 4. Engine Semantics (Correct, Deterministic, Efficient)

### 4.1 Query semantics (no `#show` dependency)

Engine queries must:
- read atoms via `model.symbols(atoms=True)` (not `shown=True`)
- parse a user pattern into an AST (predicate, arguments, nested terms, variables/constants)
- unify the pattern against candidate atoms and return bindings
- enforce constants: `world(mechaber)` must not match `world(rema)`
- support nested terms: `holds(issur(achiila, X, B), W)`

World scoping:
- Registry marks predicates as `world_scoped: true` (e.g. `issur/3`, `heter/3`, `psak/3`).
- For `world_scoped` predicates, `query(\"issur(achiila, X, B)\")` implicitly queries `holds(issur(achiila, X, B), World)` using the selected world.

### 4.2 Config and policy injection

`EngineConfig.to_asp_facts()` must emit atom-valued facts (not quoted strings) so policies can be pattern-matched and type-checked in ASP, e.g.:
- `config_world(base).`
- `config_context(lechatchila).`
- `config_safek_resolution(madrega).`
- `config_policy(shiur_system, chazon_ish).`

`HsrsEngine.configure()` must rebuild/re-ground the solver so subsequent queries reflect config changes.

### 4.3 Safek: dual-layer correctness

Safek handling is implemented in two layers:
- ASP derivations produce `psak(..., safek(...))` (and any supporting atoms) based on the ontology + config.
- Python completeness checking runs before queries for OWA predicates and returns explicit missing-fact questions; it must not depend on `#show`.

## 5. DSL / Registry / Type Checking

### 5.1 Registry is authoritative

`mistaber/dsl/vocabulary/base.yaml` becomes the canonical spec for:
- predicate names, arities, signatures (sorts)
- CWA/OWA behavior
- metadata needed by the engine and compiler:
  - `world_scoped: true|false`
  - `requires_makor: true|false`
  - `derived: true|false`

The compiler TypeChecker must use registry metadata (not hardcoded predicate lists) to enforce makor requirements.

### 5.2 Extensible registry (extensions/*.yaml)

Support `mistaber/dsl/vocabulary/extensions/*.yaml` merged into the base registry with strict rules:
- Existing predicate name+arity+signature cannot be changed (only documentation/metadata can be extended).
- New predicates must provide a full signature and CWA/OWA declaration.
- New enum values can be added for extensible sorts like `normative_basis`.

## 6. CLI / Docs / Examples (No-Drift Contract)

### 6.1 CLI facts injection

Implement `--facts` consistently for:
- `mistaber query`
- `mistaber compare`
- `mistaber explain`

`--facts` accepts either:
- inline facts: `--facts \"mixture(m1). contains(m1, fish). ...\"`
- file reference: `--facts @scenario.lp`

Implementation note: `--facts` must run through the same parsing/validation and be injected into a temporary solver control for that command.

### 6.2 Docs/examples must match the executable CLI/API

Update docs and examples to:
- use canonical membership predicates (`food/1`, `mixture/1`, ...) in ASP
- use `psak/3` for user-facing queries
- avoid references to removed predicates (`forbidden/*`, `permitted/*`)

## 7. Dashboard / Plugin Alignment

Dashboard services must:
- stop using `engine.query(\"_\")` as an atom dump
- use a dedicated engine API for atom listing (e.g. `engine.model_atoms(...)`) or a query that is explicitly supported
- categorize predicates using the registry (do not hardcode `forbidden/permitted/sakana` lists)

## 8. Testing Strategy (Prevent Regression And Drift)

Add/extend tests to guarantee:
- all `.lp` files parse and ground (catches syntax errors like `issur_types.lp`)
- every predicate used in ASP is declared in the registry (or explicitly exempted as internal)
- CLI examples in docs run (smoke) against the real CLI and match expected output schema
- query unification works for constants and nested terms
- diamond inheritance without `priority/3` yields `conflict/2` + `psak(..., safek(machloket))`

## 9. Implementation Plan (High Level)

1) Vocabulary + DSL
- Rewrite `mistaber/dsl/vocabulary/base.yaml` to match the ontology reality and the canonical vocabulary in this design.
- Add extensions merge logic and update the normalizer and type checker.

2) Ontology
- Fix `mistaber/ontology/base/issur_types.lp` syntax error.
- Remove `permitted/*` / `forbidden/*` usage from base ontology modules; replace with `issur/3`, `heter/3`, `psak/3` derivations.
- Standardize `sakana` spelling and derived status rules.

3) Engine
- Replace `#show`-dependent model inspection with `atoms=True`.
- Implement a real pattern parser + unifier for query/ask/compare.
- Wire `EngineConfig` injection and reload/reground in `configure()`.
- Make `priorities.lp` and `preferences.lp` runnable by introducing a consistent rule meta-layer or by removing the dead references.

4) CLI / Dashboard / Examples / Docs
- Implement `--facts` consistently and update docs/examples.
- Update dashboard API + frontend query presets to use `psak/3` and new engine endpoints.

5) Tests
- Add solver-grounding tests and end-to-end CLI smoke tests.

