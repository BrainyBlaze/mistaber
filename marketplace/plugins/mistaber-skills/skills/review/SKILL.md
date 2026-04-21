---
name: review
description: This skill should be used when the user asks to "review encoding", "prepare review", "final review", "create review package", "check before commit", "assemble review", or when the validate checkpoint has been approved. Provides comprehensive guidance for Phase 4 of the encoding pipeline - assembling the complete review package for final human approval.
---

# Review Skill

## Purpose

Assemble a comprehensive review package containing all artifacts, checklists, and interactive query capabilities for final human expert approval before committing the encoding.

## Prerequisites

Before invoking this skill:
1. Validate checkpoint MUST be approved
2. All validation tests passed
3. Verify via `mistaber_client.get_state()` that `validate` status is `approved`

> **Environment:** The API client is configured via environment variables:
> `MISTABER_SESSION_ID`, `MISTABER_API_KEY`, `MISTABER_API_BASE`

## MANDATORY: Session State — Mark Phase Active

> **Agent execution note:** All `mistaber_client` calls below use MCP tools directly. Invoke them as tool calls — do NOT write standalone Python scripts.

**FIRST THING you must do before any other work in this skill:**

```
mcp__mistaber__session_update_checkpoint(phase='review', status='in_progress')
```

This updates the dashboard to show this phase is active. Failure to call this will leave the session dashboard showing stale phase data.

## MANDATORY: Dashboard State Updates

Throughout this phase, you MUST call the following `mistaber_client` API functions to keep the session dashboard populated. **Failure to make these calls leaves the dashboard empty.**

### Notes — Log Key Milestones
```
# At start:
mcp__mistaber__session_add_note(phase='review', note='Starting review package assembly for {seif_reference}')

# After executive summary:
mcp__mistaber__session_add_note(phase='review', note='Executive summary drafted')

# After source verification:
mcp__mistaber__session_add_note(phase='review', note='Source verification: {verified}/{total} sources checked')

# After encoding review:
mcp__mistaber__session_add_note(phase='review', note='Encoding review: {N} rules reviewed, {issues} issues found')

# After validation evidence:
mcp__mistaber__session_add_note(phase='review', note='Validation evidence compiled: {test_count} tests, all passing')

# After halachic checklist:
mcp__mistaber__session_add_note(phase='review', note='Halachic accuracy checklist: {completed}/{total} items verified')

# After technical checklist:
mcp__mistaber__session_add_note(phase='review', note='Technical accuracy checklist: {completed}/{total} items verified')

# After encoding decisions checklist:
mcp__mistaber__session_add_note(phase='review', note='Encoding decisions review: {approved}/{total} decisions approved, {debatable} marked debatable')

# After review package complete:
mcp__mistaber__session_add_note(phase='review', note='Review package assembled and ready for human approval')
```

## Review Package Assembly

### Component 1: Executive Summary

Create a concise summary of the encoding:

```markdown
## Executive Summary

**Reference:** Yoreh Deah {siman}:{seif}
**Topic:** {topic_description}

### Encoding Metrics
| Metric | Value |
|--------|-------|
| Rules Encoded | {N} |
| Worlds Covered | {list} |
| Machloket Count | {N} |
| Complexity Score | {N}/10 |

### Status
- Corpus Preparation: ✅ Approved
- HLL Encoding: ✅ Approved
- Validation: ✅ Passed

### Key Decisions
1. {decision_1}
2. {decision_2}
```

### Component 2: Source Verification

Present original sources for human verification:

```markdown
## Source Verification

### Original Hebrew Text
```hebrew
{hebrew_text_from_corpus}
```

### English Translation
{english_translation}

### Translation Comparison
| Version | Text |
|---------|------|
| Sefaria | {text} |
| Artscroll | {text} |

### Derivation Chain

```mermaid
{mermaid_diagram_from_corpus}
```

### Commentary Excerpts

#### Shach
> {shach_excerpt}

Classification: {type}

#### Taz
> {taz_excerpt}

Classification: {type}
```

### Component 3: Encoding Review

Present the encoded rules with highlighting:

```markdown
## Encoding Review

### Base World Rules

```prolog
% === UNIVERSAL RULINGS ===
% These apply to all authorities
% NOTE: Topic-based naming (r_dag_*), not siman-seif (r_87_3_*)

rule(r_dag_no_bb).
makor(r_dag_no_bb, sa("yd:87:3")).
scope(r_dag_no_bb, base).

% Fish has no basar bechalav prohibition
asserts(base, no_bb_issur(M)) :-
    is_dag_chalav_mixture(M).
```

### Mechaber World Rules

```prolog
% === MECHABER (SEFARDI) ===
% Fish + dairy has SAKANA concern

rule(r_bb_dag_sakana).
makor(r_bb_dag_sakana, sa("yd:87:3")).
makor(r_bb_dag_sakana, beit_yosef("yd:87")).
scope(r_bb_dag_sakana, mechaber).

asserts(mechaber, sakana(M)) :-    % <-- KEY RULING
    is_dag_chalav_mixture(M).
```

### Rema World Rules

```prolog
% === REMA (ASHKENAZI) ===
% DISAGREES - Fish + dairy is PERMITTED
% Authority prefix: r_rema_*

rule(r_rema_dag_chalav_mutar).
makor(r_rema_dag_chalav_mutar, rema("yd:87:3")).
scope(r_rema_dag_chalav_mutar, rema).

override(rema, sakana(M), no_sakana) :-    % <-- OVERRIDE (descriptive value)
    is_dag_chalav_mixture(M).

asserts(rema, heter(achiila, M)) :-    % <-- OPPOSITE RULING
    is_dag_chalav_mixture(M).
```

### Statement→Rule Traceability

| Statement | Rule ID | Predicate | World |
|-----------|---------|-----------|-------|
| s1: "דגים... אין איסור" | r_dag_no_bb | no_bb_issur | base |
| s2: "מותר לבשלם" | r_dag_bishul_heter | heter(bishul) | base |
| s3: "מפני הסכנה" | r_bb_dag_sakana | sakana | mechaber |
| s3 (Rema disagrees) | r_rema_dag_chalav_mutar | heter(achiila) | rema |

### World Inheritance Diagram

```mermaid
graph TD
    BASE["base<br/>no_bb_issur(M)"] --> MECH["mechaber<br/>+ sakana(M)"]
    BASE --> REMA["rema<br/>+ heter(achiila, M)<br/>override sakana"]
    MECH --> SEF["sefardi_yo<br/>(inherits sakana)"]
    REMA --> ASHK_MB["ashk_mb<br/>(inherits heter)"]
    REMA --> ASHK_AH["ashk_ah<br/>(inherits heter)"]
```

### Machloket Details

**Topic:** dag_chalav (Fish and Dairy)

| Aspect | Mechaber | Rema |
|--------|----------|------|
| Ruling | Forbidden (sakana) | Permitted |
| Basis | Medical sources | Ashkenazi practice |
| Practical | No lox + cream cheese | Lox + cream cheese OK |
```

### Component 4: Validation Evidence

Present test results and query outputs:

```markdown
## Validation Evidence

### Test Results

| Category | Passed | Failed | Total |
|----------|--------|--------|-------|
| Positive Tests | 10 | 0 | 10 |
| Negative Tests | 5 | 0 | 5 |
| Edge Cases | 3 | 0 | 3 |
| Machloket | ✅ | - | 1 |
| Regression | 495 | 0 | 495 |

### Sample Queries

#### Query 1: Fish + Dairy in Mechaber World
```
>>> engine.ask("holds(sakana(m1), mechaber)")
True

>>> engine.analyze('''
...     food(salmon). food_type(salmon, dag).
...     food(cream). food_type(cream, chalav).
...     mixture(m1). contains(m1, salmon). contains(m1, cream).
... ''', world="mechaber")

Relevant atoms:
- is_dag_chalav_mixture(m1)
- sakana(m1)
- issur(achiila, m1, sakana)
```

#### Query 2: Same Scenario in Rema World
```
>>> engine.ask("holds(sakana(m1), rema)")
False

>>> engine.ask("holds(heter(achiila, m1), rema)")
True
```

#### Query 3: Machloket Detection
```
>>> engine.query("machloket(dag_chalav, A, B, M)")
[{'A': 'mechaber', 'B': 'rema', 'M': 'm1'}]
```

### Derivation Tree Sample

```
holds(sakana(m1), mechaber)
├─ asserts(mechaber, sakana(m1))
│  ├─ is_dag_chalav_mixture(m1)
│  │  ├─ mixture_has_basar(m1, dag)
│  │  │  └─ food_type(salmon, dag)
│  │  └─ mixture_has_chalav(m1)
│  │     └─ food_type(cream, chalav)
│  └─ rule(r_bb_dag_sakana)
│     └─ makor(r_bb_dag_sakana, sa("yd:87:3"))
└─ world(mechaber)
```
```

### Component 5: Questions & Concerns

Document any open issues:

```markdown
## Questions & Concerns

### Open Questions from Corpus Preparation

#### Q1: Sakana Scope
**Question:** Does the sakana prohibition include cooking or only eating?
**Context:** SA says "לאכלם" (to eat them), but some extend to cooking.
**Resolution:** Encoded only for eating per literal reading.
**Confidence:** Medium - may need follow-up with posek.

#### Q2: Medical Basis
**Question:** Which medical sources did Beit Yosef rely on?
**Resolution:** Left as generic "medical_sources" - specific citations unclear.

### Agent Uncertainty Flags

| Issue | Severity | Notes |
|-------|----------|-------|
| Shach sk 5 interpretation | Low | Multiple readings possible |
| Modern practice divergence | Info | Some Sefardim follow Rema |

### Recommended Follow-Up

1. Consult with posek on sakana scope question
2. Consider encoding Yalkut Yosef's position on chumra
3. Add cross-reference to YD 116 (general sakana rules)
```

## Checklists

### Halachic Accuracy Checklist

Present to human reviewer:

```markdown
## Halachic Accuracy Checklist

Please verify each item:

- [ ] **Ruling Accuracy:** Encoding accurately represents the SA's ruling
- [ ] **Conditions Complete:** All conditions from the source are captured
- [ ] **Exceptions Encoded:** All exceptions are properly encoded
- [ ] **Madrega Correct:** d_oraita/d_rabanan/minhag levels are accurate
- [ ] **Machloket Positions:** Both/all positions are accurately represented
- [ ] **Makor Chain:** Source citations are accurate and complete
- [ ] **Context Sensitivity:** Lechatchila/bedieved distinctions are correct
- [ ] **Practical Alignment:** Encoded rules match practical psak

### Specific Verifications

1. SA YD 87:3 states: "דגים וחגבים אין בהם איסור בשר בחלב"
   - [ ] Encoded as `no_bb_issur(M)` for dag - CORRECT?

2. Mechaber holds fish + dairy = sakana
   - [ ] Encoded as `asserts(mechaber, sakana(M))` - CORRECT?

3. Rema/Ashkenazi practice permits
   - [ ] Encoded as `override` + `heter` - CORRECT?
```

**MANDATORY:** For each Halachic Accuracy checklist item, first review the relevant encoding/sources, then present to the user via `AskUserQuestion` with your assessment and recommendation as the first option marked "(Recommended)". Do NOT just output the checklist as text — make it interactive so the user can approve each item individually.

### Technical Accuracy Checklist

```markdown
## Technical Accuracy Checklist

- [ ] **Predicates:** Used correctly per registry
- [ ] **Variables:** Scoped properly (no unsafe vars)
- [ ] **NAF:** Used appropriately for exceptions
- [ ] **World Inheritance:** Leveraged correctly
- [ ] **Override Mechanism:** Used for disagreements
- [ ] **Style:** Follows project conventions
- [ ] **Comments:** Explain non-obvious logic
- [ ] **Rule IDs:** Follow naming convention
- [ ] **Vocabulary Directives:** All new predicates have `@declare`, new types have `@sort`, new enums have `@enum`
- [ ] **Documentation Directives:** `@encoding_note` explains encoding rationale; `@constraint` used for integrity rules
- [ ] **Build Clean:** `python -m mistaber.dsl.build` produces zero warnings
```

**MANDATORY:** For each technical checklist item, first review the relevant encoding/sources, then present to the user via `AskUserQuestion` with your assessment and recommendation as the first option marked "(Recommended)". Do NOT just output the checklist as text.

### Encoding Decisions Checklist (MANDATORY — Section 4.7)

**Hard gate: ALL 4 decision types must have at least one approved decision.**

For EACH decision in `encoding-decisions.yaml`, present to the reviewer:

1. Show the decision text: type, question, choice, rationale
2. Show alternatives with rationale for not choosing them
3. Show confidence level and practical impact
4. Show which HLL rules implement this decision (hll_refs)
5. Ask via `AskUserQuestion`:
   - "Is encoding decision {id} ({type}) sound?"
   - Options: "Verified correct (Recommended)" / "Needs revision" / "Acceptable but debatable"

**If "Needs revision":** Decision must be reworked — return to Phase 2.

**If "Acceptable but debatable" AND confidence is `debatable`:** Reviewer MUST provide a justification note. Append to the decision record:
```yaml
reviewer_note: "Accepted because..."
```

**Completion criteria:**
- All `event_identification` decisions: approved
- All `feature_selection` decisions: approved
- All `category_assignment` decisions: approved
- All `boundary_case` decisions: approved

**MANDATORY:** After presenting all encoding decisions, log the result:
```
mcp__mistaber__session_add_note(phase='review', note='Encoding decisions review: {approved}/{total} decisions approved, {debatable} marked debatable')
```

## Interactive Query Testing

Provide interface for human to test queries:

```markdown
## Interactive Testing

The human reviewer can test queries using the Mistaber CLI or Python API:

### CLI Examples
```bash
# Test specific scenario
mistaber -o ./mistaber/ontology analyze '''
food(lox). food_type(lox, dag).
food(cream_cheese). food_type(cream_cheese, chalav).
mixture(m1). contains(m1, lox). contains(m1, cream_cheese).
''' --world mechaber

# Compare across worlds
mistaber -o ./mistaber/ontology compare "holds(sakana(M), W)" --worlds mechaber,rema

# Explain derivation
mistaber -o ./mistaber/ontology explain "holds(sakana(m1), mechaber)" --world mechaber
```

### Python API
```python
from mistaber.engine import MistaberEngine
from pathlib import Path

engine = MistaberEngine(Path("mistaber/ontology"))

# Test scenario
result = engine.analyze('''
    food(lox). food_type(lox, dag).
    food(cream_cheese). food_type(cream_cheese, chalav).
    mixture(m1). contains(m1, lox). contains(m1, cream_cheese).
''', world="mechaber")

print("Mechaber world atoms:")
for atom in result['atoms']:
    if 'sakana' in atom or 'issur' in atom or 'heter' in atom:
        print(f"  {atom}")
```

### Questions to Test

1. Does `lox + cream cheese` trigger sakana in mechaber?
2. Does `lox + cream cheese` show heter in rema?
3. Is machloket(dag_chalav, ...) detected?
4. Do inheritance rules work correctly?
```

## Review Package Output

Generate complete review package:

`review-package-YD-{siman}-{seif}.md`

Combine all components into single document.

### Encoding Decisions Review Section

The review package MUST include an "Encoding Decisions Review" section listing each decision from `encoding-decisions.yaml` with its approval status:

```markdown
## Encoding Decisions Review

| ID | Type | Question | Choice | Confidence | Status |
|----|------|----------|--------|------------|--------|
| {id} | {type} | {question} | {choice} | {confidence} | Approved / Debatable / Needs revision |

### Decision Details

#### {id}: {question}
- **Type:** {type}
- **Choice:** {choice}
- **Rationale:** {rationale}
- **Alternatives considered:**
  - {alt_1}: {why_not}
  - {alt_2}: {why_not}
- **Confidence:** {confidence}
- **Practical impact:** {practical_impact}
- **HLL references:** {hll_refs}
- **Reviewer status:** {approved|debatable|needs_revision}
- **Reviewer note:** {note, if debatable}
```

## Checkpoint Criteria

Before marking review complete, human must confirm:

- [ ] Halachic accuracy checklist - ALL items verified
- [ ] Technical accuracy checklist - ALL items verified
- [ ] Encoding decisions checklist - ALL 4 decision types have at least one approved decision
- [ ] Interactive queries behave as expected
- [ ] All open questions documented or resolved
- [ ] Ready for permanent inclusion in ontology

## Validation (hard gate — run this before marking checkpoint pending_review)

Before calling `mcp__mistaber__session_update_checkpoint(phase="review", status="pending_review", ...)`, invoke the encoding-validator subagent:

    Agent(
      subagent_type="encoding-validator",
      prompt="Validate phase=review for session=${MISTABER_SESSION_ID}, siman=<N>, seif=<M>"
    )

The subagent will write `.mistaber-artifacts/validation-report-review.md`. Read it.

If the frontmatter declares `passed: true`: proceed to the checkpoint transition. The validator-gate.py hook will verify the artifact and allow the call.

If `passed: false`: the `findings_summary` block lists exactly which items failed with `detail` strings. Address every one, then re-invoke the validator. Do NOT attempt to bypass — the gate will reject the transition with the same failure detail.

The validator is read-only. You are the only writer to source code.

## MANDATORY: Definition of Done — Self-Validation Checklist

**You MUST verify ALL items below BEFORE calling `update_checkpoint` with `pending_review`.** Do NOT skip any item.

### Protocol Compliance
- [ ] Called `update_checkpoint("review", status="in_progress")` at the very start
- [ ] Added notes at each milestone via `add_note()`
- [ ] Did NOT skip any component (1 through 5)
- [ ] Presented EACH checklist item to user via `AskUserQuestion` — did NOT just output the checklist
- [ ] Used `AskUserQuestion` with options `["Verified correct", "Needs correction"]` for each item
- [ ] Presented EACH encoding decision from `encoding-decisions.yaml` via `AskUserQuestion`
- [ ] All 4 decision types (`event_identification`, `feature_selection`, `category_assignment`, `boundary_case`) have at least one approved decision

### Artifacts
- [ ] `review-package-YD-{siman}-{seif}.md` in `.mistaber-artifacts/`
- [ ] Review package contains ALL 5 components (summary, sources, encoding, validation, questions)
- [ ] Review package contains "Encoding Decisions Review" section with approval status for each decision
- [ ] All three checklists completed (halachic + technical + encoding decisions)

### Content Quality
- [ ] Source citations are traceable to Sefaria
- [ ] All rules have complete makor chains
- [ ] Machloket is correctly attributed
- [ ] No unresolved questions remain
- [ ] All open questions documented or resolved

### Session-completion readiness (preview for commit phase)
Review is the last gate before the commit phase locks the work in. Preview the
three "session-truly-complete" requirements here, so reviewers catch gaps early:
- [ ] The DSL source path (`mistaber/dsl/corpus/yd_{siman}/seif_{seif}.hll` or
  the siman-scoped equivalent) exists and matches the validation-phase artifact.
  If it doesn't, the encoding can't be regenerated — BLOCK the phase transition.
- [ ] The intended archive path (`mistaber/corpus/yoreh_deah/siman_{siman}/seif_{seif}/`)
  is reachable from the review package (plan to archive there in commit phase).
- [ ] `mistaber/corpus/corpus-manifest.yaml` is planned to receive a row for
  `{siman}:{seif}` during the commit phase. Flag to the reviewer that *without
  a manifest update in the commit phase, the session will NOT be considered
  truly complete*, regardless of what else lands.

### Dashboard Verification
- [ ] Notes have entries covering each review component
- [ ] At least 5 notes logged during this phase

## Session State Update

After verifying ALL items above, update state. **Include metadata with checklistProgress** so the dashboard CurrentPhaseCard renders correctly:

```
mcp__mistaber__session_update_phase(phase='review')
mcp__mistaber__session_update_checkpoint(
    phase='review',
    status='pending_review',
    artifacts=[
        {'path': '.mistaber-artifacts/review-package-YD-{siman}-{seif}.md', 'type': 'markdown', 'size': 0},
    ],
    metadata={
        'checklistProgress': {
            'completed': <items_verified>,
            'total': <total_items>,
        },
    },
)
```

## Additional Resources

### Reference Files

- **`references/review-checklist.md`** - Detailed checklist guidance

### Utility Scripts

- **`scripts/generate-review.py`** - Generate review package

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
| [Detailed Review Docs](https://docs.mistaber.ai/plugin/skills/review/) | In-depth skill documentation |
