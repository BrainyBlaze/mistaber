# Session Tests & Queries — Design

## Goal

Show session test/query files in the sidebar with run buttons, execute them via the mistaber CLI, display results in the Output tab, and persist results as JSON sidecars for agent reuse.

## Architecture

Three distinct concepts:

1. **Session tests** (`.py`) — pytest integration tests verifying encoding correctness
2. **Session queries** (`.lp`) — ASP scenario files testing specific halachic scenarios via `mistaber analyze`
3. **Test results** (`.json` sidecars) — persisted output from each run, readable by both dashboard and agent

All files live in `<session-worktree>/.mistaber-artifacts/tests/`. The YAML test-scenarios file (`test-scenarios-YD-{siman}-{seif}.yaml`) remains the declarative specification; `.lp` and `.py` files are executable artifacts derived from it during the validate phase.

---

## Backend

### New resolver: `session_tests.py`

Separate from existing `tests.py` (which serves project-level pytest).

**`get_session_tests(session_id) -> List[SessionTestFile]`**
- Lists `.lp` and `.py` files from the session's `.mistaber-artifacts/tests/`
- Returns name, filename, type (QUERY/TEST), and `lastResult` from `.json` sidecar if it exists

**`run_session_test(session_id, filename) -> SessionTestResult`**
- For `.lp`: runs `mistaber -f json analyze <file>` as subprocess
- For `.py`: runs `python -m pytest <file> -v --tb=short` as subprocess
- Writes result to `.json` sidecar (same basename)
- Returns full output, pass/fail, duration, derived atoms (for `.lp`), error message

### GraphQL types

```graphql
enum SessionTestType { QUERY, TEST }

type SessionTestFile {
  name: String!
  filename: String!
  type: SessionTestType!
  lastResult: SessionTestResult
}

type SessionTestResult {
  passed: Boolean!
  output: String!
  durationMs: Float!
  atoms: [String!]     # for .lp — derived atoms
  error: String
  ranAt: String!       # ISO timestamp
}
```

### Schema registration

- Query: `sessionTests(sessionId: String!) -> [SessionTestFile!]!`
- Mutation: `runSessionTest(sessionId: String!, filename: String!) -> SessionTestResult!`

### Execution: CLI subprocess

Run via `mistaber -f json analyze <file>` rather than importing engine in-process. This isolates execution, avoids memory leaks, and gives the same output the agent sees.

---

## Frontend

### Tests panel (sidebar)

When a session is active, show that session's `.mistaber-artifacts/tests/` files grouped by type:

```
Tests panel
├── Header: "Tests" + "Run All" button
├── Section: "Queries" (.lp files)
│   ├── scenario_pos_87_3.lp  [▶] [✓ 0.3s]
│   └── scenario_neg_87_3.lp  [▶] [✗]
├── Section: "Tests" (.py files)
│   └── test_yd_87_3.py       [▶] [✓ 2.1s]
```

When no session active: placeholder "Select a session to see tests."

Status indicators: unrun (gray), running (spinner), passed (green + duration), failed (red).

### Run flow

1. Click play → `runSessionTest` mutation
2. Result updates file status inline
3. Full output pushed to `outputStore.addEntry()` with type `'test'` or `'query'`
4. Bottom panel auto-switches to Output tab
5. React Query invalidates `sessionTests` → sidecar `.json` populates `lastResult`

### Output tab

Already supports test/query entry types with duration and preformatted content. No changes needed.

---

## Agent skill integration

### Validate skill update

Add instructions to generate runnable files alongside the YAML spec:

```
.mistaber-artifacts/
├── test-scenarios-YD-87-3.yaml          # declarative spec (existing)
├── tests/
│   ├── scenario_pos_87_3.lp             # runnable positive tests
│   ├── scenario_neg_87_3.lp             # runnable negative tests
│   ├── scenario_machloket_87_3.lp       # runnable machloket tests
│   ├── test_yd_87_3.py                  # pytest integration test
│   └── *.json                           # auto-generated run results
```

### validation-handler.py hook update

Write `.json` sidecar after each test execution so results persist for both dashboard and agent.

### Session init

`mkdir -p .mistaber-artifacts/tests/` during worktree creation.

### Result persistence for agent

Agent reads `.json` sidecars directly from `.mistaber-artifacts/tests/` — no API needed, just filesystem access within the worktree.

---

## Summary

| Component | Change |
|-----------|--------|
| `session_tests.py` (new) | Resolver: list + run session test files |
| `types/session_tests.py` (new) | GraphQL types |
| `schema.py` | Register sessionTests query + runSessionTest mutation |
| `TestsPanel.tsx` | Rewrite for session-aware test list with run buttons |
| `useGraphQL.ts` | Add useSessionTests + useRunSessionTest hooks |
| `graphql-operations.ts` | Add queries/mutations |
| `validate/SKILL.md` | Add runnable .lp/.py generation instructions |
| `validation-handler.py` | Write .json sidecars on test execution |
| Session init flow | Create `.mistaber-artifacts/tests/` directory |
