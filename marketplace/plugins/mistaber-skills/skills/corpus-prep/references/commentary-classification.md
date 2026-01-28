# Commentary Classification Guide

Systematic classification of halachic commentary types for accurate encoding.

## Commentary Type Taxonomy

### Type 1: CLARIFICATION

Commentary that explains the base ruling without changing its scope or application.

**Characteristics:**
- Explains terminology
- Provides examples
- Resolves ambiguity in the base text
- Does NOT add conditions or exceptions

**Example:**
```
SA: "Beheima tehora" (kosher domesticated animal)
Shach: "This includes cow, sheep, and goat"
```

**Encoding Impact:**
- No new rules needed
- May inform predicate definitions
- Add as comment/documentation

**Classification Marker:**
```yaml
type: CLARIFICATION
affects_rules: false
documentation_only: true
```

### Type 2: QUALIFICATION

Commentary that adds conditions, limits, or exceptions to the base ruling.

**Characteristics:**
- Adds "if/when/unless" conditions
- Specifies context (lechatchila/bedieved)
- Limits scope of application
- Distinguishes cases

**Example:**
```
SA: "Forbidden to eat"
Taz: "This is lechatchila, but bedieved if already mixed, it is permitted"
```

**Encoding Impact:**
- Creates context-sensitive rules
- May require interpretation layer
- Adds conditions to rule body

**Classification Marker:**
```yaml
type: QUALIFICATION
affects_rules: true
creates_conditions: true
context_sensitive: true
```

### Type 3: EXTENSION

Commentary that applies the base ruling to additional cases not explicitly mentioned.

**Characteristics:**
- "Kal vachomer" (a fortiori) reasoning
- Analogical extension
- Application to modern cases
- Derived prohibitions

**Example:**
```
SA: "Forbidden to cook meat in milk"
Commentary: "This applies also to heating without boiling"
```

**Encoding Impact:**
- May create new rules
- Extends predicate coverage
- Adds derived conclusions

**Classification Marker:**
```yaml
type: EXTENSION
affects_rules: true
creates_new_rules: true
reasoning_type: "kal_vachomer" | "gezeira_shava" | "analogy"
```

### Type 4: DISPUTE (MACHLOKET)

Commentary that disagrees with the base ruling or presents an alternative position.

**Characteristics:**
- Explicitly disagrees with SA/Rema
- Presents minority opinion
- Records dispute between earlier authorities
- Recommends different practice

**Example:**
```
SA (Mechaber): "Fish with milk is forbidden due to sakana"
Rema: [Disagrees by omission - Ashkenazi practice permits]
```

**Encoding Impact:**
- Creates world-specific rules
- Requires machloket/4 predicate
- May create override/3 entries

**Classification Marker:**
```yaml
type: DISPUTE
affects_rules: true
creates_machloket: true
positions:
  - authority: mechaber
    ruling: issur
  - authority: rema
    ruling: heter
```

### Type 5: PRACTICAL

Commentary that provides practical guidance for applying the ruling.

**Characteristics:**
- How-to instructions
- Common scenarios
- Practical chumrot (stringencies)
- Real-world application

**Example:**
```
SA: "One must wait between meat and milk"
Shach: "In practice, one should rinse the mouth and eat hard bread"
```

**Encoding Impact:**
- May create procedural rules
- Adds practical predicates
- Context-specific guidance

**Classification Marker:**
```yaml
type: PRACTICAL
affects_rules: possibly
creates_procedures: true
guidance_level: "recommended" | "required" | "minhag"
```

### Type 6: SOURCING

Commentary that provides source citations without changing the ruling.

**Characteristics:**
- Cites Talmudic source
- References earlier poskim
- Provides textual basis
- Etymology or derivation

**Example:**
```
SA: "Three prohibitions"
Shach: "As derived from Chullin 104b from the three Torah verses"
```

**Encoding Impact:**
- Informs makor chain
- No new rules
- Documentation value

**Classification Marker:**
```yaml
type: SOURCING
affects_rules: false
informs_makor: true
sources_cited:
  - "Chullin 104b"
  - "Shemot 23:19"
```

### Type 7: STRINGENCY (CHUMRA)

Commentary that recommends additional stringency beyond the letter of the law.

**Characteristics:**
- "Tov lehachmir" (good to be strict)
- Baal nefesh practice
- Extra precaution
- Not obligatory

**Example:**
```
SA: "Permitted bedieved"
Commentary: "A baal nefesh should be strict even bedieved"
```

**Encoding Impact:**
- Creates chumra-level rules
- Marks with madrega(chumra)
- Optional compliance

**Classification Marker:**
```yaml
type: STRINGENCY
affects_rules: true
madrega: chumra
obligatory: false
```

### Type 8: LENIENCY (KULA)

Commentary that permits more than the base ruling suggests.

**Characteristics:**
- Finds grounds for leniency
- Hefsed merubeh exception
- Shaat hadchak permit
- Combines factors for leniency

**Example:**
```
SA: "Forbidden"
Commentary: "In case of great loss, one may rely on lenient opinion"
```

**Encoding Impact:**
- Creates context-conditional rules
- Adds hefsed/shaat_hadchak conditions
- May reference minority opinion

**Classification Marker:**
```yaml
type: LENIENCY
affects_rules: true
conditions:
  - hefsed_merubeh
  - shaat_hadchak
based_on: "minority_opinion" | "sevara" | "combination"
```

## Classification Decision Tree

```
Commentary Text
      │
      ├─── Does it change the ruling? ───No───► CLARIFICATION or SOURCING
      │           │
      │          Yes
      │           │
      ├─── Does it disagree? ───Yes───► DISPUTE
      │           │
      │          No
      │           │
      ├─── Does it add conditions? ───Yes───► QUALIFICATION
      │           │
      │          No
      │           │
      ├─── Does it extend to new cases? ───Yes───► EXTENSION
      │           │
      │          No
      │           │
      ├─── Is it stricter? ───Yes───► STRINGENCY
      │           │
      │          No
      │           │
      ├─── Is it more lenient? ───Yes───► LENIENCY
      │           │
      │          No
      │           │
      └─── Is it practical guidance? ───Yes───► PRACTICAL
```

## Commentary Authority Hierarchy

### Primary Commentators (TIER 1)

**Shach (Siftei Kohen) - R' Shabsai HaKohen**
- Authority: Highest for Yoreh Deah
- Style: Precise, analytical
- Common types: QUALIFICATION, SOURCING
- Ashkenazi-aligned but broadly accepted

**Taz (Turei Zahav) - R' David HaLevi Segal**
- Authority: Co-equal with Shach
- Style: Practical, sometimes lenient
- Common types: PRACTICAL, LENIENCY
- Often disagrees with Shach

**Rema - R' Moshe Isserles**
- Authority: Definitive for Ashkenazim
- Style: Concise glosses
- Common types: DISPUTE, QUALIFICATION
- Ashkenazi practice source

### Secondary Commentators (TIER 2)

**Pri Megadim**
- Commentary on Shach and Taz
- Reconciles disputes
- Common types: CLARIFICATION, QUALIFICATION

**Chochmat Adam**
- Practical summary
- Common types: PRACTICAL, SUMMARY

**Aruch HaShulchan**
- Modern codification
- Common types: QUALIFICATION, PRACTICAL

### Extended Commentators (TIER 3)

**Pitchei Teshuva**
- Responsa digest
- Common types: SOURCING, DISPUTE

**Darchei Teshuva**
- Comprehensive collection
- Common types: DISPUTE, EXTENSION

**Be'er Heitev**
- Summary of commentators
- Common types: CLARIFICATION, SOURCING

### Modern Authorities (TIER 4)

**Yalkut Yosef**
- Sefardi practice
- Common types: PRACTICAL, DISPUTE

**Mishnah Berurah** (for YD cross-references)
- Ashkenazi practice
- Common types: PRACTICAL, QUALIFICATION

## Multi-Commentary Analysis

When multiple commentators discuss the same point:

### Agreement Pattern
```yaml
point: "Beheima includes cow, sheep, goat"
commentators:
  shach: CLARIFICATION
  taz: CLARIFICATION
  pm: CLARIFICATION
consensus: true
encoding: single_rule_with_multiple_makor
```

### Disagreement Pattern
```yaml
point: "Bedieved status of accidental mixture"
commentators:
  shach:
    type: QUALIFICATION
    position: forbidden_even_bedieved
  taz:
    type: LENIENCY
    position: permitted_bedieved
consensus: false
encoding: machloket_between_commentators
```

### Qualification Chain
```yaml
base_ruling: "Forbidden to eat"
shach:
  type: QUALIFICATION
  adds: "unless accidental"
taz_on_shach:
  type: QUALIFICATION
  adds: "and only with great loss"
encoding: nested_conditions
```

## Encoding Guidelines by Type

### CLARIFICATION → Documentation
```prolog
% No rule change, add as comment
% Shach: "Beheima includes cow, sheep, goat"
% This informs the beheima/1 predicate definition
```

### QUALIFICATION → Context Rules
```prolog
% Taz: "Bedieved permitted with hefsed"
asserts(W, heter(achiila, M)) :-
    mixture_condition(M),
    context(bedieved),
    hefsed_merubeh.
```

### EXTENSION → New Rules
```prolog
% Commentary extends to heating
asserts(W, issur(hachama, M, Level)) :-
    is_beheima_chalav_mixture(M),
    asserts(W, issur(bishul, M, Level)).
```

### DISPUTE → World-Specific
```prolog
% Shach's position
asserts(shach_world, ruling_a(M)) :- condition(M).

% Taz's position
asserts(taz_world, ruling_b(M)) :- condition(M).

machloket(topic, shach, taz, M) :- condition(M).
```

### STRINGENCY → Chumra Rules
```prolog
% Baal nefesh stringency
rule(r_chumra_xyz).
madrega(r_chumra_xyz, chumra).
asserts(W, chumra(action, M)) :- condition(M), baal_nefesh.
```

### LENIENCY → Context-Conditional
```prolog
% Lenient in specific contexts
asserts(W, heter(action, M)) :-
    condition(M),
    (hefsed_merubeh; shaat_hadchak).
```

## Classification Workflow

1. **Read commentary passage**
2. **Identify relationship to base ruling**
3. **Apply decision tree**
4. **Assign primary type**
5. **Note secondary characteristics**
6. **Determine encoding impact**
7. **Document in corpus-sources.yaml**

```yaml
commentaries:
  shach:
    - location: "sk 1"
      text_he: "..."
      text_en: "..."
      type: QUALIFICATION
      secondary_types: [SOURCING]
      affects_rules: true
      encoding_notes: "Creates bedieved exception"
```
