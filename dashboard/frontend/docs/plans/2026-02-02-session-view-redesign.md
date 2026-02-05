# Session View Redesign

**Date:** 2026-02-02
**Status:** Approved
**Author:** Claude + User collaboration

## Overview

Redesign the SessionDetailView component from a basic card-based layout to a full-width, information-dense status dashboard. The session view is a **read-only visualization** of encoding workflow progress, with data sourced from a YAML file updated by an encoding agent.

## Design Principles

1. **Full-width and dense** — Use entire editor area, no wasted space
2. **Action-first** — Artifacts are clickable to open files in editor
3. **Status at a glance** — Phase progress, complexity, questions visible immediately
4. **Read-only observer** — Dashboard never writes to session file

## Layout Structure

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ YD:87:3 — Corpus Prep                              Started: 2h ago │ ● Sync │
├───────────────┬─────────────────────────────────────────────────────────────┤
│               │                                                             │
│  PHASE        │  CURRENT PHASE DETAILS                                      │
│  TIMELINE     │  Status, artifacts list, phase-specific metrics             │
│               │                                                             │
│  ● Corpus ◄── ├─────────────────────────────────────────────────────────────┤
│  ○ Encode     │                                                             │
│  ○ Validate   │  COMPLEXITY        │  SOURCE CHAIN      │  QUESTIONS        │
│  ○ Review     │  Radar + factors   │  Fetch timeline    │  Full display     │
│  ○ Commit     │                    │                    │                   │
│               ├─────────────────────────────────────────────────────────────┤
│  Total: 2h 8m │  DEPENDENCIES               │  NOTES                        │
│               │  Required/optional deps     │  Timestamped activity log     │
└───────────────┴─────────────────────────────────────────────────────────────┘
```

## Components

### 1. Session Header

- **Seif reference** in monospace (e.g., "YD:87:3")
- **Current phase name** as subtitle
- **Session duration** ("Started: 2h ago")
- **Sync indicator** (green dot = synced, amber = syncing, red = error)

### 2. Phase Timeline (Left Rail)

Compact vertical timeline, always visible:

| Status | Visual |
|--------|--------|
| `approved` | Green filled circle ● |
| `in_progress` | Amber pulsing half-fill ◐ |
| `pending_review` | Purple half-fill ◑ |
| `not_started` | Gray outline ○ |
| `tests_failed` | Red with ✗ |
| `compile_failed` | Red with ✗ |

- Time spent shown below each phase
- Click phase to scroll main area to that phase's details
- Total duration at bottom

### 3. Current Phase Card

Prominent card showing active phase details:

- **Status badge** with color
- **Artifacts count** and list
- **Phase-specific metrics:**
  - Validate: test results (passed/failed/skipped), compile status (SAT/UNSAT)
  - Review: checklist progress
  - Encode: rules count, worlds list

### 4. Artifacts List

Interactive file list with:

- File icon by type (📄 md, 📋 yaml, 🔗 mermaid)
- File name and size
- **Click row:** Opens file in editor + reveals in explorer
- **Hover:** Full path tooltip
- **[↗] button:** Opens all as tab group

### 5. Metrics Grid

Three compact cards in a row:

#### Complexity Card
- Score as large number with color (green 1-4, yellow 5-7, orange 8-10)
- Small 5-axis radar chart
- Factor breakdown: machloket, depth, chain, cross-refs, novel predicates

#### Source Chain Card
- Vertical timeline of Sefaria fetches
- Timestamp + reference + tool used
- Clickable links to Sefaria

#### Questions Card
- Full question display (not just counts)
- Pending questions: amber background, prominent
- Resolved questions: muted, collapsible
- Shows context snippet for each question
- Grouped by phase with badge

### 6. Dependencies Card

- **Required:** List with status (✓ completed / ✗ missing)
- **Optional:** Muted list
- Each dependency links to its session if exists

### 7. Notes Log

- Timestamped entries from agent
- Phase badge on each note
- Scrollable with newest at top
- Filter by phase (optional)

## Visual Styling

### Colors

```
Status:
- approved:       #22c55e (green-500)
- in_progress:    #f59e0b (amber-500)
- pending_review: #a855f7 (purple-500)
- not_started:    #6b7280 (gray-500)
- failed:         #ef4444 (red-500)

Accents:
- Sefaria links:  #60a5fa (blue-400)
- Complexity hi:  #f97316 (orange-500)
- Complexity md:  #eab308 (yellow-500)
- Complexity lo:  #22c55e (green-500)
```

### Typography

| Element | Style |
|---------|-------|
| Seif reference | 20px mono, semibold |
| Section headers | 11px caps, tracking, muted |
| Metric values | 24px tabular nums |
| Body text | 13px regular |
| Timestamps/paths | 11px mono, muted |

### Spacing

- Main container: `p-4`
- Phase rail: `w-48`, sticky top, `border-r`
- Cards: `p-3` (compact), `gap-2` internal
- Between sections: `gap-4`

## Data Flow

### Source
```
Encoding Agent → .mistaber-session.yaml → Backend → GraphQL → Session View
```

### Refresh Strategy

| Trigger | Behavior |
|---------|----------|
| File change | Backend pushes via GraphQL subscription |
| Manual refresh | User clicks refresh or presses `R` |
| Poll fallback | Every 30s if subscriptions unavailable |
| Tab focus | Re-fetch when tab becomes active |

### Sync Indicator States

- **● Synced:** Green dot, "Updated 3s ago"
- **◐ Syncing:** Amber spinning
- **○ Stale:** Gray, "Updated 2m ago" (>60s without update)
- **✗ Disconnected:** Red, "Unable to sync"

## Interactions

| Element | Action | Result |
|---------|--------|--------|
| Artifact row | Click | Opens file in editor + reveals in explorer |
| Artifact row | Hover | Highlight + full path tooltip |
| Phase dot | Click | Scroll to phase section |
| Phase dot | Hover | Status + time tooltip |
| Sefaria ref | Click | Opens in new tab |
| Question | Hover | Expands full context |
| Keyboard `R` | Press | Refresh data |
| Keyboard `↑/↓` | Press | Navigate phases |

## Error Handling

| Error | Display |
|-------|---------|
| YAML parse error | "Session file corrupted" + expandable raw error |
| File not found | "Session not found" + path suggestion |
| Network error | Sync indicator red + retry button |
| Missing artifact | Row shows ⚠ "File not found" (muted) |

## Component Structure

```
SessionDetailView/
├── SessionHeader.tsx
├── PhaseTimeline.tsx
├── CurrentPhaseCard.tsx
├── MetricsGrid.tsx
│   ├── ComplexityCard.tsx
│   ├── SourceChainCard.tsx
│   └── QuestionsCard.tsx
├── ArtifactsList.tsx
├── DependenciesCard.tsx
├── NotesLog.tsx
└── hooks/
    ├── useSessionData.ts
    └── useFileOpener.ts
```

## Implementation Notes

1. **GraphQL schema** may need updates to expose full YAML data (complexity, source_chain, questions, notes)
2. **File opener** requires integration with VS Code extension API or postMessage protocol
3. **Subscriptions** for live updates — consider WebSocket or SSE fallback
4. **Radar chart** for complexity — use a lightweight SVG library or custom component

## Out of Scope

- Session creation/editing (handled by agent)
- Phase advancement controls (removed per user request)
- Multi-session comparison view
