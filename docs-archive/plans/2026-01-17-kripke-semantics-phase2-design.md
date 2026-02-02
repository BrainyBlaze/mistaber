# Kripke Semantics for HSRS Phase 2

**Date**: 2026-01-17
**Status**: Approved
**Scope**: Multi-world reasoning, machloket detection, safek handling, explanation generation

---

## 1. Overview

### Goals

Phase 2 introduces Kripke semantics to enable:

1. **Machloket detection** - Identify disputes between halachic authorities
2. **Psak derivation** - Compute the correct ruling for a user's world/shitah
3. **Full provenance** - Trace every conclusion to its sources and derivation path

### Key Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| World inheritance | Default-with-exceptions | Matches real halachic tradition; minimizes duplication |
| Diamond problem | Preserve both | Informationally complete; resolution at query time |
| Commentators | Hybrid model | Major create sub-worlds; minor add interpretation layers |
| Safek handling | Three-layer combination | World policy + rule marking + propagation |
| Explanation depth | Full provenance | Derivation tree + world + rule + madrega |
| Query interface | All modes + push/pull | Maximum flexibility for different use cases |

---

## 2. Core Kripke Model

### World Structure (Three Tiers)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  TIER 1: Foundation                                                          │
│  ┌──────┐                                                                    │
│  │ base │  (Shulchan Aruch common ground)                                   │
│  └──┬───┘                                                                    │
├─────┼───────────────────────────────────────────────────────────────────────┤
│  TIER 2: Primary Authorities                                                 │
│     ├──────────────┬───────────────┐                                        │
│     ▼              ▼               ▼                                        │
│ ┌─────────┐  ┌─────────┐    ┌─────────┐                                     │
│ │mechaber │  │  rema   │    │  gra    │                                     │
│ └────┬────┘  └────┬────┘    └────┬────┘                                     │
├──────┼────────────┼──────────────┼──────────────────────────────────────────┤
│  TIER 3: Major Commentator Streams (sub-worlds)                              │
│      │            ├────────┬─────┴────┐                                     │
│      ▼            ▼        ▼          ▼                                     │
│ ┌─────────┐ ┌─────────┐ ┌─────┐ ┌─────────┐                                 │
│ │ sefardi │ │ashk_mb  │ │ashk_│ │ashk_gra │                                 │
│ │(Yalkut) │ │(M.Beru.)│ │ah   │ │(Vilna)  │                                 │
│ └─────────┘ └─────────┘ └─────┘ └─────────┘                                 │
└─────────────────────────────────────────────────────────────────────────────┘
```

### ASP Definitions

```prolog
% World declarations (Tiers 1-3)
world(base).
world(mechaber).  world(rema).  world(gra).
world(ashk_mb).   world(ashk_ah).  world(sefardi_yo).

% Accessibility (inheritance)
accessible(mechaber, base).
accessible(rema, base).
accessible(ashk_mb, rema).
accessible(ashk_ah, rema).

% Designated actual world
actual_world(ashk_mb).  % Configurable per session
```

### Truth Propagation

```prolog
% Inherit from accessible worlds (default)
holds(Prop, W_child) :-
    accessible(W_child, W_parent),
    holds(Prop, W_parent),
    not overridden(Prop, W_child).

% Override mechanism
overridden(Prop, W) :- override(W, Prop, _).

% Local assertions take precedence
holds(Prop, W) :- asserts(W, Prop).
```

### DAG Validation

```prolog
% No cycles allowed
:- accessible(W, W).
:- accessible(W1, W2), accessible_transitive(W2, W1).
```

### Interpretation Layers (Minor Commentators)

```prolog
% Commentators within a world
commentator(shach).
commentator(taz).
commentator(pri_megadim).

interprets(shach, mechaber).
interprets(taz, mechaber).
interprets(pri_megadim, shach).

% Interpretations add/modify conditions
interpretation(shach, r_fish_dairy, adds_condition(cooked(Mixture))).
interpretation(taz, r_fish_dairy, removes_condition(cooked(Mixture))).

% Precedence within world
interpretation_precedence(mechaber, [shach, taz, pri_megadim]).
```

---

## 3. Machloket Detection & Conflict Handling

### Machloket Types

```prolog
% Level 1: Cross-world machloket
machloket_worlds(Prop, W1, W2) :-
    world(W1), world(W2), W1 != W2,
    holds(Prop, W1),
    holds(neg(Prop), W2).

% Level 2: Interpretation machloket
machloket_interpretations(Rule, Comm1, Comm2, World) :-
    interpretation(Comm1, Rule, I1),
    interpretation(Comm2, Rule, I2),
    Comm1 != Comm2,
    interprets(Comm1, World),
    interprets(Comm2, World),
    conflicts(I1, I2).

% Level 3: Inherited machloket (diamond problem)
machloket_inherited(Prop, W_child) :-
    accessible(W_child, W_parent1),
    accessible(W_child, W_parent2),
    W_parent1 != W_parent2,
    holds(Prop, W_parent1),
    holds(neg(Prop), W_parent2),
    not resolved(Prop, W_child).
```

### Diamond Problem Resolution

Conflicting conclusions are preserved as local machloket:

```prolog
holds(forbidden(achiila, fish_dairy), combined) :-
    machloket_inherited(forbidden(achiila, fish_dairy), combined).
holds(permitted(achiila, fish_dairy), combined) :-
    machloket_inherited(permitted(achiila, fish_dairy), combined).

has_unresolved_machloket(combined, forbidden(achiila, fish_dairy)).
```

Resolution happens at query time via `resolve_by` parameter:
- `None` - return both (show machloket)
- `"chumra"` - prefer stringent
- `"kula"` - prefer lenient
- `"madrega"` - prefer higher obligation level
- `specific_world` - prefer that world's conclusion

---

## 4. Safek (Doubt) Handling

### Three-Layer Model

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  LAYER 1: World-Level Policy                                                 │
│  "What's the default safek treatment for this community?"                   │
├─────────────────────────────────────────────────────────────────────────────┤
│  LAYER 2: Rule-Level Marking                                                 │
│  "Is this specific rule/fact uncertain?"                                    │
├─────────────────────────────────────────────────────────────────────────────┤
│  LAYER 3: Propagation                                                        │
│  "If premises are safek, what's the conclusion's status?"                   │
└─────────────────────────────────────────────────────────────────────────────┘
```

### Layer 1: World-Level Policy

```prolog
safek_policy(base, d_oraita, l_chumra).
safek_policy(base, d_rabanan, l_kula).
safek_policy(ashk_mb, d_rabanan, l_chumra).  % MB stricter

effective_safek_policy(W, Madrega, Treatment) :-
    safek_policy(W, Madrega, Treatment).
effective_safek_policy(W_child, Madrega, Treatment) :-
    accessible(W_child, W_parent),
    effective_safek_policy(W_parent, Madrega, Treatment),
    not safek_policy(W_child, Madrega, _).
```

### Layer 2: Rule-Level Marking

```prolog
safek_status(fact_id, safek).
safek_reason(fact_id, "eid echad").

safek_type(F, safek_b_metzius) :- uncertain_facts(F).
safek_type(F, safek_b_din) :- uncertain_halacha(F).
safek_type(F, sfek_sfeika) :- double_doubt(F).

safek_madrega(r_basar_bechalav, d_oraita).
safek_madrega(r_gevinas_akum, d_rabanan).
```

### Layer 3: Propagation

```prolog
certainty(vadai).
certainty(safek).
certainty(sfek_sfeika).

conclusion_certainty(Conclusion, safek) :-
    derived_from(Conclusion, Premise),
    premise_certainty(Premise, safek),
    not overrides_certainty(Conclusion).

conclusion_certainty(Conclusion, sfek_sfeika) :-
    derived_from(Conclusion, Premise1),
    derived_from(Conclusion, Premise2),
    Premise1 != Premise2,
    premise_certainty(Premise1, safek),
    premise_certainty(Premise2, safek),
    independent_doubts(Premise1, Premise2).
```

### Resolution

```prolog
resolved_status(W, Prop, forbidden) :-
    holds_safek(W, Prop, forbidden),
    safek_madrega(Prop, Madrega),
    effective_safek_policy(W, Madrega, l_chumra).

resolved_status(W, Prop, permitted) :-
    holds_safek(W, Prop, forbidden),
    safek_madrega(Prop, Madrega),
    effective_safek_policy(W, Madrega, l_kula).
```

---

## 5. Explanation & Provenance

### Derivation Structure

```python
@dataclass
class Derivation:
    conclusion: str
    rule_id: str
    world: str
    madrega: str
    makor: list[str]
    certainty: str            # vadai | safek | sfek_sfeika
    premises: list[Derivation]
    inherited_from: str | None
    interpretation: str | None
```

### Example Output

```
RULING: Eating mixture m1 is FORBIDDEN
World: Ashkenazi (Mishnah Berurah)
Madrega: D'Oraita (Biblical)
Certainty: Vadai (Certain)

DERIVATION:
1. m1 is a mixture of basar and chalav
   ├─ m1 contains chicken (classified as: of → basar)
   └─ m1 contains milk (classified as: chalav)
2. Cooking/eating basar b'chalav is forbidden [SA YD 87:1]
3. Rule inherited: base → rema → ashk_mb

SOURCES:
• Shulchan Aruch, Yoreh Deah 87:1
• Rambam, Hilchot Ma'achalot Asurot 9:1
```

### xclingo2 Integration

```prolog
%!trace_rule {"r_basar_bechalav: mixture {M} is forbidden for eating"}
forbidden(W, achiila, M, ctx_normal) :-
    world(W),
    mixture(M),
    mixture_is_basar_bechalav(M).

%!trace {"inherited from {W_parent} via accessible({W}, {W_parent})"}
holds(Prop, W) :-
    accessible(W, W_parent),
    holds(Prop, W_parent),
    not overridden(Prop, W).
```

---

## 6. HsrsEngine Query Interface

### Main Class

```python
class HsrsEngine:
    def __init__(self, ontology_path: Path, default_world: str = "base"):
        self.ctl = clingo.Control(["--warn=none"])
        self._load_ontology(ontology_path)
        self.default_world = default_world
```

### Push Mode (Scenario Analysis)

```python
scenario = """
    mixture(cholent).
    contains(cholent, beef).
    contains(cholent, potato).
"""
results = engine.analyze(scenario, world="ashk_mb")
```

### Pull Mode (Direct Queries)

```python
forbidden_foods = engine.query(
    "forbidden(W, achiila, F, ctx_normal)",
    world="ashk_mb"
)

is_forbidden = engine.ask(
    "forbidden(ashk_mb, achiila, fish_cheese, ctx_normal)"
)
```

### Comparative Mode

```python
comparison = engine.compare(
    proposition="forbidden(W, achiila, fish_dairy, ctx_normal)",
    worlds=["mechaber", "rema", "ashk_mb", "sefardi_yo"]
)
```

### Machloket Discovery

```python
disputes = engine.find_machloket(
    worlds=["mechaber", "rema"],
    domain="YD:87-92"
)
```

### Configuration

```python
engine.configure(
    world="ashk_mb",
    interpretation_precedence=["mishnah_berurah", "shach", "taz"],
    safek_resolution="chumra",
    context="ctx_normal"
)
```

---

## 7. File Structure

```
mistaber/engine/
├── __init__.py
├── engine.py           # HsrsEngine main class
├── kripke/
│   ├── __init__.py
│   ├── worlds.py       # World DAG management
│   ├── accessibility.py
│   └── validation.py
├── safek/
│   ├── __init__.py
│   ├── policy.py
│   ├── propagation.py
│   └── resolution.py
├── machloket/
│   ├── __init__.py
│   ├── detection.py
│   └── comparison.py
├── explain/
│   ├── __init__.py
│   ├── derivation.py
│   ├── provenance.py
│   └── formatter.py
└── query/
    ├── __init__.py
    ├── push.py
    ├── pull.py
    └── compare.py

mistaber/ontology/
├── schema/             # (existing)
├── base/               # (existing)
├── worlds/             # NEW
│   ├── base.lp
│   ├── mechaber.lp
│   ├── rema.lp
│   ├── ashk_mb.lp
│   └── sefardi_yo.lp
└── interpretations/    # NEW
    ├── shach.lp
    ├── taz.lp
    └── mishnah_berurah.lp
```

---

## 8. Testing Strategy

### Test Modules

```python
class TestWorldInheritance:
    def test_child_inherits_parent_conclusions(self): ...
    def test_child_can_override_parent(self): ...
    def test_dag_rejects_cycles(self): ...

class TestMachloket:
    def test_detects_cross_world_machloket(self): ...
    def test_preserves_diamond_conflicts(self): ...
    def test_resolution_by_chumra(self): ...

class TestSafek:
    def test_policy_inheritance(self): ...
    def test_propagation_through_derivation(self): ...
    def test_sfek_sfeika_detection(self): ...

class TestExplanation:
    def test_derivation_tree_complete(self): ...
    def test_makor_chain_present(self): ...
    def test_world_path_accurate(self): ...
```

### Acceptance Criteria

| Criterion | Test |
|-----------|------|
| World DAG is acyclic | `test_dag_rejects_cycles` |
| Each world returns ruling OR explicit machloket | `test_resolution_*` |
| Every conclusion traceable to makor | `test_makor_chain_present` |
| Override logic is deterministic | `test_child_can_override_parent` |
| Machloket detection matches derived conclusions | `test_detects_cross_world_machloket` |

---

## 9. Implementation Order

1. **Core Kripke infrastructure** - worlds.py, accessibility.py, validation.py
2. **World definition files** - base.lp, mechaber.lp, rema.lp
3. **Basic HsrsEngine** - load ontology, simple query
4. **Machloket detection** - cross-world, inherited
5. **Safek handling** - policy, propagation, resolution
6. **Explanation generation** - derivation trees, provenance
7. **Interpretation layers** - commentator support
8. **Full query interface** - push, pull, compare modes

---

## Appendix: Technology Stack

| Component | Technology |
|-----------|------------|
| ASP Solver | clingo 5.6+ |
| Preferences | asprin (for conflict resolution) |
| Explanation | xclingo2 |
| Python | 3.11+ |
