# Validation Checks Reference

This document provides detailed specifications for all validation checks performed on HLL encodings.

## Phase A: Compilation Validation

### A.1 HLL Compilation Check

**Purpose:** Verify HLL file compiles without syntax errors.

**Process:**
1. Load HLL file
2. Parse directives (@world, @rule, @makor, @madrega)
3. Validate directive syntax
4. Transform to ASP

**Pass Criteria:**
- No parse errors
- All directives valid
- Transformation completes

**Failure Actions:**
- Report exact line number and error
- Show code context
- Suggest fixes

**Example Error:**
```
HLL Compilation Error:
  File: worlds/mechaber.lp
  Line 45: Invalid makor format

  Found:   makor(r_dag_no_bb, sa(yd:87:3)).
  Expected: makor(r_dag_no_bb, sa("yd:87:3")).

  Fix: Add quotes around reference string
```

### A.2 ASP Grounding Check

**Purpose:** Verify Clingo can ground the program.

**Process:**
1. Load all ontology files
2. Invoke Clingo grounding
3. Check for grounding errors

**Pass Criteria:**
- Grounding completes without errors
- No unsafe variables
- No infinite loops detected

**Common Failures:**
- **Unsafe variable:** Variable appears only in negative literals
- **Grounding timeout:** Rule generates too many ground instances
- **Undefined predicate:** Referenced predicate not defined

**Example Error:**
```
ASP Grounding Error:
  Rule: asserts(W, issur(achiila, M, L)) :- undefined_pred(M).
  Error: 'undefined_pred' not defined

  Fix: Define predicate or check spelling
```

### A.3 Satisfiability Check

**Purpose:** Verify the program is satisfiable (not contradictory).

**Process:**
1. Run Clingo solver
2. Request at least one answer set
3. Verify SAT/UNSAT status

**Pass Criteria:**
- Program is SAT (at least one model exists)
- Models are finite

**CRITICAL:** UNSAT means rules are contradictory. This MUST be resolved.

**UNSAT Analysis Process:**
1. Extract minimal unsatisfiable core
2. Identify conflicting rules
3. Present to human reviewer

**Example UNSAT:**
```
UNSAT DETECTED - Rules are contradictory

Conflicting Rules:
  1. asserts(base, issur(achiila, M, d_oraita)) :- condition(M).
  2. asserts(base, heter(achiila, M)) :- condition(M).

Problem: Same mixture cannot be both issur and heter in same world.

Resolution Options:
  a) Add distinguishing condition
  b) Move one rule to different world
  c) Add override mechanism
```

---

## Phase B: Semantic Validation

### B.1 Disjointness Verification

**Purpose:** Verify mutually exclusive predicates don't overlap.

**Disjoint Pairs:**
| Predicate A | Predicate B | Meaning |
|------------|-------------|---------|
| issur(A, M, L) | heter(A, M) | Can't be both forbidden and permitted |
| sakana(M) | no_sakana(M) | Can't have and not have danger |
| batel(M) | lo_batel(M) | Can't be both nullified and not |
| d_oraita | d_rabanan | Rule can't be both levels |

**Check Implementation:**
```prolog
% Disjointness constraint
:- holds(issur(A, M, _), W), holds(heter(A, M), W),
   not override(W, issur(A, M, _), _).
```

**Pass Criteria:**
- No violations of disjointness constraints
- Or violations explained by override mechanism

**Example Violation:**
```
Disjointness Violation:
  World: mechaber
  Conflict: issur(achiila, m1, d_rabanan) AND heter(achiila, m1)

  This is a semantic error - same action on same mixture
  cannot be both forbidden and permitted.
```

### B.2 Madrega Consistency

**Purpose:** Verify madrega levels match source chain.

**Consistency Rules:**
- `d_oraita` → Must have Torah source in makor chain
- `d_rabanan` → Must NOT have Torah as primary source
- `minhag` → Should cite minhag-based sources
- `chumra` → Can have any source (stringency choice)

**Check Implementation:**
```python
def check_madrega_consistency(rule_id, madrega, makor_chain):
    if madrega == "d_oraita":
        if not has_torah_source(makor_chain):
            return Warning(
                f"Rule {rule_id} marked d_oraita but "
                "makor chain doesn't reach Torah"
            )
    elif madrega == "d_rabanan":
        if has_torah_source(makor_chain) and is_direct_torah(makor_chain):
            return Warning(
                f"Rule {rule_id} marked d_rabanan but "
                "has direct Torah source"
            )
    return None
```

### B.3 World Inheritance Verification

**Purpose:** Verify world inheritance works correctly.

**Inheritance Rules:**
```
base → mechaber → sefardi_yo
base → rema → ashk_mb
base → rema → ashk_ah
base → gra → ashk_ah
```

**Checks:**
1. Base assertions propagate to child worlds
2. Overrides only in child worlds
3. No orphan overrides (overriding non-existent assertions)

**Example Check:**
```python
def verify_inheritance(base_assertions, world, world_holdings):
    for assertion in base_assertions:
        if assertion not in world_holdings:
            if not is_overridden(world, assertion):
                yield Error(
                    f"Inheritance broken: {assertion} from base "
                    f"not in {world} and not overridden"
                )
```

### B.4 Makor Chain Integrity

**Purpose:** Verify every normative rule has complete source attribution.

**Requirements:**
- Every `rule/1` with normative predicate MUST have `makor/2`
- Chain should reach authoritative terminus:
  - Torah (for d_oraita)
  - Mishnah/Gemara/Takana (for d_rabanan)
  - Documented minhag (for minhag)

**Check Implementation:**
```python
def check_makor_integrity(rule_id, makor_chain, madrega):
    if not makor_chain:
        return Error(f"Rule {rule_id} has no makor")

    if madrega == "d_oraita" and not reaches_torah(makor_chain):
        return Warning(
            f"D'oraita rule {rule_id} doesn't reach Torah source"
        )

    if not has_primary_source(makor_chain):
        return Error(f"Rule {rule_id} missing primary SA source")

    return None
```

---

## Phase C: Behavioral Testing

### C.1 Positive Test Structure

**Purpose:** Verify expected conclusions hold.

**Test Structure:**
```yaml
test:
  id: test_positive_001
  type: positive
  description: "Fish + dairy mixture triggers sakana in mechaber"

  setup:
    facts:
      - "food(salmon)."
      - "food_type(salmon, dag)."
      - "food(cream)."
      - "food_type(cream, chalav)."
      - "mixture(m1)."
      - "contains(m1, salmon)."
      - "contains(m1, cream)."

  world: mechaber

  assertions:
    - atom: "holds(sakana(m1), mechaber)"
      expected: true
    - atom: "holds(issur(achiila, m1, sakana), mechaber)"
      expected: true
```

**Execution:**
1. Load base ontology
2. Add setup facts
3. Run query for each assertion
4. Compare actual vs expected

### C.2 Negative Test Structure

**Purpose:** Verify prohibited conclusions do NOT hold.

**Test Structure:**
```yaml
test:
  id: test_negative_001
  type: negative
  description: "Fish + dairy should NOT trigger sakana in rema"

  setup:
    facts:
      - "food(salmon). food_type(salmon, dag)."
      - "food(cream). food_type(cream, chalav)."
      - "mixture(m1). contains(m1, salmon). contains(m1, cream)."

  world: rema

  assertions:
    - atom: "holds(sakana(m1), rema)"
      expected: false
```

### C.3 Edge Case Test Structure

**Purpose:** Verify boundary conditions.

**Edge Cases to Test:**
- Empty mixture
- Single-component mixture
- Same food type twice
- Missing food_type
- Unknown food

**Test Structure:**
```yaml
test:
  id: test_edge_empty_mixture
  type: edge_case
  description: "Empty mixture should not trigger any rules"

  setup:
    facts:
      - "mixture(m_empty)."
      # No contains/2 facts

  assertions:
    - atom: "holds(issur(achiila, m_empty, _), base)"
      expected: false
    - atom: "holds(sakana(m_empty), _)"
      expected: false
```

### C.4 Machloket Test Structure

**Purpose:** Verify disputes are correctly modeled.

**Test Structure:**
```yaml
test:
  id: test_machloket_dag_chalav
  type: machloket
  description: "Dag bechalav machloket between mechaber and rema"

  setup:
    facts:
      - "food(fish). food_type(fish, dag)."
      - "food(milk). food_type(milk, chalav)."
      - "mixture(m1). contains(m1, fish). contains(m1, milk)."

  dispute:
    topic: dag_chalav
    authorities:
      - authority: mechaber
        expected_holding: "sakana(m1)"
      - authority: rema
        expected_holding: "heter(achiila, m1)"

  machloket_marker:
    predicate: "machloket(dag_chalav, mechaber, rema, m1)"
    expected: true
```

### C.5 Regression Test Execution

**Purpose:** Ensure new rules don't break existing behavior.

**Process:**
1. Run all existing test files
2. Compare results to baseline
3. Report any changes

**Pass Criteria:**
- All previously passing tests still pass
- No new failures introduced
- Performance not significantly degraded

---

## Phase D: Query Verification

### D.1 Engine API Tests

**Purpose:** Verify query API functions correctly.

**API Methods to Test:**

#### ask()
```python
# Boolean query
result = engine.ask("holds(issur(achiila, m1, d_oraita), base)")
assert isinstance(result, bool)
```

#### query()
```python
# Open query
results = engine.query("holds(issur(A, M, L), W)")
assert isinstance(results, list)
assert all("A" in r and "M" in r and "L" in r and "W" in r for r in results)
```

#### compare()
```python
# Cross-world comparison
comparison = engine.compare(
    "holds(sakana(M), W)",
    worlds=["mechaber", "rema"]
)
assert "mechaber" in comparison
assert "rema" in comparison
```

#### explain()
```python
# Derivation explanation
explanation = engine.explain(
    "holds(sakana(m1), mechaber)",
    additional_facts="..."
)
assert "derivation" in explanation
assert "tree" in explanation
```

### D.2 Derivation Tests

**Purpose:** Verify derivation chains are correctly returned.

**Test Structure:**
```yaml
test:
  id: test_derivation_sakana
  query: "holds(sakana(m1), mechaber)"

  expected_derivation_contains:
    - "asserts(mechaber, sakana(m1))"
    - "is_dag_chalav_mixture(m1)"
    - "rule(r_bb_dag_sakana)"
    - "makor(r_bb_dag_sakana, sa(\"yd:87:3\"))"
```

### D.3 Performance Tests

**Purpose:** Ensure queries complete in acceptable time.

**Thresholds:**
| Operation | Target | Warning | Failure |
|-----------|--------|---------|---------|
| Grounding | < 500ms | < 1s | > 2s |
| First query | < 100ms | < 200ms | > 500ms |
| Subsequent queries | < 50ms | < 100ms | > 200ms |
| Complex comparison | < 200ms | < 500ms | > 1s |

**Test Implementation:**
```python
import time

def test_query_performance():
    start = time.time()
    for _ in range(100):
        engine.query("holds(issur(A, M, L), W)")
    elapsed = time.time() - start

    avg_ms = (elapsed / 100) * 1000

    if avg_ms > 200:
        return Failure(f"Query too slow: {avg_ms:.1f}ms")
    elif avg_ms > 100:
        return Warning(f"Query slower than target: {avg_ms:.1f}ms")
    else:
        return Pass(f"Query performance: {avg_ms:.1f}ms")
```

---

## Validation Report Format

### Summary Section

```markdown
## Validation Summary

| Check | Status | Details |
|-------|--------|---------|
| HLL Compilation | ✅ Pass | No errors |
| ASP Grounding | ✅ Pass | 1,245 atoms |
| Satisfiability | ✅ SAT | 3 models |
| Disjointness | ✅ Pass | No violations |
| Madrega | ⚠️ Warning | 1 warning |
| World Inheritance | ✅ Pass | Correct |
| Makor Integrity | ✅ Pass | All complete |
| Positive Tests | ✅ 15/15 | All pass |
| Negative Tests | ✅ 8/8 | All pass |
| Edge Cases | ✅ 5/5 | All pass |
| Machloket | ✅ Pass | Verified |
| Regression | ✅ 495/495 | No failures |
| Performance | ✅ Pass | 45ms avg |
```

### Detailed Results

For each check category, provide:
1. Pass/Fail status
2. Count of items checked
3. Details of any failures
4. Warnings if applicable

### Actionable Items

List items requiring attention:
- Errors that MUST be fixed
- Warnings to review
- Recommendations for improvement
