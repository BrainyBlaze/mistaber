---
name: hll-encode
description: This skill should be used when the user asks to "encode rules", "write HLL", "create ASP rules", "encode seif", "translate to HLL", "encode machloket", "create ontology rules", "generate rules from corpus", or when the corpus-prep checkpoint has been approved. Provides comprehensive guidance for Phase 2 of the encoding pipeline - transforming approved corpus into HLL/ASP rules with proper world scoping and source attribution.
---

# HLL Encoding Skill

## Purpose

Transform approved corpus preparation into HLL (Halachic Logic Language) rules with proper world scoping, makor attribution, madrega levels, and ASP-compatible syntax.

## Prerequisites

Before invoking this skill:
1. Corpus-prep checkpoint MUST be approved
2. Load approved corpus artifacts (sources YAML)
3. Load ontology context (predicates, sorts, worlds)
4. Verify via `mistaber_client.get_state()` that `corpus-prep` status is `approved`

> **Environment:** The API client is configured via environment variables:
> `MISTABER_SESSION_ID`, `MISTABER_API_TOKEN`, `MISTABER_API_BASE`

## MANDATORY: Session State — Mark Phase Active

> **Agent execution note:** All `mistaber_client` calls below are shown as `python3 -c "..."` bash commands. Run these directly in your terminal — do NOT write standalone Python scripts.

**FIRST THING you must do before any other work in this skill:**

```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import update_checkpoint
update_checkpoint('hll-encode', status='in_progress')
"
```

This updates the dashboard to show this phase is active. Failure to call this will leave the session dashboard showing stale phase data.

## MANDATORY: Dashboard State Updates

Throughout this phase, you MUST call the following `mistaber_client` API functions to keep the session dashboard populated. **Failure to make these calls leaves the dashboard empty.**

### Notes — Log Key Milestones
```bash
# At start:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('hll-encode', 'Starting HLL encoding for {seif_reference}')
"

# After context initialization:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('hll-encode', 'Loaded {N} predicates, {M} existing worlds from ontology')
"

# After statement transformation:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('hll-encode', 'Transformed {N} halachic statements to rule candidates')
"

# After base world rules:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('hll-encode', 'Generated {N} base rules in base.hll')
"

# After world-specific rules:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('hll-encode', 'Generated rules for {N} worlds: {world_names}')
"

# After machloket encoding:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('hll-encode', 'Encoded {N} machloket positions with override rules')
"

# After makor chain:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('hll-encode', 'Attached makor chain: {N} source attributions')
"

# After pre-compile validation:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('hll-encode', 'Pre-compile check: {status} — {N} rules, {M} warnings')
"

# After output generation:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('hll-encode', 'Generated encoding artifacts: {artifact_count} files')
"
```

### Source Chain — Log Reference Lookups
If you look up existing ontology files, predicate definitions, or examples during encoding:
```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import log_source_fetch
log_source_fetch('get_text', '{reference_looked_up}', 'ontology')
"
```

## Phase A: Encoding Context Initialization

### Step 1: Load Approved Corpus

Read the approved corpus files:
- `corpus-sources-YD-{siman}-{seif}.yaml`
- `corpus-questions-YD-{siman}-{seif}.yaml` (for resolved questions)

Extract:
- Atomic statements
- Commentary classifications
- Machloket entries
- Derivation chains
- Resolved questions

**Load encoding decisions:**
- Read `encoding-decisions-YD-{siman}-{seif}.yaml` from approved corpus-prep artifacts
- Each decision ID will be cross-referenced in `@encoding_note` directives

### Step 2: Load Ontology Context

Read current DSL source state (dsl/ is the source of truth, NOT ontology/):

```python
# Read predicate registry (auto-generated — defines all sorts, predicates, enums)
predicates = read_file("mistaber/dsl/vocabulary/base.yaml")

# Read existing world definitions
worlds = glob("mistaber/dsl/worlds/*.hll")

# Read existing corpus rules for this siman
existing = glob("mistaber/dsl/corpus/yd_{siman}/*.hll")
```

### Step 3: Initialize Rule ID Generator

Rule IDs follow a **topic-based** pattern (NOT siman-seif):
```
r_{topic}_{specific}
```

Common topic prefixes:
- `r_bb_*` - basar bechalav (meat and milk)
- `r_dag_*` - fish-related rules
- `r_rema_*` - Rema-specific rules (authority prefix for disputes)
- `r_yo_*` - Yalkut Yosef rules

Examples:
- `r_bb_beheima_achiila` - basar bechalav beheima eating
- `r_dag_no_bb` - fish has no BB issur
- `r_rema_dag_chalav_mutar` - Rema's fish-dairy permission

### Step 4: Load Encoding Templates

Reference encoding patterns from:
- `${CLAUDE_PLUGIN_ROOT}/references/hll-syntax.md`
- `${CLAUDE_PLUGIN_ROOT}/references/encoding-patterns.md`

### Step 5: Directive Selection Guide

When encoding halachic content into HLL, use this decision tree to select the right directive:

**Introducing new vocabulary?**
- New food type, action, or entity? → `@sort` + `@declare`
- New enumeration values? → `@enum`
- Existing sort needs subtypes? → `@subsort`

**Writing world-specific rules?**
- Start each world file with → `@world_def(world, parent)`
- World independently confirms parent's position? → `@endorses`
- World has unique position? → Plain `asserts/2` rules
- World disagrees with parent? → `override/3` pattern

**Encoding commentator interpretations?**
- Commentator modifies a rule? → `@interpretation` with `@makor`
- Declare commentator relationship first → `@interprets`

**Source attribution?**
- Every rule block needs sources → `@makor([...])` (must follow a `@rule`)
- Every rule block needs level → `@madrega(level)` (must follow a `@rule`)
- Multiple `@rule` blocks per file are supported (block-scoped)

**Output control?**
- Use `@show(pred/arity)` instead of `#show`

**Documentation?**
- Add rationale for non-obvious choices → `@encoding_note("...")`

**@encoding_note Cross-Referencing (MANDATORY for new encodings):**

Every `@encoding_note` in corpus `.hll` files created during the current encoding session MUST reference a decision ID from `encoding-decisions.yaml`. Pre-existing corpus files (e.g., yd_87, yd_89) that predate this framework are exempt — their `@encoding_note` directives remain valid without decision IDs.

```hll
@encoding_note("ED-87-3-001: Modeled as mixture based on SA 'im' language")
@encoding_note("ED-87-3-002: Mechaber classifies as sakana per Beit Yosef")
```

As you write rules, update the `hll_refs` field in `encoding-decisions.yaml` with the file path and line number of each referencing `@encoding_note`.

**Integrity constraints?**
- Name and categorize constraints → `@constraint(name, category, "description")`

**After writing all `.hll` files:**
```bash
python -m mistaber.dsl.build
```
This compiles `dsl/` → `ontology/` and updates `base.yaml`.

**Quick Reference Table:**

| Directive | Purpose | Example |
|-----------|---------|---------|
| `@sort` | Declare a type | `@sort(food, physical, "Physical food items")` |
| `@subsort` | Type hierarchy | `@subsort(beheima, food)` |
| `@declare` | Register predicate | `@declare(is_food, [food], cwa=true)` |
| `@enum` | Fixed members | `@enum(madrega_type, [d_oraita, d_rabanan, minhag, chumra])` |
| `@world_def` | Define world | `@world_def(mechaber, base)` |
| `@endorses` | Affirm inherited position | `@endorses(gra, issur(...), when="...")` |
| `@interprets` | Commentator relationship | `@interprets(shach, mechaber)` |
| `@interpretation` | Rule modification | `@interpretation(shach, r_id, adds_condition, param)` |
| `@show` | Output filter | `@show(asserts/2)` |
| `@encoding_note` | Rationale note | `@encoding_note("explanation...")` |
| `@constraint` | Named constraint | `@constraint(name, integrity, "description")` |

#### Mandatory Directives Per File Type

| File Type | Mandatory Directives |
|-----------|---------------------|
| `corpus/*.hll` | `@declare` for all new predicates, `@encoding_note` for rationale |
| `worlds/*.hll` | `@world_def`, `@declare` for new predicates |
| `interpretations/*.hll` | `@interprets`, `@interpretation`, `@makor` |
| `schema/*.hll` | `@sort`, `@enum`, `@declare`, `@constraint` |
| Test `.hll` files | `@show` for output filtering |

## Phase B: Statement-to-Rule Transformation

For each atomic statement from the corpus:

### Step 1: Statement Classification

Map statement type to rule category:

| Statement Type | Rule Category | Primary Predicate |
|---------------|---------------|-------------------|
| ISSUR | Prohibition | `issur(action, M, level)` |
| ISSUR_SAKANA | Health danger | `sakana(M)` |
| HETER | Permission | `heter(action, M)` |
| CHIYUV | Obligation | `chiyuv(action, M, level)` |
| DEFINITION | Category | `is_X(entity)` |
| CONDITION | Prerequisite | Part of rule body |
| EXCEPTION | Override | `override/3` or NAF |

### Step 2: Predicate Selection

Match the statement to predicates in `base.yaml`:

```yaml
# Statement: "Meat and milk is forbidden to eat"
# Maps to:
predicate: issur
arity: 3
arguments:
  - action: achiila
  - mixture: M (variable)
  - level: d_oraita
```

Validate predicate exists:
```python
assert predicate_exists("issur", 3), f"Predicate issur/3 not in registry"
```

#### Introducing New Predicates

If a halachic statement requires a predicate not in the registry:

1. **New type needed?** → Add `@sort(name, domain, "description")`
2. **New enumeration?** → Add `@enum(sort_name, [value1, value2, ...])`
3. **New predicate?** → Add `@declare(name, [arg_sorts], hebrew="...", english="...", cwa=true)`
   - Set `derived=true` for predicates computed from other predicates
   - Set `cwa=false` for open-world predicates (rare)

**Every predicate you define MUST have a `@declare` directive.** Without it, the predicate
won't appear in `base.yaml`, `meta.lp`, or the dashboard ontology graph.

### Step 3: Argument Mapping

Map statement entities to ASP variables/constants:

| Entity Type | Mapping | Example |
|------------|---------|---------|
| Generic mixture | Variable M | `mixture(M)` |
| Specific food | Constant | `food(salmon)` |
| Action type | Constant | `achiila`, `bishul`, `hanaah` |
| Level | Constant | `d_oraita`, `d_rabanan` |

### Step 4: Condition Extraction

Parse conditional language into rule body:

| Natural Language | ASP Body |
|-----------------|----------|
| "If X contains Y" | `contains(X, Y)` |
| "When cooked together" | `mixture(M), cooked(M)` |
| "Unless nullified" | `not batel(M)` |
| "In case of X" | `context(X)` |

### Step 5: Madrega Assignment

Determine normative level based on:
- Derivation chain terminus (Torah = d_oraita)
- Explicit statement in SA ("d'rabanan")
- Commentary classification

```prolog
% D'oraita - has Torah source
madrega(r_rule_id, d_oraita).

% D'rabanan - rabbinic extension
madrega(r_rule_id, d_rabanan).

% Minhag - custom
madrega(r_rule_id, minhag).

% Chumra - stringency
madrega(r_rule_id, chumra).
```

## Phase C: World-Scoped Rule Generation

### Scope Decision Tree

```
Statement
    │
    ├─── Universal (all poskim agree)? ───Yes───► base world
    │           │
    │          No
    │           │
    ├─── Mechaber/Rema split? ───Yes───► mechaber + rema worlds
    │           │
    │          No
    │           │
    ├─── Commentary dispute? ───Yes───► interpretation layer
    │           │
    │          No
    │           │
    └─── Modern authority ruling? ───Yes───► tier 3 world
```

### Base World Rules

For universally agreed rulings (write to `dsl/corpus/`, NOT `ontology/`):

```prolog
% mistaber/dsl/corpus/yd_87/base.hll (shared definitions)
% NOTE: Universal rules with no machloket go in dsl/corpus/yd_XX/base.hll

% === SEIF 1: BEHEIMA + CHALAV ===
% Universal: All agree beheima + chalav is forbidden d'oraita

% Rule metadata (topic-based naming: r_bb_* for basar bechalav)
rule(r_bb_beheima_achiila).
makor(r_bb_beheima_achiila, sa("yd:87:1")).
makor(r_bb_beheima_achiila, torah("shemot:23:19")).
madrega(r_bb_beheima_achiila, d_oraita).
scope(r_bb_beheima_achiila, base).

% The rule itself - in base world, inherited by all
asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).
```

### Mechaber World Rules

For Sefardi-specific rulings (in `dsl/worlds/mechaber.hll`):

```prolog
% mistaber/dsl/worlds/mechaber.hll
% NOTE: #include is not needed in HLL — the build pipeline handles dependencies

% === MECHABER-SPECIFIC: DAG + CHALAV SAKANA ===

rule(r_bb_dag_sakana).
makor(r_bb_dag_sakana, sa("yd:87:3")).
makor(r_bb_dag_sakana, beit_yosef("yd:87")).
scope(r_bb_dag_sakana, mechaber).

asserts(mechaber, sakana(M)) :-
    is_dag_chalav_mixture(M).

asserts(mechaber, issur(achiila, M, sakana)) :-
    is_dag_chalav_mixture(M).
```

### Rema World Rules

For Ashkenazi-specific rulings with overrides (in `dsl/worlds/rema.hll`):

```prolog
% mistaber/dsl/worlds/rema.hll
% NOTE: #include is not needed in HLL — the build pipeline handles dependencies

% === REMA-SPECIFIC: DAG + CHALAV MUTAR ===

rule(r_rema_dag_chalav_mutar).
makor(r_rema_dag_chalav_mutar, rema("yd:87:3")).
makor(r_rema_dag_chalav_mutar, taz("yd:87:3")).
makor(r_rema_dag_chalav_mutar, shach("yd:87:5")).
scope(r_rema_dag_chalav_mutar, rema).

% Override Mechaber's sakana ruling
% IMPORTANT: Third argument is the NEW VALUE (descriptive), not 'invalid'
override(rema, sakana(M), no_sakana) :-
    is_dag_chalav_mixture(M).

% Explicitly assert permission
asserts(rema, heter(achiila, M)) :-
    is_dag_chalav_mixture(M).

asserts(rema, no_sakana(M)) :-
    is_dag_chalav_mixture(M).
```

### Tier 3 World Rules

For modern authorities (in `dsl/worlds/sefardi_yo.hll`):

```prolog
% mistaber/dsl/worlds/sefardi_yo.hll
% NOTE: #include is not needed in HLL — the build pipeline handles dependencies

% === SEFARDI_YO (Yalkut Yosef) ===
% Inherits from mechaber, follows dag sakana

rule(r_yo_dag_sakana).
makor(r_yo_dag_sakana, yalkut_yosef("yd:87:3")).
scope(r_yo_dag_sakana, sefardi_yo).

% Inherits mechaber's sakana, no override needed
```

## Phase D: Machloket Encoding

For each machloket in corpus:

### Step 1: Structure the Dispute

```yaml
machloket:
  topic: dag_bechalav
  positions:
    - authority: mechaber
      ruling: sakana
    - authority: rema
      ruling: mutar
  practical_difference: "Fish with dairy dishes"
```

### Step 2: Generate Opposing Rules

Already generated in Phase C world-specific rules.

### Step 3: Generate Machloket Marker

```prolog
% Machloket marker for detection
machloket(dag_chalav, mechaber, rema, M) :-
    is_dag_chalav_mixture(M).
```

### Step 4: Documentation

Add comment block:
```prolog
% ============================================================================
% MACHLOKET: Fish and Dairy (Dag Bechalav)
% ============================================================================
% Mechaber: Forbidden due to sakana (health danger)
%   Source: Beit Yosef citing medical sources
% Rema: Permitted (Ashkenazi practice)
%   Source: Rema silence + Taz/Shach clarification
% Practical: Lox with cream cheese, fish in cream sauce
% ============================================================================
```

## Phase E: Context & Exception Handling

### Context-Sensitive Rules

Encode lechatchila/bedieved distinctions:

```prolog
% Lechatchila: Ideally, do not mix
asserts(W, issur(achiila, M, Level)) :-
    condition(M),
    context(lechatchila).

% Bedieved: If already mixed, may be permitted
asserts(W, heter(achiila, M)) :-
    condition(M),
    context(bedieved),
    additional_condition.
```

### Exception Encoding with NAF

Use negation-as-failure for "unless" clauses:

```prolog
% "Forbidden UNLESS nullified in 60:1"
asserts(W, issur(achiila, M, Level)) :-
    is_basar_chalav_mixture(M),
    not batel_b_shishim(M).

% "Permitted IF already mixed AND not intentional"
asserts(W, heter(achiila, M)) :-
    is_basar_chalav_mixture(M),
    batel_b_shishim(M),
    not intentional_mixture(M).
```

### Safek Handling

Encode doubt resolution based on madrega:

```prolog
% Safek d'oraita l'chumra (default)
safek_resolution(W, Query, chumra) :-
    query_madrega(Query, d_oraita),
    safek_policy(W, d_oraita, l_chumra).

% Safek d'rabanan l'kula
safek_resolution(W, Query, kula) :-
    query_madrega(Query, d_rabanan),
    safek_policy(W, d_rabanan, l_kula).
```

## Phase F: Makor Chain Attachment

### Primary Makor

Every normative rule MUST have at least one makor:

```prolog
% Required: SA citation
makor(r_rule_id, sa("yd:87:1")).
```

### Chain Makor

Add full derivation chain for d'oraita rules:

```prolog
% Full chain for beheima achiila (topic-based naming)
makor(r_bb_beheima_achiila, sa("yd:87:1")).
makor(r_bb_beheima_achiila, tur("yd:87")).
makor(r_bb_beheima_achiila, rambam("maachalot:9:1")).
makor(r_bb_beheima_achiila, gemara("chullin:104b")).
makor(r_bb_beheima_achiila, mishnah("chullin:8:1")).
makor(r_bb_beheima_achiila, torah("shemot:23:19")).
```

### Completeness Verification

Every rule must have:
- [ ] At least one `makor/2` fact
- [ ] For normative rules: `madrega/2` fact
- [ ] For scoped rules: `scope/2` fact

## Phase G: Static Validation (Pre-Compile)

### Step 1: Syntax Validation

Check all rules for:
- Correct ASP syntax (`.` terminator)
- Balanced parentheses
- Valid variable names (uppercase start)
- Valid constant names (lowercase start)

### Step 2: Predicate Validation

For each used predicate:
```python
for pred, arity in used_predicates:
    assert predicate_in_registry(pred, arity), \
        f"Unknown predicate: {pred}/{arity}"
```

### Step 3: Directive Validation

Verify HLL directives:
- `@world` specifies valid world (file-level, one per file; duplicates produce a warning)
- `@rule` has unique ID (block-scoped; each opens a new metadata block)
- `@makor` follows a `@rule` (orphan `@makor` without preceding `@rule` produces a warning)
- `@madrega` follows a `@rule` and uses valid level (orphan produces a warning)
- `@sort` has valid domain (`physical`, `normative`, `classification`)
- `@declare` references only declared sorts in its argument list
- `@enum` references a sort declared with `@sort`
- `@world_def` parent world(s) exist
- `@endorses` has a `when=` condition
- `@interprets` commentator and authority are valid
- `@interpretation` action is one of: `adds_condition`, `removes_condition`, `expands_scope`, `narrows_scope`
- `@show` uses valid `predicate/arity` format
- `@constraint` has valid category (`integrity`, `disjointness`, `completeness`)

### Step 4: World Consistency

Check world references:
```python
for world in referenced_worlds:
    assert world_exists(world), f"Unknown world: {world}"
```

### Step 5: Cross-Reference Validation

Verify referenced predicates match definitions:
```python
# If rule uses is_beheima_chalav_mixture/1
# Verify it's defined elsewhere
```

## Phase H: Output Generation

### Output 1: HLL Source Files

**CRITICAL: Write .hll files to `dsl/`, NOT .lp files to `ontology/`.**

**File Organization (DSL-first architecture):**
- **Shared definitions**: `mistaber/dsl/corpus/yd_{siman}/base.hll`
- **World-specific rules**: Add to existing `mistaber/dsl/worlds/{world}.hll`

The build pipeline handles all dependencies — no `#include` needed. Use `@show` instead of `#show`.

**After writing all .hll files, compile to ontology:**
```bash
python -m mistaber.dsl.build
```

**Example structure for seif with machloket:**

`dsl/corpus/yd_87/base.hll` (shared definitions):
```prolog
% mistaber/dsl/corpus/yd_87/base.hll
% Yoreh Deah Siman 87: Basar Bechalav
%
% Shared definitions and UNIVERSAL rules (no machloket)

% Food type definitions
basar_type(beheima).
basar_type(of).
basar_type(dag).

% Mixture predicates
is_beheima_chalav_mixture(M) :-
    mixture_has_basar(M, beheima),
    mixture_has_chalav(M).

is_dag_chalav_mixture(M) :-
    mixture_has_basar(M, dag),
    mixture_has_chalav(M).

% === UNIVERSAL RULES (base world) ===
rule(r_bb_beheima_achiila).
% ... universal rules ...
```

`dsl/worlds/mechaber.hll` and `dsl/worlds/rema.hll` (world-specific):
```prolog
% === MECHABER/REMA RULES ===
% [Rules specific to each world]

% === MACHLOKET MARKERS ===
% [machloket/4 predicates]

% === SHOW DIRECTIVES ===
@show(asserts, 2)
@show(holds, 2)
#show machloket/4.
```

### Output 2: Encoding Report

`encoding-report-YD-{siman}-{seif}.md`

See `${CLAUDE_PLUGIN_ROOT}/templates/encoding-report.md`

**Decision Traceability Matrix** (in encoding-report):

| Decision ID | Type | Choice | HLL Rules Affected |
|-------------|------|--------|--------------------|
| ED-87-3-001 | event_identification | Mixture model | is_dag_chalav_mixture/1, mixture_has_dag/1 |
| ED-87-3-002 | category_assignment | Mechaber: sakana | asserts(mechaber, sakana(M)) |

### Output 3: Statement-Rule Mapping

`encoding-mapping-YD-{siman}-{seif}.yaml`

```yaml
reference: "YD:87:3"
encoded_at: "2026-01-25T14:00:00Z"

mappings:
  - statement_id: s1
    rule_ids:
      - r_dag_no_bb
    predicate: "definition"
    notes: "Definition - no BB prohibition for fish"

  - statement_id: s2
    rule_ids:
      - r_dag_bishul_mutar
      - r_dag_achiila_mutar
    predicate: "heter"
    notes: "Permission to cook and eat"

  - statement_id: s3
    rule_ids:
      - r_bb_dag_sakana
    predicate: "sakana/issur"
    world: mechaber
    machloket: true
    notes: "Mechaber's sakana position - disputed by Rema"
```

### Output 4: Pre-Compile Results

`encoding-validation-YD-{siman}-{seif}.yaml`

```yaml
reference: "YD:87:3"
validated_at: "2026-01-25T14:30:00Z"

syntax_check:
  status: passed
  issues: []

predicate_check:
  status: passed
  predicates_used: 12
  all_registered: true

directive_check:
  status: passed
  rules_with_makor: 5
  rules_with_madrega: 5

world_check:
  status: passed
  worlds_referenced: [base, mechaber, rema]
  all_exist: true

summary:
  total_rules: 8
  base_rules: 2
  world_specific: 6
  machloket_markers: 1
```

## Checkpoint Criteria

Before requesting human approval, verify:

- [ ] All atomic statements have corresponding rules
- [ ] Predicates correctly chosen and validated
- [ ] World scoping accurate (base vs. specific)
- [ ] Machloket properly encoded with both positions
- [ ] Makor chain complete for all rules
- [ ] Madrega levels correct (d_oraita/d_rabanan/etc.)
- [ ] Pre-compile validation passes
- [ ] All four outputs generated

## MANDATORY: Definition of Done — Self-Validation Checklist

**You MUST verify ALL items below BEFORE calling `update_checkpoint` with `pending_review`.** Do NOT skip any item.

### Protocol Compliance
- [ ] Called `update_checkpoint("hll-encode", status="in_progress")` at the very start
- [ ] Added notes at each milestone via `add_note()`
- [ ] Did NOT skip any phase (A through H)
- [ ] Did NOT use raw `import clingo` or `clingo.Control()` (blocked by hooks)
- [ ] Used `mistaber` CLI or `MistaberEngine` API for all compilation

### Artifacts
- [ ] `base.hll` created in `mistaber/dsl/corpus/yd_{siman}/`
- [ ] World-specific rules added to `mistaber/dsl/worlds/{world}.hll`
- [ ] `python -m mistaber.dsl.build` succeeds (compiles dsl/ → ontology/)
- [ ] `encoding-report-YD-{siman}-{seif}.md` in `.mistaber-artifacts/`
- [ ] `encoding-mapping-YD-{siman}-{seif}.yaml` in `.mistaber-artifacts/`
- [ ] All files contain valid, non-empty HLL rules

### Content Quality
- [ ] Every rule has proper `makor()` attribution
- [ ] World scoping is correct (base vs specific worlds)
- [ ] Machloket properly encoded with both positions
- [ ] Madrega levels correct (d_oraita/d_rabanan/etc.)
- [ ] Pre-compile validation passes
- [ ] No duplicate or conflicting rules
- [ ] All new predicates have `@declare` directives with `hebrew` and `english`
- [ ] All new types have `@sort` directives with valid domain
- [ ] All new enumerations have `@enum` directives
- [ ] At least one `@encoding_note` documents encoding rationale
- [ ] Every decision in `encoding-decisions.yaml` has at least one `@encoding_note` referencing it
- [ ] Every `@encoding_note` in the current session's corpus files references a valid decision ID from the YAML (pre-existing files exempt)
- [ ] `@constraint` used for any integrity constraints
- [ ] No undeclared predicates in type checker warnings (build output clean)

### Dashboard Verification
- [ ] Notes have entries (run `mistaber_client.get_state()` and check `notes` is non-empty)
- [ ] At least 5 notes logged during this phase

## Session State Update

After verifying ALL items above, update state. **Include metadata with rulesCount and worlds** so the dashboard CurrentPhaseCard renders correctly:

```bash
# Collect actual counts and substitute into the command
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import update_phase, update_checkpoint
rules_count = <total number of HLL rules generated>
worlds_list = ['mechaber', 'rema', 'shach']  # example — use actual world names
update_phase('hll-encode')
update_checkpoint('hll-encode',
    status='pending_review',
    artifacts=[
        {'path': 'mistaber/dsl/corpus/yd_{siman}/base.hll', 'type': 'hll', 'size': 0},
        {'path': 'mistaber/dsl/worlds/mechaber.hll', 'type': 'hll', 'size': 0},
        {'path': 'mistaber/dsl/worlds/rema.hll', 'type': 'hll', 'size': 0},
        {'path': '.mistaber-artifacts/encoding-report-YD-{siman}-{seif}.md', 'type': 'markdown', 'size': 0},
        {'path': '.mistaber-artifacts/encoding-mapping-YD-{siman}-{seif}.yaml', 'type': 'yaml', 'size': 0},
    ],
    metadata={'rulesCount': rules_count, 'worlds': worlds_list},
)
"
```

## Additional Resources

### Reference Files

For detailed guidance, consult:
- **`references/hll-syntax.md`** - Complete HLL syntax reference
- **`references/encoding-patterns.md`** - Common encoding patterns
- **`references/predicate-registry.md`** - Full predicate registry

### Example Files

Working examples in `examples/`:
- **`examples/seif-encoding-simple.hll`** - Simple seif encoding (universal rules, no machloket)
- **`examples/seif-encoding-machloket.hll`** - Machloket encoding (mechaber vs rema with world overrides)

### Utility Scripts

Scripts in `scripts/`:
- **`scripts/validate-hll.py`** - Validate HLL syntax
- **`scripts/check-predicates.py`** - Check predicate usage

## Main Documentation Links

For comprehensive documentation, see the main Mistaber documentation site:

| Resource | Description |
|----------|-------------|
| [HLL Language Reference](https://docs.mistaber.ai/reference/hll-language/) | Complete HLL syntax and directives |
| [Predicate Registry](https://docs.mistaber.ai/reference/predicates/) | All available predicates |
| [World Hierarchy](https://docs.mistaber.ai/explanation/architecture/kripke-implementation/) | Kripke world implementation |
| [Encoding Guidelines](https://docs.mistaber.ai/guidelines/) | Best practices for encoding |
| [Glossary](https://docs.mistaber.ai/explanation/glossary/) | Terms and definitions |
| [Troubleshooting](https://docs.mistaber.ai/getting-started/troubleshooting/) | Common issues and solutions |
| [Detailed HLL-Encode Docs](https://docs.mistaber.ai/plugin/skills/hll-encode/) | In-depth skill documentation |
