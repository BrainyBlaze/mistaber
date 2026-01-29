# Mistaber IDE Design Document

**Date:** 2026-01-29
**Status:** Draft
**Author:** Claude + User collaboration

## Overview

Transform the current half-implemented dashboard into a fully functional **Mistaber IDE** — a dedicated development environment for encoding and validating halachic content. This document captures requirements gathered through brainstorming and defines the complete system architecture.

## Key Requirements

1. **API Revision:** Replace REST with GraphQL for flexible, nested data queries
2. **100% Test Coverage:** Code coverage, feature coverage, and API coverage with single `make test`
3. **Four Essential Validation Views:** Side-by-side, Narrative, Diff, Interactive proof
4. **IDE Components:** Embedded terminal, file explorer, code editor, source browser, world switcher, session manager, coverage dashboard, test/query executor
5. **Deep Terminal Integration:** Claude Code embedded with bidirectional executor access
6. **Artifact-First + Full Exploration:** Parse `.mistaber-artifacts/` and explore entire ontology

---

## Section 1: Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Mistaber IDE (React + Vite)                  │
├─────────────┬───────────────────────────────────────┬───────────────┤
│   Sidebar   │              Main Content             │   Terminal    │
│  (240px)    │         (Resizable Panels)            │   (Footer)    │
│             │                                       │   Resizable   │
│ - Explorer  │  ┌─────────────────────────────────┐  │               │
│ - Search    │  │     Active View (Tab-based)     │  │  xterm.js +   │
│ - Worlds    │  │                                 │  │  node-pty     │
│ - Sessions  │  │  - Validation Views (4 types)   │  │               │
│ - Coverage  │  │  - Editor + Query Executor      │  │  Claude Code  │
│             │  │  - Graph View                   │  │  Integration  │
│             │  │  - Source Browser               │  │               │
│             │  └─────────────────────────────────┘  │               │
└─────────────┴───────────────────────────────────────┴───────────────┘
                                    │
                                    ▼
                    ┌───────────────────────────────┐
                    │   GraphQL API (Strawberry)    │
                    ├───────────────────────────────┤
                    │  - Ontology queries           │
                    │  - Rule execution             │
                    │  - Session management         │
                    │  - Sefaria integration        │
                    │  - Coverage reporting         │
                    └───────────────────────────────┘
                                    │
                    ┌───────────────┴───────────────┐
                    ▼                               ▼
        ┌───────────────────┐           ┌───────────────────┐
        │   Clingo Engine   │           │   Sefaria API     │
        │   (ASP Solver)    │           │   (External)      │
        └───────────────────┘           └───────────────────┘
```

### Technology Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18 + Vite + TypeScript |
| UI Components | shadcn/ui (Radix primitives) |
| State Management | TanStack Query (GraphQL) |
| Terminal | xterm.js + node-pty via WebSocket |
| API | FastAPI + Strawberry (GraphQL) |
| Database | SQLite (sessions) + File system (rules) |
| Testing | pytest + vitest + playwright |

---

## Section 2: Terminal Integration (Claude Code Embedded)

### Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Footer Terminal                       │
│  ┌─────────────────────────────────────────────────────┐│
│  │ $ claude                                            ││
│  │ Claude Code v1.x                                    ││
│  │ > Execute query: waiting_hours(W, H)                ││
│  │ Running...                                          ││
│  │ ═══════════════════════════════════════════════════ ││
│  │ [Resize Handle - drag to expand/collapse]           ││
│  └─────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────┘
```

### Implementation

**Backend WebSocket Server:**
```python
# dashboard/backend/terminal.py
from fastapi import WebSocket
import pty
import os
import asyncio

class TerminalManager:
    async def spawn_shell(self, websocket: WebSocket):
        master_fd, slave_fd = pty.openpty()
        pid = os.fork()
        if pid == 0:
            os.setsid()
            os.dup2(slave_fd, 0)
            os.dup2(slave_fd, 1)
            os.dup2(slave_fd, 2)
            os.execvp("claude", ["claude"])
        else:
            # Stream output to websocket
            await self.stream_output(master_fd, websocket)
```

**Frontend Terminal Component:**
```typescript
// dashboard/frontend/src/components/Terminal.tsx
import { Terminal } from 'xterm'
import { FitAddon } from 'xterm-addon-fit'
import { WebLinksAddon } from 'xterm-addon-web-links'

export function EmbeddedTerminal() {
  const termRef = useRef<HTMLDivElement>(null)
  const [height, setHeight] = useState(200) // Resizable

  useEffect(() => {
    const term = new Terminal({
      cursorBlink: true,
      fontSize: 14,
      fontFamily: 'JetBrains Mono, monospace',
      theme: { background: '#1a1a1a' }
    })

    const fitAddon = new FitAddon()
    term.loadAddon(fitAddon)
    term.loadAddon(new WebLinksAddon())

    term.open(termRef.current!)
    fitAddon.fit()

    // Connect to backend WebSocket
    const ws = new WebSocket('ws://localhost:8000/terminal')
    term.onData(data => ws.send(data))
    ws.onmessage = e => term.write(e.data)

    return () => { term.dispose(); ws.close() }
  }, [])

  return (
    <div className="terminal-container" style={{ height }}>
      <ResizeHandle onResize={setHeight} />
      <div ref={termRef} className="h-full" />
    </div>
  )
}
```

### Features

- **Resizable:** Drag handle to expand/collapse terminal height
- **Persistent session:** Terminal state persists across view changes
- **Copy/paste:** Full clipboard support
- **Links:** Clickable file paths and URLs
- **Themes:** Matches IDE dark/light mode

---

## Section 3: Sidebar Navigation

```
┌─────────────────────┐
│ 🔍 Search...        │  ← Global search (Cmd+K)
├─────────────────────┤
│ 📁 EXPLORER         │
│   ▼ .mistaber-artifacts/
│     ├─ corpus/
│     ├─ queries/
│     └─ session.yaml
│   ▼ mistaber/ontology/
│     ├─ domains/
│     └─ rules/
├─────────────────────┤
│ 🌍 WORLDS           │
│   ● w_mechaber (47)
│   ○ w_rama (52)
│   ○ w_consensus (41)
├─────────────────────┤
│ 📋 SESSIONS         │
│   ▶ YD 89:1 (review)
│   ▷ YD 89:2 (pending)
├─────────────────────┤
│ 📊 COVERAGE         │
│   Code:    98% ████░
│   Feature: 85% ████░
│   API:    100% █████
└─────────────────────┘
```

### Components

1. **Global Search (Cmd+K)**
   - Fuzzy search across files, predicates, rules, sources
   - Recent searches history
   - Quick actions (run test, open file, etc.)

2. **Explorer**
   - File tree with artifact-first ordering
   - Context menu: Open, Rename, Delete, Copy Path
   - Drag-drop to editor
   - File icons by type (.lp, .yaml, .md)

3. **Worlds Panel**
   - Radio selection for active world
   - Atom count badges
   - Multi-select for comparison mode

4. **Sessions Panel**
   - Active session highlighted
   - Phase indicator (corpus/encode/validate/review/commit)
   - Click to switch context

5. **Coverage Summary**
   - Mini progress bars
   - Click to open full Coverage Dashboard

---

## Section 4: Validation Views

### 4.1 Side-by-Side View

```
┌─────────────────────────────┬─────────────────────────────┐
│     SOURCE TEXT             │     ENCODED RULES           │
├─────────────────────────────┼─────────────────────────────┤
│ שולחן ערוך יורה דעה פט:א    │ % YD 89:1 - Waiting Period  │
│                             │                             │
│ [בשר בחלב]                  │ waiting_required(           │
│ אחר שאכל [בשר] צריך להמתין  │   meat, dairy, W            │
│ [שש שעות] עד שיאכל גבינה    │ ) :- ate(meat, W).          │
│                             │                             │
│ ─────────────────────────── │ waiting_hours(W, 6) :-      │
│ Highlighted: waiting period │   world(W, mechaber).       │
│ requirement text            │                             │
└─────────────────────────────┴─────────────────────────────┘
```

**Features:**
- Synchronized scrolling between panels
- Click source phrase → highlight corresponding rule
- Click rule → highlight source phrase
- Annotation mode: draw connections manually
- Export as annotated PDF

### 4.2 Narrative Walkthrough View

```
┌─────────────────────────────────────────────────────────────┐
│  ENCODING NARRATIVE: YD 89:1                                │
├─────────────────────────────────────────────────────────────┤
│  ┌─────────────────────────────────────────────────────────┐│
│  │ Step 1: Core Requirement                                ││
│  │ ─────────────────────────────────────────────────────── ││
│  │ Source: "אחר שאכל בשר צריך להמתין"                      ││
│  │ "After eating meat one must wait"                       ││
│  │                                                         ││
│  │ Encoded as:                                             ││
│  │ ```asp                                                  ││
│  │ waiting_required(meat, dairy, W) :- ate(meat, W).       ││
│  │ ```                                                     ││
│  │ This rule establishes that eating meat triggers a       ││
│  │ waiting requirement before dairy consumption.           ││
│  └─────────────────────────────────────────────────────────┘│
│                           ↓                                 │
│  ┌─────────────────────────────────────────────────────────┐│
│  │ Step 2: Duration (Mechaber)                             ││
│  │ ─────────────────────────────────────────────────────── ││
│  │ Source: "שש שעות"                                       ││
│  │ "Six hours"                                             ││
│  │ ...                                                     ││
│  └─────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

**Features:**
- Markdown rendering with syntax highlighting
- Collapsible steps
- Progress indicator (step X of Y)
- Auto-generated from `.mistaber-artifacts/narrative.md`
- Edit mode: refine explanations inline

### 4.3 Diff-Style View

```
┌─────────────────────────────────────────────────────────────┐
│  AUTHORITY DIFFERENCES: YD 89:1                             │
├─────────────────────────────────────────────────────────────┤
│  waiting_hours(W, H)                                        │
│  ─────────────────────────────────────────────────────────  │
│  │ w_mechaber      │ w_rama          │ w_consensus    │    │
│  ├─────────────────┼─────────────────┼────────────────┤    │
│  │ H = 6           │ H = 6           │ H = 6          │ ✓  │
│  └─────────────────┴─────────────────┴────────────────┘    │
│                                                             │
│  dutch_custom_allowed(W)                                    │
│  ─────────────────────────────────────────────────────────  │
│  │ w_mechaber      │ w_rama          │ w_consensus    │    │
│  ├─────────────────┼─────────────────┼────────────────┤    │
│  │ ✗ (not defined) │ ✓ (allowed)     │ ✗              │ ≠  │
│  └─────────────────┴─────────────────┴────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

**Features:**
- Table format comparing atoms across worlds
- Color coding: green (match), red (conflict), gray (undefined)
- Filter by: all predicates, conflicts only, specific domain
- Expandable rows showing full rule context
- Export as comparison report

### 4.4 Interactive Proof View

```
┌─────────────────────────────────────────────────────────────┐
│  PROOF EXPLORER: waiting_hours(w_mechaber, 6)               │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│  Goal: waiting_hours(w_mechaber, 6)                         │
│    │                                                        │
│    ├─► Rule: waiting_hours(W, 6) :- world(W, mechaber).     │
│    │     │                                                  │
│    │     └─► Subgoal: world(w_mechaber, mechaber)           │
│    │           │                                            │
│    │           └─► Fact: world(w_mechaber, mechaber). ✓     │
│    │                                                        │
│    └─► Source: Shulchan Aruch YD 89:1                       │
│          "שש שעות" (six hours)                              │
│                                                             │
│  [Expand All] [Collapse All] [Show Sources] [Export]        │
└─────────────────────────────────────────────────────────────┘
```

**Features:**
- Tree visualization of derivation
- Click node → expand/collapse subtree
- Hover → show rule definition tooltip
- Source attribution at leaf nodes
- Step-through mode: animate proof construction
- Counter-example explorer for failed queries

---

## Section 5: Editor & Query Executor

### Code Editor Panel

- **Monaco Editor** with custom ASP/Clingo language support
- Syntax highlighting for: predicates, variables, constraints, comments
- Inline diagnostics from Clingo parser errors
- Go-to-definition for predicates (jumps to ontology definition)
- Hover tooltips showing predicate signatures and descriptions

### Query Executor Panel

Three execution modes:

1. **Interactive Query** — type query pattern, execute, see results
2. **File Query** — select `.lp` file from artifacts, execute entire file
3. **Test Query** — run test suite queries with assertions

**Results Display:**
- Tabular view for ground atoms
- Tree view for nested structures (worlds, proofs)
- JSON export button
- "Pin" results to compare multiple queries side-by-side

### Claude Code ↔ Executor Integration

**Programmatic Access:**

The Query Executor exposes a WebSocket channel that Claude Code can invoke:

```typescript
// Terminal can send commands to executor
ws.send({ type: 'execute_query', pattern: 'waiting_hours(W, H)' })
ws.send({ type: 'execute_file', path: '.mistaber-artifacts/queries/test_waiting.lp' })
ws.send({ type: 'run_tests', suite: 'yd_89_1' })
```

**Artifact File Picker:**

When Claude requests "test a query", the executor shows a file picker modal:
- Lists all `.lp` files from `.mistaber-artifacts/queries/`
- Shows file preview on hover
- Claude can specify file path directly OR user can select visually
- Selected file content shown in editor before execution

**Bidirectional Communication:**
- Executor results stream back to terminal (Claude sees output)
- Executor can request Claude's attention via terminal notification
- Shared clipboard between editor and terminal

---

## Section 6: Graph View

**Purpose:** Visualize ontology relationships, rule dependencies, and derivation chains.

### Graph Types

1. **Ontology Graph** — predicates as nodes, type relationships as edges
   - Color-coded by domain (time, food, authority, action)
   - Click node → show predicate definition, usages
   - Filter by domain/category

2. **Rule Dependency Graph** — which rules reference which predicates
   - Directed edges showing data flow
   - Highlight cycles (potential issues)
   - Click rule → show full rule in editor

3. **Derivation Chain** — source text → intermediate sources → encoded rule
   - Timeline view showing halachic transmission
   - Each node shows source reference + relevant quote
   - Links to Source Browser

### Interactions

- Zoom/pan with mouse
- Search for predicate/rule and center on it
- Export graph as SVG/PNG
- Toggle label visibility for cleaner view

---

## Section 7: Source Browser (Sefaria Integration)

**Purpose:** View original Hebrew sources alongside encoded rules.

### Layout

- Left panel: Source text (Hebrew) from Sefaria API
- Right panel: English translation (toggleable)
- Bottom panel: Linked rules that cite this source

### Features

- **Search:** Query Sefaria by reference or keyword
- **Cross-reference:** Click any source citation in rules → opens here
- **Annotation overlay:** Highlight which phrases map to which predicates
- **Comparison view:** View multiple sources side-by-side
- **Commentary expansion:** Show Rashi, Tosafot, etc. inline

### Sefaria API Integration

```typescript
// GraphQL query for source with links
query GetSourceWithLinks($ref: String!) {
  sefariaText(reference: $ref) {
    hebrew
    english
    links { targetRef, type, snippet }
  }
}
```

---

## Section 8: World Switcher

**Purpose:** Navigate between Kripke worlds representing different halachic authorities.

### Display

- Dropdown/tabs showing available worlds: `w_mechaber`, `w_rama`, `w_consensus`
- Badge showing atom counts per world
- Visual diff indicator when worlds diverge

### Functionality

- **Compare mode:** Select 2+ worlds, see side-by-side atom differences
- **Merge view:** Which atoms exist in all worlds vs. specific worlds
- **Authority info:** Click world → show posek biography, dates, scope
- **Query scoping:** When world selected, queries filter to that world

---

## Section 9: Session Manager

**Purpose:** Track encoding sessions from `.mistaber-session.yaml`.

### Session List

- Active sessions with status indicators
- Historical sessions (completed/abandoned)
- Quick resume: click to load session context

### Session Detail View

- Current phase (corpus-prep/hll-encode/validate/review/commit)
- Checkpoint status for each phase
- Files modified in session
- Test results history
- Time spent per phase

### Session Actions

- Create new session (opens corpus-prep wizard)
- Archive session
- Export session report (markdown summary)

---

## Section 10: Coverage Dashboard

**Purpose:** Track test coverage across code, features, and API.

### Coverage Types

1. **Code Coverage** (pytest-cov)
   - Line/branch coverage percentages
   - Treemap visualization by module
   - Click module → see uncovered lines

2. **Feature Coverage**
   - Checklist of encoded seifim
   - Test status per seif (✓/✗/pending)
   - Link to test files

3. **API Coverage**
   - GraphQL schema coverage
   - Which queries/mutations have tests
   - Response time benchmarks

### Aggregate View

- Single percentage combining all coverage types
- Trend graph over time (from git history)
- CI integration status

---

## Section 11: GraphQL API Design

### Schema Overview

```graphql
type Query {
  # Ontology
  predicates(domain: String, search: String): [Predicate!]!
  predicate(name: String!): Predicate

  # Rules
  rules(file: String, predicate: String): [Rule!]!
  rule(id: ID!): Rule

  # Execution
  executeQuery(pattern: String!, world: String): QueryResult!
  executeFile(path: String!): QueryResult!
  runTests(suite: String): TestResult!

  # Sources
  sefariaText(reference: String!): SefariaText
  derivationChain(ruleId: ID!): [SourceNode!]!

  # Session
  sessions: [Session!]!
  activeSession: Session

  # Coverage
  coverage: CoverageReport!
}

type Mutation {
  # Session management
  createSession(seif: String!): Session!
  advancePhase(sessionId: ID!): Session!

  # Terminal integration
  executeTerminalCommand(command: String!): TerminalOutput!
}

type Subscription {
  # Real-time updates
  queryProgress(queryId: ID!): QueryProgress!
  terminalOutput: TerminalLine!
  testProgress(suiteId: ID!): TestProgress!
}
```

### Key Types

```graphql
type Predicate {
  name: String!
  arity: Int!
  domain: String!
  signature: String!
  description: String
  usedInRules: [Rule!]!
}

type Rule {
  id: ID!
  file: String!
  line: Int!
  head: String!
  body: [String!]!
  worlds: [String!]!
  sources: [SourceAttribution!]!
}

type QueryResult {
  atoms: [Atom!]!
  groundingTime: Float!
  solveTime: Float!
  warnings: [String!]!
}

type Session {
  id: ID!
  seif: String!
  phase: Phase!
  checkpoints: [Checkpoint!]!
  artifacts: [Artifact!]!
  createdAt: DateTime!
}

type SefariaText {
  reference: String!
  hebrew: String!
  english: String
  links: [SefariaLink!]!
}

type SourceAttribution {
  reference: String!
  quote: String
  ruleId: ID!
}

type CoverageReport {
  code: CoverageMetric!
  feature: CoverageMetric!
  api: CoverageMetric!
  aggregate: Float!
}

type CoverageMetric {
  percentage: Float!
  covered: Int!
  total: Int!
  uncoveredItems: [String!]!
}

enum Phase {
  CORPUS_PREP
  HLL_ENCODE
  VALIDATE
  REVIEW
  COMMIT
}
```

---

## Section 12: Testing Strategy

### Backend (Python/FastAPI)

```
pytest + coverage.py + hypothesis
├── tests/unit/           # Pure function tests
├── tests/integration/    # Database + API tests
├── tests/e2e/           # Full workflow tests
└── conftest.py          # Shared fixtures
```

**Coverage target:** 100% line coverage for API layer

**Test Categories:**
- Unit: Individual functions, parsers, validators
- Integration: GraphQL resolvers with mocked Clingo
- E2E: Full encoding pipeline simulation

### Frontend (React/Vite)

```
vitest + @testing-library/react + playwright
├── src/**/*.test.tsx    # Component unit tests
├── tests/integration/   # Multi-component tests
└── e2e/                 # Playwright browser tests
```

**Coverage target:** 100% branch coverage for all components

**Test Categories:**
- Unit: Individual components in isolation
- Integration: Component interactions, state management
- E2E: Full user workflows in real browser

### Unified Command

```makefile
# Makefile
.PHONY: test test-backend test-frontend test-e2e

test: test-backend test-frontend test-e2e
	@echo "✓ All tests passed!"

test-backend:
	@echo "Running backend tests..."
	cd dashboard/backend && pytest --cov=. --cov-report=term-missing --cov-fail-under=100

test-frontend:
	@echo "Running frontend tests..."
	cd dashboard/frontend && npm run test:coverage

test-e2e:
	@echo "Running E2E tests..."
	cd dashboard/frontend && npm run test:e2e
```

---

## Section 13: Implementation Phases

### Phase 1: API Foundation
- [ ] Set up Strawberry GraphQL
- [ ] Migrate existing REST endpoints to GraphQL
- [ ] Implement subscriptions for real-time updates
- [ ] Write 100% API test coverage

### Phase 2: Terminal Integration
- [ ] Implement WebSocket terminal server
- [ ] Add xterm.js frontend component
- [ ] Build resizable footer layout
- [ ] Connect Claude Code process

### Phase 3: Core IDE Components
- [ ] Sidebar with file explorer
- [ ] Monaco editor with ASP syntax
- [ ] Query executor with file picker
- [ ] Session manager

### Phase 4: Validation Views
- [ ] Side-by-side view
- [ ] Narrative walkthrough view
- [ ] Diff-style view
- [ ] Interactive proof view

### Phase 5: Advanced Features
- [ ] Graph visualization
- [ ] Source browser (Sefaria)
- [ ] World switcher with comparison
- [ ] Coverage dashboard

### Phase 6: Polish & Testing
- [ ] 100% frontend test coverage
- [ ] E2E test suite
- [ ] Performance optimization
- [ ] Documentation

---

## Appendix A: Current State Analysis

**Existing REST Endpoints (to migrate):**
- GET /api/ontology/predicates
- GET /api/ontology/rules
- POST /api/query/execute
- GET /api/query/atoms
- GET /api/worlds
- GET /api/sessions
- ... (20+ endpoints total)

**Existing Frontend Views (to rebuild):**
- QueryView (partially working)
- OntologyBrowser (scroll issues)
- RulesView (basic)
- WorldsView (placeholder)
- ... (7 views total)

**Test Coverage (current):**
- Backend: ~5%
- Frontend: ~0%
- E2E: None

---

## Appendix B: File Structure

```
dashboard/
├── backend/
│   ├── app/
│   │   ├── graphql/
│   │   │   ├── schema.py
│   │   │   ├── resolvers/
│   │   │   │   ├── ontology.py
│   │   │   │   ├── query.py
│   │   │   │   ├── session.py
│   │   │   │   └── coverage.py
│   │   │   └── types/
│   │   ├── services/
│   │   │   ├── clingo_executor.py
│   │   │   ├── sefaria_client.py
│   │   │   └── terminal_manager.py
│   │   └── main.py
│   ├── tests/
│   │   ├── unit/
│   │   ├── integration/
│   │   └── conftest.py
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/              # shadcn components
│   │   │   ├── Terminal.tsx
│   │   │   ├── Sidebar/
│   │   │   ├── Editor/
│   │   │   ├── QueryExecutor/
│   │   │   └── ValidationViews/
│   │   ├── views/
│   │   ├── hooks/
│   │   ├── graphql/
│   │   │   ├── queries.ts
│   │   │   ├── mutations.ts
│   │   │   └── subscriptions.ts
│   │   └── App.tsx
│   ├── tests/
│   │   ├── integration/
│   │   └── e2e/
│   ├── package.json
│   └── vite.config.ts
└── Makefile
```
