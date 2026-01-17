# Phase 2: Kripke Semantics Architecture

## Overview

Phase 2 extends HSRS with multi-world reasoning using Kripke semantics, enabling:
- Representation of multiple halachic authorities as "possible worlds"
- Detection of machloket (disputes) between authorities
- Psak (ruling) derivation based on user's shitah
- Full provenance explanation

## Components

### World Management (`core/engine/kripke/`)

```
┌─────────────────────────────────────────────────────────────┐
│  WorldDAGValidator                                           │
│  - Validates world graph is acyclic                         │
│  - Uses DFS with white/gray/black coloring                  │
│  - Raises CyclicWorldError on cycle detection               │
├─────────────────────────────────────────────────────────────┤
│  WorldManager                                                │
│  - Manages world DAG with add/get/ancestors                 │
│  - Supports diamond inheritance pattern                      │
│  - Tracks actual_world for query context                    │
└─────────────────────────────────────────────────────────────┘
```

### World Definitions (`core/ontology/worlds/`)

```
base.lp           Root world with default safek policies
  │
  ├── mechaber.lp   Sefardi tradition (R' Yosef Karo)
  │
  └── rema.lp       Ashkenazi tradition (R' Moshe Isserles)
```

### Truth Propagation (`kripke_rules.lp`)

```prolog
% Local assertions
holds(Prop, W) :- asserts(W, Prop), world(W).

% Inheritance from parent
holds(Prop, W_child) :-
    accessible(W_child, W_parent),
    holds(Prop, W_parent),
    not overridden(Prop, W_child).
```

### HsrsEngine Query Modes

| Mode | Method | Purpose |
|------|--------|---------|
| Pull | `query(pattern)` | Direct query for atoms |
| Compare | `compare(pattern, worlds)` | Compare results across worlds |
| Push | `analyze(scenario, world)` | Analyze scenario in context |

### Machloket Detection (`core/engine/machloket/`)

Detects disputes by comparing `holds/2` across worlds:

```python
detector = MachloketDetector(engine)
disputes = detector.find_machloket_between(
    "status(fish_dairy, X)",
    worlds=["mechaber", "rema"]
)
```

### Safek Handling (`core/engine/safek/`)

Three-layer model:
1. **World Policy** - Default resolution per madrega
2. **Rule Marking** - Individual rule certainty
3. **Propagation** - Certainty through derivation chains

### Explanation (`core/engine/explain/`)

```
Derivation (dataclass)
  ├── conclusion: str
  ├── rule_id: str
  ├── world: str
  ├── madrega: Optional[str]
  ├── certainty: str
  ├── premises: List[Derivation]
  └── inherited_from: Optional[str]

ExplanationFormatter
  └── format(derivation) -> human-readable text
```

## Data Flow

```
User Query
    │
    ▼
┌─────────────┐
│ HsrsEngine  │
│  query()    │
│  compare()  │
│  analyze()  │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Clingo    │
│   Solver    │
└──────┬──────┘
       │
       ▼
┌─────────────────────────────────────┐
│ Results filtered by world context   │
│ - MachloketDetector for disputes    │
│ - SafekPolicy for doubt resolution  │
│ - Derivation for explanation        │
└─────────────────────────────────────┘
```
