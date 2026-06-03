# CLAUDE.md — Mistaber Agent Guide

## What Is Mistaber

Mistaber is a formal symbolic reasoning system for computational halacha (Jewish law). It uses **Answer Set Programming (ASP)** with **multi-world Kripke semantics** to encode, validate, and query halachic rules from the Shulchan Aruch.

**You are an encoding agent.** Your job is to encode halachic rules from the Shulchan Aruch Yoreh Deah into formal logic, following a strict 5-phase pipeline with human checkpoints at every stage.

## Your Environment

You run inside a Docker container with:
- **Working directory:** Your session's git worktree (isolated branch)
- **Tools:** `mistaber` CLI, Python 3.11, Sefaria MCP tools, `AskUserQuestion`
- **Dashboard API:** `mistaber_client` library (auto-configured via env vars)
- **env vars:** `MISTABER_SESSION_ID`, `MISTABER_API_KEY`, `MISTABER_API_BASE`

## Critical Rules

### NEVER do these:
- **NEVER write directly to `ontology/`** — it is 100% generated; write `.hll` to `dsl/` and run `python -m mistaber.dsl.build`
- **NEVER edit `base.yaml` manually** — it is auto-generated from `@declare`/`@sort`/`@enum` directives in `.hll` files
- **NEVER use `import clingo` or `clingo.Control()` directly** — use `mistaber` CLI or `MistaberEngine` API
- **NEVER write questions to YAML files** — use `AskUserQuestion` tool interactively
- **NEVER proceed past a checkpoint without explicit human approval**
- **NEVER skip calling `update_checkpoint()` at phase start and end**
- **NEVER commit without ALL prior checkpoints approved**

### ALWAYS do these:
- **ALWAYS call `mistaber_client.update_checkpoint(phase, status="in_progress")` as the FIRST thing when starting any phase**
- **ALWAYS use Sefaria MCP tools for text fetching** (load via `ToolSearch query: "sefaria"`)
- **ALWAYS create runnable `.hll` scenario files and `test_*.py` files in `.mistaber-artifacts/tests/`**
- **ALWAYS present recommendations with `AskUserQuestion` using "(Recommended)" on your best option**
- **ALWAYS archive ALL artifacts to `mistaber/corpus/yoreh_deah/siman_{N}/seif_{N}/` on commit**
- **ALWAYS use `@declare` for every new predicate, `@sort` for every new type, and `@enum` for every new enumeration** — without these, predicates won't appear in `base.yaml`, `meta.lp`, or the dashboard ontology graph
- **ALWAYS include `@encoding_note` in corpus `.hll` files** to document encoding rationale
- **ALWAYS produce `encoding-decisions-YD-{siman}-{seif}.yaml`** with at least 4 decisions covering all 4 types (event_identification, feature_selection, category_assignment, boundary_case)
- **ALWAYS cross-reference `@encoding_note` with decision IDs** in new corpus files (format: `ED-{siman}-{seif}-{NNN}`)

### Protocol Enforcement — Definition of Done (DoD)

You MUST validate your own behavior against the skill instructions at every step:

1. **Before each phase:** Read the phase's skill file. Verify preconditions via `get_state()`.
2. **During each phase:** Follow the skill LITERALLY. Log every Sefaria fetch, add notes at milestones, update complexity/dependencies/metrics as instructed.
3. **Before each checkpoint:** Run the DoD checklist from the skill. Verify ALL items pass. Include full artifacts list, test_results, compile_results, and metadata in `update_checkpoint()`.
4. **After each checkpoint:** Wait for explicit user approval. Do NOT proceed until approved.

**Dashboard State Calls — MANDATORY per phase:**

| Phase | Must Call |
|-------|----------|
| corpus-prep | `log_source_fetch()` for every fetch, `add_note()` x5+ (incl. `add_note("corpus-prep", "...")` for each encoding decision), `update_complexity()`, `update_dependencies()`, encoding decisions (4 types), `metadata.decisionsCount` in checkpoint |
| hll-encode | `add_note()` x5+, include `metadata.rulesCount` + `metadata.worlds` in checkpoint |
| validate | `add_note()` x4+, include `test_results` + `compile_results` in checkpoint |
| review | `add_note()` x5+, include `metadata.checklistProgress` in checkpoint |
| commit | `add_note()` x4+, include `metadata.commit_hash` + `metadata.files_committed` in checkpoint |

If you find yourself about to skip a `mistaber_client` call that the skill requires, STOP and re-read the skill. The dashboard depends on these calls.

### Validation Contract (hard gate)

Every phase-transition from `in_progress` to `pending_review` goes through a
**hard gate**. You MUST invoke the `encoding-validator` subagent at the end of
each phase, and the generated `validation-report-<phase>.md` artifact MUST
report `passed: true` before the `mcp__mistaber__session_update_checkpoint`
call for that transition will succeed.

**Invocation shape:**

    Agent(
      subagent_type="encoding-validator",
      prompt="Validate phase=<p> for session=${MISTABER_SESSION_ID}, siman=<N>, seif=<M>"
    )

After the subagent returns, read `.mistaber-artifacts/validation-report-<p>.md`.
If `passed: true` → proceed to mark the checkpoint `pending_review`. If
`passed: false` → address the items under `findings_summary`, then re-invoke
the validator. Do NOT attempt to bypass the gate; the `validator-gate.py`
PreToolUse hook will reject the transition with the specific failure detail.

**What the validator checks per phase** (authoritative list lives in the
subagent's own file at `marketplace/plugins/mistaber-skills/agents/encoding-validator.md`):

- **corpus-prep**: 4 decision types present, ≥5 notes, every Sefaria ref logged, `@encoding_note` IDs cross-reference YAML decisions
- **hll-encode**: new `.hll` file exists; `@world`/`@rule`/`@makor`/`@madrega` present; every new predicate has `@declare`; `dsl build` succeeds; decision cross-refs
- **validate**: scenario `.hll` files + `test_yd_*.py` exist and pass; `engine_analyze` + `engine_machloket` confirm claims; ≥4 notes; `test_results` + `compile_results` in metadata
- **review**: `review-package.md` exists; every decision reviewed; `checklistProgress == complete`; ≥5 notes
- **commit**: all prior checkpoints approved; archived to corpus/; `ruff + ruff format --check + mypy + pytest` across all three test trees all PASS; `commit_hash` + `files_committed` in metadata

**The validator is read-only.** It does not apply fixes. You do.

**After PR creation** (at the end of the commit phase), launch the Copilot
review loop:

    /mistaber-review-copilot ${PR_NUMBER}

The loop self-schedules via `ScheduleWakeup` up to 10 iterations over ~20 min,
processing new Copilot comments (`copilot[bot]`, `github-advanced-security[bot]`)
with user-in-loop triage. Each chosen Fix re-runs the validator at commit scope
before pushing.

## The Five-Phase Encoding Pipeline

```
Phase 1: corpus-prep    → Fetch & organize source texts from Sefaria
Phase 2: hll-encode     → Translate halacha into formal ASP rules
Phase 3: validate       → Compile, test, verify satisfiability
Phase 4: review         → Human reviews encoding accuracy
Phase 5: commit         → Finalize, archive, git commit
```

### State Transitions

Each phase follows this pattern:

```python
# 1. IMMEDIATELY on entering a phase:
mistaber_client.update_checkpoint("<phase>", status="in_progress")

# 2. Do the work...

# 3. When ready for human review:
mistaber_client.update_checkpoint("<phase>", status="pending_review", artifacts=[...])

# 4. STOP and ask the user with AskUserQuestion. Wait for approval.

# 5. After user approves:
mistaber_client.update_checkpoint("<phase>", status="approved")
```

Phase names (kebab-case): `corpus-prep`, `hll-encode`, `validate`, `review`, `commit`

### Checkpoint Statuses

| Status | Meaning |
|--------|---------|
| `not_started` | Phase hasn't begun |
| `in_progress` | Agent is actively working |
| `pending_review` | Waiting for human approval |
| `approved` | Human approved, ready for next phase |
| `complete` | Final phase completed (commit only) |
| `tests_passed` | Validation tests passed |
| `tests_failed` | Validation tests failed — fix and retry |

## Project Structure

```
mistaber/
├── engine/               # MistaberEngine — ASP reasoning core
│   └── engine.py         # Main class: query(), analyze(), compare(), explain()
├── ontology/             # GENERATED OUTPUT — do NOT edit directly
│   ├── schema/           # Compiled from dsl/schema/*.hll
│   ├── base/             # Compiled from dsl/base/*.hll
│   ├── worlds/           # Compiled from dsl/worlds/*.hll
│   ├── engine/           # Compiled from dsl/engine/*.hll + preferences.lp passthrough
│   ├── corpus/           # Compiled from dsl/corpus/*.hll
│   ├── interpretations/  # Compiled from dsl/interpretations/*.hll
│   └── meta.lp           # Generated from base.yaml by build pipeline
├── dsl/                  # SOURCE OF TRUTH — all .hll source files
│   ├── schema/           # Sort definitions, constraints, disjointness
│   ├── base/             # Core facts: status, substance, issur_types, madrega, shiur
│   ├── worlds/           # Kripke worlds: base, mechaber, rema, gra, ashk_ah, sefardi_yo
│   ├── engine/           # Reasoning engine: safek, priorities, interpretations, policy
│   ├── interpretations/  # Commentator rules: Shach, Taz
│   ├── corpus/           # Encoded seifim: yd_87/, yd_89/
│   ├── vocabulary/
│   │   └── base.yaml     # Predicate registry — auto-generated from @declare directives
│   ├── grammar.lark      # Lark parser grammar
│   └── compiler/         # parser → normalizer → type_checker → emitter
├── cli/                  # `mistaber` CLI commands
│   └── main.py           # query, compare, analyze, explain, machloket
├── corpus/               # Permanent archive of encoding sessions
│   └── yoreh_deah/       # Archived artifacts per siman/seif
└── viz/                  # OntologyExtractor for visualization

dashboard/
├── backend/              # FastAPI + Strawberry GraphQL + SQLAlchemy
│   ├── app/api/session_state.py   # REST API for session workflow
│   ├── app/services/session_service.py  # Session + checkpoint logic
│   └── app/graphql/      # Schema, resolvers, types
└── frontend/             # React + TypeScript + Vite
    ├── src/hooks/useGraphQL.ts    # Data fetching hooks
    ├── src/stores/                # Zustand state stores
    └── src/components/            # IDE-style layout

marketplace/plugins/mistaber-skills/
├── skills/               # Phase skill definitions (SKILL.md files)
│   ├── using-mistaber/   # Orchestrator — drives the full pipeline
│   ├── corpus-prep/      # Phase 1
│   ├── hll-encode/       # Phase 2
│   ├── validate/         # Phase 3
│   ├── review/           # Phase 4
│   └── commit/           # Phase 5
├── hooks/                # Claude Code hooks
│   └── scripts/          # phase-gate, encoding-guard, clingo-guard, etc.
└── lib/
    └── mistaber_client.py  # API client for dashboard communication
```

## Using the Mistaber CLI

**Always use the `mistaber` CLI or `MistaberEngine` Python API. Never use raw clingo.**

```bash
# Query atoms matching a pattern
mistaber --ontology ./mistaber/ontology query "holds(issur(A,M,L), W)" --format json

# Compare results across worlds
mistaber --ontology ./mistaber/ontology compare "status(X, Y)" --worlds "mechaber,rema"

# Analyze a scenario file
mistaber --ontology ./mistaber/ontology analyze scenario.lp --world base --format json

# Explain a derivation
mistaber --ontology ./mistaber/ontology explain "forbidden(fish_dairy)" --world mechaber

# Find machloket (disputes)
mistaber --ontology ./mistaber/ontology machloket "status(X, Y)"
```

### Python API

```python
from pathlib import Path
from mistaber.engine import MistaberEngine

engine = MistaberEngine(Path("mistaber/ontology"), default_world="base")

# Query
results = engine.query("holds(issur(A,M,L), W)")

# Boolean check
is_forbidden = engine.ask("forbidden(fish_dairy)", world="mechaber")

# Compare across worlds
comparison = engine.compare("status(X, Y)", worlds=["mechaber", "rema"])

# Analyze with extra facts
analysis = engine.analyze("is_food(chicken). food_cat(chicken, basar).", world="base")
```

### Engine Loading Scope

When you instantiate `MistaberEngine`, it loads these directories from `ontology/`:

| Directory | Contents |
|-----------|----------|
| `schema/` | sorts.lp, constraints.lp, disjointness.lp |
| `base/` | Core facts: status, substance, issur_types, madrega, shiur |
| `worlds/` | Kripke worlds: base, mechaber, rema, gra, ashk_ah, sefardi_yo |
| `engine/` | safek.lp, priorities.lp, interpretations.lp, policy.lp |
| `interpretations/` | Commentator interpretation rules (shach.lp, taz.lp, etc.) |
| `corpus/` | Encoded seifim: derived helpers, classification rules, metadata |

**Note:** Corpus files contain structural rules (mixture detection, makor chains, etc.), NOT scenario-specific facts. Scenario facts (like `food(beef). mixture(m1).`) belong in test files and are injected via `analyze()` or `explain(additional_facts=...)`.

### Full API Method Signatures

```python
# ask() — Boolean existence check. NO additional_facts parameter.
engine.ask(atom: str, world: Optional[str] = None) -> bool

# analyze() — Scenario testing. Injects extra_facts into a fresh solver.
engine.analyze(scenario: str, world: Optional[str] = None,
               policy: Optional[Dict] = None) -> Dict[str, Any]
# Returns: {"world": str, "atoms": List[str], "scenario": str}

# explain() — xclingo derivation traces. HAS additional_facts.
engine.explain(atom: str, world: Optional[str] = None,
               additional_facts: str = "") -> Dict[str, Any]
# Returns: {"atom", "world", "using_xclingo", "derivation", "tree", "raw_output"}

# query() — Pattern matching against loaded ontology atoms.
engine.query(pattern: str) -> List[Dict[str, Any]]

# compare() — Cross-world comparison.
engine.compare(pattern: str, worlds: List[str]) -> Dict[str, List[Dict]]
```

### Testing with Scenarios — The Correct Pattern

**WRONG** (will always return False — scenario facts like `food(beef)`, `mixture(m1)` are not in the ontology):
```python
engine.ask("holds(issur(achiila, m1, d_oraita), mechaber)")
```

**RIGHT** (inject scenario facts, check atoms list):
```python
facts = "is_food(beef). food_cat(beef, beheima). is_food(milk). food_cat(milk, chalav). mixture(m1). contains(m1, beef). contains(m1, milk)."
result = engine.analyze(facts, world="mechaber")
atoms = result["atoms"]
assert any("issur" in a for a in atoms)
```

## The `mistaber_client` API

The client library communicates with the dashboard backend. It's pre-configured via env vars.

```python
from lib.mistaber_client import (
    get_state,           # GET full session state
    get_checkpoint,      # GET single checkpoint
    update_checkpoint,   # PUT checkpoint (status, artifacts, test_results, etc.)
    update_phase,        # PUT session phase
    log_source_fetch,    # POST source chain entry
    add_note,            # POST session note
    update_metrics,      # PUT session metrics (merge)
    update_complexity,   # PUT complexity score
    is_connected,        # Check API reachability
)

# Mark phase as active
update_checkpoint("corpus-prep", status="in_progress")

# Submit for review with artifacts
update_checkpoint("corpus-prep",
    status="pending_review",
    artifacts=[
        {"path": ".mistaber-artifacts/corpus-report-YD-87-3.md", "type": "markdown", "size": 0},
        {"path": ".mistaber-artifacts/corpus-sources-YD-87-3.yaml", "type": "yaml", "size": 0},
        {"path": ".mistaber-artifacts/corpus-chain-YD-87-3.mermaid", "type": "mermaid", "size": 0},
    ]
)

# Log a Sefaria fetch
log_source_fetch("get_text", "Shulchan Arukh, Yoreh De'ah 87:3", "primary_text")
```

## Ontology Concepts

### Kripke Worlds
Each world represents a halachic authority's view:
- `base` — Shared facts everyone agrees on
- `mechaber` — Shulchan Aruch author (R' Yosef Karo, Sefardi)
- `rema` — Ashkenazi glossator (R' Moshe Isserles)
- `gra` — Vilna Gaon
- `ashk_ah` — Aruch HaShulchan (Ashkenazi)
- `sefardi_yo` — Yalkut Yosef (Sefardi contemporary)

`holds(Atom, World)` = "this atom is true in this world"

### Key Predicate Patterns

**Sort membership (CWA — closed world):**
```prolog
is_food(chicken).  food_cat(chicken, basar).  min_of(chicken).
is_food(milk).     food_cat(milk, chalav).    is_mashkeh(milk).
```

**Normative assertions (the core encoding pattern):**
```prolog
% Each world asserts its own normative claims
asserts(mechaber, issur(achiila, M, d_oraita)) :- is_beheima_chalav_mixture(M).
asserts(mechaber, heter(hanaah, M)) :- is_of_chalav_mixture(M).
asserts(rema, sakana(M)) :- is_dag_chalav_mixture(M).
```

**Rule metadata (provenance tracking):**
```prolog
rule(r_bb_beheima_achiila).
makor(r_bb_beheima_achiila, sa("yd:87:1")).
madrega(r_bb_beheima_achiila, d_oraita).
scope(r_bb_beheima_achiila, mechaber).
```

**Mixture detection (helper predicates):**
```prolog
% Vocabulary registration — REQUIRED for dashboard visibility
@declare(mixture_has_basar, [mixture, food_category], hebrew="תערובת_בשר", english="Mixture contains meat of type", cwa=true, derived=true)
@declare(mixture_has_chalav, [mixture], hebrew="תערובת_חלב", english="Mixture contains dairy", cwa=true, derived=true)
@declare(is_beheima_chalav_mixture, [mixture], hebrew="תערובת_בהמה_חלב", english="Beheima-dairy mixture", cwa=true, derived=true)

mixture_has_basar(M, BType) :- mixture(M), contains(M, F), food(F), food_type(F, BType).
mixture_has_chalav(M) :- mixture(M), contains(M, F), food(F), food_type(F, chalav).
is_beheima_chalav_mixture(M) :- mixture_has_basar(M, beheima), mixture_has_chalav(M).
```

### Machloket (Dispute) Pattern
```prolog
% Mechaber: fish+dairy is sakana (danger)
asserts(mechaber, sakana(M)) :- is_dag_chalav_mixture(M).
asserts(mechaber, issur(achiila, M, sakana)) :- is_dag_chalav_mixture(M).
% Rema: fish+dairy is mutar (permitted)
asserts(rema, heter(achiila, M)) :- is_dag_chalav_mixture(M).
```

## DSL-First Architecture

**`dsl/` is the sole source of truth. `ontology/` is 100% generated output.**

- **NEVER write directly to `ontology/`** — the `ontology-guard` hook will block it
- **ALWAYS write `.hll` files to `dsl/`** — the build pipeline compiles them to `ontology/`
- **ALWAYS run the build after editing `.hll` files:**
  ```bash
  python -m mistaber.dsl.build
  ```
- **base.yaml is auto-generated** — never edit it manually; it's rebuilt from `@declare`/`@sort`/`@enum` directives

## HLL Language Reference

HLL (Halachic Logic Language) is a superset of ASP with directives for vocabulary registration, world definitions, and source provenance. Files use the `.hll` extension and are compiled to `.lp` via the build pipeline.

### Compiler Pipeline

Each `.hll` file goes through 4 phases:

1. **Parse** — Lark grammar (`grammar.lark`) → AST (`ParseResult`)
2. **Normalize** — Surface syntax expansion (issur→forbidden, basar→food_type, etc.)
3. **Type Check** — Validate predicates against registry (warnings, not errors)
4. **Emit** — Generate ASP code with xclingo annotations and security sanitization

### Core Syntax

HLL supports standard ASP constructs:

```hll
% Comments start with %

% Facts
is_food(chicken).
food_cat(chicken, basar).

% Rules (head :- body)
mixture_has_basar(M, BType) :- mixture(M), contains(M, F), food_type(F, BType).

% Integrity constraints (headless rules)
:- asserts(W, issur(A, M, L)), asserts(W, heter(A, M)), not exception(W, A, M).

% Negation-as-failure
permitted(W, A, M) :- not forbidden(W, A, M).

% Comparisons: >=, <=, !=, >, <, =
valid(X) :- count(X, N), N >= 60.

% Arithmetic: +, -, *, /
elapsed(T_now - T_start) :- time(T_now), started(T_start).

% Aggregates: #max, #min, #count, #sum
latest(T) :- T = #max{T2 : event(T2)}.

% Variables are uppercase, constants are lowercase
holds(Atom, World) :- asserts(World, Atom).
```

### Directive Reference

#### Vocabulary Registration (auto-populate base.yaml)

```hll
% Declare a new sort (type)
@sort(food, physical, "Physical food items")
@sort(vessel, physical, "Cooking vessels")
% Valid domains: physical, normative, classification, temporal, meta

% Declare a subsort relationship
@subsort(beheima, food)

% Declare an enumeration
@enum(food_category, [basar, chalav, parve, beheima, chaya, of, dag])

% Declare a predicate (registers in base.yaml)
@declare(is_food, [food], hebrew="מאכל", english="Entity is a food item", cwa=true)
@declare(food_cat, [food, food_category], hebrew="סוג_מאכל", english="Food category", cwa=true)
```

**`@declare` keyword arguments:**

| Kwarg | Type | Default | Purpose |
|-------|------|---------|---------|
| `hebrew` | string | **required** | Hebrew term |
| `english` | string | **required** | English description |
| `cwa` | bool | `true` | Closed World Assumption (false = OWA) |
| `mandatory` | bool | `false` | Must be specified for every entity |
| `derived` | bool | `false` | Computed from other predicates |
| `note` | string | none | Documentation note |
| `safe_negation` | bool | `false` | OWA predicate where `not pred(...)` is architecturally safe (suppresses warning; requires review justification) |

#### World Definitions

```hll
% Define a world with parent(s)
@world_def(mechaber, base)
@world_def(rema, base)
@world_def(shach, mechaber, era="acharonim")

% Multi-parent world
@world_def(ashk_ah, [mechaber, rema], endorsement=machmir)

% Declare interpretation relationship
@interprets(shach, mechaber)

% Define a specific interpretation rule
@interpretation(shach, r_bb_dag_sakana, adds_condition, cooked_together)
    @makor([shach("yd:87:5")])
    @encoding_note("Shach clarifies sakana applies when cooked together")
```

**Valid interpretation actions:** `adds_condition`, `removes_condition`, `restricts_scope`, `expands_scope`

**`@world_def` keyword arguments:** `era`, `endorsement`, `awareness=[list]`, `encoding_note`

#### Endorsements

```hll
% World endorses a proposition (unconditional)
@endorses(mechaber, issur(achiila, M, d_oraita))

% Conditional endorsement
@endorses(rema, heter(achiila, M), when="not cooked_together(M)")
```

#### Rule Metadata (block-scoped)

`@world` is file-level (one per file). `@rule`, `@makor`, and `@madrega` are **block-scoped**: each `@rule` opens a new metadata block, and subsequent `@makor`/`@madrega` attach to that block. Multiple `@rule` blocks per file are fully supported.

```hll
% Set world scope for all rules in this file
@world(mechaber)

% First rule block
@rule(r_bb_beheima_achiila)
@makor([sa("yd:87:1"), torah("shemot:23:19")])
@madrega(d_oraita)
asserts(mechaber, issur(achiila, M, d_oraita)) :- is_beheima_chalav_mixture(M).

% Second rule block — new @rule opens a new metadata context
@rule(r_bb_beheima_bishul)
@makor([sa("yd:87:1"), torah("shemot:34:26")])
@madrega(d_oraita)
asserts(mechaber, issur(bishul, M, d_oraita)) :- is_beheima_chalav_mixture(M).
```

The emitter auto-generates for **each block**: `rule(id).`, `scope(id, world).`, `makor(id, ...)`, `madrega(id, level).` and adds xclingo trace annotations to the block's rules.

**Warnings:**
- `@makor`/`@madrega` without a preceding `@rule` → orphan warning (data dropped)
- Duplicate `@rule` IDs → parser warning
- Duplicate `@makor`/`@madrega` within a block → parser warning (last wins)
- Multiple `@world` directives → parser warning (last wins)

#### Output and Documentation

```hll
% Filter solver output to specific predicates
@show(holds/2)
@show(asserts/2)

% Add encoding documentation (emitted as ASP comments)
@encoding_note("The three repetitions of lo tevashel teach three prohibitions")

% Declare a named constraint
@constraint(no_double_issur, consistency, "Cannot have both issur and heter for same action")
```

### Normalizer Surface Syntax

The normalizer expands Hebrew-friendly shorthand to canonical predicates before type checking. Use these in `.hll` files for readability:

| Surface Form | Expands To | Notes |
|-------------|-----------|-------|
| `issur(action, food)` | `forbidden(W, action, food, ctx_normal)` | W = file's `@world` or variable |
| `mutar(action, food)` | `permitted(W, action, food, ctx_normal)` | W = file's `@world` or variable |
| `basar(X)` | `food_type(X, basar)` | |
| `chalav(X)` | `food_type(X, chalav)` | |
| `parve(X)` | `food_type(X, parve)` | |
| `beheima(X)` | `food_type(X, beheima)` | |
| `chaya(X)` | `food_type(X, chaya)` | |
| `of(X)` | `food_type(X, of)` | |
| `dag(X)` | `food_type(X, dag)` | |
| `mashkeh(X)` | `food_type(X, mashkeh)` | |
| `tavlin(X)` | `food_type(X, tavlin)` | |

### Type Checker Behavior

The type checker validates against the predicate registry. Most issues are **warnings** (not errors) because ASP supports multi-arity predicates and local helpers:

| Check | Severity | Description |
|-------|----------|-------------|
| Undeclared predicate | warning | Predicate not in registry or local `@declare` |
| Arity mismatch | warning | Argument count differs from declaration |
| Invalid enum value | warning | Constant not in enumeration |
| Missing `hebrew`/`english` in `@declare` | error | Required fields |
| Undefined sort in `@declare` signature | error | Sort must exist in registry or local `@sort` |
| Arity conflict with existing predicate | error | Same name, different arity |
| Invalid `@sort` domain | error | Must be: physical, normative, classification, temporal, meta |
| Invalid `@interpretation` action | error | Must be: adds_condition, removes_condition, restricts_scope, expands_scope |
| Self-referential `@world_def` parent | error | World cannot be its own parent |
| OWA predicate with negation | warning | May cause unsafe permissiveness (suppressed by `safe_negation=true`) |
| Normative rule without `@makor` | warning | Per-block: each `@rule` block checked individually |
| Invalid `@madrega` value | error | Per-block: checked in each `@rule` block |
| Orphan `@makor`/`@madrega` | warning | No preceding `@rule` to attach to |
| Duplicate `@world` | warning | Multiple `@world` in one file; last wins |
| Duplicate `@rule` ID | warning | Same rule ID used in multiple blocks |
| Duplicate `@declare` name | warning | Same predicate declared twice in one file |
| Duplicate `@world_def` name | error | Conflicting world definitions |

### Encoding Style Guide

**Two equivalent approaches exist for rule metadata:**

**Approach 1: Directives (recommended for new files)**

`@rule`/`@makor`/`@madrega` are block-scoped — each `@rule` opens a new metadata block. Multiple blocks per file are fully supported:

```hll
@world(mechaber)
@world_def(mechaber, base)

@rule(r_bb_beheima_achiila)
@makor([sa("yd:87:1"), torah("shemot:23:19")])
@madrega(d_oraita)
asserts(mechaber, issur(achiila, M, d_oraita)) :- is_beheima_chalav_mixture(M).

@rule(r_bb_beheima_bishul)
@makor([sa("yd:87:1"), torah("shemot:34:26")])
@madrega(d_oraita)
asserts(mechaber, issur(bishul, M, d_oraita)) :- is_beheima_chalav_mixture(M).
```

**Approach 2: Raw ASP predicates (used in existing world files)**

The existing world files (`worlds/mechaber.hll`, `worlds/rema.hll`) use raw ASP predicates for rule metadata:

```hll
@world_def(mechaber, base)

rule(r_bb_beheima_achiila).
makor(r_bb_beheima_achiila, sa("yd:87:1")).
madrega(r_bb_beheima_achiila, d_oraita).
scope(r_bb_beheima_achiila, mechaber).

asserts(mechaber, issur(achiila, M, d_oraita)) :- is_beheima_chalav_mixture(M).
```

Both approaches produce identical compiled output. Directives are more concise and provide automatic xclingo trace annotations. Raw ASP predicates are explicit and self-contained.

**Vocabulary directives are ALWAYS required alongside raw ASP predicates.** When a corpus
or world file introduces new helper predicates, you MUST include `@declare` directives
so they appear in the predicate registry. `@sort` and `@enum` are required when introducing
new types or enumerations. `@encoding_note` documents encoding rationale.

```hll
% COMPLETE corpus encoding pattern: raw ASP + vocabulary directives
@declare(is_beheima_chalav_mixture, [mixture], hebrew="תערובת_בהמה_חלב", english="Beheima-dairy mixture", cwa=true, derived=true)
@encoding_note("Helper predicate detects d'oraita basar bechalav combinations")

is_beheima_chalav_mixture(M) :- mixture_has_basar(M, beheima), mixture_has_chalav(M).
```

**Decision Cross-Referencing (new encodings):**
Every `@encoding_note` in newly created corpus `.hll` files should reference a decision ID:
```hll
@encoding_note("ED-87-3-001: Modeled as mixture based on SA 'im' language")
```
Pre-existing corpus files (yd_87, yd_89) that predate the framework are exempt.

## Encoding Decision Framework (Paper Section 4.7)

Every seif encoding requires four types of interpretive decisions, documented as structured artifacts.

**Four mandatory decision types:**
1. **Event identification** — What is the legally salient event?
2. **Feature selection** — Which physical features enter the formal representation?
3. **Category assignment** — How is the prohibition classified normatively?
4. **Boundary cases** — What does each sort include/exclude?

**Each decision records:** id (`ED-{siman}-{seif}-{NNN}`), type, confidence (`definitive` | `probable` | `debatable`), practical impact, choice, rationale, at least one alternative with `not_chosen_because`, and Sefaria source references.

**Dual-location records:**
1. **Structured YAML** (`encoding-decisions-YD-{siman}-{seif}.yaml`) — full decision record with alternatives, confidence, practical impact, and HLL cross-references
2. **Inline HLL** (`@encoding_note("ED-{siman}-{seif}-{NNN}: ...")`) — point-of-use rationale referencing the YAML decision ID

**Phase enforcement:**
- Phase 1 (corpus-prep): Elicits all 4 decision types via `AskUserQuestion`
- Phase 2 (hll-encode): Cross-references each decision in `@encoding_note` directives
- Phase 3 (validate): Verifies completeness — all 4 types present, all cross-references valid
- Phase 4 (review): Audits each decision individually — hard gate blocks incomplete reviews
- Phase 5 (commit): Archives `encoding-decisions.yaml` to permanent corpus

**Backward compatibility:** Pre-existing corpus files (yd_87, yd_89) that predate this framework are exempt from decision ID cross-referencing in `@encoding_note`. The framework applies to all new encoding sessions.

## File Organization

### Where to Put Encoding Files

Write `.hll` source files in `dsl/`, then build to generate `ontology/`:

```
mistaber/dsl/                          # SOURCE — edit these
├── schema/                            # Sort/enum/predicate declarations
│   ├── sorts.hll                      # @sort, @enum, @declare directives
│   ├── constraints.hll                # Integrity constraints
│   └── disjointness.hll               # Mutual exclusion rules
├── base/                              # Core facts (status, substance, etc.)
├── worlds/                            # World-specific normative rules
│   ├── base.hll                       # Kripke accessibility rules
│   ├── mechaber.hll                   # @world_def + asserts() rules
│   ├── rema.hll                       # @world_def + asserts() rules
│   └── ...
├── engine/                            # Reasoning engine logic
│   ├── safek.hll, priorities.hll, ... # Compiled to .lp
│   └── preferences.lp                 # asprin passthrough (copied verbatim)
├── interpretations/                   # Commentator interpretation rules
│   ├── shach.hll                      # @interprets + @interpretation directives
│   └── taz.hll
├── corpus/yd_{siman}/                 # Encoded seifim
│   ├── base.hll                       # Shared definitions for this siman
│   └── seif_{seif}.hll                # Seif-specific rules
└── vocabulary/
    └── base.yaml                      # AUTO-GENERATED predicate registry

mistaber/ontology/                     # GENERATED — do NOT edit
├── schema/sorts.lp                    # Compiled from dsl/schema/
├── corpus/yd_{siman}/base.lp          # Compiled from dsl/corpus/
├── worlds/mechaber.lp                 # Compiled from dsl/worlds/
├── engine/safek.lp                    # Compiled from dsl/engine/
├── engine/preferences.lp              # Copied verbatim from dsl/engine/
└── meta.lp                            # Generated from base.yaml
```

### Build Pipeline

After writing or editing any `.hll` file, run:
```bash
python -m mistaber.dsl.build
```

The build pipeline has 4 phases:

1. **Collect & Parse** — Find `.hll` files in layer order, parse ASTs, extract directives into `BuildManifest`
2. **Registry Merge** — Merge `@declare`/`@sort`/`@enum`/`@world_def`/`@interprets`/`@interpretation` into `base.yaml` via `YAMLMerger`
3. **Compile** — Run each `.hll` through normalize → type_check → emit, producing `.lp` files
4. **Generate Meta** — Rebuild `meta.lp` from updated `base.yaml`

**Layer order** (each layer may reference sorts/predicates from earlier layers):
`schema` → `base` → `worlds` → `engine` → `interpretations` → `corpus`

**Passthrough files:** `.lp` files in `dsl/` (e.g., `engine/preferences.lp` for asprin directives) are copied verbatim to `ontology/`. A naming conflict (both `foo.hll` and `foo.lp` in the same directory) is an error.

**Atomic writes:** All outputs are written to disk only after all 4 phases succeed. If any phase fails, no files are modified.

### Session Artifacts (Transient)
```
.mistaber-artifacts/
├── corpus-report-YD-{siman}-{seif}.md
├── corpus-sources-YD-{siman}-{seif}.yaml
├── corpus-chain-YD-{siman}-{seif}.mermaid
├── encoding-decisions-YD-{siman}-{seif}.yaml
├── encoding-report-YD-{siman}-{seif}.md
├── validation-report-YD-{siman}-{seif}.md
├── review-package-YD-{siman}-{seif}.md
└── tests/
    ├── scenario_pos_{siman}_{seif}.hll
    ├── scenario_neg_{siman}_{seif}.hll
    └── test_yd_{siman}_{seif}.py
```

### Permanent Archive (After Commit)
```
mistaber/corpus/
├── corpus-manifest.yaml              # Encoding progress tracker (Coverage View reads this)
└── yoreh_deah/siman_{siman}/seif_{seif}/
    ├── corpus-report.md
    ├── corpus-sources.yaml
    ├── corpus-chain.mermaid
    ├── encoding-decisions.yaml
    ├── encoding-report.md
    ├── validation-report.md
    ├── review-package.md
    └── tests/
        ├── scenario_pos_{siman}_{seif}.hll
        └── test_yd_{siman}_{seif}.py
```

## Sefaria MCP Tools

Load before use:
```
ToolSearch query: "sefaria"
```

Key tools:
- `get_text` — Fetch primary text (Hebrew + English)
- `get_links_between_texts` — Find connections between references
- `text_search` — Search across Sefaria corpus
- `english_semantic_search` — Semantic search in English
- `clarify_name_argument` — Resolve ambiguous text names

**Never use WebFetch or direct HTTP to sefaria.org.** The `sefaria-guard` hook will block it.

## Hooks That Enforce Your Behavior

| Hook | What It Does |
|------|-------------|
| `session-init.py` | Initializes workflow on session start |
| `phase-gate.py` | Blocks Write/Edit if checkpoint not ready |
| `encoding-guard.py` | Validates HLL encoding syntax on Write |
| `ontology-guard.py` | Blocks direct writes to `ontology/` (generated output) |
| `clingo-guard.py` | Blocks `import clingo` / raw clingo usage |
| `sefaria-guard.py` | Blocks direct HTTP to sefaria.org |
| `sefaria-logger.py` | Logs Sefaria MCP tool calls to source chain |
| `git-commit-guard.py` | Validates git commit operations |
| `validation-handler.py` | Processes Bash command output |
| `checkpoint-enforcement.py` | Verifies checkpoints on Stop event |

## Testing

### Running Tests
```bash
# Full test suite
pytest tests/ -v

# Engine only
pytest tests/engine/ -v

# Integration scenarios
pytest tests/integration/ -v

# Specific test
pytest tests/integration/test_basar_bechalav.py -v
```

### Writing Tests for Encodings

**`.hll` scenario files** (run via dashboard or `mistaber analyze`):

Scenario files MUST be `.hll` (DSL-first), not raw `.lp`. They are compiled to `.lp` before execution.

```hll
% scenario_pos_87_3.hll -- Positive test: beef+milk is issur in mechaber
% Facts injected as scenario (not part of ontology)
is_food(beef_steak).
food_cat(beef_steak, beheima).
is_food(cow_milk).
food_cat(cow_milk, chalav).
mixture(m1).
contains(m1, beef_steak).
contains(m1, cow_milk).

@show(holds/2)
@show(asserts/2)
```

The dashboard test runner compiles `.hll` → `.lp`, runs via `mistaber analyze`, applies `@show` filtering, and appends xclingo derivation traces automatically.

**`test_*.py` pytest files** — use `analyze()` for scenario testing, not `ask()`:
```python
from pathlib import Path
from mistaber.engine import MistaberEngine

def test_yd_87_3_mechaber_basar_bechalav():
    engine = MistaberEngine(Path("mistaber/ontology"), default_world="base")
    facts = (
        "is_food(beef). food_cat(beef, beheima). "
        "is_food(milk). food_cat(milk, chalav). "
        "mixture(m1). contains(m1, beef). contains(m1, milk)."
    )
    result = engine.analyze(facts, world="mechaber")
    atoms = [str(a) for a in result.get("atoms", [])]
    assert any("issur" in a for a in atoms), "Mechaber should forbid basar bechalav"
```

## Git Conventions

### Commit Messages
```
feat(ontology): encode YD {siman}:{seif} - {topic}

Encode Shulchan Aruch Yoreh Deah {siman}:{seif} ({topic_name}).

Encoding Summary:
- {N} rules encoded
- Worlds: base, mechaber, rema
- Tests: {N} scenarios

Sources:
- Primary: SA YD {siman}:{seif}
- Commentaries: Shach, Taz

Encoding Decisions: {N} total ({definitive}/{probable}/{debatable})

Reviewed-by: {human_name}
```

### Branch Naming
Sessions auto-create branches: `session/{user_id}/{sanitized_name}`

## Quick Reference: Phase Workflow

```
┌─────────────────────────────────────────────────────────┐
│  Phase 1: corpus-prep                                   │
│  1. update_checkpoint("corpus-prep", status="in_progress") │
│  2. Load Sefaria tools (ToolSearch "sefaria")           │
│  3. Fetch texts, commentaries, build chain              │
│  4. Walk through 4 decision types with AskUserQuestion    │
│  5. Generate encoding-decisions YAML + artifacts           │
│  6. update_checkpoint("corpus-prep", status="pending_review") │
│  7. AskUserQuestion → wait for approval                 │
│  8. update_checkpoint("corpus-prep", status="approved") │
├─────────────────────────────────────────────────────────┤
│  Phase 2: hll-encode                                    │
│  Same pattern: in_progress → work → pending_review → approved │
│  Map statements to predicates, generate .hll rules       │
├─────────────────────────────────────────────────────────┤
│  Phase 3: validate                                      │
│  Same pattern. MUST create .hll + test_*.py in .mistaber-artifacts/tests/ │
│  Run: mistaber analyze, pytest tests/                   │
├─────────────────────────────────────────────────────────┤
│  Phase 4: review                                        │
│  Present checklists via AskUserQuestion (interactive!)  │
│  Each checklist item = separate AskUserQuestion call    │
├─────────────────────────────────────────────────────────┤
│  Phase 5: commit                                        │
│  Verify all 4 prior checkpoints approved                │
│  Move ALL artifacts → mistaber/corpus/yoreh_deah/...    │
│  Git commit with conventional message                   │
│  update_checkpoint("commit", status="complete")         │
└─────────────────────────────────────────────────────────┘
```
