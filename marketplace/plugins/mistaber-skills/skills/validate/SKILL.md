---
name: validate
description: This skill should be used when the user asks to "validate encoding", "run tests", "compile rules", "check rules", "verify encoding", "test encoding", "run validation", or when the hll-encode checkpoint has been approved. Provides comprehensive guidance for Phase 3 of the encoding pipeline - compiling rules, running semantic checks, and generating test scenarios.
---

# Validation Skill

> **IMPORTANT: Do NOT use raw clingo.** Always use the `mistaber` CLI or `MistaberEngine` Python API. Raw `import clingo` / `clingo.Control()` is blocked by hooks and will be rejected.

## Purpose

Compile encoded HLL rules, run semantic validation checks, generate and execute test scenarios, and verify machloket encoding before human review.

## Prerequisites

Before invoking this skill:
1. HLL-encode checkpoint MUST be approved
2. Encoded `.lp` files exist:
   - Shared definitions in `mistaber/ontology/corpus/yd_{siman}/base.lp`
   - World-specific rules in `mistaber/ontology/worlds/*.lp`
3. Encoding report and mapping artifacts exist
4. Verify via `mistaber_client.get_state()` that `hll-encode` status is `approved`

> **Environment:** The API client is configured via environment variables:
> `MISTABER_SESSION_ID`, `MISTABER_API_TOKEN`, `MISTABER_API_BASE`

## MANDATORY: Session State — Mark Phase Active

> **Agent execution note:** All `mistaber_client` calls below are shown as `python3 -c "..."` bash commands. Run these directly in your terminal — do NOT write standalone Python scripts.

**FIRST THING you must do before any other work in this skill:**

```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import update_checkpoint
update_checkpoint('validate', status='in_progress')
"
```

This updates the dashboard to show this phase is active. Failure to call this will leave the session dashboard showing stale phase data.

## MANDATORY: Dashboard State Updates

Throughout this phase, you MUST call the following `mistaber_client` API functions to keep the session dashboard populated. **Failure to make these calls leaves the dashboard empty.**

### Notes — Log Key Milestones
```bash
# At start:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('validate', 'Starting validation for {seif_reference}')
"

# After compilation:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('validate', 'Compilation: {SAT/UNSAT} — {N} rules loaded, {M} atoms grounded')
"

# After semantic checks:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('validate', 'Semantic checks: {passed}/{total} passed')
"

# After behavioral tests:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('validate', 'Behavioral tests: {passed}p {failed}f {skipped}s')
"

# After test file generation:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('validate', 'Generated test files: {N} .lp scenarios, {M} .py tests')
"

# After query verification:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('validate', 'Query verification: {N} queries tested, all consistent')
"

# After report generation:
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import add_note
add_note('validate', 'Validation report generated with {total_checks} total checks')
"
```

## Phase A: Compilation Validation

### Step 1: HLL Compilation

Compile HLL to ASP using the compiler:

```python
from mistaber.dsl.compiler import compile_hll_file, CompileError

# Note: World-specific rules are in worlds/*.lp, shared definitions in corpus/yd_XX/base.lp
try:
    # Compile all world files that include the new rules
    for world_file in Path("mistaber/ontology/worlds").glob("*.lp"):
        result = compile_hll_file(world_file)
    compilation_status = "passed"
except CompileError as e:
    compilation_status = "failed"
    error_details = str(e)
```

### Step 2: ASP Grounding Test

Test that Clingo can ground the program:

```python
from mistaber.engine import MistaberEngine
from pathlib import Path

# Use MistaberEngine API (NOT raw clingo)
try:
    engine = MistaberEngine(Path("mistaber/ontology"), default_world="base")
    grounding_status = "passed"
except Exception as e:
    grounding_status = "failed"
    grounding_error = str(e)
```

### Step 3: Satisfiability Check

Verify the program is satisfiable (has at least one answer set):

```python
# Test satisfiability via MistaberEngine
atoms = engine.atoms()
if len(atoms) == 0:
    satisfiability = "UNSAT"
    # CRITICAL: rules are contradictory
else:
    satisfiability = "SAT"
```

**CRITICAL:** UNSAT means the rules contain contradictions. This MUST be resolved before proceeding.

## Phase B: Semantic Validation

### Step 1: Disjointness Verification

Verify no entity violates disjointness constraints:

```prolog
% No food can be both basar and chalav
:- food(F), food_type(F, basar), food_type(F, chalav).

% No mixture can have contradictory status
:- asserts(W, issur(A, M, _)), asserts(W, heter(A, M)), not override(W, _, _).
```

Run validation query:
```python
violations = engine.query("disjoint_violation(X, Y)")
if violations:
    semantic_errors.append(f"Disjointness violation: {violations}")
```

### Step 2: Madrega Consistency

Verify d'oraita rules have Torah sources:

```python
for rule in rules_with_madrega_doraita:
    makor_chain = get_makor_chain(rule)
    if not has_torah_source(makor_chain):
        warnings.append(
            f"Rule {rule} marked d_oraita but chain doesn't reach Torah"
        )
```

### Step 3: World Inheritance Verification

Verify world hierarchy is respected:

```python
# Check that asserts flow correctly through accessible/2
for world in ["mechaber", "rema", "sefardi_yo", "ashk_mb"]:
    base_assertions = engine.query(f"asserts(base, X)")
    world_holds = engine.query(f"holds(X, {world})")

    # Base assertions should propagate unless overridden
    for assertion in base_assertions:
        if assertion not in world_holds:
            if not is_overridden(world, assertion):
                errors.append(f"Inheritance broken: {assertion} not in {world}")
```

### Step 4: Makor Chain Integrity

Verify every normative rule has makor:

```python
normative_rules = engine.query("rule(R), scope(R, _)")
for rule in normative_rules:
    makor = engine.query(f"makor({rule['R']}, _)")
    if not makor:
        errors.append(f"Rule {rule['R']} missing makor")
```

## Phase C: Behavioral Testing

### Step 1: Generate Test Scenarios from Corpus

Based on the corpus statements, generate test cases:

```yaml
# test-scenarios-YD-87-3.yaml
scenarios:
  - id: test_dag_chalav_mechaber
    description: "Fish + dairy mixture should trigger sakana in mechaber world"
    setup: |
      food(salmon). food_type(salmon, dag).
      food(cream). food_type(cream, chalav).
      mixture(m1). contains(m1, salmon). contains(m1, cream).
    expected:
      mechaber:
        - holds(sakana(m1), mechaber)
        - holds(issur(achiila, m1, sakana), mechaber)
      rema:
        - holds(heter(achiila, m1), rema)
        - holds(no_sakana(m1), rema)
```

### Step 2: Positive Tests

Test that expected conclusions hold:

```python
def run_positive_test(scenario, world):
    # Setup scenario
    result = engine.analyze(scenario['setup'], world=world)

    # Check expected atoms
    for expected in scenario['expected'][world]:
        assert expected in result['atoms'], \
            f"Expected {expected} not found in {world}"
```

### Step 3: Negative Tests

Test that incorrect conclusions do NOT hold:

```python
def run_negative_test(scenario, world):
    result = engine.analyze(scenario['setup'], world=world)

    for unexpected in scenario.get('unexpected', {}).get(world, []):
        assert unexpected not in result['atoms'], \
            f"Unexpected {unexpected} found in {world}"
```

### Step 4: Edge Cases

Test boundary conditions:

```yaml
edge_cases:
  - id: empty_mixture
    description: "Empty mixture should not trigger rules"
    setup: "mixture(m_empty)."
    expected:
      base:
        - not holds(issur(achiila, m_empty, _), base)

  - id: single_component
    description: "Single component mixture"
    setup: |
      food(beef). food_type(beef, beheima).
      mixture(m_single). contains(m_single, beef).
    expected:
      base:
        - not holds(issur(achiila, m_single, _), base)
```

### Step 5: Machloket Verification

Verify both positions are derivable:

```python
def verify_machloket(machloket_entry):
    topic = machloket_entry['topic']
    auth_a = machloket_entry['position_a']['authority']
    auth_b = machloket_entry['position_b']['authority']

    # Check position A holds in world A
    result_a = engine.query(f"holds({auth_a}_position, {auth_a})")
    assert result_a, f"Position A not derivable in {auth_a}"

    # Check position B holds in world B
    result_b = engine.query(f"holds({auth_b}_position, {auth_b})")
    assert result_b, f"Position B not derivable in {auth_b}"

    # Check machloket marker exists
    marker = engine.query(f"machloket({topic}, {auth_a}, {auth_b}, _)")
    assert marker, f"Machloket marker missing for {topic}"
```

### Step 6: Regression Testing

Run all existing tests to ensure no regressions:

```bash
pytest tests/ontology/ -v
```

Parse results:
```python
def parse_pytest_results(output):
    passed = int(re.search(r'(\d+) passed', output).group(1))
    failed = int(re.search(r'(\d+) failed', output).group(1) or 0)
    skipped = int(re.search(r'(\d+) skipped', output).group(1) or 0)

    return {
        'passed': passed,
        'failed': failed,
        'skipped': skipped,
        'total': passed + failed + skipped,
        'success': failed == 0
    }
```

### Step 7: Context Sensitivity Testing

Test lechatchila/bedieved distinctions:

```yaml
context_tests:
  - id: test_lechatchila
    context: lechatchila
    setup: "..."
    expected: "strict ruling"

  - id: test_bedieved
    context: bedieved
    setup: "..."
    expected: "lenient ruling"
```

## Phase D: Generate Runnable Test Files

After defining test scenarios in the YAML spec, generate runnable files in `.mistaber-artifacts/tests/` for dashboard integration:

**MANDATORY:** You MUST create at least one `.lp` scenario file and one `test_*.py` pytest file in `.mistaber-artifacts/tests/` before requesting checkpoint approval. The checkpoint-enforcement hook will block if these files are missing.

### .lp Scenario Files

For each test group (positive, negative, machloket), generate a standalone `.lp` file:

**Naming:** `scenario_<group>_<siman>_<seif>.lp`

#### MANDATORY: `#show` Directives

Every `.lp` scenario file **MUST** include `#show` directives to filter output to only the relevant derived atoms. Without `#show`, the solver dumps **all** 700+ atoms from the full ontology, making output unreadable.

**Rules for `#show` directives:**
1. Always include `#show holds/2.` — this is the primary conclusion predicate
2. Add `#show` for any domain-specific derived predicates being tested (e.g., `is_beheima_chalav_mixture/1`, `sakana/1`)
3. Add `#show machloket/4.` if testing machloket scenarios
4. Do NOT show base facts like `food/1`, `food_type/2`, `mixture/1`, `contains/2` — these are inputs, not conclusions
5. Place `#show` directives at the **end** of the file, after all facts and rules

```prolog
% scenario_pos_87_3.lp — Positive tests for YD 87:3
% Auto-generated from test-scenarios-YD-87-3.yaml

% Setup facts
food(beef_steak).
food_type(beef_steak, beheima).
food(cow_milk).
food_type(cow_milk, chalav).
mixture(beef_milk_mix).
contains(beef_milk_mix, beef_steak).
contains(beef_milk_mix, cow_milk).

% Expected: holds(issur(achiila,beef_milk_mix,d_oraita),mechaber) should be derivable

% === Output filter — show only derived conclusions ===
#show holds/2.
#show is_beheima_chalav_mixture/1.
#show machloket/4.
```

**Expected clean output (~20 atoms instead of 700+):**
```
holds(issur(achiila,beef_milk_mix,d_oraita),mechaber)
holds(issur(achiila,beef_milk_mix,basar_bechalav),base)
is_beheima_chalav_mixture(beef_milk_mix)
```

The dashboard test runner will also automatically append **derivation traces** for key `holds/2` atoms using xclingo, so test output includes both the conclusions and how they were derived.

### Pytest Files

Generate a single pytest file per seif:

**Naming:** `test_yd_<siman>_<seif>.py`

```python
"""Integration tests for YD {siman}:{seif} encoding."""
from pathlib import Path
from mistaber.engine import MistaberEngine

ONTOLOGY = Path("mistaber/ontology")

def test_positive_basar_bechalav():
    engine = MistaberEngine(ONTOLOGY, default_world="base")
    facts = "food(beef). food_type(beef, beheima). food(milk). food_type(milk, chalav). mixture(m). contains(m, beef). contains(m, milk)."
    result = engine.analyze(facts)
    atoms = [str(a) for a in result.get("atoms", [])]
    assert any("issur" in a for a in atoms)
```

### Result Persistence

After running tests (via dashboard or manually), results are saved as JSON sidecars:
- `scenario_pos_87_3.json` — last run output, pass/fail, atoms
- `test_yd_87_3.json` — last pytest output, pass/fail, duration

The agent can read these `.json` files to check previous results without re-running.

## Phase E: Query Verification

### Step 1: Engine API Testing

Test all engine methods work with new rules:

```python
# Test ask()
assert engine.ask(f"holds(issur(achiila, m1, d_oraita), base)")

# Test query()
results = engine.query("holds(issur(A, M, L), W)")
assert len(results) > 0

# Test compare()
comparison = engine.compare(
    "holds(issur(achiila, M, L), W)",
    worlds=["mechaber", "rema"]
)
assert "mechaber" in comparison
assert "rema" in comparison
```

### Step 2: Derivation Chain Testing

Test explain() produces valid derivation:

```python
explanation = engine.explain(
    "holds(issur(achiila, m1, d_oraita), mechaber)",
    world="mechaber",
    additional_facts="food(beef). food_type(beef, beheima). ..."
)

assert explanation['derivation'] is not None
assert len(explanation['tree']) > 0
```

### Step 3: Performance Testing

Ensure queries complete in reasonable time:

```python
import time

start = time.time()
for _ in range(100):
    engine.query("holds(issur(A, M, L), W)")
elapsed = time.time() - start

avg_query_time = elapsed / 100
assert avg_query_time < 0.1, f"Query too slow: {avg_query_time}s"
```

## Phase F: Validation Report

Generate comprehensive validation report.

### Output 1: Validation Report

`validation-report-YD-{siman}-{seif}.md`

```markdown
# Validation Report: YD {siman}:{seif}

## Summary
- **Reference:** YD {siman}:{seif}
- **Validated:** {timestamp}
- **Status:** {PASSED/FAILED}

## Compilation
- HLL Compilation: {passed/failed}
- ASP Grounding: {passed/failed}
- Satisfiability: {SAT/UNSAT}

## Semantic Validation
- Disjointness: {passed/failed}
- Madrega Consistency: {passed/failed}
- World Inheritance: {passed/failed}
- Makor Integrity: {passed/failed}

## Behavioral Tests
- Positive Tests: {N} passed
- Negative Tests: {N} passed
- Edge Cases: {N} passed
- Machloket Verification: {passed/failed}
- Regression: {N}/{N} passed

## Query Verification
- ask(): {passed/failed}
- query(): {passed/failed}
- compare(): {passed/failed}
- explain(): {passed/failed}

## Performance
- Average Query Time: {N}ms
- Grounding Time: {N}ms

## Issues Found
{list of issues if any}
```

### Output 2: Validation Results YAML

`validation-results-YD-{siman}-{seif}.yaml`

```yaml
reference: "YD:{siman}:{seif}"
validated_at: "{timestamp}"
status: passed  # or failed

compilation:
  hll_compilation: passed
  asp_grounding: passed
  satisfiability: SAT

semantic:
  disjointness: passed
  madrega_consistency: passed
  world_inheritance: passed
  makor_integrity: passed

behavioral:
  positive_tests:
    total: 10
    passed: 10
    failed: 0
  negative_tests:
    total: 5
    passed: 5
    failed: 0
  edge_cases:
    total: 3
    passed: 3
    failed: 0
  machloket:
    verified: true
  regression:
    total: 495
    passed: 495
    failed: 0
    skipped: 0

performance:
  avg_query_ms: 45
  grounding_ms: 120
```

### Output 3: Test Scenarios

`test-scenarios-YD-{siman}-{seif}.yaml`

Full test scenarios for future regression testing.

### Output 4: Performance Metrics

`performance-metrics-YD-{siman}-{seif}.yaml`

Detailed performance measurements.

## Checkpoint Criteria

Before requesting human approval, verify:

- [ ] Compilation successful (no syntax errors)
- [ ] Program is SAT (no contradictions)
- [ ] All semantic checks pass
- [ ] All generated tests pass
- [ ] Machloket properly verified
- [ ] No regression failures
- [ ] Performance acceptable (<100ms avg query)

## MANDATORY: Definition of Done — Self-Validation Checklist

**You MUST verify ALL items below BEFORE calling `update_checkpoint` with `pending_review`.** Do NOT skip any item.

### Protocol Compliance
- [ ] Called `update_checkpoint("validate", status="in_progress")` at the very start
- [ ] Added notes at each milestone via `add_note()`
- [ ] Did NOT skip any phase (A through F)
- [ ] Did NOT use raw `import clingo` or `clingo.Control()` — used `mistaber` CLI or `MistaberEngine` only
- [ ] Generated at least one `.lp` scenario file AND one `test_*.py` pytest file in `.mistaber-artifacts/tests/`

### Artifacts
- [ ] `validation-report-YD-{siman}-{seif}.md` in `.mistaber-artifacts/`
- [ ] At least one `.lp` scenario file in `.mistaber-artifacts/tests/`
- [ ] At least one `test_*.py` file in `.mistaber-artifacts/tests/`
- [ ] All `.lp` test files include `#show` directives (at minimum `#show holds/2.`)
- [ ] All test files are syntactically valid and runnable

### Test Results
- [ ] Compilation succeeded (SAT on base ontology + new rules)
- [ ] All semantic checks passed
- [ ] All generated tests passed
- [ ] Machloket properly verified (different worlds yield different results)
- [ ] No regression failures

### Dashboard Verification
- [ ] Notes have entries covering each validation sub-phase
- [ ] At least 4 notes logged during this phase

## Session State Update

After verifying ALL items above, update state. **Include test_results and compile_results** so the dashboard CurrentPhaseCard renders correctly:

```bash
python3 -c "
import sys; sys.path.insert(0, '/app/marketplace/plugins/mistaber-skills')
from lib.mistaber_client import update_phase, update_checkpoint
update_phase('validate')
update_checkpoint('validate',
    status='pending_review',
    artifacts=[
        {'path': '.mistaber-artifacts/validation-report-YD-{siman}-{seif}.md', 'type': 'markdown', 'size': 0},
        {'path': '.mistaber-artifacts/tests/scenario_pos_{siman}_{seif}.lp', 'type': 'lp', 'size': 0},
        {'path': '.mistaber-artifacts/tests/test_yd_{siman}_{seif}.py', 'type': 'python', 'size': 0},
    ],
    test_results={
        'passed': <actual_passed_count>,
        'failed': <actual_failed_count>,
        'skipped': <actual_skipped_count>,
    },
    compile_results={
        'status': '<SAT or UNSAT>',
    },
)
"
```

## Additional Resources

### Reference Files

- **`references/validation-checks.md`** - Detailed validation check reference
- **`references/test-patterns.md`** - Test scenario patterns

### Utility Scripts

- **`scripts/run-validation.py`** - Full validation runner
- **`scripts/generate-tests.py`** - Test scenario generator

## Main Documentation Links

For comprehensive documentation, see the main Mistaber documentation site:

| Resource | Description |
|----------|-------------|
| [HLL Language Reference](https://docs.mistaber.ai/reference/hll-language/) | Complete HLL syntax and directives |
| [Predicate Registry](https://docs.mistaber.ai/reference/predicates/) | All available predicates |
| [World Hierarchy](https://docs.mistaber.ai/explanation/architecture/kripke-implementation/) | Kripke world implementation |
| [Encoding Guidelines](https://docs.mistaber.ai/guidelines/) | Best practices for encoding |
| [Glossary](https://docs.mistaber.ai/explanation/glossary/) | Terms and definitions |
| [Troubleshooting](https://docs.mistaber.ai/getting-started/troubleshooting/) | Common issues and solutions |
| [Detailed Validate Docs](https://docs.mistaber.ai/plugin/skills/validate/) | In-depth skill documentation |
