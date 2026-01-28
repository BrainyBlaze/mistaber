# Review Checklist Reference

This document provides detailed guidance for completing the final review checklists before committing HLL encodings.

## Halachic Accuracy Checklist

### H1: Ruling Accuracy

**Question:** Does the encoding accurately represent the Shulchan Aruch's ruling?

**How to Verify:**
1. Read the original Hebrew text
2. Compare to the English translation
3. Verify each `asserts/2` fact matches a statement in the source
4. Check no statements were omitted
5. Check no statements were added/invented

**Red Flags:**
- Rules that don't trace to specific text
- Predicates that seem interpretive rather than explicit
- Missing edge cases mentioned in source

**Example Verification:**
```
SA Text: "דגים וחגבים אין בהם איסור בשר בחלב"
Translation: "Fish and locusts have no meat-and-milk prohibition"

Encoding:
asserts(base, no_bb_issur(M)) :- is_dag_chalav_mixture(M).

✅ CORRECT: Directly encodes "no BB issur" for fish
```

---

### H2: Conditions Complete

**Question:** Are all conditions from the source captured in rule bodies?

**How to Verify:**
1. List all conditional language in source ("if", "when", "in case")
2. Check each appears as a body literal in rules
3. Verify logical operators match (AND, OR, UNLESS)

**Conditional Language Mapping:**
| Source Language | ASP Encoding |
|-----------------|--------------|
| "if X" | `X` in body |
| "when X" | `X` in body |
| "X and Y" | `X, Y` (conjunction) |
| "X or Y" | Separate rules |
| "unless X" | `not X` (NAF) |
| "except for X" | `not X` or separate rule |

**Example:**
```
SA: "If the milk fell into meat while cooking..."

Rule body should include:
... :- fell_into(Chalav, Basar), cooking(M), ...
```

---

### H3: Exceptions Encoded

**Question:** Are all exceptions properly encoded?

**How to Verify:**
1. Find all exception language ("except", "unless", "but not")
2. Verify NAF or override mechanism used
3. Check exception conditions are correct

**Exception Patterns:**
```prolog
% Pattern 1: NAF for "unless"
asserts(W, issur(A, M, L)) :-
    condition(M),
    not exception(M).

% Pattern 2: Override for "except in world X"
override(rema, issur(A, M, L), heter) :-
    exception_applies(M).

% Pattern 3: Separate rule for exception
asserts(W, heter(A, M)) :-
    would_be_issur(M),
    exception_condition(M).
```

---

### H4: Madrega Correct

**Question:** Are d_oraita/d_rabanan/minhag levels accurate?

**How to Verify:**
1. Check derivation chain for each rule
2. d_oraita MUST have Torah source
3. d_rabanan should cite Gemara/Mishna without direct Torah link
4. minhag should cite custom-based sources

**Madrega Decision Tree:**
```
Does derivation chain reach Torah?
├── YES → Check if direct application
│   ├── Direct application → d_oraita
│   └── Rabbinic extension → d_rabanan
└── NO → Is it from Gemara/Mishna?
    ├── YES → d_rabanan
    └── NO → Is it a custom?
        ├── YES → minhag
        └── NO → chumra (stringency)
```

**Common Mistakes:**
- Marking of+chalav as d_oraita (it's d_rabanan)
- Marking sakana as d_rabanan (it's chumra/minhag)
- Missing Torah source for d_oraita rules

---

### H5: Machloket Positions

**Question:** Are both/all positions in disputes accurately represented?

**How to Verify:**
1. List all disputes identified in corpus
2. Check each has rules in respective worlds
3. Verify positions match sources
4. Check machloket/4 marker exists

**Machloket Verification:**
```
Dispute: Dag Bechalav

Position A (Mechaber):
- World: mechaber
- Holding: sakana(M)
- Source: SA YD 87:3, Beit Yosef
✅ Encoded correctly

Position B (Rema):
- World: rema
- Holding: heter(achiila, M)
- Source: Rema, Taz, Shach
✅ Encoded correctly

Machloket Marker:
machloket(dag_chalav, mechaber, rema, M) :-
    is_dag_chalav_mixture(M).
✅ Present
```

---

### H6: Makor Chain

**Question:** Are source citations accurate and complete?

**How to Verify:**
1. Every rule with normative predicate MUST have makor
2. Chain should reach authoritative terminus
3. Citations should be accurate (correct siman, seif, sk)

**Makor Completeness:**
```
For d_oraita rule r_bb_beheima_achiila:

makor(r_bb_beheima_achiila, sa("yd:87:1")).      ✅ Primary
makor(r_bb_beheima_achiila, tur("yd:87")).      ✅ Intermediate
makor(r_bb_beheima_achiila, rambam("maachalot:9:1")). ✅ Intermediate
makor(r_bb_beheima_achiila, gemara("chullin:115b")). ✅ Intermediate
makor(r_bb_beheima_achiila, torah("shemot:23:19")). ✅ TERMINUS

Chain Status: COMPLETE
```

---

### H7: Context Sensitivity

**Question:** Are lechatchila/bedieved distinctions correct?

**How to Verify:**
1. Find context-dependent language in source
2. Check context predicates used appropriately
3. Verify stricter rulings for lechatchila

**Context Patterns:**
| Source Language | Context Value |
|-----------------|---------------|
| "ideally", "ab initio" | lechatchila |
| "after the fact" | bedieved |
| "in case of loss" | hefsed_meruba |
| "pressing circumstances" | shaat_hadchak |

---

### H8: Practical Alignment

**Question:** Do encoded rules match practical psak?

**How to Verify:**
1. Consider common practical scenarios
2. Run query tests
3. Verify results match expected practical ruling

**Practical Test Cases:**
```
Scenario: Lox with cream cheese for Sefardi

Query: holds(issur(achiila, M, _), mechaber)
Expected: Yes (sakana)
Practical: Sefardim avoid fish+dairy

Scenario: Same for Ashkenazi

Query: holds(heter(achiila, M), rema)
Expected: Yes
Practical: Ashkenazim eat fish+dairy
```

---

## Technical Accuracy Checklist

### T1: Predicates Used Correctly

**Question:** Are predicates used per the registry?

**How to Verify:**
1. Check each predicate against registry
2. Verify arity is correct
3. Verify argument types match

**Common Predicate Errors:**
| Predicate | Common Error | Correct Usage |
|-----------|--------------|---------------|
| issur/3 | Missing level | issur(action, M, level) |
| heter/2 | Extra arguments | heter(action, M) |
| sakana/1 | Using as predicate name | sakana(M) not sakana |

---

### T2: Variables Scoped Properly

**Question:** Are variables scoped correctly (no unsafe variables)?

**How to Verify:**
1. Every variable in head must appear in positive body literal
2. No variables only in negative literals
3. Anonymous _ used for unused positions

**Unsafe Variable Detection:**
```prolog
% UNSAFE - M only appears in negation
asserts(W, issur(achiila, M, L)) :-
    not heter(achiila, M).    % M not grounded!

% SAFE - M appears in positive literal
asserts(W, issur(achiila, M, L)) :-
    mixture(M),               % M grounded here
    not heter(achiila, M).
```

---

### T3: NAF Used Appropriately

**Question:** Is negation-as-failure used correctly?

**How to Verify:**
1. NAF only for default negation (absence of evidence)
2. Not for classical negation
3. Variables in NAF must be grounded elsewhere

**NAF Guidelines:**
```prolog
% CORRECT: NAF for "unless nullified"
asserts(W, issur(A, M, L)) :-
    condition(M),
    not batel(M).    % Issur unless nullified

% INCORRECT: NAF creating circular dependency
a :- not b.
b :- not a.         % Circular!
```

---

### T4: World Inheritance Leveraged

**Question:** Is world inheritance used correctly?

**How to Verify:**
1. Universal rules in base world
2. World-specific rules only where needed
3. No redundant rules that would inherit

**Inheritance Best Practices:**
```prolog
% GOOD: Universal in base
asserts(base, no_bb_issur(M)) :- is_dag_chalav_mixture(M).
% Inherits to mechaber, rema, etc.

% BAD: Repeated in each world
asserts(mechaber, no_bb_issur(M)) :- is_dag_chalav_mixture(M).
asserts(rema, no_bb_issur(M)) :- is_dag_chalav_mixture(M).
% Redundant!
```

---

### T5: Override Mechanism Correct

**Question:** Is the override mechanism used correctly for disagreements?

**How to Verify:**
1. Override used to cancel inherited assertions
2. Override target matches what would inherit
3. New assertion made for different position

**Override Pattern:**
```prolog
% 1. Base/parent asserts something
asserts(mechaber, sakana(M)) :- condition(M).

% 2. Child overrides - IMPORTANT: Third arg is NEW VALUE (descriptive), not 'invalid'
override(rema, sakana(M), no_sakana) :- condition(M).

% 3. Child asserts alternative (optional)
asserts(rema, no_sakana(M)) :- condition(M).
```

---

### T6: Style Conventions

**Question:** Does the encoding follow style conventions?

**Conventions:**
- [ ] Rule IDs: `r_{topic}_{specific}` (topic-based naming)
- [ ] File header with metadata
- [ ] Sections with clear comments
- [ ] Consistent indentation
- [ ] Show directives at end

---

### T7: Comments Explain Logic

**Question:** Are non-obvious rules commented?

**When to Comment:**
- Complex conditions
- NAF usage rationale
- Override reasoning
- Machloket context
- Sources for unusual interpretations

---

### T8: Rule IDs Follow Convention

**Question:** Do all rule IDs follow the naming convention?

**Convention:** `r_{topic}_{specific}` (topic-based naming)

Common prefixes:
- `r_bb_*` - basar bechalav (meat and milk)
- `r_dag_*` - fish-related
- `r_rema_*` - Rema-specific (authority prefix for disputes)

**Examples:**
- ✅ `r_bb_beheima_achiila` (topic-based)
- ✅ `r_bb_dag_sakana` (topic-based)
- ✅ `r_rema_dag_chalav_mutar` (authority prefix for dispute)
- ❌ `dag_rule` (missing r_ prefix)
- ❌ `r_87_3_1` (wrong pattern - should be topic-based)

---

## Quality Checklist

### Q1: All Tests Pass

**Question:** Do all validation tests pass?

**Verify:**
- Positive tests: All expected atoms derived
- Negative tests: No unexpected atoms
- Edge cases: Boundary conditions handled
- Machloket: Both positions derivable
- Regression: No existing tests broken

---

### Q2: No Regression Failures

**Question:** Does the new encoding break existing behavior?

**Verify:**
- Run full test suite
- Compare to baseline
- Investigate any changes

---

### Q3: Documentation Complete

**Question:** Is all documentation complete?

**Required Documentation:**
- [ ] Encoding report generated
- [ ] Statement-to-rule mapping
- [ ] Derivation chain diagram
- [ ] Machloket summary

---

### Q4: Source Chain Logged

**Question:** Were all Sefaria fetches logged?

**Verify:**
- `source-chain-log-YD-{siman}-{seif}.yaml` exists
- All fetched references listed
- Timestamps recorded

---

### Q5: Session Artifacts Preserved

**Question:** Are all session artifacts preserved?

**Required Artifacts:**
- [ ] Corpus report
- [ ] Corpus sources YAML
- [ ] Encoding report
- [ ] Encoding mapping
- [ ] Validation report
- [ ] Test scenarios
- [ ] Review package

---

### Q6: Ready for Production

**Question:** Is the encoding ready for production use?

**Final Checks:**
- [ ] No TODOs or placeholders in code
- [ ] No temporary debugging code
- [ ] Performance acceptable
- [ ] Human reviewer approved
