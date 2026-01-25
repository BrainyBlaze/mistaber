# Predicate Registry Reference

This document provides the complete registry of predicates available for HLL encoding in the Mistaber system.

## Core Normative Predicates

### issur/3 - Prohibition

**Signature:** `issur(Action, Mixture, Level)`

**Purpose:** Encodes a prohibition on an action involving a mixture.

**Arguments:**
- `Action` - The prohibited action (constant)
  - `achiila` - eating
  - `bishul` - cooking
  - `hanaah` - deriving benefit
  - `achshevei` - treating as important
- `Mixture` - The mixture entity (variable M or constant)
- `Level` - The prohibition level (constant)
  - `d_oraita` - Biblical
  - `d_rabanan` - Rabbinic
  - `sakana` - Health danger
  - `minhag` - Custom-based

**Examples:**
```prolog
% Biblical prohibition on eating meat and milk
asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Rabbinic prohibition on cooking chicken with milk
asserts(base, issur(bishul, M, d_rabanan)) :-
    is_of_chalav_mixture(M).
```

### heter/2 - Permission

**Signature:** `heter(Action, Mixture)`

**Purpose:** Encodes a permission for an action involving a mixture.

**Arguments:**
- `Action` - The permitted action (same constants as issur)
- `Mixture` - The mixture entity

**Examples:**
```prolog
% Fish with dairy is permitted for Ashkenazim
asserts(rema, heter(achiila, M)) :-
    is_dag_chalav_mixture(M).

% After nullification, eating is permitted
asserts(base, heter(achiila, M)) :-
    is_basar_chalav_mixture(M),
    batel_b_shishim(M).
```

### chiyuv/3 - Obligation

**Signature:** `chiyuv(Action, Subject, Level)`

**Purpose:** Encodes an obligation to perform an action.

**Arguments:**
- `Action` - The required action
- `Subject` - Who/what must do the action
- `Level` - Obligation level (d_oraita, d_rabanan, minhag)

**Examples:**
```prolog
% Obligation to separate meat and dairy dishes
asserts(base, chiyuv(hafrada, kelim, d_rabanan)) :-
    kelim_used_for_basar(K1),
    kelim_used_for_chalav(K2).
```

### sakana/1 - Health Danger

**Signature:** `sakana(Mixture)`

**Purpose:** Marks a mixture as presenting health danger (sakana).

**Arguments:**
- `Mixture` - The dangerous mixture

**Examples:**
```prolog
% Mechaber holds fish + dairy is dangerous
asserts(mechaber, sakana(M)) :-
    is_dag_chalav_mixture(M).
```

### no_sakana/1 - No Health Danger

**Signature:** `no_sakana(Mixture)`

**Purpose:** Explicitly marks a mixture as NOT presenting health danger.

**Arguments:**
- `Mixture` - The mixture

**Examples:**
```prolog
% Rema holds fish + dairy is not dangerous
asserts(rema, no_sakana(M)) :-
    is_dag_chalav_mixture(M).
```

---

## Definitional Predicates

### is_X/1 - Category Membership

**Pattern:** `is_{category}(Entity)`

**Purpose:** Defines category membership for entities.

**Registered Categories:**
- `is_beheima(X)` - domestic mammal (cow, sheep, goat)
- `is_chaya(X)` - wild mammal (deer, gazelle)
- `is_of(X)` - fowl
- `is_dag(X)` - fish
- `is_chalav(X)` - dairy product
- `is_basar(X)` - meat
- `is_treifa(X)` - non-kosher animal
- `is_neveila(X)` - improperly slaughtered
- `is_kosher(X)` - kosher item

**Examples:**
```prolog
% Define beef as beheima
is_beheima(beef).

% Define salmon as dag
is_dag(salmon).
```

### food/1 - Food Entity

**Signature:** `food(Entity)`

**Purpose:** Declares an entity as a food item.

**Examples:**
```prolog
food(beef).
food(milk).
food(salmon).
```

### food_type/2 - Food Type Classification

**Signature:** `food_type(Food, Type)`

**Purpose:** Associates a food with its type category.

**Types:**
- `beheima` - domestic mammal
- `of` - fowl
- `dag` - fish
- `chalav` - dairy
- `parve` - neutral

**Examples:**
```prolog
food_type(beef, beheima).
food_type(chicken, of).
food_type(salmon, dag).
food_type(milk, chalav).
food_type(egg, parve).
```

---

## Mixture Predicates

### mixture/1 - Mixture Entity

**Signature:** `mixture(M)`

**Purpose:** Declares an entity as a mixture.

**Examples:**
```prolog
mixture(m1).
```

### contains/2 - Mixture Contents

**Signature:** `contains(Mixture, Food)`

**Purpose:** Associates a mixture with its food contents.

**Examples:**
```prolog
contains(m1, beef).
contains(m1, milk).
```

### is_beheima_chalav_mixture/1 - Meat-Dairy Mixture

**Signature:** `is_beheima_chalav_mixture(M)`

**Purpose:** Identifies a mixture as containing beheima meat and dairy.

**Definition:**
```prolog
is_beheima_chalav_mixture(M) :-
    mixture(M),
    contains(M, F1), food_type(F1, beheima),
    contains(M, F2), food_type(F2, chalav).
```

### is_of_chalav_mixture/1 - Fowl-Dairy Mixture

**Signature:** `is_of_chalav_mixture(M)`

**Purpose:** Identifies a mixture as containing fowl and dairy.

**Definition:**
```prolog
is_of_chalav_mixture(M) :-
    mixture(M),
    contains(M, F1), food_type(F1, of),
    contains(M, F2), food_type(F2, chalav).
```

### is_dag_chalav_mixture/1 - Fish-Dairy Mixture

**Signature:** `is_dag_chalav_mixture(M)`

**Purpose:** Identifies a mixture as containing fish and dairy.

**Definition:**
```prolog
is_dag_chalav_mixture(M) :-
    mixture(M),
    contains(M, F1), food_type(F1, dag),
    contains(M, F2), food_type(F2, chalav).
```

---

## Nullification Predicates

### batel_b_shishim/1 - Nullified in Sixty

**Signature:** `batel_b_shishim(M)`

**Purpose:** Indicates a mixture component is nullified by 60:1 ratio.

**Usage:**
```prolog
asserts(base, heter(achiila, M)) :-
    is_basar_chalav_mixture(M),
    batel_b_shishim(M).
```

### batel_b_rov/1 - Nullified by Majority

**Signature:** `batel_b_rov(M)`

**Purpose:** Indicates a component is nullified by simple majority.

### lo_batel/1 - Not Nullified

**Signature:** `lo_batel(M)`

**Purpose:** Indicates a component cannot be nullified (davar sheyesh lo matirin, etc.).

---

## Context Predicates

### context/1 - Situational Context

**Signature:** `context(Situation)`

**Purpose:** Specifies the situational context for a ruling.

**Situations:**
- `lechatchila` - ideally, ab initio
- `bedieved` - after the fact
- `hefsed_meruba` - significant financial loss
- `shaat_hadchak` - pressing circumstances
- `tzorech_gadol` - great need
- `choleh` - illness

**Usage:**
```prolog
% Stricter ruling for lechatchila
asserts(base, issur(achiila, M, d_rabanan)) :-
    condition(M),
    context(lechatchila).

% More lenient for bedieved
asserts(base, heter(achiila, M)) :-
    condition(M),
    context(bedieved),
    mitigating_factor(M).
```

---

## Safek (Doubt) Predicates

### safek/2 - Doubt Status

**Signature:** `safek(Query, Type)`

**Purpose:** Marks a query result as doubtful.

**Types:**
- `d_oraita` - doubt in Biblical matter
- `d_rabanan` - doubt in Rabbinic matter
- `metzius` - factual doubt

### safek_resolution/3 - Doubt Resolution

**Signature:** `safek_resolution(World, Query, Resolution)`

**Purpose:** Specifies how doubt is resolved.

**Resolutions:**
- `chumra` - stringent (safek d'oraita l'chumra)
- `kula` - lenient (safek d'rabanan l'kula)

---

## Metadata Predicates

### rule/1 - Rule Declaration

**Signature:** `rule(RuleId)`

**Purpose:** Declares a rule identifier.

**Naming Convention:** `r_{topic}_{specific}` (topic-based, NOT siman-seif)

The actual Mistaber codebase uses topic-based naming:
- `r_bb_*` - basar bechalav (meat and milk) rules
- `r_dag_*` - fish-related rules
- `r_rema_*` - Rema-specific rules (authority prefix for disputes)
- `r_yo_*` - Yalkut Yosef rules

**Examples:**
```prolog
rule(r_bb_beheima_achiila).    % basar bechalav - beheima eating
rule(r_bb_beheima_bishul).     % basar bechalav - beheima cooking
rule(r_dag_no_bb).             % fish has no BB issur
rule(r_rema_dag_chalav_mutar). % Rema's fish-dairy permission
```

### makor/2 - Source Citation

**Signature:** `makor(RuleId, Source)`

**Purpose:** Links a rule to its source.

**Source Formats:**
- `sa("yd:87:1")` - Shulchan Aruch
- `rema("yd:87:1")` - Rema gloss
- `shach("yd:87:1")` - Shach
- `taz("yd:87:1")` - Taz
- `tur("yd:87")` - Tur
- `rambam("maachalot:9:1")` - Rambam
- `gemara("chullin:104b")` - Gemara
- `mishnah("chullin:8:1")` - Mishnah
- `torah("shemot:23:19")` - Torah

**Examples:**
```prolog
makor(r_bb_beheima_achiila, sa("yd:87:1")).
makor(r_bb_beheima_achiila, torah("shemot:23:19")).
```

### madrega/2 - Normative Level

**Signature:** `madrega(RuleId, Level)`

**Purpose:** Specifies the normative level of a rule.

**Levels:**
- `d_oraita` - Biblical obligation
- `d_rabanan` - Rabbinic obligation
- `minhag` - Custom
- `chumra` - Stringency

**Examples:**
```prolog
madrega(r_bb_beheima_achiila, d_oraita).
madrega(r_bb_dag_sakana, chumra).
```

### scope/2 - World Scope

**Signature:** `scope(RuleId, World)`

**Purpose:** Specifies the world scope of a rule.

**Worlds:**
- `base` - universal (all authorities)
- `mechaber` - Sefardi (Beit Yosef)
- `rema` - Ashkenazi
- `gra` - Vilna Gaon
- `sefardi_yo` - Yalkut Yosef
- `ashk_mb` - Mishnah Berurah
- `ashk_ah` - Aruch HaShulchan

**Examples:**
```prolog
scope(r_bb_beheima_achiila, base).
scope(r_bb_dag_sakana, mechaber).
```

---

## World Predicates

### world/1 - World Declaration

**Signature:** `world(W)`

**Purpose:** Declares a world in the Kripke structure.

### accessible/2 - World Accessibility

**Signature:** `accessible(Parent, Child)`

**Purpose:** Defines world inheritance hierarchy.

**Default Hierarchy:**
```prolog
accessible(base, mechaber).
accessible(base, rema).
accessible(base, gra).
accessible(mechaber, sefardi_yo).
accessible(rema, ashk_mb).
accessible(rema, ashk_ah).
accessible(gra, ashk_ah).
```

### asserts/2 - World Assertion

**Signature:** `asserts(World, Atom)`

**Purpose:** Asserts an atom in a specific world.

### holds/2 - Derived Holding

**Signature:** `holds(Atom, World)`

**Purpose:** Indicates an atom holds in a world (considering inheritance).

### override/3 - Override Mechanism

**Signature:** `override(World, OldAtom, NewAtom)`

**Purpose:** Overrides an inherited assertion in a world.

**Examples:**
```prolog
% Rema overrides Mechaber's sakana
override(rema, sakana(M), no_sakana) :-
    is_dag_chalav_mixture(M).
```

---

## Machloket Predicates

### machloket/4 - Dispute Marker

**Signature:** `machloket(Topic, AuthorityA, AuthorityB, Context)`

**Purpose:** Marks a dispute between authorities.

**Arguments:**
- `Topic` - The topic of dispute (atom)
- `AuthorityA` - First authority (world)
- `AuthorityB` - Second authority (world)
- `Context` - The context entity (variable)

**Examples:**
```prolog
machloket(dag_chalav, mechaber, rema, M) :-
    is_dag_chalav_mixture(M).
```

---

## Validation Predicates

For testing and validation:

### test_setup/1 - Test Scenario Setup

**Signature:** `test_setup(ScenarioId)`

### expected/3 - Expected Result

**Signature:** `expected(ScenarioId, World, Atom)`

### actual/3 - Actual Result

**Signature:** `actual(ScenarioId, World, Atom)`

---

## Predicate Arity Quick Reference

| Predicate | Arity | Category |
|-----------|-------|----------|
| issur | 3 | Normative |
| heter | 2 | Normative |
| chiyuv | 3 | Normative |
| sakana | 1 | Normative |
| no_sakana | 1 | Normative |
| food | 1 | Definitional |
| food_type | 2 | Definitional |
| mixture | 1 | Definitional |
| contains | 2 | Definitional |
| is_* | 1 | Definitional |
| batel_b_shishim | 1 | Nullification |
| batel_b_rov | 1 | Nullification |
| lo_batel | 1 | Nullification |
| context | 1 | Context |
| safek | 2 | Doubt |
| safek_resolution | 3 | Doubt |
| rule | 1 | Metadata |
| makor | 2 | Metadata |
| madrega | 2 | Metadata |
| scope | 2 | Metadata |
| world | 1 | World |
| accessible | 2 | World |
| asserts | 2 | World |
| holds | 2 | World |
| override | 3 | World |
| machloket | 4 | Machloket |

---

## Adding New Predicates

To add a new predicate:

1. Define in `mistaber/ontology/schema/sorts.lp`:
   ```prolog
   % New predicate: taam/2 (taste absorption)
   #sort taam_level = {kalush, dak, bari}.
   ```

2. Document in this registry with:
   - Signature
   - Purpose
   - Arguments
   - Examples

3. Update validation scripts to recognize the predicate.

4. Create encoding patterns in `encoding-patterns.md`.
