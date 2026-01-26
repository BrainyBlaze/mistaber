/**
 * Main application shell layout.
 *
 * Provides the persistent header, sidebar navigation, and main content area.
 * Uses Zustand store for global state (world context, current reference).
 */

import { Header } from "./Header"
import { Sidebar } from "./Sidebar"
import { QueryView } from "@/views/QueryView"
import { WorldsView } from "@/views/WorldsView"
import { SourcesView } from "@/views/SourcesView"
import { TestsView } from "@/views/TestsView"
import { ChecklistView } from "@/views/ChecklistView"
import { CoverageView } from "@/views/CoverageView"
import { FilesView } from "@/views/FilesView"
import { SessionView } from "@/views/SessionView"
import { useDashboardStore } from "@/stores/dashboardStore"
import { useState } from "react"

type View =
  | "sources"
  | "query"
  | "tests"
  | "worlds"
  | "checklist"
  | "coverage"
  | "files"
  | "session"

export function AppShell() {
  const [currentView, setCurrentView] = useState<View>("query")
  const { currentWorld, setCurrentWorld, currentReference } = useDashboardStore()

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
      />

      <div className="flex-1 flex overflow-hidden">
        <Sidebar currentView={currentView} onViewChange={setCurrentView} />

        <main className="flex-1 overflow-auto p-4">{renderView()}</main>
      </div>
    </div>
  )
}
