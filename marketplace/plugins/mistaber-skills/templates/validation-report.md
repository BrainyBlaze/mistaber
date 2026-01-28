# Validation Report: YD {SIMAN}:{SEIF}

**Validated:** {TIMESTAMP}
**Status:** Pending Review

---

## Executive Summary

| Metric | Value |
|--------|-------|
| Reference | YD {SIMAN}:{SEIF} |
| Topic | {TOPIC_TITLE} |
| Compilation | {PASS/FAIL} |
| Grounding | {PASS/FAIL} |
| Satisfiability | {SAT/UNSAT} |
| Tests Passed | {N}/{TOTAL} |
| Machloket Verified | {YES/NO} |
| Regression | {PASS/FAIL} |

---

## Phase A: Compilation Validation

### HLL Compilation

**Command:**
```bash
python -m mistaber.compiler mistaber/ontology/corpus/yd_{SIMAN}/seif_{SEIF}.lp
```

**Result:** {PASS/FAIL}

{IF FAIL}
**Errors:**
```
{COMPILER_ERROR_OUTPUT}
```

**Analysis:**
- Error Type: {SYNTAX/SEMANTIC/DIRECTIVE}
- Location: Line {N}
- Fix Required: {DESCRIPTION}
{/IF}

### ASP Grounding

**Command:**
```bash
clingo --text mistaber/ontology/corpus/yd_{SIMAN}/seif_{SEIF}.lp
```

**Result:** {PASS/FAIL}

**Grounding Statistics:**
| Metric | Value |
|--------|-------|
| Rules grounded | {N} |
| Atoms created | {N} |
| Grounding time | {N}ms |

{IF FAIL}
**Grounding Errors:**
```
{GROUNDING_ERROR_OUTPUT}
```

**Analysis:**
- Issue: {UNGROUNDED_VARIABLE/INFINITE_LOOP/OTHER}
- Affected Rules: {RULE_IDS}
- Fix Required: {DESCRIPTION}
{/IF}

### Satisfiability Check

**Command:**
```bash
clingo mistaber/ontology/corpus/yd_{SIMAN}/seif_{SEIF}.lp 0
```

**Result:** {SAT/UNSAT}

**Answer Sets:** {N} models found

{IF UNSAT}
**UNSAT Analysis:**

The rules are unsatisfiable, indicating a logical contradiction.

**Conflict Detection:**
```
{MINIMAL_UNSATISFIABLE_CORE}
```

**Likely Cause:**
- {CONFLICTING_RULES_DESCRIPTION}

**Resolution:**
- {RECOMMENDED_FIX}
{/IF}

{IF SAT}
**Sample Answer Set:**
```prolog
{SAMPLE_ANSWER_SET_ATOMS}
```
{/IF}

---

## Phase B: Semantic Validation

### Disjointness Tests

Verify mutually exclusive predicates do not overlap.

| Test | Predicate Pair | Result | Details |
|------|----------------|--------|---------|
| D1 | issur/heter | {PASS/FAIL} | {DETAILS} |
| D2 | mutar/assur | {PASS/FAIL} | {DETAILS} |
| D3 | chiyuv/patur | {PASS/FAIL} | {DETAILS} |
| D4 | sakana/safe | {PASS/FAIL} | {DETAILS} |

{IF ANY FAIL}
**Disjointness Violation:**

```prolog
% Found overlapping assertions:
{CONFLICTING_ATOMS}
```

**Analysis:** {EXPLANATION_OF_CONFLICT}
{/IF}

### Madrega Consistency

Verify madrega assignments are valid.

| Rule ID | Assigned Madrega | Valid | Notes |
|---------|------------------|-------|-------|
| {RULE_ID} | {MADREGA} | {YES/NO} | {NOTES} |
| ... | ... | ... | ... |

**Madrega Distribution:**
```
d_oraita:  {N} rules
d_rabanan: {N} rules
minhag:    {N} rules
chumra:    {N} rules
```

### World Inheritance

Verify world inheritance is correctly applied.

| Test | World | Inherits From | Result |
|------|-------|---------------|--------|
| W1 | mechaber | base | {PASS/FAIL} |
| W2 | rema | base | {PASS/FAIL} |
| W3 | gra | base | {PASS/FAIL} |
| W4 | sefardi_yo | mechaber | {PASS/FAIL} |
| W5 | ashk_mb | rema | {PASS/FAIL} |
| W6 | ashk_ah | rema, gra | {PASS/FAIL} |

**Inheritance Queries:**

```prolog
% Test: mechaber inherits base rules
?- holds(mechaber, issur(X, Y, Z)), not asserts(mechaber, issur(X, Y, Z)).
% Expected: Should find base rules that hold in mechaber
% Result: {PASS/FAIL}
```

### Makor Completeness

Verify all rules have source attribution.

| Rule ID | Has Makor | Chain Complete | Notes |
|---------|-----------|----------------|-------|
| {RULE_ID} | {YES/NO} | {YES/NO} | {NOTES} |
| ... | ... | ... | ... |

**Missing Makor:**
{IF ANY}
- {RULE_ID}: No makor attribution
- ...
{/IF}

**Incomplete Chains:**
{IF ANY}
- {RULE_ID}: Chain stops at {SOURCE}, does not reach authoritative terminus
- ...
{/IF}

---

## Phase C: Behavioral Testing

### Test Suite Summary

| Category | Passed | Failed | Skipped | Coverage |
|----------|--------|--------|---------|----------|
| Positive | {N} | {N} | {N} | {N}% |
| Negative | {N} | {N} | {N} | {N}% |
| Edge Cases | {N} | {N} | {N} | {N}% |
| Machloket | {N} | {N} | {N} | {N}% |
| Regression | {N} | {N} | {N} | {N}% |
| **Total** | **{N}** | **{N}** | **{N}** | **{N}%** |

### Positive Tests

Tests verifying expected behavior holds.

{FOR EACH TEST}

#### Test: {TEST_NAME}

**Description:** {WHAT_IS_BEING_TESTED}

**Setup:**
```prolog
{FACT_SETUP}
```

**Query:**
```prolog
?- {QUERY}
```

**Expected:** {EXPECTED_RESULT}
**Actual:** {ACTUAL_RESULT}
**Status:** {PASS/FAIL}

{IF FAIL}
**Failure Analysis:**
- Expected: {EXPECTED}
- Got: {ACTUAL}
- Likely Cause: {CAUSE}
{/IF}

---

{/FOR EACH}

### Negative Tests

Tests verifying prohibited cases fail correctly.

{FOR EACH TEST}

#### Test: {TEST_NAME}

**Description:** {WHAT_SHOULD_NOT_HOLD}

**Setup:**
```prolog
{FACT_SETUP}
```

**Query:**
```prolog
?- {QUERY}
```

**Expected:** {SHOULD_NOT_HOLD}
**Actual:** {ACTUAL_RESULT}
**Status:** {PASS/FAIL}

---

{/FOR EACH}

### Edge Case Tests

Tests for boundary conditions and special cases.

{FOR EACH TEST}

#### Test: {TEST_NAME}

**Edge Condition:** {DESCRIPTION}

**Setup:**
```prolog
{FACT_SETUP}
```

**Query:**
```prolog
?- {QUERY}
```

**Expected:** {EXPECTED_BEHAVIOR}
**Actual:** {ACTUAL_RESULT}
**Status:** {PASS/FAIL}

---

{/FOR EACH}

### Machloket Tests

Tests verifying disputes are correctly modeled.

{FOR EACH MACHLOKET}

#### Machloket: {TOPIC}

**Authorities:** {AUTH_A} vs {AUTH_B}

##### Position A Test ({AUTH_A})

**Query:**
```prolog
?- holds({AUTH_A}, {PREDICATE_A}).
```

**Expected:** True
**Actual:** {RESULT}
**Status:** {PASS/FAIL}

##### Position B Test ({AUTH_B})

**Query:**
```prolog
?- holds({AUTH_B}, {PREDICATE_B}).
```

**Expected:** True
**Actual:** {RESULT}
**Status:** {PASS/FAIL}

##### Disagreement Test

**Query:**
```prolog
?- machloket({TOPIC}, {AUTH_A}, {AUTH_B}, M).
```

**Expected:** True with machloket marker
**Actual:** {RESULT}
**Status:** {PASS/FAIL}

---

{/FOR EACH}

### Regression Tests

Tests ensuring new rules don't break existing behavior.

**Corpus Files Tested:**
{LIST_OF_FILES}

| File | Tests | Passed | Failed |
|------|-------|--------|--------|
| {FILE} | {N} | {N} | {N} |
| ... | ... | ... | ... |

{IF ANY FAIL}
**Regression Failures:**

#### {TEST_NAME}

**File:** {FILE_PATH}
**Previous Result:** {EXPECTED}
**Current Result:** {ACTUAL}
**Breaking Change:** {DESCRIPTION}

**Recommendation:** {FIX_OR_ACCEPT}
{/IF}

---

## Phase D: Query Verification

### API Query Tests

Tests verifying the query API works correctly.

{FOR EACH QUERY TEST}

#### Query: {DESCRIPTION}

**API Call:**
```python
result = engine.query(
    world="{WORLD}",
    predicate="{PREDICATE}",
    args={ARGS}
)
```

**Expected:** {EXPECTED_RESULT}
**Actual:** {ACTUAL_RESULT}
**Status:** {PASS/FAIL}

---

{/FOR EACH}

### Derivation Tests

Tests verifying derivation chains are correctly returned.

{FOR EACH DERIVATION TEST}

#### Derivation: {RULE_ID}

**Query:**
```python
derivation = engine.get_derivation("{RULE_ID}")
```

**Expected Chain:**
```
{EXPECTED_CHAIN}
```

**Actual Chain:**
```
{ACTUAL_CHAIN}
```

**Status:** {PASS/FAIL}

---

{/FOR EACH}

### Performance Tests

| Metric | Target | Actual | Status |
|--------|--------|--------|--------|
| Grounding time | < 100ms | {N}ms | {PASS/FAIL} |
| First query | < 50ms | {N}ms | {PASS/FAIL} |
| Subsequent queries | < 10ms | {N}ms | {PASS/FAIL} |
| Memory usage | < 100MB | {N}MB | {PASS/FAIL} |

---

## Test Scenarios

### Generated Test File

The following test scenarios were generated and executed:

```yaml
# test-scenarios-YD-{SIMAN}-{SEIF}.yaml
test_suite:
  seif: "YD:{SIMAN}:{SEIF}"
  generated: "{TIMESTAMP}"

  positive_tests:
    - name: "{TEST_NAME}"
      description: "{DESCRIPTION}"
      setup:
        - "{FACT_1}"
        - "{FACT_2}"
      query: "{QUERY}"
      expected: "{EXPECTED}"

  negative_tests:
    - name: "{TEST_NAME}"
      description: "{DESCRIPTION}"
      setup:
        - "{FACT_1}"
      query: "{QUERY}"
      expected_failure: true

  edge_cases:
    - name: "{TEST_NAME}"
      description: "{DESCRIPTION}"
      setup:
        - "{FACT_1}"
      query: "{QUERY}"
      expected: "{EXPECTED}"

  machloket_tests:
    - topic: "{TOPIC}"
      authorities: ["{AUTH_A}", "{AUTH_B}"]
      tests:
        - world: "{AUTH_A}"
          query: "{QUERY}"
          expected: "{EXPECTED}"
        - world: "{AUTH_B}"
          query: "{QUERY}"
          expected: "{EXPECTED}"
```

---

## Validation Results Summary

### Pass/Fail Summary

| Phase | Component | Status |
|-------|-----------|--------|
| A | HLL Compilation | {PASS/FAIL} |
| A | ASP Grounding | {PASS/FAIL} |
| A | Satisfiability | {PASS/FAIL} |
| B | Disjointness | {PASS/FAIL} |
| B | Madrega Consistency | {PASS/FAIL} |
| B | World Inheritance | {PASS/FAIL} |
| B | Makor Completeness | {PASS/FAIL} |
| C | Positive Tests | {PASS/FAIL} |
| C | Negative Tests | {PASS/FAIL} |
| C | Edge Cases | {PASS/FAIL} |
| C | Machloket Tests | {PASS/FAIL} |
| C | Regression Tests | {PASS/FAIL} |
| D | API Queries | {PASS/FAIL} |
| D | Derivation | {PASS/FAIL} |
| D | Performance | {PASS/FAIL} |

### Overall Validation Status

**Status:** {PASS/FAIL}

{IF PASS}
✅ All validation checks passed. Ready for review.
{/IF}

{IF FAIL}
❌ Validation failed. The following issues must be resolved:

{FOR EACH FAILURE}
1. **{PHASE}: {COMPONENT}**
   - Issue: {DESCRIPTION}
   - Severity: {CRITICAL/WARNING}
   - Action: {REQUIRED_ACTION}
{/FOR EACH}
{/IF}

---

## Checkpoint Review Criteria

Please verify the following before approval:

- [ ] Compilation succeeds without errors
- [ ] Grounding completes without warnings
- [ ] Satisfiability is SAT (not UNSAT)
- [ ] All disjointness tests pass
- [ ] Madrega assignments are appropriate
- [ ] World inheritance is correct
- [ ] Makor attribution is complete
- [ ] Positive tests validate expected behavior
- [ ] Negative tests confirm prohibited behavior
- [ ] Edge cases are handled correctly
- [ ] Machloket positions are distinguishable
- [ ] Regression tests pass
- [ ] API queries return expected results
- [ ] Performance meets targets

---

## Approval

**Status:** ⏳ Pending Review

To approve this validation for final review, respond with:
> "Approved" or "Validation approved"

To request changes:
> "Needs revision: [specific feedback]"

---

*Generated by Mistaber Encoding Pipeline*
