# Dashboard User Guide — Design Document

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Create a standalone, self-contained user guide for encoders who use the Mistaber Dashboard IDE to encode halacha.

**Audience:** Scholars and encoders — not developers. No React, GraphQL, or framework jargon. Use halachic terminology naturally (siman, seif, machloket, makor).

**Approach:** Full step-by-step walkthroughs for every dashboard feature, organized by workflow area.

---

## File Structure

```
docs/dashboard/
├── index.md                    # Landing page: what the dashboard is, IDE layout tour
├── getting-started.md          # First launch, login, understanding the layout
├── sessions/
│   ├── creating-sessions.md    # Creating and configuring encoding sessions
│   ├── session-workflow.md     # Phase progression, checkpoints, status tracking
│   └── session-detail.md       # Metrics, phases, dependencies, artifacts, notes
├── ontology/
│   ├── browsing-ontology.md    # Force-directed graph: filter, search, zoom, export
│   └── ontology-sidebar.md     # Detail panel: sort properties, predicate signatures, enum values
├── encoding/
│   ├── file-explorer.md        # Navigating ontology LP files
│   ├── code-editor.md          # Monaco editor with Clingo syntax highlighting
│   └── terminal.md             # Integrated terminal, tmux sessions, Claude Code agent
├── coverage/
│   ├── coverage-overview.md    # Coverage dashboard, section chips, drill-down
│   └── heatmap-metrics.md      # Heatmap, quality metrics, activity timeline
├── tools/
│   ├── query-executor.md       # Running ASP queries, viewing results
│   ├── validation-views.md     # Proof, narrative, side-by-side, diff views
│   └── keyboard-shortcuts.md   # All shortcuts and command palette
└── reference/
    └── ui-glossary.md          # Panel names, icons, status indicators, terminology
```

14 files total.

---

## Content Template

Each file follows this structure:

1. **Opening** — One paragraph: what this feature does and when you use it.
2. **Prerequisites** — What you need first (e.g., "Create a session before using the terminal").
3. **Step-by-step walkthrough** — Numbered steps with what to click, what you see, and what it means.
4. **Tips and gotchas** — Practical advice for common issues.
5. **Cross-references** — Links to related pages within `docs/dashboard/` only.

---

## Writing Conventions

- **Voice:** Direct, second person ("Click the Sessions icon"), present tense.
- **Active voice** throughout. "The heatmap shows coverage" not "Coverage is shown by the heatmap."
- **Positive form.** "Use domain filters to narrow the view" not "Don't forget to use domain filters."
- **Omit needless words.** No filler, no hedging.
- **Bold** for UI element names: **Activity Bar**, **Phase Timeline**, **Coverage Heatmap**.
- **Code blocks** only for commands the encoder types (terminal commands, query patterns).
- **H1** = page title (one per file). **H2** = major sections. **H3** = subsections when needed.
- **Numbered lists** for step sequences. **Bulleted lists** for feature descriptions.
- **Cross-references** use relative paths: `[creating a session](../sessions/creating-sessions.md)`.
- No links outside `docs/dashboard/`. The section is self-contained.

---

## Content Scope by Section

### Getting Started
Launch instructions (`cd dashboard && make dev`). Login flow. IDE layout tour: Activity Bar (left), Sidebar panels, Editor area (center), Bottom Panel (output/problems), Status Bar (bottom), resizable footer with terminal. ASCII layout diagram.

### Sessions (3 files)
- **Creating:** Open Sessions Panel, click New Session, fill reference/description, understand what happens (git worktree, phase tracking begins).
- **Workflow:** Walk through all 5 phases (corpus prep, HLL encoding, validation, review, commit) as shown in the Phase Timeline. Explain checkpoints and phase advancement.
- **Detail:** Metrics grid (complexity, progress), dependencies card, artifacts list, notes log.

### Ontology (2 files)
- **Browsing:** Force-directed graph with domain filtering (physical/normative/classification), search bar, node selection, hover highlighting, zoom/pan, SVG export. Node shapes: circles for sorts, diamonds for predicates, small circles for enums.
- **Sidebar:** Detail panel on node click — sort properties (domain, constraints), predicate signatures (arity, argument types), enum values.

### Encoding (3 files)
- **File explorer:** Tree view of ontology LP files, open files in editor tabs.
- **Code editor:** Monaco with Clingo/LP syntax, file tabs, save behavior.
- **Terminal:** tmux-backed terminal scoped to session worktree, Claude Code agent available, persistent across page refreshes.

### Coverage (2 files)
- **Overview:** Coverage dashboard layout, section chips showing status, drill into seif details.
- **Heatmap:** Reading the heatmap colors, quality metrics (completeness, accuracy), activity timeline showing encoding history.

### Tools (3 files)
- **Query executor:** Enter ASP patterns, execute, read results in output panel.
- **Validation views:** Proof view (derivation tree), narrative view (natural language), side-by-side (source vs. encoding), diff view.
- **Keyboard shortcuts:** Complete reference table, command palette usage.

### Reference
- **UI glossary:** Every panel name, icon, status indicator, and color code defined once.

---

## Implementation Notes

- Read actual component source code to ensure accuracy of described UI elements.
- Pull real data examples from the ontology (29 sorts, 72 predicates, 12 enums) for concrete illustrations.
- Verify all keyboard shortcuts from `useKeyboardShortcuts.ts` and `KeyboardShortcutsDialog.tsx`.
- Check session workflow phases against `PhaseTimeline.tsx` and backend `session.py` types.
