# HLL (Halachic Logic Language) Syntax Reference

Complete syntax reference for Mistaber's domain-specific language.

## Grammar Overview

HLL extends Answer Set Programming (ASP) with halacha-specific directives.

```
program     := (directive | rule | fact | constraint)*
directive   := world_directive | rule_directive | makor_directive | madrega_directive
             | declare_directive | sort_directive | subsort_directive | enum_directive
             | world_def_directive | endorses_directive | interprets_directive
             | interpretation_directive | show_directive | encoding_note_directive
             | constraint_directive
rule        := head ":-" body "."
fact        := head "."
constraint  := ":-" body "."
```

## Directives

### @world Directive

Specifies the target world for all rules in this file. File-level (one per file).

**Syntax:**
```
@world(world_name)
```

**Warning:** Multiple `@world` directives in one file produce a parser warning; only the last one takes effect.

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

Opens a new **block-scoped** metadata context. Subsequent `@makor` and `@madrega` directives attach to this block. Multiple `@rule` blocks per file are fully supported.

**Syntax:**
```
@rule(rule_id)
```

**Block Scoping:** Each `@rule` opens a new block that extends until the next `@rule` or end of file. All `@makor` and `@madrega` directives between two `@rule` directives belong to the first block.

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
% Single rule block
@rule(r_bb_beheima_achiila)
@makor([sa("yd:87:1")])
@madrega(d_oraita)
asserts(base, issur(achiila, M, d_oraita)) :- is_beheima_chalav_mixture(M).

% Multiple rule blocks in one file
@rule(r_bb_beheima_bishul)
@makor([sa("yd:87:1"), torah("shemot:34:26")])
@madrega(d_oraita)
asserts(base, issur(bishul, M, d_oraita)) :- is_beheima_chalav_mixture(M).
```

**Warnings:**
- Duplicate `@rule` IDs → parser warning (both blocks kept, but trace IDs become ambiguous)
- `@makor`/`@madrega` without preceding `@rule` → orphan warning (data is dropped)

### @makor Directive

Attaches source citations to the current `@rule` block. Must appear after a `@rule` directive.

**Syntax:**
```
@makor([source1, source2, ...])
```

**Warning:** Duplicate `@makor` within the same `@rule` block produces a parser warning; only the last one takes effect.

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

Specifies the normative level of the current `@rule` block. Must appear after a `@rule` directive.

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
@rule(r_bb_beheima_achiila)
@madrega(d_oraita)
```

**Warning:** Duplicate `@madrega` within the same `@rule` block produces a parser warning; only the last one takes effect.

### @sort Directive

Declares a sort (type) in the ontology vocabulary.

**Syntax:**
```
@sort(name, domain, description)
@sort(name, domain, description, key=value, ...)
```

**Arguments:**
- `name` — Sort identifier (lowercase)
- `domain` — Classification domain: `physical`, `normative`, `classification`
- `description` — Human-readable description (quoted string)

**Optional key-value pairs:**
- `encoding_note="..."` — Rationale for this sort

**Examples:**
```prolog
@sort(food, physical, "Physical food items")
@sort(world, normative, "Possible worlds in modal logic")
@sort(food_category, classification, "Types of food (basar, chalav, etc.)")
@sort(integer, classification, "Numeric values")
```

**Build effect:** Registered in `base.yaml` under `sorts` section. Generates sort-membership atoms in `meta.lp`.

### @subsort Directive

Declares a subsort (type hierarchy) relationship.

**Syntax:**
```
@subsort(child, parent)
```

**Arguments:**
- `child` — The child sort (more specific)
- `parent` — The parent sort (more general)

**Example:**
```prolog
@subsort(beheima, food)
@subsort(of, food)
```

**Build effect:** Generates `subsort(child, parent).` fact in compiled output. Enables type hierarchy reasoning in the engine.

### @declare Directive

Declares a predicate in the ontology vocabulary. This is the primary way to register predicates — they are auto-registered in `base.yaml` by the build pipeline.

**Syntax:**
```
@declare(name, [sort1, sort2, ...], key=value, ...)
```

**Arguments:**
- `name` — Predicate name (lowercase)
- `[sort1, sort2, ...]` — List of argument sorts (defines arity)

**Optional key-value pairs:**
- `hebrew="..."` — Hebrew name
- `english="..."` — English description
- `cwa=true|false` — Closed World Assumption (default: true)
- `derived=true|false` — Whether this predicate is derived from rules
- `mandatory=true|false` — Whether instances must be declared
- `note="..."` — Implementation note

**Examples:**
```prolog
@declare(is_food, [food], hebrew="מאכל", english="Entity is a food item", cwa=true, note="Closed world - only explicitly declared foods exist")
@declare(food_cat, [food, food_category], hebrew="סוג_מאכל", english="Food has category (basar, chalav, parve, etc.)", cwa=true, note="Core taxonomic classification")
@declare(status, [food, status_type], hebrew="סטטוס", english="Normative status classification", cwa=false, derived=true, note="Derived from other predicates")
@declare(is_kosher, [food], hebrew="כשר", english="Food is inherently kosher", cwa=false, note="Open world - absence doesn't imply non-kosher")
@declare(accessible, [world, world], hebrew="נגיש", english="Modal accessibility relation", cwa=false, note="For deontic and counterfactual reasoning")
```

**Build effect:** Registered in `base.yaml` under `predicates` section with full metadata. Generates predicate declaration atoms in `meta.lp`.

**When to use:** Use `@declare` for EVERY new predicate you introduce. This ensures it appears in the predicate registry and the dashboard ontology view. Never edit `base.yaml` manually — it is auto-generated from `@declare` directives.

### @enum Directive

Declares an enumeration type with fixed members.

**Syntax:**
```
@enum(sort_name, [member1, member2, ...])
```

**Arguments:**
- `sort_name` — The sort being enumerated (must be declared with `@sort` first)
- `[member1, member2, ...]` — List of member constants

**Examples:**
```prolog
@enum(food_category, [maakhal, basar, chalav, parve, beheima, chaya, of, dag, mashkeh, tavlin, yayin, dagan, yerek, peri, ofeh])
@enum(action_type, [achiila, bishul, hanaah, melicha, kavush, netila])
@enum(madrega_type, [d_oraita, d_rabanan, minhag, chumra])
@enum(status_type, [assur, mutar, chiyuv, reshut, mitzvah, sakanah])
@enum(context, [ctx_normal, ctx_hefsed, ctx_shaat_hadchak, ctx_choleh, ctx_pikuach_nefesh])
```

**Build effect:** Generates membership facts (`food_category(basar).`, `food_category(chalav).`, etc.) in compiled output. Registered in `base.yaml` under `enums` section.

### @world_def Directive

Defines a Kripke world and its parent(s). This replaces manual `world/1` and `accessible/2` facts.

**Syntax:**
```
@world_def(world_name, parent)
@world_def(world_name, [parent1, parent2], key=value, ...)
```

**Arguments:**
- `world_name` — World identifier
- `parent` — Single parent world, or `[list]` for multiple inheritance

**Optional key-value pairs:**
- `era="..."` — Historical era (e.g., `"rishonim"`, `"acharonim"`, `"contemporary"`)
- `endorsement_mode="active"` — World actively endorses inherited positions
- `encoding_note="..."` — Why this world exists

**Examples:**
```prolog
% Single parent
@world_def(mechaber, base)
@world_def(rema, base)
@world_def(gra, base)
@world_def(sefardi_yo, mechaber)

% Multiple parents (diamond inheritance)
@world_def(ashk_ah, [rema, gra])

% With metadata
@world_def(ashk_mb, rema)
```

**Build effect:** Generates `world(name).`, `accessible(parent, name).`, and world metadata atoms. Must appear at the TOP of world-specific `.hll` files.

### @endorses Directive

Marks a world's independent affirmation of an inherited position. Use this instead of `asserts/2` when a world independently derives the same conclusion as its parent.

**Syntax:**
```
@endorses(world, proposition, key=value, ...)
```

**Arguments:**
- `world` — The world endorsing
- `proposition` — The atom being endorsed (can include variables)

**Required key-value:**
- `when="body_condition"` — The rule body condition (as a quoted string)

**Optional key-value:**
- `encoding_note="..."` — Why this is an endorsement rather than inheritance

**Examples:**
```prolog
@endorses(gra, issur(achiila, M, d_oraita),
    when="is_beheima_chalav_mixture(M)",
    encoding_note="Biur HaGra YD 87:1 cites Chullin 104b-115a directly")

@endorses(gra, issur(bishul, M, d_oraita),
    when="is_beheima_chalav_mixture(M)",
    encoding_note="Biur HaGra YD 87:1 independent derivation from Torah sources")

@endorses(gra, issur(hanaah, M, d_oraita),
    when="is_beheima_chalav_mixture(M)",
    encoding_note="Biur HaGra YD 87:1 independent derivation from Devarim 14:21")

@endorses(gra, issur(achiila, M, d_rabanan),
    when="is_of_chalav_mixture(M)",
    encoding_note="Biur HaGra YD 87:3 affirms d'rabanan status from Chullin 104a")
```

**Build effect:** Generates `endorses(world, proposition).` fact AND the standard `asserts(world, proposition) :- body.` rule. The `holds_via/3` engine distinguishes endorsed from merely inherited holdings.

**When to use vs `asserts/2`:**
- **@endorses** — World independently reaches the same conclusion as parent (e.g., GRA derives beheima d'oraita from Talmud, same as base world)
- **asserts/2** — World has a UNIQUE position not in parent (e.g., GRA permits of+chalav cooking, which base world does not explicitly address)

### @interprets Directive

Declares that a commentator interprets a particular authority. Must appear at the top of interpretation files, before any `@interpretation` directives.

**Syntax:**
```
@interprets(commentator, authority)
```

**Arguments:**
- `commentator` — The commentator's identifier (e.g., `shach`, `taz`)
- `authority` — The authority being interpreted (e.g., `mechaber`)

**Examples:**
```prolog
@interprets(shach, mechaber)
@interprets(taz, mechaber)
```

**Build effect:** Generates `interprets(commentator, authority).` fact. Also registers the commentator in the engine's interpretation resolution system.

### @interpretation Directive

Encodes a specific commentator's modification to a rule. Supports nested `@makor` and `@encoding_note` sub-directives.

**Syntax:**
```
@interpretation(commentator, rule_id, action, parameter)
    @makor([source1, source2, ...])
    @encoding_note("description")
```

**Arguments:**
- `commentator` — Who is interpreting (e.g., `shach`, `taz`)
- `rule_id` — The rule being interpreted (must be a declared `@rule`)
- `action` — Type of modification: `adds_condition`, `removes_condition`, `expands_scope`, `narrows_scope`
- `parameter` — The specific modification

**Sub-directives (optional, indented):**
- `@makor([...])` — Source citations for this interpretation
- `@encoding_note("...")` — Explanation of the interpretation

**Examples:**
```prolog
@interprets(shach, mechaber)

@interpretation(shach, r_bb_dag_sakana, adds_condition, cooked_together)
    @makor([shach("yd:87:5")])
    @encoding_note("Shach clarifies sakana applies specifically when cooked together")

@interpretation(shach, r_bitul_shishim, adds_condition, not_noten_taam_lifgam)
    @makor([shach("yd:98:1")])

@interprets(taz, mechaber)

@interpretation(taz, r_bb_dag_sakana, removes_condition, sakana)
    @makor([taz("yd:87:3")])
    @encoding_note("Taz argues this is a scribal error - original text said meat, not dairy")

@interpretation(taz, r_bitul_shishim, expands_scope, hefsed_merubeh)
    @makor([taz("yd:92")])
```

**Build effect:** Generates `adds_condition(commentator, rule_id, parameter).` (or `removes_condition`, `expands_scope`, `narrows_scope`) fact, plus `makor(interpretation(...), source).` facts and encoding note comments.

### @show Directive

Controls ASP output visibility. Use this INSTEAD of `#show` in HLL files.

**Syntax:**
```
@show(predicate/arity)
```

**Examples:**
```prolog
@show(asserts/2)
@show(holds/2)
@show(override/3)
@show(machloket/4)
@show(makor/2)
@show(rule/1)
@show(world/1)
@show(accessible/2)
```

**Build effect:** Generates `#show predicate/arity.` in compiled `.lp` output.

**Why use `@show` instead of `#show`:** The build pipeline processes all `@show` directives to ensure consistent output filtering across all compiled files. Always use `@show` in `.hll` source files.

### @encoding_note Directive

Attaches a rationale note to the preceding directive or rule. Used for documentation and displayed in the dashboard ontology view.

**Syntax:**
```
@encoding_note("description")
```

**Usage contexts:**
- As a standalone directive after any other directive
- As a nested sub-directive inside `@interpretation`
- As a key-value pair inside `@endorses` or `@sort` (via `encoding_note="..."`)

**Examples:**
```prolog
% Standalone (attached to preceding @interpretation)
@interpretation(shach, r_bb_dag_sakana, adds_condition, cooked_together)
    @encoding_note("Shach clarifies sakana applies specifically when cooked together")

% As kv-pair in @endorses
@endorses(gra, issur(achiila, M, d_oraita),
    when="is_beheima_chalav_mixture(M)",
    encoding_note="Biur HaGra YD 87:1 cites Chullin 104b-115a directly")
```

**Build effect:** Generates `encoding_note(entity, "text").` atom in `meta.lp`. Displayed in the dashboard's ontology sidebar panel.

### @constraint Directive

Declares a named integrity constraint with an identifier, category, and description. The constraint body (`:- body.`) follows on the next line.

**Syntax:**
```
@constraint(name, category, "description")
:- body_literal1, body_literal2, ....
```

**Arguments:**
- `name` — Constraint identifier (lowercase)
- `category` — Category: `integrity`, `disjointness`, `completeness`
- `description` — Human-readable description (quoted string)

**Examples:**
```prolog
@constraint(no_dual_status, integrity, "Food cannot be both assur and mutar")
:- asserts(W, assur(F)), asserts(W, mutar(F)), world(W), is_food(F).

@constraint(food_classification_required, completeness, "Every food must have a top-level classification")
:- food(F), not food_type(F, basar), not food_type(F, chalav), not food_type(F, parve), not classification_unknown(F).

@constraint(exclusive_food_type, disjointness, "Food cannot be both basar and chalav")
:- food_type(F, basar), food_type(F, chalav).
```

**Build effect:** Generates the named constraint with a comment in the compiled output. The constraint body (`:- ...`) is passed through directly as an ASP integrity constraint.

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

For world-specific rule files (`worlds/*.hll`):

```prolog
% mistaber/dsl/worlds/mechaber.hll
% Mechaber (Sefardi) World - World-specific rules
%
% Encoded: YYYY-MM-DD
% Reviewer: [Name]
%
% Summary: World-specific rules for Mechaber tradition

% === Include Dependencies ===
#include "../corpus/yd_87/base.hll".
#include "../schema/sorts.hll".

% === Rule Declarations ===
% [rule/makor/madrega facts using topic-based naming]

% === Rules ===
% [asserts rules for this specific world]

% === Show Directives ===
#show asserts/2.
#show holds/2.
```

For shared definition files (`corpus/yd_{siman}/base.hll`):

```prolog
% mistaber/dsl/corpus/yd_87/base.hll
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
#include "relative/path/file.hll".
```

**Standard includes:**
```prolog
#include "../../schema/sorts.hll".      % Sort definitions
#include "../../base/madrega.hll".      % Madrega rules
#include "base.hll".                    % Siman base file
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

Using directives (recommended):
```prolog
@world(base)

@rule(r_bb_beheima_achiila)
@makor([sa("yd:87:1")])
@madrega(d_oraita)

% Rule - applies to all worlds via inheritance
asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).
```

Equivalent using raw ASP predicates:
```prolog
rule(r_bb_beheima_achiila).
makor(r_bb_beheima_achiila, sa("yd:87:1")).
madrega(r_bb_beheima_achiila, d_oraita).
scope(r_bb_beheima_achiila, base).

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

1. `rule(r_id)` declaration — via `@rule(r_id)` directive or raw `rule(r_id).` fact
2. At least one source citation — via `@makor([...])` directive or raw `makor(r_id, source).` fact
3. Normative level — via `@madrega(level)` directive or raw `madrega(r_id, level).` fact
4. `scope(r_id, world)` for world-specific rules — auto-generated from `@world` + `@rule`, or raw `scope(r_id, world).` fact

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
