/**
 * Main application shell layout.
 *
 * Provides the persistent header, sidebar navigation, main content area,
 * and resizable terminal footer.
 * Uses Zustand store for global state (world context, current reference).
 * Registers global keyboard shortcuts for view navigation, query execution,
 * and the shortcuts help dialog.
 */

import { Header } from "./Header"
import { ConnectionBanner } from "@/components/ConnectionBanner"
import { Sidebar } from "./Sidebar"
import type { SidebarBadge } from "./Sidebar"
import { StatusBar } from "./StatusBar"
import { ResizableFooter } from "./ResizableFooter"
import { Terminal } from "@/components/Terminal/Terminal"
import { LoadingSpinner } from "@/components/LoadingSpinner"
import { useDashboardStore } from "@/stores/dashboardStore"
import { lazy, Suspense, useState, useMemo, useCallback } from "react"

// Lazy-loaded views – each resolves to a separate JS chunk
const QueryView = lazy(() => import("@/views/QueryView"))
const WorldsView = lazy(() => import("@/views/WorldsView"))
const SourcesView = lazy(() => import("@/views/SourcesView"))
const TestsView = lazy(() => import("@/views/TestsView"))
const ChecklistView = lazy(() => import("@/views/ChecklistView"))
const CoverageView = lazy(() => import("@/views/CoverageView"))
const FilesView = lazy(() => import("@/views/FilesView"))
const SessionView = lazy(() => import("@/views/SessionView"))
import { useKeyboardShortcuts } from "@/hooks/useKeyboardShortcuts"
import { KeyboardShortcutsDialog } from "@/components/KeyboardShortcutsDialog"
import { CommandPalette } from "@/components/CommandPalette"
import { useTests, useCoverageProgress, useSessions } from "@/hooks/useEngine"
import type { ShortcutAction } from "@/hooks/useKeyboardShortcuts"

type View =
  | "sources"
  | "query"
  | "tests"
  | "worlds"
  | "checklist"
  | "coverage"
  | "files"
  | "session"

/**
 * Ordered list of views corresponding to Alt+1 through Alt+8 shortcuts.
 */
const VIEW_ORDER: View[] = [
  "sources",
  "query",
  "tests",
  "worlds",
  "checklist",
  "coverage",
  "files",
  "session",
]

/**
 * Compute a sidebar badge for the Tests view.
 *
 * Uses the total test count from `useTests()`. Since individual test
 * pass/fail status is only available after running the test suite,
 * the badge displays the total count with neutral status.
 */
function computeTestsBadge(
  testsData: { tests: { id: string }[]; count: number } | undefined
): SidebarBadge | undefined {
  if (!testsData) return undefined
  const total = testsData.count
  if (total === 0) return undefined
  return { label: `${total}`, status: "neutral" }
}

/**
 * Compute a sidebar badge for the Coverage view.
 *
 * Shows the overall encoding progress percentage with color coding:
 * - >80% = success (green)
 * - >50% = warning (amber)
 * - <=50% = error (red)
 */
function computeCoverageBadge(
  progressData: { percent_complete: number } | undefined
): SidebarBadge | undefined {
  if (!progressData) return undefined
  const raw = progressData.percent_complete
  // Show "<1%" for small non-zero values to avoid misleading "0%"
  const label = raw > 0 && raw < 1 ? "<1%" : `${Math.round(raw)}%`
  let status: SidebarBadge["status"]
  if (raw > 80) {
    status = "success"
  } else if (raw > 50) {
    status = "warning"
  } else {
    status = "error"
  }
  return { label, status }
}

/**
 * Compute a sidebar badge for the Checklist view.
 *
 * Counts sessions with `status === "in_progress"`. Shown only when
 * at least one active session exists.
 */
function computeChecklistBadge(
  sessionsData: { status: string }[] | undefined
): SidebarBadge | undefined {
  if (!sessionsData) return undefined
  const inProgress = sessionsData.filter((s) => s.status === "in_progress").length
  if (inProgress === 0) return undefined
  return { label: `${inProgress} active`, status: "neutral" }
}

export function AppShell() {
  const [currentView, setCurrentView] = useState<View>("query")
  const [shortcutsDialogOpen, setShortcutsDialogOpen] = useState(false)
  const [commandPaletteOpen, setCommandPaletteOpen] = useState(false)
  const [terminalHeight, setTerminalHeight] = useState(200)
  const [terminalVisible, setTerminalVisible] = useState(true)
  const { currentWorld, setCurrentWorld, currentReference } = useDashboardStore()

  // Data hooks for sidebar badge computation
  const { data: testsData } = useTests()
  const { data: coverageData } = useCoverageProgress()
  const { data: sessionsData } = useSessions()

  // Compute badge values, memoized to avoid recalculation on unrelated renders
  const badges = useMemo<Partial<Record<View, SidebarBadge>>>(() => {
    const result: Partial<Record<View, SidebarBadge>> = {}

    const testsBadge = computeTestsBadge(testsData)
    if (testsBadge) result.tests = testsBadge

    const coverageBadge = computeCoverageBadge(coverageData)
    if (coverageBadge) result.coverage = coverageBadge

    const checklistBadge = computeChecklistBadge(sessionsData)
    if (checklistBadge) result.checklist = checklistBadge

    return result
  }, [testsData, coverageData, sessionsData])

  const handleShowShortcuts = useCallback(() => {
    setShortcutsDialogOpen(true)
  }, [])

  // Build the keyboard shortcuts array with handlers
  const shortcuts = useMemo<ShortcutAction[]>(() => {
    const actions: ShortcutAction[] = []

    // Alt+1..8: Navigate to views
    for (let i = 0; i < VIEW_ORDER.length; i++) {
      const view = VIEW_ORDER[i]
      actions.push({
        key: `alt+${i + 1}`,
        label: `Go to ${view.charAt(0).toUpperCase() + view.slice(1)}`,
        category: "navigation",
        handler: () => setCurrentView(view),
      })
    }

    // Ctrl+Enter: Run query via custom DOM event
    actions.push({
      key: "ctrl+enter",
      label: "Run query",
      category: "query",
      handler: () => {
        document.dispatchEvent(new CustomEvent("mistaber:run-query"))
      },
    })

    // Ctrl+K: Open command palette
    actions.push({
      key: "ctrl+k",
      label: "Open command palette",
      category: "global",
      handler: () => setCommandPaletteOpen(true),
    })

    // Ctrl+B: Toggle sidebar
    actions.push({
      key: "ctrl+b",
      label: "Toggle sidebar",
      category: "global",
      handler: () => useDashboardStore.getState().toggleSidebar(),
    })

    // Shift+?: Show keyboard shortcuts help
    actions.push({
      key: "shift+?",
      label: "Show keyboard shortcuts",
      category: "global",
      handler: () => setShortcutsDialogOpen(true),
    })

    // Ctrl+`: Toggle terminal
    actions.push({
      key: "ctrl+`",
      label: "Toggle terminal",
      category: "global",
      handler: () => setTerminalVisible((v) => !v),
    })

    return actions
  }, [])

  useKeyboardShortcuts(shortcuts)

  const renderView = () => {
    switch (currentView) {
      case "query":
        return <QueryView />
      case "worlds":
        return <WorldsView />
      case "sources":
        return <SourcesView />
      case "tests":
        return <TestsView />
      case "checklist":
        return <ChecklistView />
      case "coverage":
        return <CoverageView />
      case "files":
        return <FilesView />
      case "session":
        return <SessionView />
      default:
        return null
    }
  }

  return (
    <div className="h-screen flex flex-col bg-background">
      <Header
        currentReference={currentReference}
        currentWorld={currentWorld}
        onWorldChange={setCurrentWorld}
        onShowShortcuts={handleShowShortcuts}
      />
      <ConnectionBanner />

      <div className="flex-1 flex overflow-hidden">
        <Sidebar
          currentView={currentView}
          onViewChange={setCurrentView}
          badges={badges}
        />
        <main className="flex-1 overflow-auto p-4">
          <Suspense
            fallback={
              <div className="flex items-center justify-center h-full">
                <LoadingSpinner label="Loading view..." size="lg" />
              </div>
            }
          >
            <div
              key={currentView}
              className="animate-in fade-in duration-150 h-full"
            >
              {renderView()}
            </div>
          </Suspense>
        </main>
      </div>

      {/* Resizable terminal footer */}
      {terminalVisible && (
        <ResizableFooter
          defaultHeight={terminalHeight}
          minHeight={100}
          maxHeight={600}
          onHeightChange={setTerminalHeight}
        >
          <Terminal height={terminalHeight} />
        </ResizableFooter>
      )}

      <StatusBar />

      <KeyboardShortcutsDialog
        open={shortcutsDialogOpen}
        onOpenChange={setShortcutsDialogOpen}
      />

      <CommandPalette
        open={commandPaletteOpen}
        onOpenChange={setCommandPaletteOpen}
        currentView={currentView}
        onViewChange={setCurrentView}
      />
    </div>
  )
}
