# Coverage View Redesign

**Date:** 2026-02-02
**Status:** Approved
**Author:** Claude + User collaboration

## Overview

Redesign the CoverageView component with a **heatmap-centric** approach. The heatmap is the unique value of this view — it shows encoding progress across 200+ seifim at a glance, revealing patterns, gaps, and clusters that metrics alone cannot convey.

## Design Principles

1. **Heatmap is the hero** — Full-width, prominent, the center of attention
2. **Metrics support, don't compete** — Compressed into bottom panel
3. **Section filtering via chips** — Quick toggling, not a sidebar
4. **Actionable details** — Selected seif shows session links, artifacts

## Layout Structure

```
┌─────────────────────────────────────────────────────────────────────────────┐
│  HEADER: Title + Progress Bar + Stats + Export Buttons                      │
├─────────────────────────────────────────────────────────────────────────────┤
│  SECTION CHIPS: [All] [Dam] [Melicha] [●Basar Bechalav] [Taaruvot]         │
├─────────────────────────────────────────────────────────────────────────────┤
│                                                                             │
│  HEATMAP GRID (full-width)                                                  │
│  Rows = Simanim, Columns = Seifim, Cells = Status                          │
│                                                                             │
├────────────────────────┬────────────────────────┬───────────────────────────┤
│  QUALITY METRICS       │  ACTIVITY TIMELINE     │  SELECTED SEIF DETAILS    │
│  Test coverage, etc.   │  30-day bar chart      │  Status, session, actions │
└────────────────────────┴────────────────────────┴───────────────────────────┘
```

## Components

### 1. Header & Progress Bar

**Layout:**
```
┌─────────────────────────────────────────────────────────────────────────────┐
│  📊 Yoreh Deah Coverage                                                     │
│  ████████████████████████████░░░░░░░░░░░░  67%                             │
│  143 seifim encoded  ·  98 approved  ·  12 in review  ·  33 in progress    │
│                                              [JSON] [PDF] [YAML] [⟳ Sync]  │
└─────────────────────────────────────────────────────────────────────────────┘
```

**Specs:**
| Element | Spec |
|---------|------|
| Title | 20px semibold, chart icon |
| Progress bar | Full-width, 8px height, gradient fill |
| Percentage | 48px bold, right-aligned |
| Stats row | Inline badges with status colors |
| Export buttons | Ghost buttons, right-aligned |
| Sync indicator | Last update time, click to refresh |

### 2. Section Filter Chips

**Layout:**
```
[All]  [Dam 65-68]  [Melicha 69-78]  [●Basar Bechalav 87-97]  [Taaruvot 98-111]
```

**Specs:**
| Element | Spec |
|---------|------|
| Chip style | Pill-shaped, `px-3 py-1`, border |
| Selected | Solid primary fill, white text |
| Unselected | Ghost with border, muted text |
| Content | Section name + siman range |
| Tooltip | Hebrew name on hover |

**Behavior:**
- Radio selection (one active at a time)
- "All" shows entire heatmap
- Selection filters heatmap to that section

### 3. Heatmap Grid (Hero Component)

**Layout:**
```
      1   2   3   4   5   6   7   8   9  10  11
 87   ●   ●   ●   ◐   ○   ○   ○   ○   ○   ○   ○
 88   ●   ●
 89   ●   ●   ◐   ○
 90   ●   ○
 91   ●   ●   ●   ●   ◐   ◐   ○   ○
 ...

 ● Approved   ◐ In Review   ◑ In Progress   ○ Not Started
```

**Specs:**
| Element | Spec |
|---------|------|
| Cell size | 24x24px with 2px gap |
| Siman labels | Left column, 14px mono, sticky |
| Seif headers | Top row, 12px (when zoomed) |
| Cell shape | Rounded square |

**Cell Colors:**
| Status | Color | Code |
|--------|-------|------|
| approved | Green | `#22c55e` |
| in_review | Purple | `#a855f7` |
| in_progress | Amber | `#f59e0b` |
| queued | Blue outline | `#3b82f6` |
| not_started | Gray muted | `#374151` |

**Interactions:**
| Action | Result |
|--------|--------|
| Hover | Tooltip: "YD 87:3 — Approved" |
| Click | Select cell, update details panel |
| Double-click | Open session if exists |
| Arrow keys | Navigate cells |
| Enter | Select focused cell |

### 4. Bottom Panel

Three-column layout at bottom:

#### 4A: Quality Metrics

```
QUALITY METRICS

Test Coverage
████████████░░░  78%

Tests/Seif      4.2
Machloket/Seif  1.3
Avg Review     23m
Checklist      94%

─────────────────
● 45 approved
◐ 12 in review
✗  8 rejected
```

#### 4B: Activity Timeline

```
ACTIVITY

▁▂▃▅▆█▇▅▃▂▁▂▃▄▅▆▇█▅▃
─────────────────────
Jan 5          Feb 2

▪ Created  ▪ Approved

Avg: 3.2 / day
Peak: 12 (Jan 15)
Streak: 7 days
```

- Stacked bar chart (30 days)
- Blue = created, Green = approved
- Hover for exact counts

#### 4C: Selected Seif Details

```
SELECTED
YD 87:3

Status: ● Approved
Approved: Jan 28, 2026
Reviewer: human

Session: 628d10b3
───────────────────

┌────────────────────────┐
│  ▶ Open Session        │
└────────────────────────┘
[View Artifacts] [Source]

Artifacts:
📄 corpus-report.md    4KB
📋 encoding.lp         2KB
📋 tests.yaml          1KB
```

**Interactions:**
| Action | Result |
|--------|--------|
| Open Session | Opens SessionDetailView in new tab |
| View Artifacts | Lists all artifacts for this seif |
| Source | Navigates to Sefaria reference |
| Click artifact | Opens in editor + reveals in explorer |

**Empty state:**
```
        ◎
  Click a cell to see
  seif details
```

## Visual Styling

### Colors

```
Status Colors:
- approved:      #22c55e (green-500)
- in_review:     #a855f7 (purple-500)
- in_progress:   #f59e0b (amber-500)
- queued:        #3b82f6 (blue-500) outline
- not_started:   #374151 (gray-700)

Progress Gradient:
- 0%:   #ef4444 (red)
- 50%:  #f59e0b (amber)
- 100%: #22c55e (green)
```

### Typography

| Element | Spec |
|---------|------|
| Coverage % | 48px bold tabular |
| Section headers | 11px caps tracking |
| Siman labels | 14px mono |
| Metric values | 16px tabular |
| Selected reference | 18px mono bold |

## Component Structure

```
CoverageView/
├── CoverageHeader.tsx       # Title, progress bar, stats, export
├── SectionChips.tsx         # Filter chip row
├── CoverageHeatmap.tsx      # Full-width heatmap grid
│   ├── HeatmapRow.tsx       # Single siman row
│   └── HeatmapCell.tsx      # Single seif cell
├── BottomPanel.tsx          # Container for three panels
│   ├── QualityMetrics.tsx   # Test coverage, machloket, etc.
│   ├── ActivityTimeline.tsx # 30-day bar chart
│   └── SeifDetails.tsx      # Selected seif info + actions
└── hooks/
    ├── useCoverageData.ts   # Aggregate hook for all coverage data
    └── useHeatmapNavigation.ts # Keyboard navigation
```

## Data Flow

### Data Sources (REST API)

| Endpoint | Data |
|----------|------|
| `/coverage/progress` | Overall stats (encoded/approved counts) |
| `/coverage/sections` | Section breakdown with percentages |
| `/coverage/heatmap?section=X` | Heatmap data per section |
| `/coverage/siman/{n}` | Seif-level details for siman |
| `/coverage/metrics` | Quality metrics |
| `/coverage/timeline?days=30` | Activity timeline |

### Refresh Strategy

- Initial load: Fetch all data in parallel
- Section change: Refetch heatmap only
- Cell selection: Fetch siman details
- Manual refresh: Refetch all
- Auto-refresh: Every 60s (configurable)

## Keyboard Navigation

| Key | Action |
|-----|--------|
| `←` `→` `↑` `↓` | Navigate heatmap cells |
| `Enter` | Select focused cell |
| `Escape` | Deselect cell |
| `1-4` | Quick switch sections |
| `0` | Show all sections |
| `R` | Refresh data |
| `E` | Export JSON |

## Responsive Behavior

| Breakpoint | Adaptation |
|------------|------------|
| Desktop (>1200px) | Full 3-column bottom panel |
| Tablet (800-1200px) | 2-column bottom (metrics + details), timeline hidden |
| Mobile (<800px) | Heatmap scrollable, bottom panel stacked |

## Implementation Notes

1. **Heatmap virtualization** — For large datasets, virtualize rows to maintain performance
2. **Canvas rendering** — Consider canvas for heatmap if DOM cells are slow
3. **GraphQL migration** — Current data comes from REST; may need GraphQL resolvers
4. **Tooltip positioning** — Ensure tooltips don't overflow viewport edges
5. **Export functions** — Reuse existing JSON/PDF/YAML exporters

## Out of Scope

- Editing seif status (read-only view)
- Creating sessions from coverage view
- Historical coverage snapshots (only current state)
- Comparison between time periods
