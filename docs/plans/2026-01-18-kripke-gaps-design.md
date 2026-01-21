# Kripke Semantics Gaps Implementation Design

**Date**: 2026-01-18
**Status**: Approved
**Scope**: Tier 3 worlds, interpretation layer, configure() method, policy parameters

---

## 1. Overview

This design addresses 4 major gaps identified in the HSRS implementation audit:

| Gap | Description | Priority |
|-----|-------------|----------|
| Tier 3 Worlds | Missing ashk_mb, ashk_ah, sefardi_yo worlds | MAJOR |
| Interpretation Layer | No commentator support (Shach, Taz, etc.) | MAJOR |
| configure() Method | No runtime configuration on HsrsEngine | MAJOR |
| Policy Parameter | No policy dict in query methods | MAJOR |

---

## 2. Formal Kripke Model

### 2.1 Frame Definition

HSRS uses a Kripke frame ⟨W, R⟩ where:

- **W** = {base, mechaber, rema, gra, ashk_mb, ashk_ah, sefardi_yo, ...}
- **R** ⊆ W × W is the accessibility relation with properties:
  - NOT reflexive: ¬(w R w)
  - Transitive: (w₁ R w₂ ∧ w₂ R w₃) → w₁ R w₃
  - Antisymmetric: (w₁ R w₂) → ¬(w₂ R w₁) — DAG structure

### 2.2 Satisfaction Relation

For proposition P at world w:

```
M ⊨_w P  iff
  (1) asserts(w, P)  — locally asserted, OR
  (2) ∃v: (w R v) ∧ M ⊨_v P ∧ ¬overridden(P, w) — inherited and not overridden
```

### 2.3 Modified Hereditary Condition

Standard intuitionistic: If ⊨_w P and w R v, then ⊨_v P

HSRS modification: If ⊨_w P and w R v, then ⊨_v P **unless** overridden(P, v)

This allows child worlds to disagree with parents (machloket).

---

## 3. World Hierarchy (Tier 3)

### 3.1 Complete DAG Structure

```
                            ┌─────────┐
                            │  base   │  (Tier 1: Foundation)
                            │ W₀      │
                            └────┬────┘
                                 │ R (accessible)
                    ┌────────────┼────────────┐
                    │            │            │
               ┌────▼────┐  ┌────▼────┐  ┌────▼────┐
               │mechaber │  │  rema   │  │   gra   │  (Tier 2: Primary)
               │ W₁      │  │  W₂     │  │   W₃    │
               └────┬────┘  └────┬────┘  └────┬────┘
                    │            │            │
                    │       ┌────┴────┐       │
                    │       │         │       │
               ┌────▼────┐ ┌▼───────┐ ┌▼──────▼───┐
               │sefardi  │ │ashk_mb │ │  ashk_ah  │  (Tier 3: Streams)
               │_yo  W₄  │ │  W₅    │ │    W₆     │
               └─────────┘ └────────┘ └───────────┘
```

### 3.2 Accessibility Relations (ASP)

```prolog
% Tier 1 → Tier 2
accessible(mechaber, base).
accessible(rema, base).
accessible(gra, base).

% Tier 2 → Tier 3
accessible(sefardi_yo, mechaber).
accessible(ashk_mb, rema).
accessible(ashk_ah, rema).

% Transitive closure
ancestor(W1, W2) :- accessible(W1, W2).
ancestor(W1, W3) :- accessible(W1, W2), ancestor(W2, W3).

% DAG validation
:- ancestor(W, W).
```

### 3.3 Tier 3 World Characteristics

| World | Parent | Community | Safek Policy |
|-------|--------|-----------|--------------|
| `sefardi_yo` | mechaber | Sefardi/Edot HaMizrach | d'rabanan → l'kula |
| `ashk_mb` | rema | Ashkenazi (Litvish) | d'rabanan → l'chumra |
| `ashk_ah` | rema | Ashkenazi (Russian) | d'rabanan → l'kula |

---

## 4. Interpretation Layer

### 4.1 Conceptual Model

Commentators are NOT separate worlds. They are interpretation functions that operate WITHIN a world, modifying rule conditions.

```
Standard Model: M = ⟨W, R, V⟩
With Interpretations: M' = ⟨W, R, V'⟩ where V' = I(V)
```

### 4.2 Commentator Predicates

```prolog
% Commentator declarations
commentator(shach).
commentator(taz).
commentator(pri_megadim).
commentator(pri_chadash).

% Interpretation relationships
interprets(shach, mechaber).
interprets(taz, mechaber).
interprets(pri_megadim, shach).
interprets(pri_megadim, taz).
interprets(pri_chadash, mechaber).
```

### 4.3 Interpretation Types

```prolog
% Type 1: Adds condition to rule
interpretation(Comm, Rule, adds_condition(Cond)) :-
    adds_condition(Comm, Rule, Cond).

% Type 2: Removes/relaxes condition
interpretation(Comm, Rule, removes_condition(Cond)) :-
    removes_condition(Comm, Rule, Cond).

% Type 3: Restricts scope
interpretation(Comm, Rule, restricts_to(Scope)) :-
    restricts_scope(Comm, Rule, Scope).

% Type 4: Expands scope
interpretation(Comm, Rule, expands_to(Scope)) :-
    expands_scope(Comm, Rule, Scope).
```

### 4.4 Precedence Resolution

```prolog
% Precedence ordering (higher = wins)
interpretation_precedence(mechaber, shach, 2).
interpretation_precedence(mechaber, taz, 1).
interpretation_precedence(mechaber, pri_chadash, 3).

% Effective interpretation with conflict resolution
effective_interpretation(World, Rule, Interp) :-
    interprets(Comm, Authority),
    accessible(World, Authority),
    interpretation(Comm, Rule, Interp),
    interpretation_precedence(Authority, Comm, Prec),
    not superseded_interpretation(World, Rule, Comm, Prec).

superseded_interpretation(World, Rule, Comm1, Prec1) :-
    interpretation(Comm1, Rule, I1),
    interpretation(Comm2, Rule, I2),
    conflicts(I1, I2),
    interpretation_precedence(_, Comm2, Prec2),
    Prec2 > Prec1.
```

---

## 5. Python API Enhancements

### 5.1 EngineConfig Dataclass

```python
@dataclass
class EngineConfig:
    """Runtime configuration for HsrsEngine."""

    world: str = "base"
    interpretation_precedence: List[str] = field(
        default_factory=lambda: ["taz", "shach"]  # Higher index = wins; Shach wins by default
    )
    safek_resolution: str = "madrega"
    context: str = "lechatchila"
    policy: Dict[str, str] = field(default_factory=lambda: {
        "safek_issur": "strict",
        "shiur_system": "chazon_ish",
        "minhag_region": "ashkenaz",
    })

    def to_asp_facts(self) -> str:
        """Convert config to ASP facts for injection."""
        facts = []
        facts.append(f'config_world("{self.world}").')
        facts.append(f'config_context("{self.context}").')
        for key, value in self.policy.items():
            facts.append(f'config_policy("{key}", "{value}").')
        for i, comm in enumerate(self.interpretation_precedence):
            facts.append(f'config_interp_precedence("{comm}", {i+1}).')
        return "\n".join(facts)
```

### 5.2 configure() Method

```python
def configure(
    self,
    world: Optional[str] = None,
    interpretation_precedence: Optional[List[str]] = None,
    safek_resolution: Optional[str] = None,
    context: Optional[str] = None,
    policy: Optional[Dict[str, str]] = None
) -> "HsrsEngine":
    """Configure engine runtime settings. Returns self for chaining."""
    if world is not None:
        self._config.world = world
    if interpretation_precedence is not None:
        self._config.interpretation_precedence = interpretation_precedence
    if safek_resolution is not None:
        self._config.safek_resolution = safek_resolution
    if context is not None:
        self._config.context = context
    if policy is not None:
        self._config.policy.update(policy)
    return self
```

### 5.3 Policy Parameter in Queries

```python
def query(
    self,
    pattern: str,
    world: Optional[str] = None,
    policy: Optional[Dict[str, str]] = None
) -> List[Dict[str, Any]]:
    """Query with optional world and policy overrides."""
    effective_world = world or self._config.world
    effective_policy = {**self._config.policy, **(policy or {})}
    # Inject policy as ASP facts...
```

### 5.4 ask() Convenience Method

```python
def ask(self, atom: str, world: Optional[str] = None) -> bool:
    """Boolean query - does this atom hold?"""
    results = self.query(atom, world=world)
    return len(results) > 0
```

---

## 6. File Structure

### 6.1 New Files

```
mistaber/
├── engine/
│   ├── config.py           # NEW: EngineConfig dataclass
│   ├── policy.lp           # NEW: Policy-sensitive ASP rules
│   └── interpretations.lp  # NEW: Interpretation layer ASP
└── ontology/
    ├── worlds/
    │   ├── gra.lp          # NEW: Vilna Gaon
    │   ├── ashk_mb.lp      # NEW: Mishnah Berurah stream
    │   ├── ashk_ah.lp      # NEW: Aruch Hashulchan stream
    │   └── sefardi_yo.lp   # NEW: Yalkut Yosef stream
    └── interpretations/    # NEW directory
        ├── shach.lp
        ├── taz.lp
        └── pri_chadash.lp
```

### 6.2 Modified Files

- `mistaber/engine/engine.py` - Add configure(), ask(), policy parameter
- `mistaber/ontology/worlds/base.lp` - Add GRA accessibility if needed

---

## 7. Testing Strategy

### 7.1 Test Files

| Component | Test File |
|-----------|-----------|
| Tier 3 Worlds | `tests/engine/test_tier3_worlds.py` |
| Interpretations | `tests/engine/test_interpretations.py` |
| configure() | `tests/engine/test_engine_config.py` |
| Policy param | `tests/engine/test_policy.py` |

### 7.2 Acceptance Criteria

1. All 7 worlds form valid DAG (no cycles)
2. Tier 3 inherits correctly from Tier 2
3. Interpretations modify rule conditions correctly
4. configure() persists settings across queries
5. Policy parameter overrides world defaults
6. ask() returns boolean for ground atoms
7. All existing 434 tests continue passing

---

## 8. References

- [Modal Logic - Stanford Encyclopedia](https://plato.stanford.edu/entries/logic-modal/)
- [Kripke Semantics - PlanetMath](https://planetmath.org/kripkesemantics)
- [Kripke Semantics - Wikipedia](https://en.wikipedia.org/wiki/Kripke_semantics)
- HSRS Phase 1 Design (2026-01-15)
- HSRS Phase 2 Design (2026-01-17)
