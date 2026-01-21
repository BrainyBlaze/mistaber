# HSRS: Halachic Symbolic Reasoning System

Design Document v1.1 | 2026-01-15

## Overview

HSRS is a formal ontology and reasoning engine for Jewish law (Halacha). The system builds a provenance-preserving symbolic model for a bounded subdomain (YD kashrut), capable of enumerating outcomes under specified poskim/worlds, and producing explainable derivations with citations.

**HSRS does not replace a human posek.** It is a decision-support and scholarly research tool.

### Goals

1. **Halachic Decision Support** - Given a situation, derive applicable rulings with full source chain under specified world/policy
2. **Contradiction Detection** - Identify and map disputes (machloket) between poskim
3. **Source Chain Analysis** - Trace any halacha to its roots (SA → Tur → Rambam → Gemara → Mishna → Torah)
4. **Scholarly Research** - Explore relationships, patterns, and structures computationally

### Non-Goals (v1.x)

- Replacing human psak decisions
- Modeling open-textured concepts without explicit annotation
- Full automation of text-to-rule conversion
- Probabilistic/statistical inference (MAP, Bayesian)

### Design Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Reasoning paradigm | ASP-only (no external DL reasoner) | Simpler integration; ontology as ASP facts + constraints |
| Machloket handling | Multi-world + priorities | Full expressiveness with practical psak layering |
| Corpus scope | YD Kashrut (simanim 69-111) | Bounded prototype domain |
| Rule syntax | Custom DSL (Hebrew terms) → normalized ASP | Domain expert validation + formal compilation |
| Ontology structure | Multi-axial with explicit sorts | Multiple orthogonal classification dimensions |
| Temporal model | Hybrid with decay functions (integer hours) | Captures ben_yomo, kavush without full event calculus |
| Explanation | Layered (xclingo2) | Different use cases need different detail levels |
| Unknown handling | Explicit safek predicates | Never treat unknown as false for permissibility |
| Phase 3 approach | Semi-automated with human-in-the-loop | Correctness requires manual review |

---

## 1. System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    QUERY INTERFACE                          │
│  - Halachic queries in DSL                                  │
│  - World selection (posek/shita context)                    │
│  - Policy parameters (safek_policy, shiur_system, etc.)     │
│  - Explanation depth control                                │
│  - Incompleteness detection (missing facts → questions)     │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                 REASONING ENGINE (ASP)                      │
│  - clingo 5.x for solving                                   │
│  - xclingo2 for explainable inference                       │
│  - asprin for preference/optimization (outcome selection)   │
│  - Multi-world answer set computation                       │
│  - Explicit safek/unknown propagation                       │
│  - Temporal decay functions (integer hours)                 │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│              ONTOLOGY LAYER (ASP facts + constraints)       │
│  ┌─────────────┐    ┌─────────────────────────────────┐    │
│  │   Schema    │    │         Knowledge Base          │    │
│  │             │    │                                  │    │
│  │ Sorts/Types │    │  Grounded facts (CWA)           │    │
│  │ Predicates  │    │  Incomplete facts (OWA-marked)  │    │
│  │ Constraints │    │  Source citations               │    │
│  │ Disjointness│    │  World-scoped rules             │    │
│  └─────────────┘    └─────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
                              │
┌─────────────────────────────────────────────────────────────┐
│                   CORPUS LAYER                              │
│  - Local Sefaria data dump (not API scraping)               │
│  - Link graph (what cites what)                             │
│  - Derivation chains (SA → root sources)                    │
│  - Provenance + licensing metadata                          │
└─────────────────────────────────────────────────────────────┘
```

**Data flow**: Query + World + Policy → Completeness check → ASP inference → Outcome(s) with preference ranking → Layered explanation with source chain → Response with citations.

---

## 2. Sort System and Object Domains

HSRS distinguishes two object domains with explicit sorts:

### Domain A: Physical/Situational Entities

```
sort food.        % Physical food items
sort vessel.      % Keilim
sort mixture.     % Ta'aruvot
sort action.      % Actions (cooking, eating, etc.)
sort agent.       % People/actors
sort time_point.  % Discrete time (integer hours)
sort location.    % Places
sort quantity.    % Amounts/measures
```

### Domain B: Normative/Halachic Objects

```
sort issue.       % Halachic issues (basar_bechalav, etc.)
sort ruling.      % Psak outcomes
sort rule.        % Encoded rules (with IDs)
sort source.      % Textual sources
sort posek.       % Halachic authorities
sort world.       % Posek-worlds for multi-world semantics
sort policy.      % Psak policy parameters
```

### Sort Enforcement

The DSL compiler enforces sort correctness. Every predicate declaration specifies argument sorts:

```yaml
# mistaber/dsl/vocabulary/base.yaml
predicates:
  - name: food_type
    arity: 2
    signature: [food, food_category]
    hebrew: סוג_מאכל
    english: "food F is of category C"
    cwa: true

  - name: forbidden
    arity: 4
    signature: [world, action_type, food, context]
    hebrew: אסור
    english: "in world W, action A on food F in context C is forbidden"
    cwa: false  # OWA - requires explicit evidence
```

---

## 3. Ontology Layer (ASP Facts + Constraints)

### 3.1 No External DL Reasoner

**Design decision:** The ontology is implemented entirely in ASP, not as a separate DL/OWL layer. This eliminates the OWA/CWA mismatch problem at the integration boundary.

- **Schema** = ASP integrity constraints + sort declarations
- **TBox-equivalent** = Type hierarchies as ASP rules
- **ABox-equivalent** = Ground facts with explicit completeness markers

### 3.2 Multi-axial Classification (as ASP)

#### AXIS 1: Substance (chomer)

```lp
% Sort: food_category
food_category(maakhal).
food_category(basar). food_category(chalav). food_category(parve).
food_category(beheima). food_category(chaya). food_category(of). food_category(dag).
food_category(mashkeh). food_category(tavlin).

% Hierarchy
subcategory(basar, maakhal). subcategory(chalav, maakhal). subcategory(parve, maakhal).
subcategory(beheima, basar). subcategory(chaya, basar). subcategory(of, basar). subcategory(dag, basar).

% Disjointness constraints
:- food_type(F, basar), food_type(F, chalav).
:- food_type(F, basar), food_type(F, parve).
:- food_type(F, chalav), food_type(F, parve).

% Completeness constraint for classification
:- food(F), not food_type(F, basar), not food_type(F, chalav),
   not food_type(F, parve), not classification_unknown(F).
```

#### AXIS 2: Issur Type (sug_issur)

```lp
issur_type(achiila).    % eating
issur_type(hanaah).     % benefit
issur_type(bishul).     % cooking
issur_type(taarovet).   % mixture
issur_type(kli).        % vessel
```

#### AXIS 3: Normative Level (madrega)

```lp
madrega(d_oraita).      % Torah level
madrega(d_rabanan).     % Rabbinic level
madrega(minhag).        % Custom
madrega(chumra).        % Stringency

% Strength ordering for conflict resolution
stronger(d_oraita, d_rabanan).
stronger(d_rabanan, minhag).
stronger(minhag, chumra).
```

#### AXIS 4: Status Modalities

```lp
% Beyond issur/mutar - full normative status
status(assur).          % forbidden
status(mutar).          % permitted
status(chiyuv).         % obligation
status(reshut).         % optional
status(mitzvah).        % meritorious
status(sakanah).        % danger (distinct from issur)

% Lechatchila vs bediavad
stringency_level(lechatchila).  % ab initio
stringency_level(bediavad).     % post facto
```

#### AXIS 5: Context (heksher)

```lp
% Temporal (integer hours since event)
temporal_status(ben_yomo).       % < 24 hours
temporal_status(eino_ben_yomo).  % >= 24 hours

% Temperature
temp_status(tzonen).     % cold
temp_status(cham).       % hot (yad soledet bo)
temp_status(roteiach).   % boiling

% Vessel type
kli_status(kli_rishon).
kli_status(kli_sheni).
kli_status(kli_shlishi).
```

#### AXIS 6: Shi'ur (measures)

```lp
shiur_type(k_zayit).     % olive volume
shiur_type(k_beitza).    % egg volume
shiur_type(shishim).     % 1:60 ratio
shiur_type(noten_taam).  % taste threshold
```

### 3.3 Extensibility Protocol

```
mistaber/ontology/
├── schema/
│   ├── sorts.lp              # Sort declarations
│   ├── constraints.lp        # Integrity constraints
│   └── disjointness.lp       # Disjointness axioms
├── base/
│   ├── substance.lp
│   ├── issur_types.lp
│   ├── madrega.lp
│   ├── status.lp
│   ├── context.lp
│   └── shiur.lp
└── extensions/               # Added in Phase 3 with review
    └── README.md             # Extension protocol
```

**Extension protocol:**
1. Propose new concept with source citation
2. Define sort membership and constraints
3. Verify no conflicts with existing schema (clingo consistency check)
4. Human review and approval
5. Merge with version tracking

---

## 4. Open-World vs Closed-World Handling

### 4.1 The Problem

Using `not P` (negation as failure) for permissibility-critical predicates creates unsafe permissiveness when facts are incomplete.

### 4.2 Solution: Explicit Completeness Markers

Every fact-dependent predicate is classified as CWA or OWA:

**CWA predicates** (safe to use `not`):
- `food_category/1` - categories are known
- `subcategory/2` - hierarchy is known
- `world/1`, `inherits/2` - world structure is known

**OWA predicates** (require explicit evidence or safek handling):
- `food_type/2` - a specific food's classification may be unknown
- `contains/2` - mixture contents may be unknown
- `temperature/2` - current temperature may be unknown

### 4.3 Safek (Uncertainty) Handling

```lp
% Explicit unknown markers
unknown(food_type, F) :- food(F), not known_food_type(F).
known_food_type(F) :- food_type(F, _).

% Safek propagation
safek(forbidden, W, Act, F, Ctx) :-
    unknown(food_type, F),
    potentially_forbidden(W, Act, F, Ctx).

% Never derive mutar from absence of issur for OWA predicates
:- derives(W, mutar(Act, F, Ctx)),
   safek(forbidden, W, Act, F, Ctx),
   not safek_resolved(W, Act, F, Ctx).

% Safek resolution depends on policy
safek_resolved(W, Act, F, Ctx) :-
    safek(forbidden, W, Act, F, Ctx),
    policy(W, safek_issur, lenient),    % safek d'rabanan l'kula
    madrega_of_safek(W, Act, F, Ctx, d_rabanan).

% For d'oraita: safek l'chumra
derives(W, assur(Act, F, Ctx)) :-
    safek(forbidden, W, Act, F, Ctx),
    policy(W, safek_issur, strict),
    madrega_of_safek(W, Act, F, Ctx, d_oraita).
```

### 4.4 Query Completeness Check

Before inference, the engine checks if required facts are present:

```python
def check_completeness(query, facts):
    """
    Returns (complete: bool, missing: list[Predicate])
    If not complete, returns minimal set of needed facts.
    """
    required = analyze_required_predicates(query)
    present = set(facts.keys())
    missing = []

    for pred in required:
        if pred.is_owa and pred not in present:
            missing.append(pred)

    if missing:
        return False, missing
    return True, []
```

**Query interface behavior:**
- If complete: run inference, return results
- If incomplete: return "cannot decide; please provide: [list of questions]"

---

## 5. Canonical Predicate Registry

### 5.1 Registry Format

All predicates are declared in `mistaber/dsl/vocabulary/base.yaml`:

```yaml
# mistaber/dsl/vocabulary/base.yaml

sorts:
  - name: food
    description: Physical food items
  - name: vessel
    description: Keilim/utensils
  - name: mixture
    description: Ta'aruvot
  - name: world
    description: Posek-world for multi-world semantics
  - name: action_type
    description: Types of actions (achiila, bishul, hanaah)
  - name: food_category
    description: Categories of food (basar, chalav, parve)
  - name: rule_id
    description: Unique identifier for a rule
  - name: source_ref
    description: Citation reference

predicates:
  # === Physical domain ===
  - name: food
    arity: 1
    signature: [food]
    hebrew: מאכל
    english: "F is a food item"
    cwa: true

  - name: food_type
    arity: 2
    signature: [food, food_category]
    hebrew: סוג_מאכל
    english: "food F is of category C"
    cwa: false
    note: "OWA - unknown classification triggers safek"

  - name: vessel
    arity: 1
    signature: [vessel]
    hebrew: כלי
    english: "V is a vessel"
    cwa: true

  - name: mixture
    arity: 1
    signature: [mixture]
    hebrew: תערובת
    english: "M is a mixture"
    cwa: true

  - name: contains
    arity: 2
    signature: [mixture, food]
    hebrew: מכיל
    english: "mixture M contains food F"
    cwa: false
    note: "OWA - unknown contents triggers safek"

  - name: ratio
    arity: 2
    signature: [mixture, integer]
    hebrew: יחס
    english: "mixture M has minority:majority ratio 1:N"
    cwa: false

  - name: hours_since_use
    arity: 2
    signature: [vessel, integer]
    hebrew: שעות_משימוש
    english: "vessel V was last used H hours ago"
    cwa: false

  - name: temperature
    arity: 2
    signature: [food, temp_status]
    hebrew: טמפרטורה
    english: "food F is at temperature T"
    cwa: false

  # === Normative domain ===
  - name: world
    arity: 1
    signature: [world]
    hebrew: עולם
    english: "W is a posek-world"
    cwa: true

  - name: inherits
    arity: 2
    signature: [world, world]
    hebrew: יורש
    english: "world W1 inherits from world W2"
    cwa: true

  - name: rule
    arity: 1
    signature: [rule_id]
    hebrew: כלל
    english: "R is a rule identifier"
    cwa: true

  - name: scope
    arity: 2
    signature: [rule_id, world]
    hebrew: תחולה
    english: "rule R is scoped to world W"
    cwa: true

  - name: overrides
    arity: 4
    signature: [rule_id, rule_id, world, condition]
    hebrew: דוחה
    english: "rule R1 overrides R2 in world W when condition C holds"
    cwa: true

  - name: priority
    arity: 3
    signature: [world, world, world]
    hebrew: קדימות
    english: "in context of W3, world W1 has priority over W2"
    cwa: true

  # === Derived conclusions ===
  - name: forbidden
    arity: 4
    signature: [world, action_type, food, context]
    hebrew: אסור
    english: "in world W, action A on food F in context C is forbidden"
    cwa: false
    derived: true

  - name: permitted
    arity: 4
    signature: [world, action_type, food, context]
    hebrew: מותר
    english: "in world W, action A on food F in context C is permitted"
    cwa: false
    derived: true

  - name: safek
    arity: 4
    signature: [world, action_type, food, context]
    hebrew: ספק
    english: "in world W, action A on food F in context C is uncertain"
    cwa: false
    derived: true

  # === Sources ===
  - name: makor
    arity: 2
    signature: [rule_id, source_ref]
    hebrew: מקור
    english: "rule R has source S"
    cwa: true
    mandatory: true
    note: "Every normative rule MUST have at least one makor"
```

### 5.2 Compiler Enforcement

The DSL compiler:
1. Rejects any predicate not in registry
2. Rejects arity mismatches
3. Rejects sort violations
4. Rejects normative rules without `makor`
5. Warns on OWA predicates used with negation-as-failure

---

## 6. DSL Specification (HLL v1.1)

### 6.1 World Annotation Compilation Strategy

**Strategy: Compile-time program slicing** (Option A from review)

Each world is compiled into a separate ASP module. Inheritance is resolved by including parent modules at compile time.

```
# DSL source (human-written)
@world(rema)
permitted(achiila, F, ctx_normal) :-
    food_type(F, dag),
    mixed_with(F, chalav).

# Compiles to: mistaber/corpus/worlds/rema/fish_dairy.lp
% Auto-generated from HLL - do not edit
% Source: yd/87/3/rema.hll

#include "../base/fish_dairy.lp".

permitted(achiila, F, ctx_normal) :-
    food_type(F, dag),
    mixed_with(F, chalav).

%!trace_rule {"fish with dairy permitted per Rema"}
% makor: SA YD 87:3 Rema
```

### 6.2 Normalized Core Predicates

The DSL allows Hebrew-friendly surface syntax that compiles to normalized predicates:

| Surface (HLL) | Normalized (ASP) |
|---------------|------------------|
| `issur(achiila, X)` | `forbidden(W, achiila, X, Ctx)` |
| `mutar(achiila, X)` | `permitted(W, achiila, X, Ctx)` |
| `basar(X)` | `food_type(X, basar)` |
| `ta'arovet(X, Y)` | `mixture(M), contains(M, X), contains(M, Y)` |

### 6.3 Complete Rule Example

```hll
% === HLL Source ===

@rule(r_basar_bechalav_base)
@world(base)
@makor([torah("shemot:23:19"), gemara("chulin:115b"), sa("yd:87:1")])
@madrega(d_oraita)

forbidden(bishul, M, ctx_normal) :-
    mixture(M),
    contains(M, F1), contains(M, F2),
    food_type(F1, beheima), food_type(F2, chalav).

forbidden(achiila, M, ctx_normal) :-
    mixture(M),
    contains(M, F1), contains(M, F2),
    food_type(F1, beheima), food_type(F2, chalav).

forbidden(hanaah, M, ctx_normal) :-
    mixture(M),
    contains(M, F1), contains(M, F2),
    food_type(F1, beheima), food_type(F2, chalav).

% === Compiles to normalized ASP ===

rule(r_basar_bechalav_base).
scope(r_basar_bechalav_base, base).
makor(r_basar_bechalav_base, torah("shemot:23:19")).
makor(r_basar_bechalav_base, gemara("chulin:115b")).
makor(r_basar_bechalav_base, sa("yd:87:1")).
madrega(r_basar_bechalav_base, d_oraita).

forbidden(W, bishul, M, ctx_normal) :-
    active_in_world(r_basar_bechalav_base, W),
    mixture(M),
    contains(M, F1), contains(M, F2), F1 != F2,
    food_type(F1, beheima), food_type(F2, chalav).

% ... similar for achiila, hanaah ...

%!trace_rule {"basar bechalav: cooking meat and dairy is forbidden d'oraita"}
```

---

## 7. Multi-world Semantics (Formal Definition)

### 7.1 World Structure

Worlds form a **directed acyclic graph (DAG)**, not arbitrary graph:

```lp
% World declarations
world(base).
world(mechaber). world(rema).
world(shach). world(taz). world(pri_chadash).
world(ma). world(gra).
world(mishnah_berurah).

% Inheritance (must be acyclic - enforced by constraint)
inherits(mechaber, base).
inherits(rema, base).
inherits(shach, mechaber).
inherits(taz, mechaber).
inherits(ma, rema).
inherits(gra, rema).
inherits(mishnah_berurah, rema).
inherits(mishnah_berurah, ma).

% DAG enforcement
ancestor(W1, W2) :- inherits(W1, W2).
ancestor(W1, W3) :- inherits(W1, W2), ancestor(W2, W3).
:- ancestor(W, W).  % No cycles
```

### 7.2 Rule Activation

```lp
% A rule is active in a world if:
% 1. It is directly scoped to that world, OR
% 2. It is scoped to an ancestor and not overridden

active_in_world(R, W) :-
    rule(R), world(W),
    scope(R, W).

active_in_world(R, W) :-
    rule(R), world(W),
    scope(R, W_ancestor),
    ancestor(W, W_ancestor),
    not overridden_in(R, W).

overridden_in(R, W) :-
    overrides(R_child, R, W, _),
    active_in_world(R_child, W).
```

### 7.3 Override Semantics

Overrides can be unconditional or conditional:

```lp
% Unconditional override: R1 always overrides R2 in world W
overrides(r_fish_dairy_rema, r_fish_dairy_mechaber, rema, always).

% Conditional override: R1 overrides R2 only when condition holds
overrides(r_bitul_taz, r_bitul_shach, taz_followers, condition(hefsed_merubeh)).

% Condition evaluation
override_applies(R1, R2, W) :-
    overrides(R1, R2, W, always).

override_applies(R1, R2, W) :-
    overrides(R1, R2, W, condition(C)),
    condition_holds(C).
```

### 7.4 Diamond Inheritance Resolution

When a world inherits from multiple parents that disagree:

```lp
% Explicit priority declaration required for diamonds
% priority(W_preferred, W_less_preferred, W_context)
priority(ma, rema, mishnah_berurah).  % MB follows MA over plain Rema when they conflict

% Conflict detection
conflict(W, Conclusion) :-
    world(W),
    inherits(W, W1), inherits(W, W2), W1 != W2,
    derives_in_world(W1, Conclusion),
    derives_in_world(W2, neg(Conclusion)),
    not priority(W1, W2, W),
    not priority(W2, W1, W).

% Require resolution
:- conflict(W, C), not has_resolution(W, C).

% Resolution via priority
has_resolution(W, C) :-
    conflict(W, C),
    priority(_, _, W).  % Some priority is defined
```

### 7.5 Derived Conclusions (Not Rules)

Machloket detection compares **derived conclusions**, not rule visibility:

```lp
% Derive conclusions per world
derives(W, forbidden(Act, F, Ctx)) :-
    world(W),
    active_in_world(R, W),
    rule_concludes(R, forbidden(Act, F, Ctx)),
    rule_conditions_met(R, Act, F, Ctx).

derives(W, permitted(Act, F, Ctx)) :-
    world(W),
    active_in_world(R, W),
    rule_concludes(R, permitted(Act, F, Ctx)),
    rule_conditions_met(R, Act, F, Ctx),
    not derives(W, forbidden(Act, F, Ctx)).

% Machloket detection on conclusions
machloket(Issue, W1, W2) :-
    world(W1), world(W2), W1 < W2,  % Avoid duplicates
    derives(W1, forbidden(Act, F, Ctx)),
    derives(W2, permitted(Act, F, Ctx)),
    issue_for(Act, F, Issue).

machloket(Issue, W1, W2) :-
    world(W1), world(W2), W1 < W2,
    derives(W1, permitted(Act, F, Ctx)),
    derives(W2, forbidden(Act, F, Ctx)),
    issue_for(Act, F, Issue).
```

---

## 8. Policy Parameters

Beyond world selection, practical psak depends on policy parameters:

### 8.1 Policy Types

```lp
% Policy parameter types
policy_type(safek_issur).        % How to handle uncertainty
policy_type(shiur_system).       % Which measurement system
policy_type(minhag_region).      % Regional customs
policy_type(shaat_hadchak).      % Emergency leniency
policy_type(hefsed_merubeh).     % Significant loss leniency

% Policy values
policy_value(safek_issur, strict).    % l'chumra
policy_value(safek_issur, lenient).   % l'kula (for d'rabanan)

policy_value(shiur_system, chazon_ish).
policy_value(shiur_system, rav_chaim_naeh).

policy_value(minhag_region, ashkenaz).
policy_value(minhag_region, sepharad).
policy_value(minhag_region, teiman).

policy_value(shaat_hadchak, applies).
policy_value(shaat_hadchak, not_applies).

policy_value(hefsed_merubeh, applies).
policy_value(hefsed_merubeh, not_applies).
```

### 8.2 Policy-Sensitive Rules

```lp
% Bitul shishim with shiur system
bitul_threshold(60) :- policy(_, shiur_system, rav_chaim_naeh).
bitul_threshold(57) :- policy(_, shiur_system, chazon_ish).  % Slightly different

nullified(M) :-
    mixture(M),
    ratio(M, R),
    bitul_threshold(T),
    R >= T.

% Safek handling based on policy
derives(W, permitted(Act, F, Ctx)) :-
    safek(W, Act, F, Ctx),
    policy(W, safek_issur, lenient),
    safek_madrega(W, Act, F, Ctx, d_rabanan).

derives(W, forbidden(Act, F, Ctx)) :-
    safek(W, Act, F, Ctx),
    policy(W, safek_issur, strict).
```

### 8.3 Query with Policy

```python
query(
    goal="status(achiila, mixture_1, ctx_normal)",
    world="mishnah_berurah",
    policy={
        "safek_issur": "strict",
        "shiur_system": "chazon_ish",
        "hefsed_merubeh": "not_applies"
    }
)
```

---

## 9. Reasoning Engine

### 9.1 Technology Stack

```
┌────────────────────────────────────────┐
│           xclingo2                     │  ← Explanation generation
├────────────────────────────────────────┤
│           asprin                       │  ← Preference/optimization
├────────────────────────────────────────┤
│           clingo 5.6+                  │  ← Core ASP solver
└────────────────────────────────────────┘
```

### 9.2 Determinism Engineering

**When multiple answer sets are acceptable:**
- Enumerating all machloket positions
- Showing all valid outcomes under different policies

**When single outcome is required:**
- Use asprin preference rules to select
- Preference ordering: madrega strength > world priority > specificity

```lp
% asprin preference specification
#preference(ruling_pref, superset) {
    derives(W, forbidden(A, F, C)) : madrega_weight(R, N) :
        active_in_world(R, W), rule_concludes(R, forbidden(A, F, C))
}.

#optimize(ruling_pref).
```

### 9.3 Multi-shot Solving

For efficiency with repeated queries:

```python
from clingo import Control

class HsrsEngine:
    def __init__(self):
        self.ctl = Control()
        self.ctl.load("mistaber/ontology/schema/")
        self.ctl.load("mistaber/engine/worlds.lp")
        self.ctl.ground([("base", [])])

    def query(self, world, facts, goal):
        # Incremental grounding for query-specific facts
        with self.ctl.solve(assumptions=facts) as handle:
            for model in handle:
                yield self.extract_conclusions(model, world, goal)
```

### 9.4 Explanation Output

```
QUERY: status(achiila, mixture_1, ctx_normal)?
WORLD: rema
POLICY: {safek_issur: lenient, shiur_system: rav_chaim_naeh}

COMPLETENESS CHECK: PASSED
  - food_type(chicken_1, of): known
  - food_type(butter_1, chalav): known
  - contains(mixture_1, chicken_1): known
  - contains(mixture_1, butter_1): known
  - ratio(mixture_1, 80): known

ANSWER: permitted(achiila, mixture_1, ctx_normal)

DERIVATION:
├─[1] mixture_1 is a mixture containing of (chicken) and chalav (butter)
│     FACTS: contains/2, food_type/2
├─[2] of + chalav is d'rabanan (not beheima)
│     RULE: r_of_bechalav_rabanan
│     SOURCE: Chulin 113a, SA YD 87:3
├─[3] ratio 1:80 > 1:60 threshold
│     FACT: ratio(mixture_1, 80)
│     RULE: r_bitul_shishim
│     SOURCE: SA YD 98:1
├─[4] bitul applies, mixture is nullified
│     RULE: r_bitul_mutar
│     SOURCE: SA YD 98:1
└─[5] permitted(achiila, mixture_1, ctx_normal)
      RULE: r_bitul_mutar applied in world rema
      SOURCE: SA YD 98:1, Rema ad loc.

CITATIONS:
- Shulchan Arukh YD 87:3 [sefaria://Shulchan_Arukh,_Yoreh_De'ah.87.3]
- Shulchan Arukh YD 98:1 [sefaria://Shulchan_Arukh,_Yoreh_De'ah.98.1]
- Talmud Chulin 113a [sefaria://Chullin.113a]
```

---

## 10. Temporal Reasoning

### 10.1 Integer Hours Model

Time is represented as integer hours since a reference point:

```lp
% External time injection
#external current_time(T) : time_point(T).

% Temporal predicates
ben_yomo(V) :-
    vessel(V),
    hours_since_use(V, H),
    H < 24.

eino_ben_yomo(V) :-
    vessel(V),
    hours_since_use(V, H),
    H >= 24.

% Kavush (soaking) - 24 hour rule
kavush_complete(F, V) :-
    soaking(F, V),
    hours_soaking(F, V, H),
    H >= 24.
```

### 10.2 World-Scoped Temporal Rules

Some temporal thresholds are disputed:

```lp
% Base threshold
yad_soledet_threshold(base, 45).  % Celsius, approx

% Chazon Ish is stricter
@world(chazon_ish_followers)
yad_soledet_threshold(W, 40) :- inherits(W, chazon_ish_followers).
```

---

## 11. Corpus Processing (Phase 3) - Revised

### 11.1 Human-in-the-Loop Workflow

Phase 3 is **semi-automated extraction** with mandatory human review:

```
┌─────────────────────────────────────────────────────────────┐
│ STEP 1: LOCAL DATA SETUP                                    │
│   - Download Sefaria-Export dump (not API scraping)         │
│   - Set up local search index                               │
│   - Track licenses per text source                          │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│ STEP 2: AUTOMATED EXTRACTION (per seif)                     │
│   - Parse text structure                                    │
│   - Identify atomic statements (heuristic)                  │
│   - Generate DRAFT rules (not final)                        │
│   - Flag uncertainty and ambiguity                          │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│ STEP 3: HUMAN REVIEW (mandatory)                            │
│   - Review each draft rule                                  │
│   - Correct misinterpretations                              │
│   - Add missing context/conditions                          │
│   - Approve, reject, or revise                              │
│   - Record reviewer ID and timestamp                        │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│ STEP 4: COMMENTARY ENRICHMENT                               │
│   - Fetch linked commentaries                               │
│   - Generate draft world-scoped rules                       │
│   - Human review (same workflow)                            │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│ STEP 5: DERIVATION CHAIN                                    │
│   - Traverse sources (SA → Tur → Rambam → Gemara)           │
│   - Build makor chain                                       │
│   - Human review of chain correctness                       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│ STEP 6: VALIDATION                                          │
│   - Lint against predicate registry                         │
│   - clingo consistency check                                │
│   - Integration tests against gold scenarios                │
└─────────────────────────────────────────────────────────────┘
```

### 11.2 Atomic Statement Schema

Controlled vocabulary for statement types:

```yaml
# mistaber/processing/statement_types.yaml
statement_types:
  - type: prohibition_rule
    template: "forbidden(W, {action}, {object}, {context}) :- {conditions}."
    required_fields: [action, object, context, conditions, madrega, sources]

  - type: permission_rule
    template: "permitted(W, {action}, {object}, {context}) :- {conditions}."
    required_fields: [action, object, context, conditions, sources]

  - type: exception_rule
    template: "permitted(W, {action}, {object}, {context}) :- {base_prohibition}, {exception_condition}."
    required_fields: [base_prohibition, exception_condition, sources]

  - type: measurement_rule
    template: "{measure_predicate}({object}, {threshold}) :- {conditions}."
    required_fields: [measure_predicate, threshold, sources]

  - type: classification_fact
    template: "food_type({object}, {category})."
    required_fields: [object, category, sources]
```

### 11.3 Provenance and Licensing

Every rule includes full provenance:

```yaml
# mistaber/corpus/yd/87/1/metadata.yaml
seif: "YD 87:1"
extraction_date: "2026-01-20"
text_version: "Sefaria Community Translation"
text_license: "CC-BY-NC"
original_language: "Hebrew"

rules:
  - rule_id: r_basar_bechalav_bishul
    status: approved
    reviewer: "Rabbi X"
    review_date: "2026-01-21"
    extraction_method: semi_automated
    confidence: high
    notes: "Clear prohibition, no ambiguity"

  - rule_id: r_basar_bechalav_of
    status: approved
    reviewer: "Rabbi X"
    review_date: "2026-01-21"
    extraction_method: semi_automated
    confidence: medium
    notes: "d'rabanan status requires careful sourcing"
```

### 11.4 Sefaria Integration

- **Local data dump** for systematic processing (Sefaria-Export)
- **MCP API** for interactive lookup, citation verification, link discovery
- **License tracking** per text source

```python
# Phase 3 uses local data
from sefaria_local import LocalCorpus

corpus = LocalCorpus("/data/sefaria-export")
text = corpus.get("Shulchan Arukh, Yoreh De'ah 87:1")
links = corpus.get_links("Shulchan Arukh, Yoreh De'ah 87:1")

# MCP for verification and interactive use
# (not for bulk extraction)
```

---

## 12. Directory Structure

```
hsrs/
├── mistaber/
│   ├── ontology/
│   │   ├── schema/
│   │   │   ├── sorts.lp
│   │   │   ├── constraints.lp
│   │   │   └── disjointness.lp
│   │   ├── base/
│   │   │   ├── substance.lp
│   │   │   ├── issur_types.lp
│   │   │   ├── madrega.lp
│   │   │   ├── status.lp
│   │   │   ├── context.lp
│   │   │   └── shiur.lp
│   │   └── extensions/
│   │
│   ├── dsl/
│   │   ├── grammar.ebnf
│   │   ├── vocabulary/
│   │   │   └── base.yaml          # Canonical predicate registry
│   │   ├── compiler/
│   │   │   ├── parser.py
│   │   │   ├── type_checker.py
│   │   │   ├── normalizer.py
│   │   │   └── emitter.py
│   │   └── builtins/
│   │       ├── temporal.lp
│   │       ├── bitul.lp
│   │       └── measures.lp
│   │
│   ├── engine/
│   │   ├── solver.py
│   │   ├── worlds.lp
│   │   ├── priorities.lp
│   │   ├── safek.lp               # Uncertainty handling
│   │   ├── preferences.lp         # asprin preferences
│   │   ├── completeness.py        # Query completeness check
│   │   ├── explain.py
│   │   └── query.py
│   │
│   ├── corpus/
│   │   ├── worlds/
│   │   │   ├── base/
│   │   │   ├── mechaber/
│   │   │   ├── rema/
│   │   │   └── ...
│   │   ├── yd/
│   │   │   ├── 87/
│   │   │   │   ├── 1/
│   │   │   │   │   ├── base.lp
│   │   │   │   │   ├── shach.lp
│   │   │   │   │   ├── taz.lp
│   │   │   │   │   ├── metadata.yaml
│   │   │   │   │   └── derivation.json
│   │   │   │   └── ...
│   │   │   └── ...
│   │   └── derivations/
│   │
│   └── processing/
│       ├── pipeline.py
│       ├── statement_types.yaml
│       ├── text_to_draft.py
│       ├── review_workflow.py
│       ├── link_traversal.py
│       └── validation.py
│
├── data/
│   └── sefaria-export/            # Local Sefaria dump
│
├── docs/
│   └── plans/
│       └── 2026-01-15-hsrs-design.md
│
├── tests/
│   ├── ontology/
│   │   ├── test_constraints.py
│   │   └── test_disjointness.py
│   ├── dsl/
│   │   ├── test_parser.py
│   │   ├── test_type_checker.py
│   │   └── test_normalizer.py
│   ├── engine/
│   │   ├── test_worlds.py
│   │   ├── test_safek.py
│   │   └── test_explanation.py
│   ├── integration/
│   │   └── gold_scenarios/
│   │       ├── basar_bechalav.yaml
│   │       ├── bitul.yaml
│   │       └── ...
│   └── conftest.py
│
└── .mcp.json
```

---

## 13. Validation Plan

### Phase 1 Validation (Ontology + DSL)

**Acceptance criteria:**
- Every predicate in `.lp` files is declared in `base.yaml`
- All arity and sort constraints pass
- Disjointness constraints are satisfiable
- DSL compiler rejects invalid input

**Tests:**
```python
# tests/dsl/test_type_checker.py
def test_rejects_undeclared_predicate():
    source = "@world(base)\nfoo(X) :- bar(X)."  # foo, bar not declared
    with pytest.raises(UndeclaredPredicateError):
        compile_hll(source)

def test_rejects_arity_mismatch():
    source = "@world(base)\nfood_type(X)."  # should be arity 2
    with pytest.raises(ArityMismatchError):
        compile_hll(source)

def test_rejects_missing_makor():
    source = "@world(base)\nforbidden(W, achiila, F, C) :- some_condition(F)."
    with pytest.raises(MissingMakorError):
        compile_hll(source)
```

### Phase 2 Validation (Reasoning + Worlds)

**Acceptance criteria:**
- Each world returns exactly one ruling OR explicit set of admissible rulings
- Every conclusion traceable to makor chain
- World inheritance is acyclic
- Override logic is deterministic

**Tests:**
```python
# tests/engine/test_worlds.py
def test_world_dag_no_cycles():
    engine = HsrsEngine()
    assert engine.verify_world_dag()

def test_machloket_detection_matches_derived_conclusions():
    engine = HsrsEngine()
    machloket = engine.find_machloket("fish_dairy", ["mechaber", "rema"])
    assert machloket == [("mechaber", "forbidden"), ("rema", "permitted")]

def test_explanation_has_complete_makor_chain():
    result = engine.query("forbidden(achiila, mixture_1)?", world="base")
    for step in result.derivation:
        assert step.makor is not None
```

### Phase 3 Validation (Corpus)

**Acceptance criteria:**
- All generated rules pass lint
- All rules have provenance metadata
- Random sample QA passes human review
- Integration tests against gold scenarios pass

**Tests:**
```yaml
# tests/integration/gold_scenarios/basar_bechalav.yaml
scenario: basic_basar_bechalav
description: "Meat and milk cooked together"
facts:
  - mixture(m1)
  - contains(m1, beef_1)
  - contains(m1, milk_1)
  - food_type(beef_1, beheima)
  - food_type(milk_1, chalav)
  - temperature(m1, roteiach)

expected:
  base:
    - forbidden(bishul, m1, ctx_normal)
    - forbidden(achiila, m1, ctx_normal)
    - forbidden(hanaah, m1, ctx_normal)
  mechaber:
    - forbidden(bishul, m1, ctx_normal)
  rema:
    - forbidden(bishul, m1, ctx_normal)
```

---

## 14. Implementation Phases

| Phase | Deliverable | Validation Gate |
|-------|-------------|-----------------|
| **1** | Schema + DSL compiler + predicate registry | All Phase 1 tests pass |
| **2** | Reasoning engine + multi-world + safek handling | All Phase 2 tests pass |
| **3** | Corpus processing (YD 87-92 pilot) | Human review + gold scenarios |
| **3b** | Expand to YD 69-111 | Continued review + regression |

### Technology Stack

| Component | Technology | Version |
|-----------|------------|---------|
| Orchestration | Python | 3.11+ |
| ASP Solver | clingo | 5.6+ |
| Preferences | asprin | latest |
| Explanation | xclingo2 | latest |
| DSL Parsing | Lark | latest |
| Local corpus | Sefaria-Export | latest dump |
| Interactive | Sefaria MCP | SSE endpoints |

---

## Appendix A: Glossary

| Term | Transliteration | Meaning |
|------|-----------------|---------|
| בשר | basar | meat |
| חלב | chalav | dairy/milk |
| פרווה | parve | neutral |
| איסור | issur | prohibition |
| מותר | mutar | permitted |
| ספק | safek | doubt/uncertainty |
| לכתחילה | lechatchila | ab initio (ideal) |
| בדיעבד | bediavad | post facto |
| דאורייתא | d'oraita | Torah-level |
| דרבנן | d'rabanan | Rabbinic-level |
| מחלוקת | machloket | dispute |
| פוסק | posek | halachic decisor |
| מקור | makor | source |
| ביטול | bitul | nullification |
| שיעור | shiur | measure |
| כלי | kli | vessel |
| בן יומו | ben yomo | within 24 hours |
| נותן טעם | noten ta'am | imparts flavor |
| תערובת | ta'arovet | mixture |

---

## Appendix B: Change Log

### v1.1 (2026-01-15)

Changes from v1.0 based on design review:

1. **Revised scope claim** - No longer claims "entire corpus"; bounded to YD kashrut prototype
2. **Removed DL layer** - Ontology is now pure ASP; eliminates OWA/CWA bridge problem
3. **Added explicit sort system** - Physical vs normative domains with enforced typing
4. **Added canonical predicate registry** - `base.yaml` with arity, sorts, CWA/OWA flags
5. **Added safek handling** - Explicit uncertainty propagation; no unsafe negation-as-failure
6. **Formalized world semantics** - DAG requirement, override conditions, diamond resolution
7. **Added policy parameters** - safek_policy, shiur_system, etc. beyond world selection
8. **Added asprin** - Preference framework for determinism when needed
9. **Revised Phase 3** - Human-in-the-loop mandatory; local data dump instead of API scraping
10. **Added provenance/licensing** - Tracked per rule with reviewer attribution
11. **Added validation plan** - Concrete test criteria for each phase
