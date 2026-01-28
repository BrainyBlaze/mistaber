# Test Scenario Patterns Reference

This document provides patterns and templates for generating comprehensive test scenarios for HLL encodings.

## Test Scenario Structure

### YAML Test Schema

```yaml
# test-scenarios-YD-{siman}-{seif}.yaml
schema_version: "1.0"
reference: "YD:{siman}:{seif}"
generated_at: "{timestamp}"

# Common setup facts used across tests
common_setup:
  foods:
    - "food(beef). food_type(beef, beheima)."
    - "food(chicken). food_type(chicken, of)."
    - "food(salmon). food_type(salmon, dag)."
    - "food(milk). food_type(milk, chalav)."
    - "food(butter). food_type(butter, chalav)."
    - "food(cheese). food_type(cheese, chalav)."

# Test suites organized by type
positive_tests: []
negative_tests: []
edge_cases: []
machloket_tests: []
regression_tests: []
```

---

## Pattern 1: Positive Test Pattern

**Purpose:** Verify expected behavior holds.

### Template

```yaml
positive_tests:
  - id: "pos_{siman}_{seif}_{topic}_{seq}"
    description: "{What should happen}"

    # Setup facts specific to this test
    setup:
      - "{fact1}"
      - "{fact2}"

    # Optional context
    context: lechatchila  # or bedieved, hefsed, etc.

    # World to test in
    world: "{world}"

    # What should hold
    query: "{atom_to_check}"
    expected: true

    # Optional: related queries
    also_check:
      - query: "{related_atom}"
        expected: true
```

### Examples

#### Basic Issur Test
```yaml
- id: pos_87_1_beheima_issur
  description: "Beef + milk mixture should be forbidden d'oraita"
  setup:
    - "mixture(m1)."
    - "contains(m1, beef)."
    - "contains(m1, milk)."
  world: base
  query: "holds(issur(achiila, m1, d_oraita), base)"
  expected: true
```

#### World-Specific Test
```yaml
- id: pos_87_3_dag_sakana_mechaber
  description: "Fish + dairy triggers sakana for Mechaber"
  setup:
    - "mixture(m_fish)."
    - "contains(m_fish, salmon)."
    - "contains(m_fish, milk)."
  world: mechaber
  query: "holds(sakana(m_fish), mechaber)"
  expected: true
  also_check:
    - query: "holds(issur(achiila, m_fish, sakana), mechaber)"
      expected: true
```

---

## Pattern 2: Negative Test Pattern

**Purpose:** Verify prohibited conclusions do NOT hold.

### Template

```yaml
negative_tests:
  - id: "neg_{siman}_{seif}_{topic}_{seq}"
    description: "{What should NOT happen}"

    setup:
      - "{fact1}"
      - "{fact2}"

    world: "{world}"

    # What should NOT hold
    query: "{atom_that_should_not_hold}"
    expected: false

    # Explanation of why it shouldn't hold
    reason: "{explanation}"
```

### Examples

#### Override Test
```yaml
- id: neg_87_3_dag_sakana_rema
  description: "Fish + dairy should NOT trigger sakana for Rema"
  setup:
    - "mixture(m_fish)."
    - "contains(m_fish, salmon)."
    - "contains(m_fish, milk)."
  world: rema
  query: "holds(sakana(m_fish), rema)"
  expected: false
  reason: "Rema overrides Mechaber's sakana ruling"
```

#### Category Exclusion Test
```yaml
- id: neg_87_1_dag_doraita
  description: "Fish + dairy should NOT trigger d'oraita issur"
  setup:
    - "mixture(m_fish)."
    - "contains(m_fish, salmon)."
    - "contains(m_fish, milk)."
  world: base
  query: "holds(issur(achiila, m_fish, d_oraita), base)"
  expected: false
  reason: "Fish is not beheima - no d'oraita BB prohibition"
```

---

## Pattern 3: Edge Case Pattern

**Purpose:** Test boundary conditions and unusual inputs.

### Template

```yaml
edge_cases:
  - id: "edge_{category}_{seq}"
    description: "{Edge case description}"
    category: "{empty|single|duplicate|missing|invalid}"

    setup:
      - "{minimal_or_unusual_facts}"

    tests:
      - query: "{query1}"
        expected: "{true|false}"
        note: "{why this is expected}"
```

### Common Edge Case Categories

#### Empty Cases
```yaml
- id: edge_empty_mixture
  description: "Empty mixture should not trigger any rules"
  category: empty
  setup:
    - "mixture(m_empty)."
    # No contains/2 facts
  tests:
    - query: "holds(issur(achiila, m_empty, _), base)"
      expected: false
      note: "No components means no issur"
    - query: "holds(sakana(m_empty), _)"
      expected: false
      note: "No components means no sakana"
```

#### Single Component Cases
```yaml
- id: edge_single_component
  description: "Single component mixture is not basar bechalav"
  category: single
  setup:
    - "mixture(m_single)."
    - "contains(m_single, beef)."
    # Only meat, no dairy
  tests:
    - query: "is_beheima_chalav_mixture(m_single)"
      expected: false
      note: "Need both beheima AND chalav"
```

#### Duplicate Cases
```yaml
- id: edge_double_meat
  description: "Two meats without dairy is not basar bechalav"
  category: duplicate
  setup:
    - "mixture(m_double)."
    - "contains(m_double, beef)."
    - "contains(m_double, chicken)."
  tests:
    - query: "is_beheima_chalav_mixture(m_double)"
      expected: false
      note: "Both are meat, no dairy"
```

#### Missing Type Cases
```yaml
- id: edge_missing_type
  description: "Food without food_type should not match patterns"
  category: missing
  setup:
    - "food(mystery)."
    - "mixture(m_mystery)."
    - "contains(m_mystery, mystery)."
    - "contains(m_mystery, milk)."
    # No food_type(mystery, _) fact
  tests:
    - query: "is_beheima_chalav_mixture(m_mystery)"
      expected: false
      note: "Cannot determine if mystery is beheima without food_type"
```

---

## Pattern 4: Machloket Test Pattern

**Purpose:** Verify disputes are correctly modeled.

### Template

```yaml
machloket_tests:
  - id: "mach_{topic}_{seq}"
    topic: "{machloket_topic}"
    description: "{What the dispute is about}"

    setup:
      - "{common_setup_for_dispute}"

    positions:
      - authority: "{auth_a}"
        world: "{world_a}"
        holds: "{expected_holding_a}"
        query: "holds({holding_a}, {world_a})"
        expected: true

      - authority: "{auth_b}"
        world: "{world_b}"
        holds: "{expected_holding_b}"
        query: "holds({holding_b}, {world_b})"
        expected: true

    # Verify positions are different
    disagreement:
      query_a_in_b: "holds({holding_a}, {world_b})"
      expected: false
      note: "{Why B doesn't hold A's position}"

    # Verify machloket marker
    marker:
      query: "machloket({topic}, {auth_a}, {auth_b}, _)"
      expected: true
```

### Example

```yaml
- id: mach_dag_chalav_01
  topic: dag_chalav
  description: "Fish and dairy sakana dispute"

  setup:
    - "mixture(m1)."
    - "contains(m1, salmon)."
    - "contains(m1, milk)."

  positions:
    - authority: Mechaber
      world: mechaber
      holds: "sakana"
      query: "holds(sakana(m1), mechaber)"
      expected: true

    - authority: Rema
      world: rema
      holds: "no_sakana"
      query: "holds(no_sakana(m1), rema)"
      expected: true

  disagreement:
    query_a_in_b: "holds(sakana(m1), rema)"
    expected: false
    note: "Rema overrides Mechaber's sakana"

  marker:
    query: "machloket(dag_chalav, mechaber, rema, m1)"
    expected: true
```

---

## Pattern 5: Inheritance Test Pattern

**Purpose:** Verify world inheritance works correctly.

### Template

```yaml
inheritance_tests:
  - id: "inherit_{parent}_{child}_{seq}"
    description: "{What should be inherited}"

    setup:
      - "{facts}"

    # Assertion in parent world
    parent:
      world: "{parent}"
      assertion: "{atom}"
      query: "holds({atom}, {parent})"
      expected: true

    # Should inherit to child
    child:
      world: "{child}"
      query: "holds({atom}, {child})"
      expected: true
      note: "Inherited from {parent}"
```

### Example

```yaml
- id: inherit_mechaber_sefardi_yo
  description: "Sefardi_yo should inherit mechaber's sakana"

  setup:
    - "mixture(m1). contains(m1, salmon). contains(m1, milk)."

  parent:
    world: mechaber
    assertion: "sakana(m1)"
    query: "holds(sakana(m1), mechaber)"
    expected: true

  child:
    world: sefardi_yo
    query: "holds(sakana(m1), sefardi_yo)"
    expected: true
    note: "Sefardi_yo inherits from mechaber via accessible/2"
```

---

## Pattern 6: Context Sensitivity Test Pattern

**Purpose:** Verify lechatchila/bedieved distinctions.

### Template

```yaml
context_tests:
  - id: "ctx_{context}_{seq}"
    description: "{How context affects ruling}"

    setup:
      - "{facts}"

    contexts:
      - context: lechatchila
        expected_ruling: "{stricter_ruling}"
        query: "{query_with_lechatchila}"
        expected: true

      - context: bedieved
        expected_ruling: "{more_lenient_ruling}"
        query: "{query_with_bedieved}"
        expected: true
```

### Example

```yaml
- id: ctx_bitul_lechatchila_bedieved
  description: "Bitul rules differ for lechatchila vs bedieved"

  setup:
    - "mixture(m1). ratio(m1, 30)."  # Less than 60

  contexts:
    - context: lechatchila
      expected_ruling: "issur (not nullified)"
      query: "holds(issur(achiila, m1, _), base), context(lechatchila)"
      expected: true

    - context: bedieved
      expected_ruling: "possibly mutar with sfek sfeika"
      query: "holds(heter(achiila, m1), base), context(bedieved)"
      expected: true  # If applicable rule exists
```

---

## Pattern 7: Regression Test Pattern

**Purpose:** Ensure existing behavior is preserved.

### Template

```yaml
regression_tests:
  - id: "reg_{original_seif}_{seq}"
    description: "Verify {original_seif} still works"
    original_encoding: "yd_{siman}/seif_{seif}.lp"

    # Baseline assertions that must continue to hold
    baseline:
      - query: "{established_query_1}"
        expected: true
        since: "{date_encoded}"

      - query: "{established_query_2}"
        expected: true
        since: "{date_encoded}"
```

### Example

```yaml
- id: reg_87_1_beheima_issur
  description: "Verify YD 87:1 beheima issur still works"
  original_encoding:
    base: "corpus/yd_87/base.lp"
    worlds: ["worlds/mechaber.lp", "worlds/rema.lp"]

  baseline:
    - query: "holds(issur(achiila, M, d_oraita), base), is_beheima_chalav_mixture(M)"
      expected: true
      since: "2026-01-20"

    - query: "holds(issur(bishul, M, d_oraita), base), is_beheima_chalav_mixture(M)"
      expected: true
      since: "2026-01-20"
```

---

## Test Generation Guidelines

### Minimum Test Coverage

For each seif encoding, generate at minimum:

| Category | Minimum Count | Description |
|----------|---------------|-------------|
| Positive | 5 | Core expected behavior |
| Negative | 3 | Things that should NOT hold |
| Edge | 3 | Boundary conditions |
| Machloket | 1 per dispute | Both positions + marker |
| Inheritance | 2 | Parent-child propagation |
| Regression | All existing | Never break old tests |

### Naming Convention

```
{type}_{siman}_{seif}_{topic}_{seq}

Examples:
pos_87_3_dag_sakana_01
neg_87_3_dag_doraita_01
edge_empty_mixture_01
mach_dag_chalav_01
inherit_mechaber_sefardi_01
reg_87_1_beheima_01
```

### Test Independence

Each test should:
- Define its own setup facts
- Not depend on other tests
- Clean up any state (if stateful)
- Be runnable in isolation

### Documentation

Each test should include:
- Clear description
- Setup rationale
- Expected result with reason
- Reference to source (SA, commentary) if applicable
