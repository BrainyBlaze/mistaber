/**
 * Main application shell layout.
 *
 * Provides the persistent header, sidebar navigation, and main content area.
 * Uses Zustand store for global state (world context, current reference).
 * Registers global keyboard shortcuts for view navigation, query execution,
 * and the shortcuts help dialog.
 */

import { Header } from "./Header"
import { ConnectionBanner } from "@/components/ConnectionBanner"
import { ResizableLayout } from "./ResizableLayout"
import { Sidebar } from "./Sidebar"
import { StatusBar } from "./StatusBar"
import { QueryView } from "@/views/QueryView"
import { WorldsView } from "@/views/WorldsView"
import { SourcesView } from "@/views/SourcesView"
import { TestsView } from "@/views/TestsView"
import { ChecklistView } from "@/views/ChecklistView"
import { CoverageView } from "@/views/CoverageView"
import { FilesView } from "@/views/FilesView"
import { SessionView } from "@/views/SessionView"
import { useDashboardStore } from "@/stores/dashboardStore"
import { useState, useMemo, useCallback } from "react"
import { useKeyboardShortcuts } from "@/hooks/useKeyboardShortcuts"
import { KeyboardShortcutsDialog } from "@/components/KeyboardShortcutsDialog"
import { CommandPalette } from "@/components/CommandPalette"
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

export function AppShell() {
  const [currentView, setCurrentView] = useState<View>("query")
  const [shortcutsDialogOpen, setShortcutsDialogOpen] = useState(false)
  const [commandPaletteOpen, setCommandPaletteOpen] = useState(false)
  const { currentWorld, setCurrentWorld, currentReference } = useDashboardStore()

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
    <div className="h-screen flex flex-col">
      <Header
        currentReference={currentReference}
        currentWorld={currentWorld}
        onWorldChange={setCurrentWorld}
        onShowShortcuts={handleShowShortcuts}
      />
      <ConnectionBanner />

      <div className="flex-1 overflow-hidden">
        <ResizableLayout
          sidebar={
            <Sidebar currentView={currentView} onViewChange={setCurrentView} />
          }
          main={
            <main className="flex-1 overflow-auto p-4 h-full">
              <div
                key={currentView}
                className="animate-in fade-in duration-150 h-full"
              >
                {renderView()}
              </div>
            </main>
          }
        />
      </div>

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
