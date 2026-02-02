# Phase 3+ Advanced Features Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Implement 7 production-grade features: synchronized highlighting, resizable panels, PDF/YAML export, ontology browser enhancements, SSE live progress, regression tracking, and world comparison diff.

**Architecture:** Each feature extends existing FastAPI backend services and React frontend views. New npm packages: `react-resizable-panels` (panel layout), `jspdf` + `jspdf-autotable` (PDF generation), `js-yaml` (YAML export). Backend additions: SSE streaming endpoint, regression history file storage, world diff computation.

**Tech Stack:** React 19, TypeScript, Tailwind CSS v4, shadcn/ui, FastAPI, Pydantic, @tanstack/react-query, Zustand, @xyflow/react

**Prerequisite:** All Phase 1-2 and Tasks 3.4-6.4 complete (commit cb3a8ad and beyond)

---

## Task 1: Install New Dependencies

**Files:**
- Modify: `dashboard/frontend/package.json`

**Step 1: Install frontend packages**

```bash
cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend
npm install react-resizable-panels jspdf jspdf-autotable js-yaml
npm install -D @types/js-yaml
```

**Step 2: Verify build passes**

```bash
cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend
npm run build
```

Expected: Build succeeds with 0 errors.

**Step 3: Commit**

```bash
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard add dashboard/frontend/package.json dashboard/frontend/package-lock.json
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard commit -m "chore(dashboard): add react-resizable-panels, jspdf, js-yaml dependencies"
```

---

## Task 2: Resizable Panel Infrastructure

Replace the fixed CSS flex layout in `AppShell.tsx` with `react-resizable-panels` so the main workspace has draggable, resizable panels. This is the foundation for all other multi-panel features.

**Files:**
- Modify: `dashboard/frontend/src/components/layout/AppShell.tsx`
- Create: `dashboard/frontend/src/components/layout/ResizableLayout.tsx`
- Modify: `dashboard/frontend/src/stores/dashboardStore.ts`

**Step 1: Create ResizableLayout component**

Create `dashboard/frontend/src/components/layout/ResizableLayout.tsx`:

```tsx
/**
 * Resizable multi-panel layout using react-resizable-panels.
 *
 * Provides a sidebar + main workspace layout where the sidebar width
 * is draggable. Also supports an optional bottom panel for output/results
 * that can be toggled and resized vertically.
 */

import { type ReactNode, useCallback } from "react"
import {
  Panel,
  PanelGroup,
  PanelResizeHandle,
} from "react-resizable-panels"
import { useDashboardStore } from "@/stores/dashboardStore"

interface ResizableLayoutProps {
  sidebar: ReactNode
  main: ReactNode
  bottom?: ReactNode
  showBottomPanel?: boolean
}

export function ResizableLayout({
  sidebar,
  main,
  bottom,
  showBottomPanel = false,
}: ResizableLayoutProps) {
  const { sidebarSize, setSidebarSize, bottomPanelSize, setBottomPanelSize } =
    useDashboardStore()

  const handleSidebarResize = useCallback(
    (sizes: number[]) => {
      if (sizes[0] !== undefined) {
        setSidebarSize(sizes[0])
      }
    },
    [setSidebarSize],
  )

  const handleVerticalResize = useCallback(
    (sizes: number[]) => {
      if (sizes[1] !== undefined) {
        setBottomPanelSize(sizes[1])
      }
    },
    [setBottomPanelSize],
  )

  return (
    <PanelGroup
      direction="horizontal"
      onLayout={handleSidebarResize}
      autoSaveId="dashboard-horizontal"
    >
      {/* Sidebar Panel */}
      <Panel
        defaultSize={sidebarSize}
        minSize={8}
        maxSize={25}
        collapsible
        collapsedSize={0}
      >
        {sidebar}
      </Panel>

      {/* Resize Handle */}
      <PanelResizeHandle className="w-1.5 bg-border hover:bg-primary/20 active:bg-primary/30 transition-colors data-[resize-handle-active]:bg-primary/30" />

      {/* Main Content Area */}
      <Panel minSize={50}>
        {showBottomPanel && bottom ? (
          <PanelGroup
            direction="vertical"
            onLayout={handleVerticalResize}
            autoSaveId="dashboard-vertical"
          >
            {/* Main workspace */}
            <Panel defaultSize={100 - bottomPanelSize} minSize={30}>
              {main}
            </Panel>

            {/* Vertical Resize Handle */}
            <PanelResizeHandle className="h-1.5 bg-border hover:bg-primary/20 active:bg-primary/30 transition-colors data-[resize-handle-active]:bg-primary/30" />

            {/* Bottom Panel */}
            <Panel
              defaultSize={bottomPanelSize}
              minSize={10}
              maxSize={60}
              collapsible
              collapsedSize={0}
            >
              {bottom}
            </Panel>
          </PanelGroup>
        ) : (
          main
        )}
      </Panel>
    </PanelGroup>
  )
}
```

**Step 2: Update dashboardStore with panel size state**

Modify `dashboard/frontend/src/stores/dashboardStore.ts`. Add these state fields and actions (preserving all existing state):

Add to the interface:
```typescript
sidebarSize: number
setSidebarSize: (size: number) => void
bottomPanelSize: number
setBottomPanelSize: (size: number) => void
```

Add to the store create:
```typescript
sidebarSize: 15,
setSidebarSize: (size) => set({ sidebarSize: size }),
bottomPanelSize: 30,
setBottomPanelSize: (size) => set({ bottomPanelSize: size }),
```

Add `sidebarSize` and `bottomPanelSize` to the `partialize` keys for persistence.

Remove the existing unused `bottomPanelHeight` and `setBottomPanelHeight` fields.

**Step 3: Integrate ResizableLayout into AppShell**

Modify `dashboard/frontend/src/components/layout/AppShell.tsx`:

Replace the current layout structure:
```tsx
<div className="flex-1 flex overflow-hidden">
  <Sidebar currentView={currentView} onViewChange={setCurrentView} />
  <main className="flex-1 overflow-auto p-4">{renderView()}</main>
</div>
```

With:
```tsx
import { ResizableLayout } from "./ResizableLayout"

// In the return JSX:
<div className="flex-1 overflow-hidden">
  <ResizableLayout
    sidebar={
      <Sidebar currentView={currentView} onViewChange={setCurrentView} />
    }
    main={
      <main className="flex-1 overflow-auto p-4 h-full">
        {renderView()}
      </main>
    }
  />
</div>
```

**Step 4: Verify build and layout**

```bash
cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend
npm run build
```

Expected: Build succeeds. The sidebar should be draggable with the resize handle between sidebar and main content.

**Step 5: Commit**

```bash
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard add dashboard/frontend/src/
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard commit -m "feat(dashboard): add resizable panel layout with draggable sidebar"
```

---

## Task 3: Synchronized Highlighting (Sources View)

Add click-to-highlight interaction between the Hebrew source text (left panel) and the encoded rules (right panel). When the user clicks a Hebrew text segment, the corresponding encoding rule highlights, and vice versa.

**Files:**
- Create: `dashboard/frontend/src/stores/highlightStore.ts`
- Modify: `dashboard/frontend/src/views/SourcesView.tsx`
- Modify: `dashboard/frontend/src/components/CodeEditor.tsx`

**Step 1: Create highlight store**

Create `dashboard/frontend/src/stores/highlightStore.ts`:

```typescript
/**
 * Shared highlighting state for synchronized source↔encoding highlighting.
 *
 * When a user clicks on a Hebrew text segment or an encoding rule,
 * the corresponding element in the other panel highlights.
 */

import { create } from "zustand"

interface HighlightState {
  /** Currently highlighted rule ID (e.g., "r1", "issur_fish_dairy") */
  highlightedRuleId: string | null
  /** Currently highlighted source segment index */
  highlightedSourceSegment: number | null
  /** Map from rule IDs to source segment indices */
  ruleToSourceMap: Record<string, number[]>
  /** Map from source segment indices to rule IDs */
  sourceToRuleMap: Record<number, string[]>

  setHighlightedRule: (ruleId: string | null) => void
  setHighlightedSource: (segmentIndex: number | null) => void
  setMappings: (
    ruleToSource: Record<string, number[]>,
    sourceToRule: Record<number, string[]>,
  ) => void
  clearHighlight: () => void
}

export const useHighlightStore = create<HighlightState>()((set) => ({
  highlightedRuleId: null,
  highlightedSourceSegment: null,
  ruleToSourceMap: {},
  sourceToRuleMap: {},

  setHighlightedRule: (ruleId) =>
    set((state) => ({
      highlightedRuleId: ruleId,
      // Auto-highlight corresponding source segments
      highlightedSourceSegment: ruleId
        ? (state.ruleToSourceMap[ruleId]?.[0] ?? null)
        : null,
    })),

  setHighlightedSource: (segmentIndex) =>
    set((state) => ({
      highlightedSourceSegment: segmentIndex,
      // Auto-highlight corresponding rule
      highlightedRuleId: segmentIndex !== null
        ? (state.sourceToRuleMap[segmentIndex]?.[0] ?? null)
        : null,
    })),

  setMappings: (ruleToSource, sourceToRule) =>
    set({ ruleToSourceMap: ruleToSource, sourceToRuleMap: sourceToRule }),

  clearHighlight: () =>
    set({ highlightedRuleId: null, highlightedSourceSegment: null }),
}))
```

**Step 2: Build mapping from encoding rules to source segments**

The mapping is built from the encoding rules' `makor` metadata and the Hebrew text structure. In `SourcesView.tsx`, after both `encoding` and `sourceText` data are loaded, compute the bidirectional mapping.

Add to `SourcesView.tsx` (after hooks, before return):

```typescript
import { useHighlightStore } from "@/stores/highlightStore"

// Inside SourcesView:
const {
  highlightedRuleId,
  highlightedSourceSegment,
  setHighlightedRule,
  setHighlightedSource,
  setMappings,
  clearHighlight,
} = useHighlightStore()

// Build rule↔source mappings when encoding data loads
useEffect(() => {
  if (!encoding?.rules) {
    setMappings({}, {})
    return
  }

  // Each rule's head predicate maps to source segments based on position.
  // Rules are ordered to match the seif structure: earlier rules correspond to
  // earlier segments of Hebrew text. This heuristic works because encodings
  // follow the source text order.
  const ruleToSource: Record<string, number[]> = {}
  const sourceToRule: Record<number, string[]> = {}
  const totalRules = encoding.rules.length

  encoding.rules.forEach((rule, idx) => {
    const ruleId = `rule-${idx}`
    // Map each rule to the proportionally corresponding source segment.
    // If we have N rules and M segments, rule i maps to segment floor(i * M / N).
    // This gives a reasonable default; future work can use makor annotations
    // for precise mapping.
    const segmentCount = Math.max(1, sourceSegmentCount)
    const segmentIdx = Math.min(
      Math.floor((idx / totalRules) * segmentCount),
      segmentCount - 1,
    )
    ruleToSource[ruleId] = [segmentIdx]
    if (!sourceToRule[segmentIdx]) sourceToRule[segmentIdx] = []
    sourceToRule[segmentIdx].push(ruleId)
  })

  setMappings(ruleToSource, sourceToRule)

  return () => clearHighlight()
}, [encoding, setMappings, clearHighlight])
```

**Step 3: Add clickable Hebrew text segments**

In the Mechaber text display in `SourcesView.tsx`, split the Hebrew text into sentence segments (split on `. ` or `׃` or period) and wrap each in a clickable span:

Replace the mechaber Hebrew text rendering:
```tsx
{sourceText.mechaber?.hebrew ? (
  <p className="text-lg leading-relaxed font-serif" dir="rtl">
    {sourceText.mechaber.hebrew}
  </p>
) : (
```

With segmented, clickable rendering:
```tsx
{sourceText.mechaber?.hebrew ? (
  <div className="text-lg leading-relaxed font-serif" dir="rtl">
    {splitIntoSegments(sourceText.mechaber.hebrew).map(
      (segment, idx) => (
        <span
          key={idx}
          className={cn(
            "cursor-pointer rounded px-0.5 transition-colors",
            highlightedSourceSegment === idx
              ? "bg-yellow-300/40 ring-1 ring-yellow-400"
              : "hover:bg-muted/50",
          )}
          onClick={() => setHighlightedSource(idx)}
        >
          {segment}
        </span>
      ),
    )}
  </div>
) : (
```

Add the segment splitter function at the top of SourcesView:
```typescript
/** Split Hebrew text into sentence-level segments for highlighting. */
function splitIntoSegments(text: string): string[] {
  // Split on periods, colons, and Hebrew end-of-pasuk markers
  const segments = text.split(/(?<=[.׃:])\s+/).filter(Boolean)
  return segments.length > 0 ? segments : [text]
}
```

Track segment count for the mapping:
```typescript
const sourceSegmentCount = useMemo(() => {
  if (!sourceText?.mechaber?.hebrew) return 0
  return splitIntoSegments(sourceText.mechaber.hebrew).length
}, [sourceText])
```

**Step 4: Add highlighted lines to CodeEditor**

Modify `dashboard/frontend/src/components/CodeEditor.tsx` to accept a `highlightedLines` prop and an `onLineClick` callback:

Add to the `CodeEditorProps` interface:
```typescript
highlightedLines?: number[]
onLineClick?: (lineIndex: number) => void
```

In the line numbers gutter, add click handler:
```tsx
<div
  key={i}
  className={cn(
    "leading-5 cursor-pointer",
    highlightedLines?.includes(i)
      ? "bg-yellow-400/20 text-yellow-300"
      : "",
  )}
  onClick={() => onLineClick?.(i)}
>
  {i + 1}
</div>
```

In the code content lines, add highlight:
```tsx
<div
  key={i}
  className={cn(
    "hover:bg-slate-800/30",
    highlightedLines?.includes(i)
      ? "bg-yellow-400/10 border-l-2 border-yellow-400"
      : "",
  )}
  onClick={() => onLineClick?.(i)}
>
```

**Step 5: Wire highlighting to encoding panel in SourcesView**

In the encoding panel's CodeEditor usage, compute which lines correspond to the highlighted rule and pass them:

```typescript
// Compute highlighted lines from rule ID
const highlightedCodeLines = useMemo(() => {
  if (!highlightedRuleId || !encoding?.rules) return []
  const ruleIdx = parseInt(highlightedRuleId.replace("rule-", ""), 10)
  if (isNaN(ruleIdx)) return []

  // Find the line range for this rule in the file content
  const lines = selectedFileContent.split("\n")
  const rule = encoding.rules[ruleIdx]
  if (!rule) return []

  // Find lines containing the rule head
  const matchingLines: number[] = []
  lines.forEach((line, lineIdx) => {
    if (line.includes(rule.head)) {
      matchingLines.push(lineIdx)
    }
  })
  return matchingLines
}, [highlightedRuleId, encoding, selectedFileContent])
```

Pass to CodeEditor:
```tsx
<CodeEditor
  value={selectedFileContent}
  language="asp"
  height="400px"
  highlightedLines={highlightedCodeLines}
  onLineClick={(lineIdx) => {
    // Find which rule this line belongs to
    const lines = selectedFileContent.split("\n")
    const line = lines[lineIdx]
    if (!line || !encoding?.rules) return
    const ruleIdx = encoding.rules.findIndex(
      (r) => line.includes(r.head),
    )
    if (ruleIdx >= 0) {
      setHighlightedRule(`rule-${ruleIdx}`)
    }
  }}
/>
```

**Step 6: Verify build**

```bash
cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend
npm run build
```

Expected: Build succeeds. Clicking Hebrew text highlights corresponding encoding lines and vice versa.

**Step 7: Commit**

```bash
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard add dashboard/frontend/src/
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard commit -m "feat(dashboard): add synchronized source↔encoding highlighting"
```

---

## Task 4: PDF and YAML Export

Add PDF and YAML export formats to the frontend export system. The existing JSON + ZIP exports are in `SessionView.tsx` and `CoverageView.tsx`. This adds PDF (formatted report) and YAML (structured data) as new options.

**Files:**
- Create: `dashboard/frontend/src/lib/pdf-export.ts`
- Create: `dashboard/frontend/src/lib/yaml-export.ts`
- Modify: `dashboard/frontend/src/lib/download.ts`
- Modify: `dashboard/frontend/src/views/SessionView.tsx`
- Modify: `dashboard/frontend/src/views/CoverageView.tsx`
- Modify: `dashboard/frontend/src/views/QueryView.tsx`

**Step 1: Create PDF export utility**

Create `dashboard/frontend/src/lib/pdf-export.ts`:

```typescript
/**
 * PDF export using jsPDF.
 *
 * Generates formatted PDF reports for:
 * - Session validation reports (checklist, evidence)
 * - Coverage summary reports
 * - Query results reports
 */

import { jsPDF } from "jspdf"
import autoTable from "jspdf-autotable"

interface SessionExportData {
  id: string
  reference: string
  status: string
  created_at: string
  checklist: Array<{
    id: string
    category: string
    label: string
    description: string
    signed: boolean
    signed_at: string | null
    evidence: string | null
  }>
  notes: string | null
}

interface CoverageExportData {
  progress: {
    total_simanim: number
    encoded_simanim: number
    total_seifim: number
    approved_seifim: number
    in_review_seifim: number
    in_progress_seifim: number
  }
  quality_metrics: {
    test_coverage: number
    avg_tests_per_seif: number
    machloket_per_seif: number
  }
  sections: Array<{
    name: string
    range: string
    progress_pct: number
    siman_count: number
  }>
}

interface QueryExportData {
  pattern: string
  world: string
  results: unknown[]
  count: number
  timestamp: string
}

export function exportSessionPDF(data: SessionExportData): void {
  const doc = new jsPDF()

  // Title
  doc.setFontSize(18)
  doc.text("Validation Report", 14, 20)

  // Reference info
  doc.setFontSize(12)
  doc.text(`Reference: ${data.reference}`, 14, 32)
  doc.text(`Status: ${data.status.toUpperCase()}`, 14, 40)
  doc.text(`Session: ${data.id}`, 14, 48)
  doc.text(`Created: ${new Date(data.created_at).toLocaleString()}`, 14, 56)

  if (data.notes) {
    doc.text(`Notes: ${data.notes}`, 14, 64)
  }

  // Checklist table
  doc.setFontSize(14)
  doc.text("Checklist", 14, 76)

  const categories = ["halachic", "technical", "testing", "quality"]
  const categoryLabels: Record<string, string> = {
    halachic: "Halachic Accuracy",
    technical: "Technical Accuracy",
    testing: "Testing",
    quality: "Quality",
  }

  let yOffset = 82

  for (const cat of categories) {
    const items = data.checklist.filter((c) => c.category === cat)
    if (items.length === 0) continue

    autoTable(doc, {
      startY: yOffset,
      head: [
        [
          { content: categoryLabels[cat] || cat, colSpan: 4, styles: { halign: "left" } },
        ],
        ["ID", "Item", "Status", "Evidence"],
      ],
      body: items.map((item) => [
        item.id,
        item.label,
        item.signed ? `Signed ${item.signed_at ? new Date(item.signed_at).toLocaleDateString() : ""}` : "Pending",
        item.evidence || "-",
      ]),
      theme: "grid",
      styles: { fontSize: 9 },
      headStyles: { fillColor: [51, 65, 85] },
    })

    yOffset = (doc as any).lastAutoTable.finalY + 8
  }

  // Summary
  const signedCount = data.checklist.filter((c) => c.signed).length
  const totalCount = data.checklist.length
  doc.setFontSize(10)
  doc.text(
    `Completion: ${signedCount}/${totalCount} (${Math.round((signedCount / totalCount) * 100)}%)`,
    14,
    yOffset + 4,
  )

  // Footer
  const pageCount = doc.getNumberOfPages()
  for (let i = 1; i <= pageCount; i++) {
    doc.setPage(i)
    doc.setFontSize(8)
    doc.text(
      `Mistaber Validator Dashboard - ${new Date().toISOString()}`,
      14,
      doc.internal.pageSize.height - 10,
    )
    doc.text(
      `Page ${i} of ${pageCount}`,
      doc.internal.pageSize.width - 40,
      doc.internal.pageSize.height - 10,
    )
  }

  doc.save(`validation-report-${data.reference.replace(/[^a-zA-Z0-9]/g, "-")}.pdf`)
}

export function exportCoveragePDF(data: CoverageExportData): void {
  const doc = new jsPDF()

  doc.setFontSize(18)
  doc.text("Coverage Report", 14, 20)

  doc.setFontSize(12)
  doc.text(`Generated: ${new Date().toLocaleString()}`, 14, 30)

  // Overall progress
  doc.setFontSize(14)
  doc.text("Overall Progress", 14, 44)

  autoTable(doc, {
    startY: 50,
    head: [["Metric", "Value"]],
    body: [
      ["Total Simanim", `${data.progress.encoded_simanim}/${data.progress.total_simanim}`],
      ["Approved Seifim", String(data.progress.approved_seifim)],
      ["In Review", String(data.progress.in_review_seifim)],
      ["In Progress", String(data.progress.in_progress_seifim)],
      ["Encoding Rate", `${Math.round((data.progress.encoded_simanim / data.progress.total_simanim) * 100)}%`],
    ],
    theme: "striped",
    headStyles: { fillColor: [51, 65, 85] },
  })

  let y = (doc as any).lastAutoTable.finalY + 12

  // Quality metrics
  doc.setFontSize(14)
  doc.text("Quality Metrics", 14, y)

  autoTable(doc, {
    startY: y + 6,
    head: [["Metric", "Value"]],
    body: [
      ["Test Coverage", `${data.quality_metrics.test_coverage}%`],
      ["Avg Tests/Seif", String(data.quality_metrics.avg_tests_per_seif)],
      ["Machloket/Seif", String(data.quality_metrics.machloket_per_seif)],
    ],
    theme: "striped",
    headStyles: { fillColor: [51, 65, 85] },
  })

  y = (doc as any).lastAutoTable.finalY + 12

  // Section progress
  if (data.sections.length > 0) {
    doc.setFontSize(14)
    doc.text("Section Progress", 14, y)

    autoTable(doc, {
      startY: y + 6,
      head: [["Section", "Range", "Progress", "Simanim"]],
      body: data.sections.map((s) => [
        s.name,
        s.range,
        `${s.progress_pct}%`,
        String(s.siman_count),
      ]),
      theme: "striped",
      headStyles: { fillColor: [51, 65, 85] },
    })
  }

  doc.save(`coverage-report-${new Date().toISOString().slice(0, 10)}.pdf`)
}

export function exportQueryPDF(data: QueryExportData): void {
  const doc = new jsPDF()

  doc.setFontSize(18)
  doc.text("Query Results", 14, 20)

  doc.setFontSize(12)
  doc.text(`Pattern: ${data.pattern}`, 14, 32)
  doc.text(`World: ${data.world}`, 14, 40)
  doc.text(`Results: ${data.count}`, 14, 48)
  doc.text(`Time: ${new Date(data.timestamp).toLocaleString()}`, 14, 56)

  // Results as table if structured
  if (data.results.length > 0 && typeof data.results[0] === "object") {
    const keys = Object.keys(data.results[0] as Record<string, unknown>)

    autoTable(doc, {
      startY: 66,
      head: [keys],
      body: data.results.map((r) =>
        keys.map((k) => String((r as Record<string, unknown>)[k] ?? "")),
      ),
      theme: "grid",
      styles: { fontSize: 9 },
      headStyles: { fillColor: [51, 65, 85] },
    })
  } else {
    doc.setFontSize(10)
    doc.text(JSON.stringify(data.results, null, 2), 14, 66)
  }

  doc.save(`query-results-${new Date().toISOString().slice(0, 10)}.pdf`)
}
```

**Step 2: Create YAML export utility**

Create `dashboard/frontend/src/lib/yaml-export.ts`:

```typescript
/**
 * YAML export using js-yaml.
 *
 * Converts structured data to YAML format for export.
 * Useful for machine-readable exports that are also human-readable.
 */

import yaml from "js-yaml"
import { downloadFile } from "./download"

export function exportAsYAML(data: unknown, filename: string): void {
  const yamlString = yaml.dump(data, {
    indent: 2,
    lineWidth: 120,
    noRefs: true,
    sortKeys: true,
  })
  const blob = new Blob([yamlString], { type: "text/yaml;charset=utf-8" })
  downloadFile(blob, filename.endsWith(".yaml") ? filename : `${filename}.yaml`)
}
```

**Step 3: Update download.ts to support Blob downloads**

Check if `dashboard/frontend/src/lib/download.ts` already has a `downloadFile` function for Blob. If not, add:

```typescript
/** Download a Blob as a file. */
export function downloadFile(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob)
  const a = document.createElement("a")
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  URL.revokeObjectURL(url)
}
```

**Step 4: Add PDF/YAML export buttons to SessionView**

In `dashboard/frontend/src/views/SessionView.tsx`, add import and buttons in the export section:

```typescript
import { exportSessionPDF } from "@/lib/pdf-export"
import { exportAsYAML } from "@/lib/yaml-export"
```

Add buttons alongside existing JSON export:
```tsx
<Button
  variant="outline"
  size="sm"
  onClick={() => {
    if (!session) return
    exportSessionPDF(session)
  }}
>
  Export PDF
</Button>
<Button
  variant="outline"
  size="sm"
  onClick={() => {
    if (!session) return
    exportAsYAML(session, `session-${session.reference}.yaml`)
  }}
>
  Export YAML
</Button>
```

**Step 5: Add PDF/YAML export to CoverageView**

In `dashboard/frontend/src/views/CoverageView.tsx`, add imports and buttons:

```typescript
import { exportCoveragePDF } from "@/lib/pdf-export"
import { exportAsYAML } from "@/lib/yaml-export"
```

Add alongside existing JSON export button:
```tsx
<Button
  variant="outline"
  size="sm"
  onClick={() => {
    const exportData = {
      progress: progress ?? { total_simanim: 0, encoded_simanim: 0, total_seifim: 0, approved_seifim: 0, in_review_seifim: 0, in_progress_seifim: 0 },
      quality_metrics: quality ?? { test_coverage: 0, avg_tests_per_seif: 0, machloket_per_seif: 0 },
      sections: sections ?? [],
    }
    exportCoveragePDF(exportData)
  }}
>
  Export PDF
</Button>
<Button
  variant="outline"
  size="sm"
  onClick={() => {
    exportAsYAML(
      { progress, quality, sections, heatmap, timeline: timeline ?? [] },
      `coverage-${new Date().toISOString().slice(0, 10)}.yaml`,
    )
  }}
>
  Export YAML
</Button>
```

**Step 6: Add PDF/YAML export to QueryView**

In `dashboard/frontend/src/views/QueryView.tsx`, add query results export:

```typescript
import { exportQueryPDF } from "@/lib/pdf-export"
import { exportAsYAML } from "@/lib/yaml-export"
```

Add buttons in the results section:
```tsx
<Button
  variant="outline"
  size="sm"
  onClick={() => {
    if (!queryMutation.data) return
    exportQueryPDF({
      pattern: generatedPattern || rawPattern,
      world: currentWorld,
      results: queryMutation.data.results,
      count: queryMutation.data.count,
      timestamp: new Date().toISOString(),
    })
  }}
>
  PDF
</Button>
<Button
  variant="outline"
  size="sm"
  onClick={() => {
    if (!queryMutation.data) return
    exportAsYAML(
      {
        pattern: generatedPattern || rawPattern,
        world: currentWorld,
        ...queryMutation.data,
        exported_at: new Date().toISOString(),
      },
      `query-results.yaml`,
    )
  }}
>
  YAML
</Button>
```

**Step 7: Verify build**

```bash
cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend
npm run build
```

Expected: Build succeeds with 0 errors.

**Step 8: Commit**

```bash
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard add dashboard/frontend/src/
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard commit -m "feat(dashboard): add PDF and YAML export formats"
```

---

## Task 5: Ontology Browser Enhancements

Enhance the QueryView ontology sidebar with: searchable predicate list, predicate definition inspect panel, sort value browser, and category filtering.

**Files:**
- Create: `dashboard/frontend/src/components/OntologyBrowser.tsx`
- Modify: `dashboard/frontend/src/views/QueryView.tsx`

**Step 1: Create OntologyBrowser component**

Create `dashboard/frontend/src/components/OntologyBrowser.tsx`:

```tsx
/**
 * Enhanced ontology browser for the Query View sidebar.
 *
 * Features:
 * - Searchable predicate list grouped by category
 * - Click [+] to populate query builder
 * - Predicate inspect panel with full definition, signature, makor chain
 * - Sort browser with valid values
 * - Category filter tabs
 */

import { useState, useMemo } from "react"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible"
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip"
import { cn } from "@/lib/utils"
import type { Predicate, Sort } from "@/lib/api"

interface OntologyBrowserProps {
  predicates: Predicate[]
  sorts: Sort[]
  onSelectPredicate: (predicate: Predicate) => void
  selectedPredicate: Predicate | null
}

/** Category display config */
const CATEGORY_CONFIG: Record<
  string,
  { label: string; color: string; description: string }
> = {
  normative: {
    label: "Normative",
    color: "bg-blue-500/10 text-blue-400 border-blue-500/30",
    description: "Legal determinations (issur, heter, sakana)",
  },
  definitional: {
    label: "Definitional",
    color: "bg-green-500/10 text-green-400 border-green-500/30",
    description: "Ontological definitions (food, mixture, contains)",
  },
  world: {
    label: "World",
    color: "bg-purple-500/10 text-purple-400 border-purple-500/30",
    description: "Kripke semantics (holds, asserts, accessible)",
  },
  metadata: {
    label: "Metadata",
    color: "bg-amber-500/10 text-amber-400 border-amber-500/30",
    description: "Provenance (rule, makor, madrega, scope)",
  },
}

export function OntologyBrowser({
  predicates,
  sorts,
  onSelectPredicate,
  selectedPredicate,
}: OntologyBrowserProps) {
  const [search, setSearch] = useState("")
  const [activeTab, setActiveTab] = useState("predicates")
  const [inspectedPredicate, setInspectedPredicate] =
    useState<Predicate | null>(null)
  const [categoryFilter, setCategoryFilter] = useState<string | null>(null)

  // Filter predicates by search and category
  const filteredPredicates = useMemo(() => {
    let filtered = predicates
    if (categoryFilter) {
      filtered = filtered.filter((p) => p.category === categoryFilter)
    }
    if (search.trim()) {
      const q = search.toLowerCase()
      filtered = filtered.filter(
        (p) =>
          p.name.toLowerCase().includes(q) ||
          p.description.toLowerCase().includes(q) ||
          p.signature.some((s) => s.toLowerCase().includes(q)),
      )
    }
    return filtered
  }, [predicates, search, categoryFilter])

  // Group by category
  const grouped = useMemo(() => {
    const groups: Record<string, Predicate[]> = {}
    for (const p of filteredPredicates) {
      if (!groups[p.category]) groups[p.category] = []
      groups[p.category].push(p)
    }
    return groups
  }, [filteredPredicates])

  return (
    <div className="flex flex-col h-full">
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="w-full">
          <TabsTrigger value="predicates" className="flex-1">
            Predicates
          </TabsTrigger>
          <TabsTrigger value="sorts" className="flex-1">
            Sorts
          </TabsTrigger>
        </TabsList>

        <TabsContent value="predicates" className="mt-2 flex-1">
          {/* Search */}
          <Input
            placeholder="Search predicates..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="mb-2"
          />

          {/* Category filter chips */}
          <div className="flex flex-wrap gap-1 mb-2">
            <Badge
              variant={categoryFilter === null ? "default" : "outline"}
              className="cursor-pointer text-xs"
              onClick={() => setCategoryFilter(null)}
            >
              All ({predicates.length})
            </Badge>
            {Object.entries(CATEGORY_CONFIG).map(([key, cfg]) => {
              const count = predicates.filter(
                (p) => p.category === key,
              ).length
              if (count === 0) return null
              return (
                <Badge
                  key={key}
                  variant={categoryFilter === key ? "default" : "outline"}
                  className={cn("cursor-pointer text-xs", cfg.color)}
                  onClick={() =>
                    setCategoryFilter(categoryFilter === key ? null : key)
                  }
                >
                  {cfg.label} ({count})
                </Badge>
              )
            })}
          </div>

          {/* Predicate list */}
          <ScrollArea className="flex-1" style={{ maxHeight: "400px" }}>
            {Object.entries(grouped).map(([category, preds]) => (
              <Collapsible key={category} defaultOpen>
                <CollapsibleTrigger className="flex items-center gap-2 py-1 px-1 w-full text-left text-xs font-semibold text-muted-foreground uppercase tracking-wider hover:text-foreground">
                  {CATEGORY_CONFIG[category]?.label || category}
                  <Badge variant="outline" className="text-xs">
                    {preds.length}
                  </Badge>
                </CollapsibleTrigger>
                <CollapsibleContent>
                  <div className="space-y-0.5 ml-1">
                    {preds.map((pred) => (
                      <div
                        key={pred.name}
                        className={cn(
                          "flex items-center gap-1 py-1 px-2 rounded text-sm cursor-pointer transition-colors group",
                          selectedPredicate?.name === pred.name
                            ? "bg-primary/10 text-primary"
                            : "hover:bg-muted",
                        )}
                      >
                        {/* Add to builder button */}
                        <Tooltip>
                          <TooltipTrigger asChild>
                            <Button
                              variant="ghost"
                              size="sm"
                              className="h-5 w-5 p-0 opacity-0 group-hover:opacity-100"
                              onClick={(e) => {
                                e.stopPropagation()
                                onSelectPredicate(pred)
                              }}
                            >
                              +
                            </Button>
                          </TooltipTrigger>
                          <TooltipContent>
                            Add to query builder
                          </TooltipContent>
                        </Tooltip>

                        {/* Predicate name + arity */}
                        <span
                          className="flex-1 font-mono"
                          onClick={() => setInspectedPredicate(pred)}
                        >
                          {pred.name}
                          <span className="text-muted-foreground">
                            /{pred.arity}
                          </span>
                        </span>

                        {/* CWA indicator */}
                        {pred.cwa && (
                          <Tooltip>
                            <TooltipTrigger>
                              <span className="text-xs text-amber-400">CWA</span>
                            </TooltipTrigger>
                            <TooltipContent>
                              Closed World Assumption
                            </TooltipContent>
                          </Tooltip>
                        )}

                        {/* Inspect button */}
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-5 px-1 text-xs opacity-0 group-hover:opacity-100"
                          onClick={() => setInspectedPredicate(pred)}
                        >
                          inspect
                        </Button>
                      </div>
                    ))}
                  </div>
                </CollapsibleContent>
              </Collapsible>
            ))}
          </ScrollArea>

          {/* Inspect panel */}
          {inspectedPredicate && (
            <div className="mt-3 p-3 border rounded-lg bg-muted/30 space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono font-semibold">
                  {inspectedPredicate.name}/{inspectedPredicate.arity}
                </span>
                <Button
                  variant="ghost"
                  size="sm"
                  className="h-5 text-xs"
                  onClick={() => setInspectedPredicate(null)}
                >
                  Close
                </Button>
              </div>

              <p className="text-sm text-muted-foreground">
                {inspectedPredicate.description}
              </p>

              <div className="text-xs space-y-1">
                <div>
                  <span className="font-medium">Signature: </span>
                  <span className="font-mono">
                    {inspectedPredicate.name}(
                    {inspectedPredicate.signature.join(", ")})
                  </span>
                </div>
                <div>
                  <span className="font-medium">Category: </span>
                  <Badge
                    variant="outline"
                    className={cn(
                      "text-xs",
                      CATEGORY_CONFIG[inspectedPredicate.category]?.color,
                    )}
                  >
                    {inspectedPredicate.category}
                  </Badge>
                </div>
                <div>
                  <span className="font-medium">Assumption: </span>
                  {inspectedPredicate.cwa ? "Closed World (CWA)" : "Open World (OWA)"}
                </div>
                <div className="pt-1">
                  <span className="font-medium">Sort values:</span>
                  <div className="mt-1 flex flex-wrap gap-1">
                    {inspectedPredicate.signature.map((sig) => {
                      const sort = sorts.find((s) => s.name === sig)
                      if (!sort) return null
                      return (
                        <div key={sig} className="text-xs">
                          <span className="text-muted-foreground">
                            {sig}:
                          </span>{" "}
                          {sort.values.join(", ")}
                        </div>
                      )
                    })}
                  </div>
                </div>
              </div>

              <Button
                size="sm"
                className="w-full mt-2"
                onClick={() => onSelectPredicate(inspectedPredicate)}
              >
                Use in Query Builder
              </Button>
            </div>
          )}
        </TabsContent>

        <TabsContent value="sorts" className="mt-2">
          <ScrollArea style={{ maxHeight: "500px" }}>
            <div className="space-y-2">
              {sorts.map((sort) => (
                <div key={sort.name} className="p-2 border rounded">
                  <div className="font-mono font-semibold text-sm">
                    {sort.name}
                  </div>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {sort.values.map((v) => (
                      <Badge key={v} variant="outline" className="text-xs">
                        {v}
                      </Badge>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </ScrollArea>
        </TabsContent>
      </Tabs>
    </div>
  )
}
```

**Step 2: Replace inline ontology sidebar in QueryView**

In `dashboard/frontend/src/views/QueryView.tsx`, find the existing ontology sidebar section and replace it with the `OntologyBrowser` component:

```tsx
import { OntologyBrowser } from "@/components/OntologyBrowser"

// Replace the existing sidebar content (the section with predicate list)
// with:
<OntologyBrowser
  predicates={predicatesData?.predicates ?? []}
  sorts={predicatesData?.sorts ?? []}
  onSelectPredicate={handleSelectPredicate}
  selectedPredicate={selectedPredicate}
/>
```

Where `handleSelectPredicate` is the existing function that populates the builder when a predicate is selected.

**Step 3: Verify build**

```bash
cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend
npm run build
```

**Step 4: Commit**

```bash
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard add dashboard/frontend/src/
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard commit -m "feat(dashboard): add enhanced ontology browser with search and inspect"
```

---

## Task 6: SSE Live Progress for Test Execution

Add Server-Sent Events endpoint for streaming test execution progress. When the user runs the full test suite, they see real-time progress updates (test-by-test) instead of waiting for the entire suite to finish.

**Files:**
- Create: `dashboard/api/routes/sse.py`
- Modify: `dashboard/api/main.py`
- Create: `dashboard/frontend/src/hooks/useSSE.ts`
- Modify: `dashboard/frontend/src/views/TestsView.tsx`

**Step 1: Create SSE endpoint**

Create `dashboard/api/routes/sse.py`:

```python
"""Server-Sent Events endpoints for live progress streaming.

Provides SSE streams for:
- Test suite execution progress (test-by-test updates)
"""

import json
import logging
import asyncio
from typing import Optional

from fastapi import APIRouter
from fastapi.responses import StreamingResponse

from dashboard.api.routes.engine import get_engine
from dashboard.api.services.test_service import TestService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sse", tags=["sse"])

# Service
_test_service: Optional[TestService] = None


def _get_test_service() -> TestService:
    """Get or create test service."""
    global _test_service
    if _test_service is None:
        engine = get_engine()
        _test_service = TestService(engine._engine)
    return _test_service


def _format_sse(event: str, data: dict) -> str:
    """Format a dict as an SSE message."""
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


async def _stream_test_execution(reference: Optional[str] = None):
    """Generator that streams test execution progress via SSE.

    Yields SSE events:
    - test:start — suite is starting, includes total count
    - test:progress — a single test completed, includes result + running counts
    - test:complete — all tests finished, includes final summary
    - test:error — an error occurred
    """
    try:
        service = _get_test_service()
        tests = service.discover_tests(reference)
        total = len(tests)

        # Start event
        yield _format_sse("test:start", {
            "total": total,
            "reference": reference,
        })

        passed = 0
        failed = 0
        skipped = 0
        results = []

        for idx, test in enumerate(tests):
            # Run single test (blocking in thread pool would be ideal,
            # but for SSE this runs inline and yields after each)
            result = service.run_test(test)
            results.append(result)

            if result["passed"]:
                passed += 1
            else:
                failed += 1

            # Progress event
            yield _format_sse("test:progress", {
                "index": idx,
                "total": total,
                "test_id": test["id"],
                "test_name": test["name"],
                "category": test.get("category", "positive"),
                "passed": result["passed"],
                "diagnosis": result.get("diagnosis"),
                "running_passed": passed,
                "running_failed": failed,
                "running_skipped": skipped,
                "progress_pct": round(((idx + 1) / total) * 100, 1),
            })

            # Small yield to allow SSE flush
            await asyncio.sleep(0.01)

        # Complete event
        pass_rate = round((passed / total * 100), 1) if total > 0 else 0
        yield _format_sse("test:complete", {
            "total": total,
            "passed": passed,
            "failed": failed,
            "skipped": skipped,
            "pass_rate": pass_rate,
            "results": results,
        })

    except Exception as e:
        logger.exception(f"SSE test execution error: {e}")
        yield _format_sse("test:error", {"error": str(e)})


@router.get("/tests/run")
async def stream_test_execution(reference: Optional[str] = None):
    """Stream test execution progress via SSE.

    Returns a text/event-stream response with real-time test results.
    """
    return StreamingResponse(
        _stream_test_execution(reference),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
```

**Step 2: Register SSE routes in main.py**

Modify `dashboard/api/main.py`:

```python
from dashboard.api.routes import engine, artifacts, sessions, coverage, export, sse

app.include_router(sse.router)
```

**Step 3: Create useSSE hook**

Create `dashboard/frontend/src/hooks/useSSE.ts`:

```typescript
/**
 * SSE (Server-Sent Events) hook for live streaming from the backend.
 *
 * Creates an EventSource connection and dispatches typed events
 * to callback handlers. Automatically handles reconnection and cleanup.
 */

import { useCallback, useRef, useState } from "react"

interface SSEOptions<TEvents extends Record<string, unknown>> {
  /** URL to connect to */
  url: string
  /** Event handlers keyed by event name */
  handlers: {
    [K in keyof TEvents]?: (data: TEvents[K]) => void
  }
  /** Called when connection opens */
  onOpen?: () => void
  /** Called on error */
  onError?: (error: Event) => void
}

interface SSEState {
  isConnected: boolean
  isStreaming: boolean
  error: string | null
}

/**
 * Hook for consuming Server-Sent Events.
 *
 * Returns a `start()` function to begin streaming and a `stop()` to abort.
 */
export function useSSE<TEvents extends Record<string, unknown>>(
  options: SSEOptions<TEvents>,
) {
  const [state, setState] = useState<SSEState>({
    isConnected: false,
    isStreaming: false,
    error: null,
  })
  const sourceRef = useRef<EventSource | null>(null)

  const stop = useCallback(() => {
    if (sourceRef.current) {
      sourceRef.current.close()
      sourceRef.current = null
    }
    setState({ isConnected: false, isStreaming: false, error: null })
  }, [])

  const start = useCallback(() => {
    // Close any existing connection
    if (sourceRef.current) {
      sourceRef.current.close()
    }

    setState({ isConnected: false, isStreaming: true, error: null })

    const source = new EventSource(options.url)
    sourceRef.current = source

    source.onopen = () => {
      setState((s) => ({ ...s, isConnected: true }))
      options.onOpen?.()
    }

    source.onerror = (event) => {
      // EventSource automatically reconnects on errors, but if
      // readyState is CLOSED, the stream has ended
      if (source.readyState === EventSource.CLOSED) {
        setState({
          isConnected: false,
          isStreaming: false,
          error: "Connection closed",
        })
      }
      options.onError?.(event)
    }

    // Register typed event handlers
    for (const [eventName, handler] of Object.entries(options.handlers)) {
      if (handler) {
        source.addEventListener(eventName, (event: MessageEvent) => {
          try {
            const data = JSON.parse(event.data)
            ;(handler as (data: unknown) => void)(data)
          } catch (e) {
            console.error(`Failed to parse SSE event ${eventName}:`, e)
          }
        })
      }
    }

    return source
  }, [options])

  return { ...state, start, stop }
}
```

**Step 4: Wire SSE into TestsView**

Modify `dashboard/frontend/src/views/TestsView.tsx` to use SSE for live progress:

Add state for streaming progress:
```typescript
import { useSSE } from "@/hooks/useSSE"

// Inside TestsView component:
const [streamProgress, setStreamProgress] = useState<{
  index: number
  total: number
  running_passed: number
  running_failed: number
  running_skipped: number
  progress_pct: number
  latest_test: string
  latest_passed: boolean
} | null>(null)

const [streamResults, setStreamResults] = useState<TestSuiteResponse | null>(null)

const apiBase = import.meta.env.VITE_API_BASE || "http://localhost:8080/api"

const { isStreaming, start: startSSE, stop: stopSSE } = useSSE({
  url: `${apiBase}/sse/tests/run`,
  handlers: {
    "test:start": (data: { total: number }) => {
      setStreamProgress({
        index: 0,
        total: data.total,
        running_passed: 0,
        running_failed: 0,
        running_skipped: 0,
        progress_pct: 0,
        latest_test: "",
        latest_passed: true,
      })
      setStreamResults(null)
    },
    "test:progress": (data: any) => {
      setStreamProgress({
        index: data.index + 1,
        total: data.total,
        running_passed: data.running_passed,
        running_failed: data.running_failed,
        running_skipped: data.running_skipped,
        progress_pct: data.progress_pct,
        latest_test: data.test_name,
        latest_passed: data.passed,
      })
    },
    "test:complete": (data: any) => {
      setStreamResults({
        total: data.total,
        passed: data.passed,
        failed: data.failed,
        skipped: data.skipped,
        pass_rate: data.pass_rate,
        results: data.results,
      })
      setStreamProgress(null)
    },
    "test:error": (data: { error: string }) => {
      console.error("SSE test error:", data.error)
      setStreamProgress(null)
    },
  },
})
```

Replace the "Run All" button handler to use SSE:
```tsx
<Button
  onClick={() => {
    if (isStreaming) {
      stopSSE()
      setStreamProgress(null)
    } else {
      startSSE()
    }
  }}
  disabled={false}
  variant={isStreaming ? "destructive" : "default"}
>
  {isStreaming ? "Stop" : "Run All"}
</Button>
```

Add live progress bar when streaming:
```tsx
{streamProgress && (
  <div className="space-y-2 p-3 border rounded-lg bg-muted/30">
    <div className="flex items-center justify-between text-sm">
      <span>
        Running test {streamProgress.index}/{streamProgress.total}
      </span>
      <span>{streamProgress.progress_pct}%</span>
    </div>
    <Progress value={streamProgress.progress_pct} />
    <div className="flex gap-3 text-xs text-muted-foreground">
      <span className="text-green-500">
        Passed: {streamProgress.running_passed}
      </span>
      <span className="text-red-500">
        Failed: {streamProgress.running_failed}
      </span>
      {streamProgress.latest_test && (
        <span>
          Latest:{" "}
          <span
            className={
              streamProgress.latest_passed
                ? "text-green-500"
                : "text-red-500"
            }
          >
            {streamProgress.latest_test}
          </span>
        </span>
      )}
    </div>
  </div>
)}
```

Use `streamResults` alongside `runTestsMutation.data`:
```typescript
// Combine SSE results with mutation results
const testSuiteResults = streamResults ?? runTestsMutation.data ?? null
```

Then use `testSuiteResults` instead of `runTestsMutation.data` throughout the component.

**Step 5: Verify build**

```bash
cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend
npm run build
```

**Step 6: Commit**

```bash
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard add dashboard/
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard commit -m "feat(dashboard): add SSE live test execution with real-time progress"
```

---

## Task 7: Test Regression Tracking

Add regression tracking: persist test results to disk, compare current results against baseline, show regressions.

**Files:**
- Create: `dashboard/api/services/regression_service.py`
- Modify: `dashboard/api/routes/sse.py`
- Modify: `dashboard/api/services/test_service.py`
- Modify: `dashboard/frontend/src/views/TestsView.tsx`
- Modify: `dashboard/frontend/src/lib/api.ts`

**Step 1: Create regression service**

Create `dashboard/api/services/regression_service.py`:

```python
"""Regression tracking service.

Persists test results to JSON files on disk and provides comparison
between current results and previous baselines.

Storage layout:
  .mistaber-dashboard/
    regression/
      baselines/
        {reference}.json        # Latest known-good baseline
      history/
        {reference}/
          {ISO-timestamp}.json  # Historical run results
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class RegressionService:
    """Service for tracking test regressions over time."""

    def __init__(self, data_dir: Optional[Path] = None):
        self._data_dir = data_dir or Path.cwd() / ".mistaber-dashboard" / "regression"
        self._baselines_dir = self._data_dir / "baselines"
        self._history_dir = self._data_dir / "history"
        self._baselines_dir.mkdir(parents=True, exist_ok=True)
        self._history_dir.mkdir(parents=True, exist_ok=True)

    def save_results(
        self,
        reference: str,
        results: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Save test results to history.

        Args:
            reference: Encoding reference (e.g., "yd_87_3")
            results: Test suite results dict

        Returns:
            Saved result metadata
        """
        safe_ref = self._safe_name(reference)
        ref_dir = self._history_dir / safe_ref
        ref_dir.mkdir(parents=True, exist_ok=True)

        timestamp = datetime.utcnow().isoformat()
        filename = f"{timestamp.replace(':', '-')}.json"

        record = {
            "reference": reference,
            "timestamp": timestamp,
            "results": results,
        }

        filepath = ref_dir / filename
        filepath.write_text(json.dumps(record, indent=2))
        logger.info(f"Saved test results to {filepath}")

        return {"path": str(filepath), "timestamp": timestamp}

    def save_baseline(
        self,
        reference: str,
        results: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Save results as the known-good baseline.

        Args:
            reference: Encoding reference
            results: Test suite results to use as baseline

        Returns:
            Baseline metadata
        """
        safe_ref = self._safe_name(reference)
        filepath = self._baselines_dir / f"{safe_ref}.json"

        record = {
            "reference": reference,
            "timestamp": datetime.utcnow().isoformat(),
            "results": results,
        }

        filepath.write_text(json.dumps(record, indent=2))
        logger.info(f"Saved baseline to {filepath}")

        return {"path": str(filepath), "timestamp": record["timestamp"]}

    def get_baseline(self, reference: str) -> Optional[Dict[str, Any]]:
        """Get the baseline for a reference."""
        safe_ref = self._safe_name(reference)
        filepath = self._baselines_dir / f"{safe_ref}.json"

        if not filepath.exists():
            return None

        return json.loads(filepath.read_text())

    def get_history(
        self,
        reference: str,
        limit: int = 20,
    ) -> List[Dict[str, Any]]:
        """Get historical test results for a reference.

        Args:
            reference: Encoding reference
            limit: Max results to return (most recent first)

        Returns:
            List of historical result records
        """
        safe_ref = self._safe_name(reference)
        ref_dir = self._history_dir / safe_ref

        if not ref_dir.exists():
            return []

        files = sorted(ref_dir.glob("*.json"), reverse=True)[:limit]
        history = []
        for f in files:
            try:
                history.append(json.loads(f.read_text()))
            except Exception as e:
                logger.warning(f"Failed to read history file {f}: {e}")

        return history

    def compare_with_baseline(
        self,
        reference: str,
        current_results: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Compare current results with baseline.

        Returns:
            Dict with regression analysis:
            - has_regressions: bool
            - new_failures: list of test IDs that were passing but now fail
            - new_passes: list of test IDs that were failing but now pass
            - unchanged: list of test IDs with same status
            - baseline_pass_rate: float
            - current_pass_rate: float
        """
        baseline = self.get_baseline(reference)

        if not baseline:
            return {
                "has_baseline": False,
                "has_regressions": False,
                "new_failures": [],
                "new_passes": [],
                "unchanged": [],
                "baseline_pass_rate": None,
                "current_pass_rate": current_results.get("pass_rate", 0),
                "message": "No baseline exists. Save current results as baseline.",
            }

        # Build maps: test_id -> passed
        baseline_map: Dict[str, bool] = {}
        for r in baseline.get("results", {}).get("results", []):
            baseline_map[r["test_id"]] = r["passed"]

        current_map: Dict[str, bool] = {}
        for r in current_results.get("results", []):
            current_map[r["test_id"]] = r["passed"]

        new_failures = []
        new_passes = []
        unchanged = []

        for test_id in set(list(baseline_map.keys()) + list(current_map.keys())):
            was_passing = baseline_map.get(test_id)
            now_passing = current_map.get(test_id)

            if was_passing is None or now_passing is None:
                continue  # Test added or removed

            if was_passing and not now_passing:
                new_failures.append(test_id)
            elif not was_passing and now_passing:
                new_passes.append(test_id)
            else:
                unchanged.append(test_id)

        return {
            "has_baseline": True,
            "has_regressions": len(new_failures) > 0,
            "new_failures": new_failures,
            "new_passes": new_passes,
            "unchanged": unchanged,
            "baseline_pass_rate": baseline.get("results", {}).get("pass_rate", 0),
            "current_pass_rate": current_results.get("pass_rate", 0),
            "baseline_timestamp": baseline.get("timestamp"),
        }

    @staticmethod
    def _safe_name(reference: str) -> str:
        """Convert reference to filesystem-safe name."""
        return reference.replace(" ", "_").replace(":", "_").replace("/", "_")
```

**Step 2: Add regression endpoints**

Add to `dashboard/api/routes/sse.py` or create a new `dashboard/api/routes/regression.py`:

```python
"""Regression tracking API routes."""

from typing import Optional

from fastapi import APIRouter, HTTPException

from dashboard.api.services.regression_service import RegressionService

router = APIRouter(prefix="/api/regression", tags=["regression"])

_regression_service: Optional[RegressionService] = None


def _get_regression_service() -> RegressionService:
    global _regression_service
    if _regression_service is None:
        _regression_service = RegressionService()
    return _regression_service


@router.post("/save")
async def save_results(reference: str, results: dict):
    """Save test results to history."""
    service = _get_regression_service()
    return service.save_results(reference, results)


@router.post("/baseline")
async def save_baseline(reference: str, results: dict):
    """Save current results as baseline."""
    service = _get_regression_service()
    return service.save_baseline(reference, results)


@router.get("/baseline/{reference}")
async def get_baseline(reference: str):
    """Get baseline for reference."""
    service = _get_regression_service()
    baseline = service.get_baseline(reference)
    if not baseline:
        raise HTTPException(status_code=404, detail="No baseline found")
    return baseline


@router.get("/history/{reference}")
async def get_history(reference: str, limit: int = 20):
    """Get test history for reference."""
    service = _get_regression_service()
    return service.get_history(reference, limit)


@router.post("/compare")
async def compare_with_baseline(reference: str, results: dict):
    """Compare results with baseline."""
    service = _get_regression_service()
    return service.compare_with_baseline(reference, results)
```

Register in main.py:
```python
from dashboard.api.routes import regression
app.include_router(regression.router)
```

**Step 3: Add regression types and API methods to frontend**

Add to `dashboard/frontend/src/lib/api.ts`:

```typescript
// Regression types
export interface RegressionComparison {
  has_baseline: boolean
  has_regressions: boolean
  new_failures: string[]
  new_passes: string[]
  unchanged: string[]
  baseline_pass_rate: number | null
  current_pass_rate: number
  baseline_timestamp?: string
  message?: string
}

// Add to api object:
async saveTestBaseline(reference: string, results: TestSuiteResponse): Promise<void> {
  await fetch(`${API_BASE}/regression/baseline?reference=${encodeURIComponent(reference)}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(results),
  })
},

async compareWithBaseline(reference: string, results: TestSuiteResponse): Promise<RegressionComparison> {
  const res = await fetch(`${API_BASE}/regression/compare?reference=${encodeURIComponent(reference)}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(results),
  })
  return handleResponse<RegressionComparison>(res)
},

async getTestHistory(reference: string, limit?: number): Promise<unknown[]> {
  const url = limit
    ? `${API_BASE}/regression/history/${encodeURIComponent(reference)}?limit=${limit}`
    : `${API_BASE}/regression/history/${encodeURIComponent(reference)}`
  const res = await fetch(url)
  return handleResponse<unknown[]>(res)
},
```

**Step 4: Add regression UI to TestsView**

Add regression comparison display after test results:

```tsx
// State
const [regression, setRegression] = useState<RegressionComparison | null>(null)

// After tests complete (in SSE complete handler or mutation onSuccess):
const compareRegression = async (results: TestSuiteResponse) => {
  try {
    const comparison = await api.compareWithBaseline(currentReference, results)
    setRegression(comparison)
    // Also save to history
    await api.saveTestBaseline(currentReference, results) // only if user clicks "Save as Baseline"
  } catch {
    // No baseline yet, that's fine
  }
}

// Regression panel UI:
{regression && (
  <Card className={regression.has_regressions ? "border-red-500" : "border-green-500"}>
    <CardHeader>
      <CardTitle className="flex items-center gap-2">
        Regression Analysis
        {regression.has_regressions ? (
          <Badge className="bg-red-600">Regressions Detected</Badge>
        ) : regression.has_baseline ? (
          <Badge className="bg-green-600">No Regressions</Badge>
        ) : (
          <Badge variant="outline">No Baseline</Badge>
        )}
      </CardTitle>
    </CardHeader>
    <CardContent className="space-y-3">
      {regression.has_baseline ? (
        <>
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-muted-foreground">Baseline: </span>
              <span className="font-medium">{regression.baseline_pass_rate}%</span>
            </div>
            <div>
              <span className="text-muted-foreground">Current: </span>
              <span className="font-medium">{regression.current_pass_rate}%</span>
            </div>
          </div>

          {regression.new_failures.length > 0 && (
            <div className="p-2 bg-red-500/10 rounded">
              <div className="text-sm font-medium text-red-500 mb-1">
                New Failures ({regression.new_failures.length})
              </div>
              {regression.new_failures.map((id) => (
                <div key={id} className="text-xs font-mono text-red-400">
                  {id}
                </div>
              ))}
            </div>
          )}

          {regression.new_passes.length > 0 && (
            <div className="p-2 bg-green-500/10 rounded">
              <div className="text-sm font-medium text-green-500 mb-1">
                Newly Passing ({regression.new_passes.length})
              </div>
              {regression.new_passes.map((id) => (
                <div key={id} className="text-xs font-mono text-green-400">
                  {id}
                </div>
              ))}
            </div>
          )}
        </>
      ) : (
        <div className="text-sm text-muted-foreground">
          {regression.message}
          <Button
            size="sm"
            className="ml-2"
            onClick={() => {
              if (testSuiteResults) {
                api.saveTestBaseline(currentReference, testSuiteResults)
              }
            }}
          >
            Save as Baseline
          </Button>
        </div>
      )}
    </CardContent>
  </Card>
)}
```

**Step 5: Verify build**

```bash
cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend
npm run build
```

**Step 6: Commit**

```bash
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard add dashboard/
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard commit -m "feat(dashboard): add test regression tracking with baseline comparison"
```

---

## Task 8: World Comparison Diff View

Enhance the Worlds View comparison tool to show a proper diff: side-by-side results with highlighted differences, summary statistics, and machloket linkage.

**Files:**
- Create: `dashboard/frontend/src/components/WorldDiff.tsx`
- Modify: `dashboard/frontend/src/views/WorldsView.tsx`
- Create: `dashboard/api/routes/diff.py` (backend diff computation)

**Step 1: Create backend diff endpoint**

Create `dashboard/api/routes/diff.py`:

```python
"""World comparison diff endpoint.

Computes semantic diff between two worlds: atoms that hold in one but not
the other, shared atoms, and machloket annotations.
"""

import logging
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from dashboard.api.routes.engine import get_engine

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/diff", tags=["diff"])


class WorldDiffRequest(BaseModel):
    """Request body for world diff."""
    world_a: str
    world_b: str
    pattern: str = "holds(X, W)"


class AtomDiff(BaseModel):
    """Diff result for a single atom."""
    atom: str
    in_a: bool
    in_b: bool
    status: str  # "only_a", "only_b", "both"


class WorldDiffResponse(BaseModel):
    """Full diff between two worlds."""
    world_a: str
    world_b: str
    pattern: str
    only_in_a: list[str]
    only_in_b: list[str]
    shared: list[str]
    total_a: int
    total_b: int
    shared_count: int
    similarity_pct: float
    machloket_related: list[str]


@router.post("/worlds", response_model=WorldDiffResponse)
async def diff_worlds(request: WorldDiffRequest):
    """Compute diff between two worlds.

    Queries both worlds with the given pattern and computes set differences.
    Also identifies machloket-related atoms.
    """
    try:
        engine = get_engine()

        # Query each world
        results_a = engine.query(request.pattern, request.world_a)
        results_b = engine.query(request.pattern, request.world_b)

        # Convert to atom strings for comparison
        def result_to_atom(r):
            if isinstance(r, dict):
                vals = [str(v) for v in r.values()]
                return ", ".join(vals)
            return str(r)

        atoms_a = set(result_to_atom(r) for r in results_a)
        atoms_b = set(result_to_atom(r) for r in results_b)

        only_a = sorted(atoms_a - atoms_b)
        only_b = sorted(atoms_b - atoms_a)
        shared = sorted(atoms_a & atoms_b)

        # Calculate similarity
        total_unique = len(atoms_a | atoms_b)
        similarity = (len(shared) / total_unique * 100) if total_unique > 0 else 100.0

        # Find machloket-related atoms
        machloket_related = []
        try:
            machloket_results = engine.query(
                f"machloket(T, {request.world_a}, {request.world_b}, E)"
            )
            machloket_related = [result_to_atom(r) for r in machloket_results]
        except Exception:
            pass

        return WorldDiffResponse(
            world_a=request.world_a,
            world_b=request.world_b,
            pattern=request.pattern,
            only_in_a=only_a,
            only_in_b=only_b,
            shared=shared,
            total_a=len(atoms_a),
            total_b=len(atoms_b),
            shared_count=len(shared),
            similarity_pct=round(similarity, 1),
            machloket_related=machloket_related,
        )

    except Exception as e:
        logger.exception(f"World diff failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))
```

Register in main.py:
```python
from dashboard.api.routes import diff
app.include_router(diff.router)
```

**Step 2: Create WorldDiff component**

Create `dashboard/frontend/src/components/WorldDiff.tsx`:

```tsx
/**
 * World comparison diff view.
 *
 * Shows side-by-side comparison of atoms that hold in two worlds,
 * with highlighted differences, summary stats, and machloket markers.
 */

import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { ScrollArea } from "@/components/ui/scroll-area"
import { cn } from "@/lib/utils"

interface WorldDiffData {
  world_a: string
  world_b: string
  only_in_a: string[]
  only_in_b: string[]
  shared: string[]
  total_a: number
  total_b: number
  shared_count: number
  similarity_pct: number
  machloket_related: string[]
}

interface WorldDiffProps {
  data: WorldDiffData
  worldNames?: Record<string, string>
}

export function WorldDiff({ data, worldNames = {} }: WorldDiffProps) {
  const nameA = worldNames[data.world_a] || data.world_a
  const nameB = worldNames[data.world_b] || data.world_b

  return (
    <div className="space-y-4">
      {/* Summary Stats */}
      <div className="grid grid-cols-3 gap-3">
        <div className="p-3 border rounded-lg text-center">
          <div className="text-2xl font-bold">{data.total_a}</div>
          <div className="text-xs text-muted-foreground">{nameA} atoms</div>
        </div>
        <div className="p-3 border rounded-lg text-center">
          <div className="text-2xl font-bold">{data.shared_count}</div>
          <div className="text-xs text-muted-foreground">Shared</div>
        </div>
        <div className="p-3 border rounded-lg text-center">
          <div className="text-2xl font-bold">{data.total_b}</div>
          <div className="text-xs text-muted-foreground">{nameB} atoms</div>
        </div>
      </div>

      {/* Similarity bar */}
      <div className="space-y-1">
        <div className="flex justify-between text-sm">
          <span>Similarity</span>
          <span className="font-medium">{data.similarity_pct}%</span>
        </div>
        <Progress value={data.similarity_pct} />
      </div>

      {/* Machloket markers */}
      {data.machloket_related.length > 0 && (
        <div className="p-3 border rounded-lg bg-amber-500/5">
          <div className="text-sm font-medium mb-1 flex items-center gap-2">
            Machloket
            <Badge variant="outline" className="text-amber-500 border-amber-500/30">
              {data.machloket_related.length} disputes
            </Badge>
          </div>
          <div className="space-y-0.5">
            {data.machloket_related.map((m, i) => (
              <div key={i} className="text-xs font-mono text-amber-400">
                {m}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Side-by-side diff */}
      <div className="grid grid-cols-2 gap-2">
        {/* Only in A */}
        <div>
          <div className="text-sm font-medium mb-1 flex items-center gap-2">
            Only in {nameA}
            <Badge variant="outline" className="text-red-400 border-red-500/30">
              {data.only_in_a.length}
            </Badge>
          </div>
          <ScrollArea className="h-[200px] border rounded-lg">
            <div className="p-2 space-y-0.5">
              {data.only_in_a.map((atom, i) => (
                <div
                  key={i}
                  className={cn(
                    "text-xs font-mono px-2 py-0.5 rounded",
                    "bg-red-500/10 text-red-300",
                    data.machloket_related.some((m) =>
                      atom.includes(m),
                    ) && "ring-1 ring-amber-400/50",
                  )}
                >
                  {atom}
                </div>
              ))}
              {data.only_in_a.length === 0 && (
                <div className="text-xs text-muted-foreground text-center py-4">
                  No unique atoms
                </div>
              )}
            </div>
          </ScrollArea>
        </div>

        {/* Only in B */}
        <div>
          <div className="text-sm font-medium mb-1 flex items-center gap-2">
            Only in {nameB}
            <Badge variant="outline" className="text-blue-400 border-blue-500/30">
              {data.only_in_b.length}
            </Badge>
          </div>
          <ScrollArea className="h-[200px] border rounded-lg">
            <div className="p-2 space-y-0.5">
              {data.only_in_b.map((atom, i) => (
                <div
                  key={i}
                  className={cn(
                    "text-xs font-mono px-2 py-0.5 rounded",
                    "bg-blue-500/10 text-blue-300",
                    data.machloket_related.some((m) =>
                      atom.includes(m),
                    ) && "ring-1 ring-amber-400/50",
                  )}
                >
                  {atom}
                </div>
              ))}
              {data.only_in_b.length === 0 && (
                <div className="text-xs text-muted-foreground text-center py-4">
                  No unique atoms
                </div>
              )}
            </div>
          </ScrollArea>
        </div>
      </div>

      {/* Shared atoms (collapsible) */}
      <details className="border rounded-lg">
        <summary className="p-2 text-sm cursor-pointer hover:bg-muted">
          Shared atoms ({data.shared_count})
        </summary>
        <ScrollArea className="h-[150px]">
          <div className="p-2 space-y-0.5">
            {data.shared.map((atom, i) => (
              <div
                key={i}
                className="text-xs font-mono px-2 py-0.5 text-muted-foreground"
              >
                {atom}
              </div>
            ))}
          </div>
        </ScrollArea>
      </details>
    </div>
  )
}
```

**Step 3: Add diff API to frontend and integrate into WorldsView**

Add to `dashboard/frontend/src/lib/api.ts`:

```typescript
export interface WorldDiffResponse {
  world_a: string
  world_b: string
  only_in_a: string[]
  only_in_b: string[]
  shared: string[]
  total_a: number
  total_b: number
  shared_count: number
  similarity_pct: number
  machloket_related: string[]
}

// Add to api object:
async diffWorlds(worldA: string, worldB: string, pattern?: string): Promise<WorldDiffResponse> {
  const res = await fetch(`${API_BASE}/diff/worlds`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      world_a: worldA,
      world_b: worldB,
      pattern: pattern || "holds(X, W)",
    }),
  })
  return handleResponse<WorldDiffResponse>(res)
},
```

In `WorldsView.tsx`, replace the existing simple comparison display with the `WorldDiff` component:

```tsx
import { WorldDiff } from "@/components/WorldDiff"

// Replace the compare mutation and results with:
const diffMutation = useMutation({
  mutationFn: ({ worldA, worldB }: { worldA: string; worldB: string }) =>
    api.diffWorlds(worldA, worldB),
})

// In the Compare tab:
<Button
  onClick={() => {
    if (compareWorldA && compareWorldB) {
      diffMutation.mutate({ worldA: compareWorldA, worldB: compareWorldB })
    }
  }}
  disabled={!compareWorldA || !compareWorldB || compareWorldA === compareWorldB || diffMutation.isPending}
>
  {diffMutation.isPending ? "Comparing..." : "Compare"}
</Button>

{diffMutation.data && (
  <WorldDiff
    data={diffMutation.data}
    worldNames={WORLD_NAMES}
  />
)}
```

**Step 4: Verify build**

```bash
cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend
npm run build
```

**Step 5: Commit**

```bash
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard add dashboard/
git -C /home/dev/prj/hsrs/.worktrees/validator-dashboard commit -m "feat(dashboard): add world comparison diff with machloket markers"
```

---

## Summary

| Task | Feature | New Files | Modified Files | Commit |
|------|---------|-----------|----------------|--------|
| 1 | Dependencies | 0 | 2 (package.json, lock) | `chore: add dependencies` |
| 2 | Resizable Panels | 1 (ResizableLayout) | 2 (AppShell, store) | `feat: resizable panels` |
| 3 | Synchronized Highlighting | 1 (highlightStore) | 2 (SourcesView, CodeEditor) | `feat: sync highlighting` |
| 4 | PDF/YAML Export | 2 (pdf-export, yaml-export) | 4 (download, Session, Coverage, Query) | `feat: PDF/YAML export` |
| 5 | Ontology Browser | 1 (OntologyBrowser) | 1 (QueryView) | `feat: ontology browser` |
| 6 | SSE Live Progress | 2 (sse.py, useSSE) | 2 (main.py, TestsView) | `feat: SSE progress` |
| 7 | Regression Tracking | 2 (regression_service, regression routes) | 3 (api.ts, TestsView, main.py) | `feat: regression tracking` |
| 8 | World Diff | 2 (diff.py, WorldDiff) | 3 (api.ts, WorldsView, main.py) | `feat: world diff` |

**Total: 11 new files, ~18 modified files, 8 commits**

---

*Plan created 2026-01-26*
