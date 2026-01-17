# HSRS System Overview

## Executive Summary

HSRS (Halachic Symbolic Reasoning System) is a formal reasoning engine for Jewish religious law (Halacha). It combines:

- **HLL (Halachic Logic Language)**: A domain-specific language for writing halachic rules
- **ASP Backend**: Answer Set Programming via Clingo solver
- **Comprehensive Ontology**: Type system and foundational rules

The system translates human-readable halachic rules into formal logic, enabling automated reasoning about complex scenarios.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER LAYER                               │
│  HLL Source Code with directives, facts, and rules              │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                      COMPILER PIPELINE                           │
│  ┌──────────┐  ┌────────────┐  ┌────────────┐  ┌─────────────┐ │
│  │  Parser  │→│ Normalizer │→│TypeChecker │→│   Emitter   │ │
│  │ (Lark)   │  │ (Surface→ │  │ (Registry  │  │ (ASP Code   │ │
│  │          │  │  Canonical)│  │  Validation│  │  Generation)│ │
│  └──────────┘  └────────────┘  └────────────┘  └─────────────┘ │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                        LOGIC LAYER                               │
│  ┌─────────────────┐  ┌──────────────────┐  ┌────────────────┐ │
│  │ Ontology Schema │  │  Ontology Base   │  │    Builtins    │ │
│  │ • sorts.lp      │  │ • substance.lp   │  │ • temporal.lp  │ │
│  │ • constraints.lp│  │ • madrega.lp     │  │ • measures.lp  │ │
│  │ • disjointness  │  │ • issur_types.lp │  │ • bitul.lp     │ │
│  └─────────────────┘  │ • status.lp      │  └────────────────┘ │
│                       │ • shiur.lp       │                      │
│                       │ • temporal.lp    │                      │
│                       │ • context.lp     │                      │
│                       └──────────────────┘                      │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                       SOLVER LAYER                               │
│                    Clingo ASP Engine                             │
│              Answer Set / Stable Model Computation               │
└──────────────────────────────┬──────────────────────────────────┘
                               │
┌──────────────────────────────▼──────────────────────────────────┐
│                     RESULTS LAYER                                │
│  • Forbidden/Permitted determinations                           │
│  • Safek (doubt) identification                                 │
│  • Context-sensitive rulings                                    │
│  • Source traceability                                          │
└─────────────────────────────────────────────────────────────────┘
```

## Core Components

### 1. HLL (Halachic Logic Language)

**Location**: `core/dsl/grammar.lark`

A domain-specific language designed for halachic reasoning:

```hll
@world(base)
@rule(r_basar_bechalav)
@makor([sa("Shulchan Aruch Yoreh Deah 87:1")])
@madrega(d_oraita)

% Facts
is_food(chicken).
food_type(chicken, basar).

% Rules
forbidden(W, achiila, M, ctx_normal) :-
    mixture(M),
    mixture_is_basar_bechalav(M).
```

### 2. Compiler Pipeline

**Location**: `core/dsl/compiler/`

| Stage | File | Responsibility |
|-------|------|----------------|
| Parser | `parser.py` | Tokenize and build AST |
| Normalizer | `normalizer.py` | Expand surface syntax |
| Type Checker | `type_checker.py` | Validate against registry |
| Emitter | `emitter.py` | Generate ASP code |
| Facade | `compiler.py` | Orchestrate pipeline |

### 3. Predicate Registry

**Location**: `core/dsl/vocabulary/base.yaml`

Canonical specification of all valid predicates:
- 73 predicates across multiple domains
- 29 sorts (types)
- 12 enumeration categories
- CWA/OWA classification for each predicate

### 4. Ontology

**Location**: `core/ontology/`

```
ontology/
├── schema/           # Type system
│   ├── sorts.lp          # Sort declarations
│   ├── constraints.lp    # Integrity constraints
│   └── disjointness.lp   # Mutual exclusivity
├── base/             # Foundational rules
│   ├── substance.lp      # Food properties
│   ├── madrega.lp        # Obligation levels
│   ├── issur_types.lp    # Prohibition types
│   ├── status.lp         # Status modalities
│   ├── shiur.lp          # Measurements
│   ├── temporal.lp       # Time-based reasoning
│   └── context.lp        # Contextual rules
└── extensions/       # User extensions
    └── README.md         # Extension protocol
```

## Key Design Decisions

### 1. Closed World vs. Open World Assumption

**CWA Predicates** (Closed World Assumption):
- Facts must be explicitly stated
- Used for: classifications, structural data
- Examples: `is_food`, `food_type`, `madrega`

**OWA Predicates** (Open World Assumption):
- Absence doesn't imply falsity
- Used for: derived conclusions
- Examples: `permitted`, `forbidden`, `safek`

### 2. Mandatory Source Attribution

Every normative rule (forbidden, permitted, safek) requires `@makor` directive:

```hll
@makor([sa("YD:87:1"), rambam("Maachalot Asurot 9:1")])
forbidden(...) :- ...
```

**Rationale**: Ensures traceability to halachic sources

### 3. Normalization Before Type Checking

Pipeline order: Parse → **Normalize** → TypeCheck → Emit

Surface syntax like `basar(X)` is expanded to `food_type(X, basar)` before validation.

**Rationale**: Registry contains only canonical predicates

### 4. Hierarchical Context System

```
ctx_shaat_hadchak (most lenient)
    ↓
ctx_hefsed (financial loss)
    ↓
ctx_normal (default, most strict)
```

What's permitted in strict context remains permitted in lenient contexts.

### 5. Madrega (Obligation Level) Ordering

```
d_oraita (Biblical) - strongest
    ↓
d_rabanan (Rabbinic)
    ↓
minhag (Custom)
    ↓
chumra (Stringency) - weakest
```

Used for conflict resolution when rulings disagree.

## Usage Example

```python
from core.dsl.compiler import compile_hll
import clingo

# 1. Write HLL source
source = """
@world(base)
@rule(r_basar_bechalav_issur)
@makor([sa("YD:87:1")])
@madrega(d_oraita)

food(beef).
food_type(beef, beheima).
food(milk).
food_type(milk, chalav).
mixture(m1).
contains(m1, beef).
contains(m1, milk).

forbidden(W, achiila, M, ctx_normal) :-
    mixture(M),
    mixture_is_basar_bechalav(M).
"""

# 2. Compile to ASP
asp_code = compile_hll(source)

# 3. Load into Clingo with ontology
ctl = clingo.Control()
ctl.load("core/ontology/schema/sorts.lp")
ctl.load("core/ontology/base/substance.lp")
ctl.add("user", [], asp_code)
ctl.ground([("base", []), ("user", [])])

# 4. Solve and examine results
with ctl.solve(yield_=True) as handle:
    for model in handle:
        atoms = [str(a) for a in model.symbols(shown=True)]
        if "mixture_is_basar_bechalav(m1)" in atoms:
            print("Mixture m1 is basar b'chalav!")
        if "forbidden(base,achiila,m1,ctx_normal)" in atoms:
            print("Eating m1 is forbidden!")
```

## Test Coverage

| Category | Tests | Description |
|----------|-------|-------------|
| DSL | 117 | Parser, type checker, normalizer, emitter, compiler |
| Ontology | 18 | Schema validation, disjointness, inheritance |
| Integration | 14 | Gold scenario, multi-world, context sensitivity |
| **Total** | **148** | Complete system validation |

## Extension Points

1. **New Predicates**: Add to `base.yaml` registry
2. **New Sorts**: Add to sorts section of registry
3. **New Rules**: Add to ontology base files
4. **New Surface Syntax**: Extend normalizer mappings
5. **New Directives**: Extend grammar and transformer

See [Extension Protocol](../core/ontology/extensions/README.md) for detailed instructions.
