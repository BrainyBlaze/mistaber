# HLL (Halachic Logic Language) Syntax Reference

Complete syntax reference for Mistaber's domain-specific language.

## Grammar Overview

HLL extends Answer Set Programming (ASP) with halacha-specific directives.

```
program     := (directive | rule | fact)*
directive   := world_directive | rule_directive | makor_directive | madrega_directive
rule        := head ":-" body "."
fact        := head "."
```

## Directives

### @world Directive

Specifies the target world for subsequent rules.

**Syntax:**
```
@world(world_name)
```

**Valid Worlds:**
- `base` - Universal Shulchan Aruch
- `mechaber` - Sefardi (R' Yosef Karo)
- `rema` - Ashkenazi (R' Moshe Isserles)
- `gra` - Vilna Gaon
- `sefardi_yo` - Yalkut Yosef
- `ashk_mb` - Mishnah Berurah tradition
- `ashk_ah` - Aruch HaShulchan

**Example:**
```prolog
@world(mechaber)
% Subsequent rules apply to mechaber world
asserts(mechaber, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).
```

### @rule Directive

Declares a unique rule identifier for source tracking.

**Syntax:**
```
@rule(rule_id)
```

**Rule ID Convention (Topic-based naming):**
```
r_{topic}_{specific}
```

Common prefixes:
- `r_bb_*` - basar bechalav (meat and milk)
- `r_dag_*` - fish-related
- `r_rema_*` - Rema-specific (authority prefix for disputes)

**Examples:**
```prolog
@rule(r_bb_beheima_achiila)
@rule(r_bb_dag_sakana)
@rule(r_bitul_shishim)
```

### @makor Directive

Attaches source citations to a rule.

**Syntax:**
```
@makor([source1, source2, ...])
```

**Source Types:**
```prolog
sa("yd:87:1")           % Shulchan Aruch
rema("yd:87:1")         % Rema gloss
tur("yd:87")            % Arba'ah Turim
rambam("maachalot:9:1") % Mishneh Torah
rif("chullin:38a")      % Rif
rosh("chullin:8:1")     % Rosh
gemara("chullin:104b")  % Talmud Bavli
yerushalmi("...")       % Talmud Yerushalmi
mishnah("chullin:8:1")  % Mishnah
tosefta("...")          % Tosefta
torah("shemot:23:19")   % Chumash
shach("yd:87:1")        % Siftei Kohen
taz("yd:87:1")          % Turei Zahav
beit_yosef("yd:87")     % Beit Yosef
pri_megadim("...")      % Pri Megadim
aruch_hashulchan("...") % Aruch HaShulchan
yalkut_yosef("...")     % Yalkut Yosef
```

**Example:**
```prolog
@makor([sa("yd:87:1"), torah("shemot:23:19"), gemara("chullin:104b")])
```

### @madrega Directive

Specifies the normative level of a rule.

**Syntax:**
```
@madrega(level)
```

**Valid Levels (strongest to weakest):**
```prolog
d_oraita    % Torah-level (Biblical)
d_rabanan   % Rabbinic-level
minhag      % Custom/tradition
chumra      % Stringency (optional)
```

**Example:**
```prolog
@madrega(d_oraita)
```

## Core ASP Syntax

### Facts

Ground atoms that are unconditionally true.

**Syntax:**
```prolog
predicate(arg1, arg2, ...).
```

**Examples:**
```prolog
world(base).
food_category(basar).
madrega_type(d_oraita).
```

### Rules

Conditional relationships with head and body.

**Syntax:**
```prolog
head :- body_literal1, body_literal2, ....
```

**Examples:**
```prolog
% Simple rule
mixture_has_basar(M) :- mixture(M), contains(M, F), food_type(F, basar).

% Rule with multiple conditions
asserts(W, issur(achiila, M, Level)) :-
    is_beheima_chalav_mixture(M),
    basar_chalav_madrega(M, Level),
    world(W).
```

### Variables

Uppercase identifiers that match any term.

**Convention:**
- `M` - Mixture
- `F` - Food
- `W` - World
- `A` - Action
- `L` or `Level` - Madrega level
- `R` - Rule
- `X`, `Y`, `Z` - Generic

**Examples:**
```prolog
asserts(W, issur(A, M, L)) :-
    condition(M, A, L),
    world(W).
```

### Constants

Lowercase identifiers or quoted strings.

**Examples:**
```prolog
% Lowercase constants
achiila, bishul, hanaah
beheima, chalav, dag
d_oraita, d_rabanan

% Quoted strings (for references)
sa("yd:87:1")
torah("shemot:23:19")
```

### Negation as Failure (NAF)

Use `not` for default negation.

**Syntax:**
```prolog
not atom
```

**Examples:**
```prolog
% Permitted unless forbidden
asserts(W, heter(achiila, M)) :-
    mixture(M),
    not asserts(W, issur(achiila, M, _)).

% Rule with exception
asserts(W, issur(achiila, M, L)) :-
    is_basar_chalav_mixture(M),
    basar_chalav_madrega(M, L),
    not batel_b_shishim(M).
```

**WARNING:** NAF creates non-monotonic reasoning. Be careful with:
- Circular negation (can cause UNSAT)
- Stratification (ensure no positive/negative cycles)

### Comments

Use `%` for line comments.

```prolog
% This is a comment
rule(r_id). % Inline comment

% Multi-line comment block
% explaining the rule below
asserts(W, issur(A, M, L)) :- condition(M).
```

## Mistaber-Specific Predicates

### World Predicates

```prolog
world(W)                    % W is a world
accessible(W1, W2)          % W1 can access W2 (inheritance)
actual_world(W)             % W is the current query world
```

### Assertion Predicates

```prolog
asserts(W, Proposition)     % World W asserts Proposition
holds(Proposition, W)       % Proposition holds in W (computed)
```

### Override Predicates

```prolog
override(W, OldProp, NewProp)  % W overrides OldProp with NewProp
overridden(Prop, W)            % Prop is overridden in W
```

### Normative Predicates

```prolog
issur(Action, Mixture, Level)  % Prohibition
heter(Action, Mixture)         % Permission
chiyuv(Action, Mixture, Level) % Obligation
sakana(Mixture)                % Health danger
```

### Source Predicates

```prolog
rule(RuleId)                   % Declare rule
makor(RuleId, Source)          % Source citation
madrega(RuleId, Level)         % Normative level
scope(RuleId, World)           % Rule scope
```

### Machloket Predicates

```prolog
machloket(Topic, Authority1, Authority2, Entity)
% Records dispute between authorities about Entity
```

### Interpretation Predicates

```prolog
interpretation(Commentator, BaseWorld, RuleId, Context, Modification)
% Commentary interpretation of a rule
```

## File Structure

### Standard File Header

For world-specific rule files (`worlds/*.lp`):

```prolog
% mistaber/ontology/worlds/mechaber.lp
% Mechaber (Sefardi) World - World-specific rules
%
% Encoded: YYYY-MM-DD
% Reviewer: [Name]
%
% Summary: World-specific rules for Mechaber tradition

% === Include Dependencies ===
#include "../corpus/yd_87/base.lp".
#include "../schema/sorts.lp".

% === Rule Declarations ===
% [rule/makor/madrega facts using topic-based naming]

% === Rules ===
% [asserts rules for this specific world]

% === Show Directives ===
#show asserts/2.
#show holds/2.
```

For shared definition files (`corpus/yd_{siman}/base.lp`):

```prolog
% mistaber/ontology/corpus/yd_87/base.lp
% Yoreh Deah Siman 87: Basar Bechalav - Shared Definitions
%
% Summary: Shared definitions and base world rules for YD 87

% === Shared Definitions ===
% [mixture classifications, food types, etc.]

% === Base World Rules (Universal) ===
% [rules that apply across all worlds]
```

### Include Directives

```prolog
#include "relative/path/file.lp".
```

**Standard includes:**
```prolog
#include "../../schema/sorts.lp".      % Sort definitions
#include "../../base/madrega.lp".      % Madrega rules
#include "base.lp".                    % Siman base file
```

### Show Directives

Control output visibility:

```prolog
#show predicate/arity.        % Show this predicate
#show predicate(X, Y) : condition.  % Conditional show
```

**Standard shows:**
```prolog
#show world/1.
#show accessible/2.
#show asserts/2.
#show holds/2.
#show override/3.
#show machloket/4.
#show rule/1.
#show makor/2.
#show madrega/2.
```

## Common Patterns

### Pattern 1: Universal Rule (Base World)

```prolog
% Rule metadata (topic-based naming: r_bb_* for basar bechalav)
rule(r_bb_beheima_achiila).
makor(r_bb_beheima_achiila, sa("yd:87:1")).
madrega(r_bb_beheima_achiila, d_oraita).
scope(r_bb_beheima_achiila, base).

% Rule - applies to all worlds via inheritance
asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).
```

### Pattern 2: World-Specific Rule

```prolog
% Mechaber-specific (topic-based naming: r_dag_*)
rule(r_bb_dag_sakana).
makor(r_bb_dag_sakana, sa("yd:87:3")).
scope(r_bb_dag_sakana, mechaber).

asserts(mechaber, sakana(M)) :-
    is_dag_chalav_mixture(M).
```

### Pattern 3: Override Pattern

```prolog
% Rema overrides Mechaber (authority prefix: r_rema_*)
rule(r_rema_dag_chalav_mutar).
makor(r_rema_dag_chalav_mutar, rema("yd:87:3")).
scope(r_rema_dag_chalav_mutar, rema).

% IMPORTANT: Third arg is NEW VALUE (descriptive), not 'invalid'
override(rema, sakana(M), no_sakana) :-
    is_dag_chalav_mixture(M).

asserts(rema, heter(achiila, M)) :-
    is_dag_chalav_mixture(M).
```

### Pattern 4: Context-Sensitive Rule

```prolog
% Lechatchila vs Bedieved
asserts(W, issur(achiila, M, L)) :-
    condition(M),
    context(lechatchila).

asserts(W, heter(achiila, M)) :-
    condition(M),
    context(bedieved),
    additional_factor.
```

### Pattern 5: Exception with NAF

```prolog
% Forbidden unless nullified
asserts(W, issur(achiila, M, L)) :-
    is_basar_chalav_mixture(M),
    madrega_for_mixture(M, L),
    not batel_b_shishim(M).
```

### Pattern 6: Machloket Marker

```prolog
% Record the dispute
machloket(dag_chalav, mechaber, rema, M) :-
    is_dag_chalav_mixture(M).
```

## Validation Rules

### Required for Normative Rules

Every rule encoding a normative statement MUST have:

1. `rule(r_id)` declaration
2. At least one `makor(r_id, source)` fact
3. `madrega(r_id, level)` for issur/heter/chiyuv rules
4. `scope(r_id, world)` for world-specific rules

### Predicate Arity Requirements

| Predicate | Arity | Arguments |
|-----------|-------|-----------|
| `issur` | 3 | (action, mixture, level) |
| `heter` | 2 | (action, mixture) |
| `chiyuv` | 3 | (action, mixture, level) |
| `sakana` | 1 | (mixture) |
| `asserts` | 2 | (world, proposition) |
| `holds` | 2 | (proposition, world) |
| `override` | 3 | (world, old_prop, new_prop) |
| `makor` | 2 | (rule_id, source) |
| `madrega` | 2 | (rule_id, level) |
| `machloket` | 4 | (topic, auth1, auth2, entity) |

### Safety Requirements

All rules must be **safe**: every variable in the head must appear positively in the body.

```prolog
% SAFE - M appears in body
asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% UNSAFE - X not grounded
asserts(base, issur(achiila, X, d_oraita)).  % ERROR!
```

## Error Messages

### Common Syntax Errors

| Error | Cause | Fix |
|-------|-------|-----|
| `unexpected '.'` | Missing body | Add `:-` and conditions |
| `unsafe variable` | Ungrounded var | Add positive occurrence |
| `undefined predicate` | Typo or missing | Check spelling/include |
| `atom expected` | Wrong case | Constants lowercase |
