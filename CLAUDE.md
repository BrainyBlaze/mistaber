# CLAUDE.md — Mistaber Agent Guide

## What Is Mistaber

Mistaber is a formal symbolic reasoning system for computational halacha (Jewish law). It uses **Answer Set Programming (ASP)** with **multi-world Kripke semantics** to encode, validate, and query halachic rules from the Shulchan Aruch.

**You are an encoding agent.** Your job is to encode halachic rules from the Shulchan Aruch Yoreh Deah into formal logic, following a strict 5-phase pipeline with human checkpoints at every stage.

## Your Environment

You run inside a Docker container with:
- **Working directory:** Your session's git worktree (isolated branch)
- **Tools:** `mistaber` CLI, Python 3.11, Sefaria MCP tools, `AskUserQuestion`
- **Dashboard API:** `mistaber_client` library (auto-configured via env vars)
- **env vars:** `MISTABER_SESSION_ID`, `MISTABER_API_TOKEN`, `MISTABER_API_BASE`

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

### Protocol Enforcement — Definition of Done (DoD)

You MUST validate your own behavior against the skill instructions at every step:

1. **Before each phase:** Read the phase's skill file. Verify preconditions via `get_state()`.
2. **During each phase:** Follow the skill LITERALLY. Log every Sefaria fetch, add notes at milestones, update complexity/dependencies/metrics as instructed.
3. **Before each checkpoint:** Run the DoD checklist from the skill. Verify ALL items pass. Include full artifacts list, test_results, compile_results, and metadata in `update_checkpoint()`.
4. **After each checkpoint:** Wait for explicit user approval. Do NOT proceed until approved.

**Dashboard State Calls — MANDATORY per phase:**

| Phase | Must Call |
|-------|----------|
| corpus-prep | `log_source_fetch()` for every fetch, `add_note()` x5+, `update_complexity()`, `update_dependencies()` |
| hll-encode | `add_note()` x5+, include `metadata.rulesCount` + `metadata.worlds` in checkpoint |
| validate | `add_note()` x4+, include `test_results` + `compile_results` in checkpoint |
| review | `add_note()` x5+, include `metadata.checklistProgress` in checkpoint |
| commit | `add_note()` x4+, include `metadata.commit_hash` + `metadata.files_committed` in checkpoint |

If you find yourself about to skip a `mistaber_client` call that the skill requires, STOP and re-read the skill. The dashboard depends on these calls.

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

**CRITICAL: The engine does NOT load `corpus/`.** When you instantiate `MistaberEngine`, it loads ONLY these directories from `ontology/`:

| Directory | Contents |
|-----------|----------|
| `schema/` | sorts.lp, constraints.lp, disjointness.lp |
| `base/` | Core facts: status, substance, issur_types, madrega, shiur |
| `worlds/` | Kripke worlds: base, mechaber, rema, gra, ashk_ah, sefardi_yo |
| `engine/` | safek.lp, priorities.lp, interpretations.lp, policy.lp |
| `interpretations/` | Commentator interpretation rules (shach.lp, taz.lp, etc.) |

**NOT loaded:** `corpus/` — This means corpus-level scenario facts are NOT available via `ask()` or `query()`. You MUST inject them as scenario facts via `analyze()` or `explain(additional_facts=...)`.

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

**WRONG** (will always return False — corpus facts not loaded):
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
    artifacts={
        "report": ".mistaber-artifacts/corpus-report-YD-87-3.md",
        "sources": ".mistaber-artifacts/corpus-sources-YD-87-3.yaml",
        "chain": ".mistaber-artifacts/corpus-chain-YD-87-3.mermaid",
    }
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

**Sorts (CWA — closed world):**
```prolog
is_food(chicken).  food_cat(chicken, basar).  min_of(chicken).
is_food(milk).     food_cat(milk, chalav).    is_mashkeh(milk).
```

**Status (OWA — open world, unknown ≠ false):**
```prolog
is_kosher(chicken).   % Known to be kosher
% is_kosher(mystery) is UNKNOWN, not false
```

**Prohibitions:**
```prolog
issur_achiila(treif_meat).   % Eating prohibition
issur_hanaah(idol_wine).     % Benefit prohibition
issur_type(basar_bechalav, mixed). % Prohibition category
```

**Normative status:**
```prolog
status(fish_dairy, mutar) :- holds(status(fish_dairy, mutar), mechaber).
```

### Machloket (Dispute) Pattern
```prolog
% Mechaber permits fish with dairy
holds(status(fish_dairy, mutar), mechaber).
% Rema has concern (sakana)
holds(status(fish_dairy, assur_sakana), rema).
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

## File Organization

### Where to Put Encoding Files

Write `.hll` source files in `dsl/`, then build to generate `ontology/`:

```
mistaber/dsl/                          # SOURCE — edit these
├── corpus/yd_{siman}/
│   ├── base.hll                       # Shared definitions for this siman
│   └── seif_{seif}.hll                # Seif-specific rules
├── worlds/                            # World-specific rules (already exist)
│   ├── mechaber.hll                   # Add holds() rules for Mechaber
│   ├── rema.hll                       # Add holds() rules for Rema
│   └── ...
└── engine/                            # Engine logic (already migrated)
    ├── safek.hll, priorities.hll, ... # Compiled to .lp
    └── preferences.lp                 # asprin passthrough (copied verbatim)

mistaber/ontology/                     # GENERATED — do NOT edit
├── corpus/yd_{siman}/base.lp          # Compiled from dsl/corpus/
├── worlds/mechaber.lp                 # Compiled from dsl/worlds/
├── engine/safek.lp                    # Compiled from dsl/engine/
└── meta.lp                            # Generated from base.yaml
```

### Build Pipeline

After writing or editing any `.hll` file, run:
```bash
python -m mistaber.dsl.build
```
This compiles all `.hll` → `.lp`, regenerates `base.yaml` and `meta.lp`.

### Session Artifacts (Transient)
```
.mistaber-artifacts/
├── corpus-report-YD-{siman}-{seif}.md
├── corpus-sources-YD-{siman}-{seif}.yaml
├── corpus-chain-YD-{siman}-{seif}.mermaid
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
mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/
├── corpus-report.md
├── corpus-sources.yaml
├── corpus-chain.mermaid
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
%% scenario_pos_87_3.hll — Positive test: beef+milk is issur in mechaber
%% Facts injected as scenario (not part of ontology)
is_food(beef_steak).
food_cat(beef_steak, beheima).
is_food(cow_milk).
food_cat(cow_milk, chalav).
mixture(m1).
contains(m1, beef_steak).
contains(m1, cow_milk).

@show(holds/2)
@show(machloket/4)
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
│  4. Generate artifacts in .mistaber-artifacts/          │
│  5. update_checkpoint("corpus-prep", status="pending_review") │
│  6. AskUserQuestion → wait for approval                 │
│  7. update_checkpoint("corpus-prep", status="approved") │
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
