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

### Step 2: Load Ontology Context

Read current ontology state:

```python
# Read predicate registry
predicates = read_file("mistaber/ontology/schema/sorts.lp")

# Read existing worlds
worlds = read_file("mistaber/ontology/worlds/kripke_rules.lp")

# Read existing corpus rules for this siman
existing = glob("mistaber/ontology/corpus/yd_{siman}/*.lp")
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

For universally agreed rulings:

```prolog
% mistaber/ontology/corpus/yd_87/base.lp (shared definitions)
% NOTE: Universal rules with no machloket go in corpus/yd_XX/base.lp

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

For Sefardi-specific rulings (in `worlds/mechaber.lp`):

```prolog
% mistaber/ontology/worlds/mechaber.lp
#include "../corpus/yd_87/base.lp".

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

For Ashkenazi-specific rulings with overrides (in `worlds/rema.lp`):

```prolog
% mistaber/ontology/worlds/rema.lp
#include "../corpus/yd_87/base.lp".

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

For modern authorities (in `worlds/sefardi_yo.lp`):

```prolog
% mistaber/ontology/worlds/sefardi_yo.lp
#include "../corpus/yd_87/base.lp".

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
- `@world` specifies valid world
- `@makor` has valid source format
- `@madrega` uses valid level
- `@rule` has unique ID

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

### Output 1: HLL Rules Files

**File Organization (CRITICAL - align with actual codebase):**
- **Shared definitions**: `mistaber/ontology/corpus/yd_{siman}/base.lp`
- **World-specific rules**: `mistaber/ontology/worlds/{world}.lp`

World files use `#include` to include shared definitions:

```prolog
% mistaber/ontology/worlds/mechaber.lp
#include "../corpus/yd_87/base.lp".
```

**Example structure for seif with machloket:**

`corpus/yd_87/base.lp` (shared definitions):
```prolog
% mistaber/ontology/corpus/yd_87/base.lp
% Yoreh Deah Siman 87: Basar Bechalav
%
% Shared definitions and UNIVERSAL rules (no machloket)

#include "../../schema/sorts.lp".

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

`worlds/mechaber.lp` and `worlds/rema.lp` (world-specific):
```prolog
% === MECHABER/REMA RULES ===
% [Rules specific to each world, with #include of base.lp]

% === MACHLOKET MARKERS ===
% [machloket/4 predicates]

% === SHOW DIRECTIVES ===
#show asserts/2.
#show holds/2.
#show machloket/4.
```

### Output 2: Encoding Report

`encoding-report-YD-{siman}-{seif}.md`

See `${CLAUDE_PLUGIN_ROOT}/templates/encoding-report.md`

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

## Session State Update

After completing encoding, update state via the API client:

```python
mistaber_client.update_phase("hll-encode")
mistaber_client.update_checkpoint("hll-encode", {
    "status": "pending_review",
    "artifacts": [
        {"path": "mistaber/ontology/corpus/yd_87/base.lp", "type": "shared_definitions"},
        {"path": "mistaber/ontology/worlds/mechaber.lp", "rules_count": 4, "world": "mechaber"},
        {"path": "mistaber/ontology/worlds/rema.lp", "rules_count": 4, "world": "rema"},
        "encoding-report-YD-87-3.md",
        "encoding-mapping-YD-87-3.yaml",
        "encoding-validation-YD-87-3.yaml",
    ],
})
```

## Additional Resources

### Reference Files

For detailed guidance, consult:
- **`references/hll-syntax.md`** - Complete HLL syntax reference
- **`references/encoding-patterns.md`** - Common encoding patterns
- **`references/predicate-registry.md`** - Full predicate registry

### Example Files

Working examples in `examples/`:
- **`examples/seif-encoding-simple.lp`** - Simple seif encoding
- **`examples/seif-encoding-machloket.lp`** - Machloket encoding

### Utility Scripts

Scripts in `scripts/`:
- **`scripts/validate-hll.py`** - Validate HLL syntax
- **`scripts/check-predicates.py`** - Check predicate usage

## Main Documentation Links

For comprehensive documentation, see the main Mistaber documentation site:

| Resource | Description |
|----------|-------------|
| [HLL Language Reference](https://brainyblaze.github.io/mistraber/reference/hll-language/) | Complete HLL syntax and directives |
| [Predicate Registry](https://brainyblaze.github.io/mistraber/reference/predicates/) | All available predicates |
| [World Hierarchy](https://brainyblaze.github.io/mistraber/explanation/architecture/kripke-implementation/) | Kripke world implementation |
| [Encoding Guidelines](https://brainyblaze.github.io/mistraber/guidelines/) | Best practices for encoding |
| [Glossary](https://brainyblaze.github.io/mistraber/explanation/glossary/) | Terms and definitions |
| [Troubleshooting](https://brainyblaze.github.io/mistraber/getting-started/troubleshooting/) | Common issues and solutions |
| [Detailed HLL-Encode Docs](https://brainyblaze.github.io/mistraber/plugin/skills/hll-encode/) | In-depth skill documentation |
