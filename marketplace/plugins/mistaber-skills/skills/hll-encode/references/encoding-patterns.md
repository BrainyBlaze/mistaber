# HLL Encoding Patterns

Common patterns for encoding halachic concepts into Mistaber's ASP representation.

## Basic Encoding Patterns

### Pattern 1: Simple Prohibition (Issur)

For straightforward prohibitions without conditions.

**Halachic Statement:**
> "It is forbidden to eat meat and milk together"

**Encoding:**
```prolog
% Rule metadata
rule(r_bb_achiila).
makor(r_bb_achiila, sa("yd:87:1")).
madrega(r_bb_achiila, d_oraita).
scope(r_bb_achiila, base).

% Rule
asserts(base, issur(achiila, M, d_oraita)) :-
    is_basar_chalav_mixture(M).
```

### Pattern 2: Permission (Heter)

For explicit permissions.

**Halachic Statement:**
> "Fish with dairy is permitted"

**Encoding:**
```prolog
rule(r_dag_chalav_heter).
makor(r_dag_chalav_heter, rema("yd:87:3")).
scope(r_dag_chalav_heter, rema).

asserts(rema, heter(achiila, M)) :-
    is_dag_chalav_mixture(M).
```

### Pattern 3: Graduated Prohibition Levels

When different categories have different prohibition levels.

**Halachic Statement:**
> "Beheima + milk is d'oraita; of + milk is d'rabanan"

**Encoding:**
```prolog
% D'oraita for beheima
rule(r_beheima_doraita).
makor(r_beheima_doraita, sa("yd:87:1")).
madrega(r_beheima_doraita, d_oraita).

asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% D'rabanan for of (poultry)
rule(r_of_drabanan).
makor(r_of_drabanan, sa("yd:87:3")).
madrega(r_of_drabanan, d_rabanan).

asserts(base, issur(achiila, M, d_rabanan)) :-
    is_of_chalav_mixture(M).
```

### Pattern 4: Multiple Prohibition Types

When a single source creates multiple prohibitions.

**Halachic Statement:**
> "Forbidden to cook, eat, and derive benefit"

**Encoding using directives (recommended):**
```prolog
@world(base)

@rule(r_bb_bishul)
@makor([sa("yd:87:1")])
@madrega(d_oraita)
asserts(base, issur(bishul, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

@rule(r_bb_achiila)
@makor([sa("yd:87:1")])
@madrega(d_oraita)
asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

@rule(r_bb_hanaah)
@makor([sa("yd:87:1")])
@madrega(d_oraita)
asserts(base, issur(hanaah, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).
```

**Equivalent using raw ASP predicates:**
```prolog
rule(r_bb_bishul).
rule(r_bb_achiila).
rule(r_bb_hanaah).

makor(r_bb_bishul, sa("yd:87:1")).
makor(r_bb_achiila, sa("yd:87:1")).
makor(r_bb_hanaah, sa("yd:87:1")).

madrega(r_bb_bishul, d_oraita).
madrega(r_bb_achiila, d_oraita).
madrega(r_bb_hanaah, d_oraita).

asserts(base, issur(bishul, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

asserts(base, issur(hanaah, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).
```

## Conditional Patterns

### Pattern 5: IF Condition

When a ruling applies under specific conditions.

**Halachic Statement:**
> "If cooked together, forbidden; if merely placed together cold, only d'rabanan"

**Encoding:**
```prolog
% Hot cooking - full prohibition
asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M),
    cooking_method(M, hot).

% Cold mixing - lighter prohibition
asserts(base, issur(achiila, M, d_rabanan)) :-
    is_beheima_chalav_mixture(M),
    cooking_method(M, cold).
```

### Pattern 6: UNLESS Exception

When a general rule has exceptions.

**Halachic Statement:**
> "Forbidden unless nullified in 60:1"

**Encoding:**
```prolog
asserts(base, issur(achiila, M, Level)) :-
    is_basar_chalav_mixture(M),
    basar_chalav_madrega(M, Level),
    not batel_b_shishim(M).

% Nullification rule
batel_b_shishim(M) :-
    mixture(M),
    ratio(M, issur, heter, Ratio),
    Ratio >= 60.
```

### Pattern 7: Lechatchila/Bedieved

Context-dependent rulings.

**Halachic Statement:**
> "Lechatchila forbidden; bedieved if already mixed, one may eat"

**Encoding:**
```prolog
% Lechatchila - strict
asserts(W, issur(achiila, M, Level)) :-
    condition(M),
    not context_bedieved.

% Bedieved - lenient
asserts(W, heter(achiila, M)) :-
    condition(M),
    context_bedieved,
    not intentional_violation.
```

### Pattern 8: Hefsed Merubeh (Great Loss)

Leniency in case of significant financial loss.

**Halachic Statement:**
> "If there would be great loss, one may rely on lenient opinion"

**Encoding:**
```prolog
% Normal case - strict
asserts(W, issur(achiila, M, Level)) :-
    condition(M),
    not hefsed_merubeh.

% Great loss - lenient
asserts(W, heter(achiila, M)) :-
    condition(M),
    hefsed_merubeh,
    exists_lenient_opinion(topic).
```

## Machloket Patterns

### Pattern 9: Simple Two-Way Dispute

Basic disagreement between two authorities.

**Halachic Statement:**
> "Mechaber forbids; Rema permits"

**Encoding:**
```prolog
% Mechaber position
rule(r_mechaber_issur).
makor(r_mechaber_issur, sa("yd:87:3")).
scope(r_mechaber_issur, mechaber).

asserts(mechaber, issur(achiila, M, sakana)) :-
    is_dag_chalav_mixture(M).

% Rema position
rule(r_rema_heter).
makor(r_rema_heter, rema("yd:87:3")).
scope(r_rema_heter, rema).

asserts(rema, heter(achiila, M)) :-
    is_dag_chalav_mixture(M).

% Machloket marker
machloket(dag_chalav, mechaber, rema, M) :-
    is_dag_chalav_mixture(M).
```

### Pattern 10: Three-Way Dispute

When multiple distinct positions exist.

**Encoding:**
```prolog
% Position A
asserts(authority_a, position_a(M)) :- condition(M).

% Position B
asserts(authority_b, position_b(M)) :- condition(M).

% Position C
asserts(authority_c, position_c(M)) :- condition(M).

% Multiple machloket markers
machloket(topic, authority_a, authority_b, M) :- condition(M).
machloket(topic, authority_a, authority_c, M) :- condition(M).
machloket(topic, authority_b, authority_c, M) :- condition(M).
```

### Pattern 11: Override Inheritance

When child world disagrees with parent.

**Halachic Statement:**
> "Rema (Ashkenazi) disagrees with Mechaber (Sefardi)"

**Encoding:**
```prolog
% Base/Mechaber asserts something
asserts(mechaber, sakana(M)) :-
    is_dag_chalav_mixture(M).

% Rema overrides
override(rema, sakana(M), no_sakana) :-
    is_dag_chalav_mixture(M).

% Rema explicitly asserts opposite
asserts(rema, no_sakana(M)) :-
    is_dag_chalav_mixture(M).
```

## World Inheritance Patterns

### Pattern 12: Tier 3 Follows Parent

Modern authority follows earlier authority.

**Halachic Statement:**
> "Yalkut Yosef follows Mechaber on dag sakana"

**Encoding:**
```prolog
% sefardi_yo inherits from mechaber via accessible/2
% No need to repeat rules - inheritance handles it

% But if YY adds something:
rule(r_yo_dag_chumra).
makor(r_yo_dag_chumra, yalkut_yosef("yd:87:3")).
scope(r_yo_dag_chumra, sefardi_yo).

asserts(sefardi_yo, chumra(dag_chalav)) :-
    is_dag_chalav_mixture(M).
```

### Pattern 13: Interpretation Layer

Commentary modifies base rule without creating new world.

**Halachic Statement:**
> "Shach qualifies: bedieved permitted with combination of factors"

**Encoding:**
```prolog
% Interpretation doesn't create new world
% It qualifies existing rule for specific contexts

interpretation(shach, mechaber, r_bb_achiila, context(bedieved), heter) :-
    sfek_sfeika,
    hefsed_merubeh.
```

## Definitional Patterns

### Pattern 14: Category Definition

Defining what belongs to a category.

**Encoding:**
```prolog
% Vocabulary registration — REQUIRED for all new types and predicates
@sort(basar_category, classification, "Types of basar for halachic classification")
@enum(basar_category, [beheima, chaya, of, dag])
@declare(basar_type, [basar_category], hebrew="סוג_בשר", english="Meat type classification", cwa=true)
@declare(is_basar_type, [basar_category], hebrew="האם_סוג_בשר", english="Validates meat type", cwa=true, derived=true)
@declare(food_is_basar, [food, basar_category], hebrew="מאכל_בשר", english="Food has basar type", cwa=true, derived=true)

% Basar types
basar_type(beheima).
basar_type(chaya).
basar_type(of).
basar_type(dag).

% Is-a relationship
is_basar_type(T) :- basar_type(T).

% Food has basar type
food_is_basar(F, Type) :-
    food(F),
    food_type(F, Type),
    is_basar_type(Type).
```

### Pattern 15: Mixture Detection

Detecting when a mixture contains relevant components.

**Encoding:**
```prolog
% Vocabulary registration — REQUIRED for derived helper predicates
@declare(mixture_has_basar, [mixture, basar_category], hebrew="תערובת_בשר", english="Mixture contains meat of type", cwa=true, derived=true)
@declare(mixture_has_chalav, [mixture], hebrew="תערובת_חלב", english="Mixture contains dairy", cwa=true, derived=true)
@declare(mixture_has_any_basar, [mixture], hebrew="תערובת_כל_בשר", english="Mixture contains any meat", cwa=true, derived=true)

% Mixture contains basar
mixture_has_basar(M, BType) :-
    mixture(M),
    contains(M, F),
    food(F),
    food_type(F, BType),
    is_basar_type(BType).

% Mixture contains chalav
mixture_has_chalav(M) :-
    mixture(M),
    contains(M, F),
    food(F),
    food_type(F, chalav).

% Combined detection
is_basar_chalav_mixture(M) :-
    mixture_has_basar(M, _),
    mixture_has_chalav(M).
```

### Pattern 16: Specific Mixture Types

Identifying specific mixture categories.

**Encoding:**
```prolog
% Vocabulary registration — REQUIRED for specific mixture type predicates
@declare(is_beheima_chalav_mixture, [mixture], hebrew="תערובת_בהמה_חלב", english="Beheima-dairy mixture (d'oraita)", cwa=true, derived=true)
@declare(is_of_chalav_mixture, [mixture], hebrew="תערובת_עוף_חלב", english="Poultry-dairy mixture (d'rabanan)", cwa=true, derived=true)
@declare(is_dag_chalav_mixture, [mixture], hebrew="תערובת_דג_חלב", english="Fish-dairy mixture (machloket)", cwa=true, derived=true)

% Beheima + chalav (d'oraita)
is_beheima_chalav_mixture(M) :-
    mixture_has_basar(M, beheima),
    mixture_has_chalav(M).

% Of + chalav (d'rabanan)
is_of_chalav_mixture(M) :-
    mixture_has_basar(M, of),
    mixture_has_chalav(M).

% Dag + chalav (machloket)
is_dag_chalav_mixture(M) :-
    mixture_has_basar(M, dag),
    mixture_has_chalav(M).
```

## Safek Patterns

### Pattern 17: Safek D'oraita L'chumra

Doubt in biblical matter resolved stringently.

**Encoding:**
```prolog
% If there's doubt AND the madrega is d'oraita
% Default to stringent ruling
safek_result(W, Query, chumra) :-
    safek(Query),
    query_madrega(Query, d_oraita).

% Apply chumra
asserts(W, issur(A, M, safek_doraita)) :-
    safek_on(A, M),
    underlying_madrega(A, M, d_oraita).
```

### Pattern 18: Safek D'rabanan L'kula

Doubt in rabbinic matter resolved leniently.

**Encoding:**
```prolog
% If there's doubt AND the madrega is d'rabanan
% Default to lenient ruling
safek_result(W, Query, kula) :-
    safek(Query),
    query_madrega(Query, d_rabanan).

% Apply kula
asserts(W, heter(A, M)) :-
    safek_on(A, M),
    underlying_madrega(A, M, d_rabanan).
```

## Quantity Patterns

### Pattern 19: Shiur (Minimum Quantity)

Rules involving minimum quantities.

**Encoding:**
```prolog
% k'zayit requirement
requires_shiur(achiila, k_zayit).

% Violation requires shiur
asserts(W, issur(achiila, M, Level)) :-
    is_basar_chalav_mixture(M),
    amount_eaten(M, Amount),
    Amount >= shiur_value(k_zayit).
```

### Pattern 20: Bitul Ratios

Nullification based on quantity ratios.

**Encoding:**
```prolog
% Standard bitul: 60:1
batel_b_shishim(M) :-
    mixture(M),
    issur_amount(M, Issur),
    heter_amount(M, Heter),
    Heter >= Issur * 60.

% Exception: min b'mino requires more
batel_min_b_mino(M) :-
    mixture(M),
    same_type_mixture(M),
    issur_amount(M, Issur),
    heter_amount(M, Heter),
    Heter >= Issur * 60,
    cannot_taste_issur(M).
```

## Temporal Patterns

### Pattern 21: Waiting Periods

Rules involving time requirements.

**Encoding:**
```prolog
% Waiting time after meat
wait_required(meat_to_dairy, 6).  % hours

% Check if waiting complete
waiting_complete(Person, meat_to_dairy) :-
    last_ate_meat(Person, Time),
    current_time(Now),
    wait_required(meat_to_dairy, Hours),
    Now - Time >= Hours.
```

### Pattern 22: Time-Bound Rules

Rules that apply at specific times.

**Encoding:**
```prolog
% Applies only on Shabbat
asserts(W, special_rule(X)) :-
    condition(X),
    is_shabbat.

% Applies during Pesach
asserts(W, pesach_rule(X)) :-
    condition(X),
    is_pesach.
```

## Anti-Patterns (What NOT to Do)

### Anti-Pattern 1: Unsafe Variables

```prolog
% WRONG - X is not grounded
asserts(base, issur(achiila, X, d_oraita)).

% CORRECT
asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).
```

### Anti-Pattern 2: Missing Makor

```prolog
% WRONG - no source attribution
asserts(mechaber, sakana(M)) :-
    is_dag_chalav_mixture(M).

% CORRECT
rule(r_bb_dag_sakana).
makor(r_bb_dag_sakana, sa("yd:87:3")).
scope(r_bb_dag_sakana, mechaber).

asserts(mechaber, sakana(M)) :-
    is_dag_chalav_mixture(M).
```

### Anti-Pattern 3: Circular Negation

```prolog
% WRONG - circular dependency
a :- not b.
b :- not a.

% This causes unstable models
```

### Anti-Pattern 4: Hardcoded Values

```prolog
% WRONG - hardcoded world
asserts(mechaber, X) :- asserts(base, X).

% CORRECT - use inheritance
% (Handled by Kripke rules)
```

### Anti-Pattern 5: Duplicate Rules

```prolog
% WRONG - same rule in multiple worlds
asserts(mechaber, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).
asserts(rema, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% CORRECT - use base world for shared rules
asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).
```

## Directive Usage Summary

Every encoding pattern should include the appropriate HLL directives. Use this table to determine which directives are required for each pattern category:

| Pattern Category | Required Directives |
|-----------------|-------------------|
| Normative assertions (1-6) | `@rule` + `@makor` + `@madrega` (block-scoped), `@world` (file-level) |
| World-specific (7-10) | `@world_def`, `@endorses`/`@interprets`/`@interpretation` |
| Override/machloket (11-13) | `@rule` + `@makor`, `@encoding_note` |
| Definitional (14) | `@sort`, `@enum`, `@declare` |
| Derived helpers (15-16) | `@declare` with `derived=true` |
| Constraints (17-18) | `@constraint` |
| All corpus files | `@encoding_note` (at least one per file) |
| All test scenarios | `@show` |

**Note:** `@rule`, `@makor`, and `@madrega` are block-scoped — each `@rule` opens a new block. Multiple blocks per file are supported. Alternatively, raw ASP predicates (`rule()`, `makor()`, `madrega()`, `scope()`) can be used directly.

**Key principle:** If you define a new predicate, it MUST have a `@declare` directive. Without it, the predicate won't appear in `base.yaml`, `meta.lp`, or the dashboard ontology graph.
