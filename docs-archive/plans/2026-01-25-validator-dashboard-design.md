# Mistaber Validator Dashboard - Design Document

**Date:** 2026-01-25
**Status:** Approved for Implementation

---

## Overview

A comprehensive web dashboard for human validators to verify Mistaber halacha encodings. Enables source verification, interactive query exploration, test execution, and structured approval workflows.

**Target User:** Single expert proficient in both halacha and formal logic (power-user interface).

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    MISTABER VALIDATOR DASHBOARD                 │
├─────────────────────────────────────────────────────────────────┤
│  Frontend (React + shadcn/ui + Tailwind)                        │
│  ├── @tanstack/react-query (data fetching/caching)              │
│  ├── @xyflow/react (interactive node graphs)                    │
│  ├── Monaco Editor (HLL/ASP syntax highlighting)                │
│  └── Zustand (lightweight state management)                     │
├─────────────────────────────────────────────────────────────────┤
│  Backend (FastAPI + Python)                                     │
│  ├── HsrsEngine wrapper (query, compare, analyze, explain)      │
│  ├── Artifact loader (corpus YAML, test scenarios, HLL files)   │
│  ├── Session state (current encoding, checklist progress)       │
│  └── WebSocket (live query results, long-running operations)    │
├─────────────────────────────────────────────────────────────────┤
│  Data Layer                                                     │
│  ├── File system (mistaber/ontology/, .mistaber-artifacts/)     │
│  ├── Clingo ASP solver (via HsrsEngine)                         │
│  └── SQLite (optional: session history, approval records)       │
└─────────────────────────────────────────────────────────────────┘
```

### Technology Stack

| Layer | Technology | Purpose |
|-------|------------|---------|
| UI Framework | React 18+ | Component-based frontend |
| UI Components | shadcn/ui | Polished, accessible components |
| Styling | Tailwind CSS | Utility-first styling |
| State | Zustand | Lightweight state management |
| Data Fetching | @tanstack/react-query | Caching, background refresh |
| Graphs | @xyflow/react | Interactive Kripke/derivation graphs |
| Code Editor | Monaco Editor | HLL/ASP syntax highlighting |
| Backend | FastAPI | REST API + WebSocket support |
| ASP Solver | Clingo (via HsrsEngine) | Logic programming queries |

### Startup

```bash
mistaber-dashboard serve --ontology ./mistaber/ontology --port 8080
# Opens browser to http://localhost:8080
```

---

## Main Layout

```
┌──────────────────────────────────────────────────────────────────────┐
│ ┌─ Header ─────────────────────────────────────────────────────────┐ │
│ │ 🏛️ Mistaber Validator    YD 87:3 - דגים בחלב ▼    [mechaber ▼]   │ │
│ └──────────────────────────────────────────────────────────────────┘ │
│ ┌─ Sidebar ──┐ ┌─ Main Workspace ─────────────────────────────────┐ │
│ │            │ │                                                   │ │
│ │ 📖 Sources │ │  Multi-panel workspace with draggable,           │ │
│ │ 📝 Encoding│ │  resizable panels. Open multiple views           │ │
│ │ 🔍 Query   │ │  simultaneously.                                 │ │
│ │ 🧪 Tests   │ │                                                   │ │
│ │ 🌐 Worlds  │ │  Layout presets:                                 │ │
│ │ ✅ Checklist│ │  - Verification Mode                             │ │
│ │ 📊 Coverage│ │  - Exploration Mode                              │ │
│ │            │ │  - Review Mode                                   │ │
│ │ ────────── │ ├───────────────────────────────────────────────────┤ │
│ │ 📁 Files   │ │  Bottom Panel (Query Results / Test Output)      │ │
│ │ 📋 Session │ │                                                   │ │
│ └────────────┘ └───────────────────────────────────────────────────┘ │
└──────────────────────────────────────────────────────────────────────┘
```

**Features:**
- Persistent header with encoding reference and world context
- Collapsible sidebar with badge indicators
- Flexible multi-panel workspace
- Saved layout presets
- Toggleable bottom panel for output

---

## View 1: Sources (Source↔Encoding Verification)

Side-by-side view confirming encoding matches original Hebrew text.

**Left Panel - Source Text:**
- Primary Hebrew text from Shulchan Aruch
- English translation
- Commentary cards (Shach, Taz) with classification badges
- Interactive derivation chain (Torah → Gemara → SA)

**Right Panel - Encoded Rules:**
- Monaco editor with syntax-highlighted HLL
- Hover predicates → registry definition
- Links to related rules (overrides, machloket)

**Features:**
- Synchronized highlighting (click Hebrew → highlights rule)
- Commentary classification: `[DISSENT]`, `[EXPLANATION]`, `[QUALIFICATION]`
- Derivation chain nodes link to Sefaria

---

## View 2: Query Builder (Interactive Exploration)

Schema-aware query builder deeply connected to the ontology.

### Visual Query Builder

```
┌─ Predicate ─────────────────────────────────────────────┐
│ Category: [Normative        ▼]                          │
│ Predicate: [issur           ▼]  arity: 3                │
│ Signature: issur(action, mixture, madrega)              │
│ CWA/OWA:   OWA (open world)                             │
└──────────────────────────────────────────────────────────┘

┌─ Arguments ─────────────────────────────────────────────┐
│ Arg 1 (action):   [● Variable X] ○ Constant             │
│                   Sort: action                          │
│                   Valid: achiila, bishul, hanaah        │
│                                                         │
│ Arg 2 (mixture):  ○ Variable   [● Constant ▼]          │
│                   [m1         ▼] (from scenario)        │
│                                                         │
│ Arg 3 (madrega):  [● Variable L] ○ Constant             │
│                   Valid: d_oraita, d_rabanan, minhag    │
└──────────────────────────────────────────────────────────┘

┌─ Wrapper ───────────────────────────────────────────────┐
│ ☑ Wrap in holds/2:  holds(issur(X, m1, L), World)       │
│ World: [● Variable W] ○ Specific [mechaber ▼]           │
└──────────────────────────────────────────────────────────┘
```

### Ontology Browser (Sidebar)

- Searchable predicate registry grouped by category
- Click [+] to populate builder
- Active rules for current encoding
- Sort definitions with valid values
- [inspect] button shows full rule with makor chain

### Scenario Context

- Editable fact base for analyze mode
- Auto-detects entities
- Templates for common scenarios

### Query Actions

- **Query** - Find all matches
- **Compare** - Compare across selected worlds
- **Analyze** - Push scenario + query
- **Explain** - Show derivation tree

### Results Display

- Interactive Kripke graph showing hit counts per world
- Results grouped by world with [Explain] buttons
- Derivation tree visualization (@xyflow/react)

---

## View 3: Tests (Execution & Results)

Execute behavioral tests with drill-down into failures.

### Test Suite Dashboard

```
┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐
│ ✅ 12   │ │ ❌ 2    │ │ ⏭ 1    │ │ 87%     │
│ passed  │ │ failed  │ │ skipped │ │ pass    │
└─────────┘ └─────────┘ └─────────┘ └─────────┘
```

### Categorized Test List

- Collapsible sections: Positive, Negative, Edge Cases, Machloket, Inheritance
- Visual status icons
- [Focus] button to run single category

### Failure Detail Panel

- Setup facts, query, expected vs actual
- **Auto-diagnosis**: Explains why unexpected result occurred
- Derivation tree for actual result
- Suggests possible causes
- Actions: Open in Query Builder, View rule, Mark known issue

### Regression Tracking

- Shows if changes broke other seifim
- Quick link to regression details

---

## View 4: Worlds (Kripke Visualization)

Interactive visualization of the 7-world Kripke hierarchy.

### Interactive Kripke Graph

```
              ┌──────┐
              │ base │
              └──┬───┘
       ┌─────────┼─────────┐
       ▼         ▼         ▼
  ┌────────┐ ┌──────┐ ┌─────┐
  │mechaber│ │ rema │ │ gra │
  │ ●2hits │ │ ○0   │ │     │
  └────┬───┘ └──┬───┘ └──┬──┘
       ▼        ▼        ▼
  ┌─────────┐ ┌─────────────┐
  │sefardi  │ │ ashk_mb/ah  │
  │_yo ●2   │ │ ○0          │
  └─────────┘ └─────────────┘
```

**Features:**
- Zoomable, pannable DAG
- Nodes show hit counts per world
- Click node → detail panel
- Visual inheritance arrows

### World Detail Panel

- Statistics: assertions, overrides, inherited rules
- Relationships: parent, children, accessibility
- List of assertions with rule IDs and makor
- "What holds here" query

### World Comparison Tool

- Select two worlds to compare
- Shows differences with explanations
- Links to machloket markers

### Inheritance Flow Diagram

- For specific atom, shows flow through DAG
- Visual trace of inheritance vs override

---

## View 5: Checklist (Structured Approval)

Systematic verification with sign-off tracking.

### Progress Dashboard

```
YD 87:3                              Overall: 75% Complete
████████████████████░░░░░░░  9/12 checks signed off

┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐
│ Halachic │ │ Technical│ │ Testing  │ │ Quality  │
│  4/5 ⚠️  │ │  3/3 ✅  │ │  1/2 ⚠️  │ │  1/2 ⚠️  │
└──────────┘ └──────────┘ └──────────┘ └──────────┘
```

### Checklist Categories

**Halachic Accuracy (H1-H5):**
- H1: Ruling Accuracy
- H2: Conditions Complete
- H3: Exceptions Encoded
- H4: Madrega Correct
- H5: Machloket Positions

**Technical Accuracy (T1-T3):**
- T1: Predicates correct
- T2: Variables scoped
- T3: World inheritance

**Testing (T1-T2):**
- T1: Automated tests pass
- T2: Edge cases verified

**Quality (Q1-Q2):**
- Q1: Makor chain complete
- Q2: No regressions

### Check Item Features

- Inline verification tools ([Query ▶] buttons)
- Evidence field for documentation
- Timestamp when signed off
- Cannot sign off until criteria met

### Final Approval Gate

- Cannot approve until all items signed
- Actions: Reject, Save Draft, Approve & Commit
- Approval notes field

---

## View 6: Corpus Coverage (Progress Tracking)

Big-picture view of entire Shulchan Aruch encoding progress.

### Overall Progress

```
Yoreh Deah Encoding Progress
████████░░░░░░░░░░░░░░░░░░░░░░  12% encoded
Simanim: 45/403  │  Seifim: 127/~2800

By Section:
Basar Bechalav (87-97)    ██████████████████░░  89%
Melicha (69-78)           ████░░░░░░░░░░░░░░░░  18%
Taaruvot (98-111)         ░░░░░░░░░░░░░░░░░░░░   0%
```

### Siman Heatmap

Visual grid showing status of every seif:
- ✅ Approved
- 🔄 In Review
- ⏳ In Progress
- 📋 Queued

Click any cell to open that seif.

### Siman Detail Table

| Seif | Topic | Status | Machloket |
|------|-------|--------|-----------|
| 1 | BB mixture prohibition | ✅ Approved | - |
| 2 | Cooking prohibition | ✅ Approved | - |
| 3 | Fish and dairy | ✅ Approved | Mech/Rema |

### Encoding Timeline

- Activity chart (approvals over time)
- Cumulative progress curve
- Milestones achieved and upcoming

### Quality Metrics

| Metric | Value | Trend |
|--------|-------|-------|
| Test Coverage | 94.2% | ▲ +2.1% |
| Avg Tests/Seif | 8.3 | ▲ +0.5 |
| Machloket/Seif | 0.26 | ─ stable |
| Review Time | 23 min | ▼ -5 min |

### Roadmap & Planning

- Current focus section with progress
- Prioritized queue of upcoming sections
- Time estimates

---

## View 7: Files & Session

### Files View

- Artifact browser (.mistaber-artifacts/, ontology/)
- Quick actions: View, Edit, Diff, Run Tests, Export
- Monaco editor with HLL/ASP syntax highlighting
- Real-time syntax validation
- Read-only by default, explicit edit mode

### Session Management

- Track validation session with activity log
- Resume interrupted sessions
- Export/restore checkpoints
- Session history

### Utilities

- Quick actions (reload, cache clear, stats)
- Keyboard shortcuts
- Sefaria integration
- Export formats (PDF, JSON, YAML, ZIP)

### Status Bar

```
🟢 Engine: Connected │ 📁 847 atoms │ 🌐 mechaber │ ⏱️ 23ms │ 💾 Auto-saved
```

---

## API Endpoints (FastAPI Backend)

### Engine Operations

```
POST /api/query
  body: { pattern: string, world?: string }
  returns: { results: Atom[], count: number }

POST /api/compare
  body: { pattern: string, worlds: string[] }
  returns: { [world: string]: Atom[] }

POST /api/analyze
  body: { scenario: string, query: string, world: string }
  returns: { atoms: Atom[], derived: Atom[] }

POST /api/explain
  body: { atom: string, world: string }
  returns: { tree: DerivationNode }
```

### Artifacts

```
GET /api/artifacts/{reference}
  returns: { corpus: Corpus, tests: TestScenarios, encoding: string }

GET /api/ontology/predicates
  returns: { predicates: Predicate[], sorts: Sort[] }

GET /api/ontology/worlds
  returns: { worlds: World[], accessibility: Edge[] }
```

### Session & Checklist

```
GET /api/session/{id}
POST /api/session
PUT /api/session/{id}/checklist/{item}
POST /api/session/{id}/approve
```

### Coverage

```
GET /api/coverage
  returns: { sections: Section[], stats: Stats }

GET /api/coverage/siman/{siman}
  returns: { seifim: Seif[], progress: number }
```

---

## Data Models

### Predicate

```typescript
interface Predicate {
  name: string;
  arity: number;
  category: 'normative' | 'definitional' | 'world' | 'metadata';
  signature: string[];  // arg sorts
  cwa: boolean;
  description: string;
}
```

### World

```typescript
interface World {
  id: string;
  name: string;
  parent: string | null;
  children: string[];
  assertionCount: number;
  overrideCount: number;
}
```

### ChecklistItem

```typescript
interface ChecklistItem {
  id: string;
  category: 'halachic' | 'technical' | 'testing' | 'quality';
  label: string;
  description: string;
  signed: boolean;
  signedAt?: string;
  evidence?: string;
  verifications?: Verification[];
}
```

### CoverageStats

```typescript
interface CoverageStats {
  totalSimanim: number;
  encodedSimanim: number;
  totalSeifim: number;
  approvedSeifim: number;
  inReviewSeifim: number;
  inProgressSeifim: number;
  queuedSeifim: number;
}
```

---

## Implementation Phases

### Phase 1: Core Infrastructure
- FastAPI backend with HsrsEngine wrapper
- Basic React app with shadcn/ui
- Query endpoint and simple query interface
- World graph visualization

### Phase 2: Validation Views
- Sources view with synchronized highlighting
- Full query builder with ontology browser
- Tests view with execution and results

### Phase 3: Approval Workflow
- Checklist view with sign-off tracking
- Session management
- Files view with Monaco editor

### Phase 4: Coverage & Polish
- Corpus coverage dashboard
- Timeline and metrics
- Export functionality
- Keyboard shortcuts

---

## Success Criteria

1. **Source Verification**: Can verify Hebrew source matches encoding in < 2 min per seif
2. **Query Exploration**: Can run any query with full ontology awareness
3. **Test Validation**: Can execute tests and diagnose failures with auto-explanation
4. **World Understanding**: Can visualize and compare Kripke worlds interactively
5. **Systematic Approval**: Can complete full checklist with audit trail
6. **Progress Tracking**: Can see big-picture coverage across entire Shulchan Aruch

---

*Design approved 2026-01-25*
