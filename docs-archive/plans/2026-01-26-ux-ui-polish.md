# UX/UI Polish Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Transform the Mistaber Validator Dashboard from a functional prototype into a pixel-perfect, scientific-grade academic tool with modern hi-tech aesthetics optimized for daily validator workflow.

**Architecture:** Systematic bottom-up polish starting with design tokens (CSS variables, color system), then layout shell (header, sidebar, status bar), then each view individually. All changes are CSS/JSX — no backend changes needed. Every modification uses the existing shadcn/ui component system and Tailwind classes.

**Tech Stack:** React 18, TypeScript, Tailwind CSS v4, shadcn/ui, Lucide React icons, OKLCH color space

---

### Task 1: Design Token System — Semantic Status Colors & Typography Scale

**Files:**
- Modify: `dashboard/frontend/src/index.css`

**Context:** Currently, status colors (green-500, red-500, yellow-500, blue-500) are hardcoded across views. We need semantic CSS variables so colors are centralized and theme-aware. We also need a tighter typography scale for the scientific/academic feel.

**Step 1: Add semantic status color variables to index.css**

Add these CSS custom properties inside the `:root` block (after the existing chart variables), and their dark-mode counterparts inside `.dark`:

```css
/* Add at end of :root block, after --sidebar-ring */
  --status-success: oklch(0.55 0.18 145);
  --status-success-soft: oklch(0.55 0.18 145 / 10%);
  --status-success-muted: oklch(0.55 0.18 145 / 50%);
  --status-error: oklch(0.55 0.22 25);
  --status-error-soft: oklch(0.55 0.22 25 / 10%);
  --status-error-muted: oklch(0.55 0.22 25 / 50%);
  --status-warning: oklch(0.75 0.15 85);
  --status-warning-soft: oklch(0.75 0.15 85 / 10%);
  --status-warning-muted: oklch(0.75 0.15 85 / 50%);
  --status-info: oklch(0.55 0.15 250);
  --status-info-soft: oklch(0.55 0.15 250 / 10%);
  --status-info-muted: oklch(0.55 0.15 250 / 50%);
  --status-neutral: oklch(0.55 0.02 260);
  --status-neutral-soft: oklch(0.55 0.02 260 / 10%);
```

Dark mode overrides inside `.dark`:
```css
  --status-success: oklch(0.65 0.2 145);
  --status-success-soft: oklch(0.65 0.2 145 / 12%);
  --status-success-muted: oklch(0.65 0.2 145 / 50%);
  --status-error: oklch(0.65 0.22 25);
  --status-error-soft: oklch(0.65 0.22 25 / 12%);
  --status-error-muted: oklch(0.65 0.22 25 / 50%);
  --status-warning: oklch(0.78 0.15 85);
  --status-warning-soft: oklch(0.78 0.15 85 / 12%);
  --status-warning-muted: oklch(0.78 0.15 85 / 50%);
  --status-info: oklch(0.65 0.15 250);
  --status-info-soft: oklch(0.65 0.15 250 / 12%);
  --status-info-muted: oklch(0.65 0.15 250 / 50%);
  --status-neutral: oklch(0.65 0.02 260);
  --status-neutral-soft: oklch(0.65 0.02 260 / 12%);
```

Register them in the `@theme inline` block:
```css
  --color-status-success: var(--status-success);
  --color-status-success-soft: var(--status-success-soft);
  --color-status-success-muted: var(--status-success-muted);
  --color-status-error: var(--status-error);
  --color-status-error-soft: var(--status-error-soft);
  --color-status-error-muted: var(--status-error-muted);
  --color-status-warning: var(--status-warning);
  --color-status-warning-soft: var(--status-warning-soft);
  --color-status-warning-muted: var(--status-warning-muted);
  --color-status-info: var(--status-info);
  --color-status-info-soft: var(--status-info-soft);
  --color-status-info-muted: var(--status-info-muted);
  --color-status-neutral: var(--status-neutral);
  --color-status-neutral-soft: var(--status-neutral-soft);
```

**Step 2: Add base typography and scrollbar styles**

Add to the `@layer base` block:

```css
@layer base {
  * {
    @apply border-border outline-ring/50;
  }
  body {
    @apply bg-background text-foreground antialiased;
    font-feature-settings: "cv02", "cv03", "cv04", "cv11";
  }
  /* Refined scrollbars for scientific UI */
  ::-webkit-scrollbar {
    width: 6px;
    height: 6px;
  }
  ::-webkit-scrollbar-track {
    background: transparent;
  }
  ::-webkit-scrollbar-thumb {
    background: oklch(0.7 0.02 260 / 30%);
    border-radius: 3px;
  }
  ::-webkit-scrollbar-thumb:hover {
    background: oklch(0.7 0.02 260 / 50%);
  }
  .dark ::-webkit-scrollbar-thumb {
    background: oklch(0.5 0.02 260 / 30%);
  }
  .dark ::-webkit-scrollbar-thumb:hover {
    background: oklch(0.5 0.02 260 / 50%);
  }
}
```

**Step 3: Verify CSS compiles**

Run: `cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend && npx tsc --noEmit`
Expected: No errors

**Step 4: Commit**

```bash
git add dashboard/frontend/src/index.css
git commit -m "style: add semantic status color tokens and typography refinements"
```

---

### Task 2: Header Polish — Scientific Instrument Branding

**Files:**
- Modify: `dashboard/frontend/src/components/layout/Header.tsx`

**Context:** The header currently shows "Mistaber Validator" + "YD 87:3" as flat text. We need to establish a strong visual identity — a clean scientific instrument header with subtle branding, keyboard shortcut badge on the help button, and refined spacing.

**Step 1: Rewrite Header component**

Replace the entire Header.tsx content:

```tsx
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Button } from "@/components/ui/button"
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip"
import { Globe, Keyboard } from "lucide-react"

interface HeaderProps {
  currentReference: string
  currentWorld: string
  onWorldChange: (world: string) => void
  onShowShortcuts?: () => void
}

const WORLDS = [
  { id: "base", label: "Base (SA)" },
  { id: "mechaber", label: "Mechaber" },
  { id: "rema", label: "Rema" },
  { id: "gra", label: "GRA" },
  { id: "sefardi_yo", label: "Sefardi (YO)" },
  { id: "ashk_mb", label: "Ashk (MB)" },
  { id: "ashk_ah", label: "Ashk (AH)" },
]

export function Header({
  currentReference,
  currentWorld,
  onWorldChange,
  onShowShortcuts,
}: HeaderProps) {
  return (
    <header className="h-12 border-b bg-background/80 backdrop-blur-sm px-4 flex items-center justify-between shrink-0">
      {/* Left: Brand + Reference */}
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <div className="size-7 rounded-md bg-primary flex items-center justify-center">
            <span className="text-xs font-bold text-primary-foreground tracking-tight">מ</span>
          </div>
          <div className="flex flex-col">
            <span className="text-sm font-semibold leading-none tracking-tight">Mistaber</span>
            <span className="text-[10px] text-muted-foreground leading-none">Validator</span>
          </div>
        </div>
        <div className="h-5 w-px bg-border" />
        <span className="text-xs font-mono text-muted-foreground bg-muted px-2 py-0.5 rounded">
          {currentReference || "—"}
        </span>
      </div>

      {/* Right: World Selector + Help */}
      <div className="flex items-center gap-2">
        <div className="flex items-center gap-1.5">
          <Globe className="size-3.5 text-muted-foreground" />
          <Select value={currentWorld} onValueChange={onWorldChange}>
            <SelectTrigger className="h-7 w-36 text-xs">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              {WORLDS.map((w) => (
                <SelectItem key={w.id} value={w.id} className="text-xs">
                  {w.label}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        {onShowShortcuts && (
          <Tooltip>
            <TooltipTrigger asChild>
              <Button
                variant="ghost"
                size="icon-xs"
                onClick={onShowShortcuts}
                aria-label="Keyboard shortcuts"
              >
                <Keyboard className="size-3.5" />
              </Button>
            </TooltipTrigger>
            <TooltipContent>
              <p>Keyboard shortcuts <kbd className="ml-1 px-1 py-0.5 text-[10px] bg-muted rounded font-mono">⇧?</kbd></p>
            </TooltipContent>
          </Tooltip>
        )}
      </div>
    </header>
  )
}
```

Key changes:
- Height reduced from h-14 (56px) to h-12 (48px) — denser
- Added Hebrew מ (mem) logo mark in a primary-colored square
- Brand split into two lines: "Mistaber" + "Validator" subtitle
- Reference shown as a mono code badge
- Globe icon next to world selector
- Keyboard icon replaces "?" text
- Backdrop blur for depth
- All text sizes reduced for tighter scientific feel

**Step 2: Update AppShell if any height references exist**

No changes needed — AppShell uses flex layout, not fixed height offsets.

**Step 3: Verify no TypeScript errors**

Run: `cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend && npx tsc --noEmit`
Expected: No errors

**Step 4: Commit**

```bash
git add dashboard/frontend/src/components/layout/Header.tsx
git commit -m "style: polish header with scientific branding and refined controls"
```

---

### Task 3: Sidebar Polish — Proper Icons, Active State, Compact Design

**Files:**
- Modify: `dashboard/frontend/src/components/layout/Sidebar.tsx`

**Context:** The sidebar currently uses letter-boxes (S, Q, T, W, C, %, F, L) as icons. We need proper Lucide icons, a polished active state indicator, tighter spacing, and keyboard shortcut hints.

**Step 1: Rewrite Sidebar component**

Replace the entire Sidebar.tsx content:

```tsx
import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Separator } from "@/components/ui/separator"
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip"
import {
  BookOpen,
  Search,
  FlaskConical,
  Network,
  ClipboardCheck,
  BarChart3,
  FolderOpen,
  FileCheck,
} from "lucide-react"
import type { LucideIcon } from "lucide-react"

type View =
  | "sources"
  | "query"
  | "tests"
  | "worlds"
  | "checklist"
  | "coverage"
  | "files"
  | "session"

interface SidebarProps {
  currentView: View
  onViewChange: (view: View) => void
}

interface NavItem {
  id: View
  label: string
  icon: LucideIcon
  shortcut: string
}

const NAV_ITEMS: NavItem[] = [
  { id: "sources", label: "Sources", icon: BookOpen, shortcut: "Alt+1" },
  { id: "query", label: "Query", icon: Search, shortcut: "Alt+2" },
  { id: "tests", label: "Tests", icon: FlaskConical, shortcut: "Alt+3" },
  { id: "worlds", label: "Worlds", icon: Network, shortcut: "Alt+4" },
  { id: "checklist", label: "Checklist", icon: ClipboardCheck, shortcut: "Alt+5" },
  { id: "coverage", label: "Coverage", icon: BarChart3, shortcut: "Alt+6" },
]

const UTIL_ITEMS: NavItem[] = [
  { id: "files", label: "Files", icon: FolderOpen, shortcut: "Alt+7" },
  { id: "session", label: "Session", icon: FileCheck, shortcut: "Alt+8" },
]

function NavButton({
  item,
  active,
  onClick,
}: {
  item: NavItem
  active: boolean
  onClick: () => void
}) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <Button
          variant="ghost"
          className={cn(
            "w-full justify-start gap-2.5 h-8 px-2.5 text-xs font-medium transition-colors",
            active
              ? "bg-primary/10 text-primary hover:bg-primary/15"
              : "text-muted-foreground hover:text-foreground"
          )}
          onClick={onClick}
        >
          <item.icon
            className={cn(
              "size-4 shrink-0",
              active ? "text-primary" : "text-muted-foreground"
            )}
          />
          {item.label}
          {active && (
            <div className="ml-auto size-1.5 rounded-full bg-primary" />
          )}
        </Button>
      </TooltipTrigger>
      <TooltipContent side="right">
        <p>
          {item.label}{" "}
          <kbd className="ml-1 px-1 py-0.5 text-[10px] bg-muted rounded font-mono">
            {item.shortcut}
          </kbd>
        </p>
      </TooltipContent>
    </Tooltip>
  )
}

export function Sidebar({ currentView, onViewChange }: SidebarProps) {
  return (
    <aside className="w-48 border-r bg-muted/20">
      <ScrollArea className="h-full py-3">
        <div className="px-3 mb-1">
          <span className="text-[10px] font-medium uppercase tracking-widest text-muted-foreground/60 px-2.5">
            Views
          </span>
        </div>
        <div className="px-2 space-y-0.5">
          {NAV_ITEMS.map((item) => (
            <NavButton
              key={item.id}
              item={item}
              active={currentView === item.id}
              onClick={() => onViewChange(item.id)}
            />
          ))}
        </div>

        <Separator className="my-3 mx-2" />

        <div className="px-3 mb-1">
          <span className="text-[10px] font-medium uppercase tracking-widest text-muted-foreground/60 px-2.5">
            Utilities
          </span>
        </div>
        <div className="px-2 space-y-0.5">
          {UTIL_ITEMS.map((item) => (
            <NavButton
              key={item.id}
              item={item}
              active={currentView === item.id}
              onClick={() => onViewChange(item.id)}
            />
          ))}
        </div>
      </ScrollArea>
    </aside>
  )
}
```

Key changes:
- Replaced letter icons with proper Lucide icons (BookOpen, Search, FlaskConical, Network, ClipboardCheck, BarChart3, FolderOpen, FileCheck)
- Active state uses primary color tinting instead of bg-secondary
- Active indicator: small primary-colored dot on the right
- Added section headers ("Views", "Utilities") with uppercase tracking
- Tooltips with keyboard shortcut badges on every nav item
- Tighter spacing (h-8 buttons, space-y-0.5)
- Reduced bg-muted opacity from /30 to /20

**Step 2: Verify no TypeScript errors**

Run: `cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend && npx tsc --noEmit`
Expected: No errors

**Step 3: Commit**

```bash
git add dashboard/frontend/src/components/layout/Sidebar.tsx
git commit -m "style: replace letter icons with Lucide, add section headers and shortcuts"
```

---

### Task 4: Status Bar Polish — Refined Density & Visual Indicators

**Files:**
- Modify: `dashboard/frontend/src/components/layout/StatusBar.tsx`

**Context:** The status bar looks like raw debug output. It needs refined typography, proper status dot animation (pulse when connected), and subtle visual grouping.

**Step 1: Update StatusBar component**

Replace the EngineStatusIndicator's dot styling and the main container:

In `EngineStatusIndicator`, change the dot classes to use semantic variables and add pulse animation when connected:

```tsx
function EngineStatusIndicator({
  status,
  tooltipContent,
}: {
  status: "ok" | "degraded" | "error" | "disconnected"
  tooltipContent: string
}) {
  const dotColor =
    status === "ok"
      ? "bg-status-success"
      : status === "degraded"
        ? "bg-status-warning"
        : "bg-status-error"

  const label =
    status === "ok"
      ? "Connected"
      : status === "degraded"
        ? "Degraded"
        : "Disconnected"

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <span className="inline-flex items-center gap-1.5">
          <span className="relative flex size-2">
            {status === "ok" && (
              <span
                className="absolute inline-flex h-full w-full animate-ping rounded-full bg-status-success opacity-40"
              />
            )}
            <span
              className={`relative inline-flex size-2 rounded-full ${dotColor}`}
            />
          </span>
          <span className="font-medium">{label}</span>
        </span>
      </TooltipTrigger>
      <TooltipContent side="top">{tooltipContent}</TooltipContent>
    </Tooltip>
  )
}
```

Update the main container div in `StatusBar` return:

```tsx
<div
  className="h-7 border-t bg-muted/20 flex items-center px-3 text-[11px] text-muted-foreground select-none cursor-default shrink-0 font-mono"
  role="status"
  aria-label="Application status"
>
```

Key changes:
- Status dot uses semantic `bg-status-success`/`bg-status-warning`/`bg-status-error` classes
- Connected status gets a pulse animation (ping effect)
- Font changed to mono at 11px for instrument-panel feel
- Background lightened from bg-muted/30 to bg-muted/20
- Engine status label gets font-medium for emphasis

**Step 2: Verify no TypeScript errors**

Run: `cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend && npx tsc --noEmit`
Expected: No errors

**Step 3: Commit**

```bash
git add dashboard/frontend/src/components/layout/StatusBar.tsx
git commit -m "style: refine status bar with semantic colors and connection pulse"
```

---

### Task 5: View-Level Polish — TestsView Status Colors Migration

**Files:**
- Modify: `dashboard/frontend/src/views/TestsView.tsx`

**Context:** TestsView has the most hardcoded colors across 4 summary metric cards, status badges, regression panels, and live progress indicators. All need migrating to semantic tokens.

**Step 1: Migrate all hardcoded colors in TestsView**

Find and replace all color patterns:

| Old Pattern | New Pattern |
|---|---|
| `bg-green-600/10` | `bg-status-success-soft` |
| `text-green-500` | `text-status-success` |
| `text-green-400` | `text-status-success` |
| `bg-green-600` | `bg-status-success` |
| `border-green-600/30` | `border-status-success-muted` |
| `border-green-500/50` | `border-status-success-muted` |
| `border-green-500` | `border-status-success` |
| `bg-green-500/10` | `bg-status-success-soft` |
| `bg-red-600/10` | `bg-status-error-soft` |
| `text-red-500` | `text-status-error` |
| `text-red-400` | `text-status-error` |
| `bg-red-600` | `bg-status-error` |
| `border-red-600/30` | `border-status-error-muted` |
| `border-red-500/50` | `border-status-error-muted` |
| `border-red-500` | `border-status-error` |
| `bg-red-500/10` | `bg-status-error-soft` |
| `bg-yellow-600/10` | `bg-status-warning-soft` |
| `text-yellow-500` | `text-status-warning` |
| `border-yellow-600/30` | `border-status-warning-muted` |
| `bg-blue-600/10` | `bg-status-info-soft` |
| `text-blue-500` | `text-status-info` |

Apply these replacements across the entire TestsView.tsx file.

**Step 2: Verify no TypeScript errors**

Run: `cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend && npx tsc --noEmit`
Expected: No errors

**Step 3: Commit**

```bash
git add dashboard/frontend/src/views/TestsView.tsx
git commit -m "style: migrate TestsView to semantic status color tokens"
```

---

### Task 6: View-Level Polish — CoverageView, WorldsView, SourcesView Color Migration

**Files:**
- Modify: `dashboard/frontend/src/views/CoverageView.tsx`
- Modify: `dashboard/frontend/src/views/WorldsView.tsx`
- Modify: `dashboard/frontend/src/views/SourcesView.tsx`

**Context:** These three views also contain hardcoded status colors that need migration to the semantic token system.

**Step 1: Migrate CoverageView colors**

In CoverageView.tsx, find the `STATUS_COLORS` object or inline status color classes and replace:

| Old Pattern | New Pattern |
|---|---|
| `bg-green-500` (approved) | `bg-status-success` |
| `bg-yellow-500` (in_review) | `bg-status-warning` |
| `bg-blue-500` (in_progress) | `bg-status-info` |
| `bg-purple-300` (queued) | `bg-status-neutral` |
| any `text-green-*` | `text-status-success` |
| any `text-yellow-*` | `text-status-warning` |
| any `text-blue-*` | `text-status-info` |

**Step 2: Migrate WorldsView colors**

In WorldsView.tsx, replace any hardcoded status-related colors.

**Step 3: Migrate SourcesView colors**

In SourcesView.tsx, replace any hardcoded highlight/status colors.

**Step 4: Verify no TypeScript errors**

Run: `cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend && npx tsc --noEmit`
Expected: No errors

**Step 5: Commit**

```bash
git add dashboard/frontend/src/views/CoverageView.tsx dashboard/frontend/src/views/WorldsView.tsx dashboard/frontend/src/views/SourcesView.tsx
git commit -m "style: migrate remaining views to semantic status color tokens"
```

---

### Task 7: Empty States & Error States — Visual Polish

**Files:**
- Create: `dashboard/frontend/src/components/EmptyState.tsx`
- Create: `dashboard/frontend/src/components/ErrorState.tsx`
- Modify: `dashboard/frontend/src/views/TestsView.tsx`
- Modify: `dashboard/frontend/src/views/WorldsView.tsx`
- Modify: `dashboard/frontend/src/views/SourcesView.tsx`
- Modify: `dashboard/frontend/src/views/FilesView.tsx`
- Modify: `dashboard/frontend/src/views/SessionView.tsx`
- Modify: `dashboard/frontend/src/views/ChecklistView.tsx`

**Context:** Empty states currently show plain text ("No tests available", "No sessions found") and error states show raw red text. We need consistent, polished empty/error state components with icons, descriptions, and optional action buttons.

**Step 1: Create EmptyState component**

```tsx
// dashboard/frontend/src/components/EmptyState.tsx
import type { LucideIcon } from "lucide-react"
import { Button } from "@/components/ui/button"

interface EmptyStateProps {
  icon: LucideIcon
  title: string
  description: string
  action?: {
    label: string
    onClick: () => void
  }
}

export function EmptyState({ icon: Icon, title, description, action }: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-12 px-4">
      <div className="size-12 rounded-xl bg-muted flex items-center justify-center mb-4">
        <Icon className="size-6 text-muted-foreground" />
      </div>
      <h3 className="text-sm font-medium mb-1">{title}</h3>
      <p className="text-xs text-muted-foreground text-center max-w-[240px]">
        {description}
      </p>
      {action && (
        <Button
          size="sm"
          variant="outline"
          className="mt-4"
          onClick={action.onClick}
        >
          {action.label}
        </Button>
      )}
    </div>
  )
}
```

**Step 2: Create ErrorState component**

```tsx
// dashboard/frontend/src/components/ErrorState.tsx
import { AlertTriangle } from "lucide-react"
import { Button } from "@/components/ui/button"

interface ErrorStateProps {
  title?: string
  message: string
  onRetry?: () => void
}

export function ErrorState({
  title = "Something went wrong",
  message,
  onRetry,
}: ErrorStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-12 px-4">
      <div className="size-12 rounded-xl bg-status-error-soft flex items-center justify-center mb-4">
        <AlertTriangle className="size-6 text-status-error" />
      </div>
      <h3 className="text-sm font-medium mb-1">{title}</h3>
      <p className="text-xs text-muted-foreground text-center max-w-[280px]">
        {message}
      </p>
      {onRetry && (
        <Button
          size="sm"
          variant="outline"
          className="mt-4"
          onClick={onRetry}
        >
          Retry
        </Button>
      )}
    </div>
  )
}
```

**Step 3: Replace empty/error states in each view**

For each view, replace the inline empty state divs with the new components. Examples:

In TestsView, replace:
```tsx
<div className="text-center py-8 text-muted-foreground">
  <div className="mb-2">No tests available</div>
  <div className="text-xs">
    Add YAML test files to tests/integration/gold_scenarios/
  </div>
</div>
```
with:
```tsx
<EmptyState
  icon={FlaskConical}
  title="No tests available"
  description="Add YAML test files to tests/integration/gold_scenarios/ to begin testing."
/>
```

In TestsView right panel, replace:
```tsx
<div className="text-center py-12 text-muted-foreground">
  <div className="text-4xl mb-4">🧪</div>
  <div>Select a test to view details</div>
  <div className="text-xs mt-2">
    Or run all tests to see results
  </div>
</div>
```
with:
```tsx
<EmptyState
  icon={FlaskConical}
  title="Select a test"
  description="Choose a test from the list or run all tests to see detailed results."
/>
```

Apply similar replacements in WorldsView (error state for failed fetch), SourcesView (error states), FilesView (no artifacts), SessionView (no sessions), ChecklistView (no session selected).

**Step 4: Verify no TypeScript errors**

Run: `cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend && npx tsc --noEmit`
Expected: No errors

**Step 5: Commit**

```bash
git add dashboard/frontend/src/components/EmptyState.tsx dashboard/frontend/src/components/ErrorState.tsx dashboard/frontend/src/views/TestsView.tsx dashboard/frontend/src/views/WorldsView.tsx dashboard/frontend/src/views/SourcesView.tsx dashboard/frontend/src/views/FilesView.tsx dashboard/frontend/src/views/SessionView.tsx dashboard/frontend/src/views/ChecklistView.tsx
git commit -m "style: add polished EmptyState and ErrorState components across all views"
```

---

### Task 8: Card Visual Hierarchy — Subtle Depth and Section Headers

**Files:**
- Modify: `dashboard/frontend/src/views/QueryView.tsx`
- Modify: `dashboard/frontend/src/views/TestsView.tsx`
- Modify: `dashboard/frontend/src/views/CoverageView.tsx`
- Modify: `dashboard/frontend/src/views/ChecklistView.tsx`
- Modify: `dashboard/frontend/src/views/SessionView.tsx`

**Context:** All cards currently look the same — equal visual weight with default `shadow-sm`. Primary content cards need slightly more emphasis than secondary/utility cards. Section headers within cards should have a cleaner look.

**Step 1: Apply visual hierarchy to cards**

In each view, classify cards as:
- **Primary** (main interaction areas): Add `shadow-sm` (keep default)
- **Secondary** (metrics, summaries): Add `border-transparent shadow-none bg-muted/30` for a flatter, embedded look
- **Status** (results, progress): Keep border but with status-colored top accent

For TestsView summary metrics card, change:
```tsx
<Card className="mb-4 flex-shrink-0">
```
to:
```tsx
<Card className="mb-3 flex-shrink-0 shadow-none bg-muted/30 border-transparent">
```

For TestsView regression card with regressions, change:
```tsx
<Card className={`mb-4 flex-shrink-0 ${regression.has_regressions ? "border-red-500" : regression.has_baseline ? "border-green-500" : ""}`}>
```
to:
```tsx
<Card className={`mb-3 flex-shrink-0 ${regression.has_regressions ? "border-status-error border-t-2" : regression.has_baseline ? "border-status-success border-t-2" : ""}`}>
```

For the live progress card, add a top accent:
```tsx
<Card className="mb-3 flex-shrink-0 border-t-2 border-t-status-info">
```

Apply similar principles across all views:
- CoverageView metric cards: flatter bg-muted/30
- ChecklistView progress card: flatter
- SessionView session list: keep bordered, detail panel: primary

**Step 2: Reduce mb-4 to mb-3 across all views for tighter spacing**

Globally in all modified views, replace `mb-4` on cards with `mb-3`.

**Step 3: Verify no TypeScript errors**

Run: `cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend && npx tsc --noEmit`
Expected: No errors

**Step 4: Commit**

```bash
git add dashboard/frontend/src/views/QueryView.tsx dashboard/frontend/src/views/TestsView.tsx dashboard/frontend/src/views/CoverageView.tsx dashboard/frontend/src/views/ChecklistView.tsx dashboard/frontend/src/views/SessionView.tsx
git commit -m "style: establish card visual hierarchy with depth levels and accent borders"
```

---

### Task 9: Visual Verification — Chrome Screenshot Audit

**Files:** None (read-only verification)

**Context:** After all styling changes, we need to visually verify every view in Chrome to ensure the polish looks correct and nothing is broken.

**Step 1: Start the dev server and navigate Chrome to each view**

Run: `cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend && npm run dev`

Then use the Chrome browser tool to navigate to `http://localhost:5173` and take screenshots of all 8 views.

**Step 2: Verify visual checklist**

For each view, confirm:
- [ ] Header shows Hebrew מ logo mark with "Mistaber" / "Validator" branding
- [ ] Sidebar shows Lucide icons with proper active state (primary tint + dot)
- [ ] Status bar has mono font and pulse on connected dot
- [ ] No hardcoded green/red/yellow/blue colors remain (all semantic)
- [ ] Empty states show icon + title + description layout
- [ ] Error states show AlertTriangle icon with retry button
- [ ] Cards have appropriate visual hierarchy (primary vs secondary)
- [ ] Scrollbars are thin and subtle
- [ ] Text is antialiased with proper font features

**Step 3: Fix any visual issues found**

If any issues are found, fix them and re-verify.

**Step 4: Commit any fixes**

```bash
git add -A
git commit -m "fix: visual polish corrections from Chrome audit"
```

---

### Task 10: Final Consistency Pass — Spacing, Typography, Micro-interactions

**Files:**
- Modify: `dashboard/frontend/src/views/QueryView.tsx`
- Modify: `dashboard/frontend/src/views/SourcesView.tsx`
- Modify: `dashboard/frontend/src/views/FilesView.tsx`
- Modify: `dashboard/frontend/src/components/OntologyBrowser.tsx`
- Modify: `dashboard/frontend/src/components/WorldDiff.tsx`

**Context:** Final consistency pass to ensure all views use uniform spacing, consistent CardTitle sizes, and have subtle hover/transition micro-interactions on interactive elements.

**Step 1: Standardize CardTitle sizing**

Ensure all CardTitle elements use `text-sm font-semibold` instead of mixed `text-lg` sizes across views. The scientific look demands compact, dense headers — large bold headers waste space.

Find all `<CardTitle className="text-lg">` and replace with `<CardTitle className="text-sm font-semibold">` unless it's a page-level title.

**Step 2: Standardize interactive element transitions**

Add `transition-colors` to all clickable div elements that don't already have it. Most already have `hover:bg-muted/50 transition-colors`, ensure consistency.

**Step 3: Ensure all `p-4` main content padding is consistent**

The AppShell wraps content in `p-4`. Ensure no view adds conflicting outer padding.

**Step 4: Verify no TypeScript errors**

Run: `cd /home/dev/prj/hsrs/.worktrees/validator-dashboard/dashboard/frontend && npx tsc --noEmit`
Expected: No errors

**Step 5: Commit**

```bash
git add dashboard/frontend/src/views/QueryView.tsx dashboard/frontend/src/views/SourcesView.tsx dashboard/frontend/src/views/FilesView.tsx dashboard/frontend/src/components/OntologyBrowser.tsx dashboard/frontend/src/components/WorldDiff.tsx
git commit -m "style: final consistency pass on spacing, typography, and transitions"
```
