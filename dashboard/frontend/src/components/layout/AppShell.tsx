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
        return (
          <div className="text-muted-foreground text-center py-12">
            <div className="text-2xl mb-2">📖 Sources View</div>
            <p className="text-sm max-w-md mx-auto">
              Side-by-side view for verifying Hebrew source text matches the
              encoded HLL rules. Requires Monaco Editor integration.
            </p>
            <p className="text-xs mt-4">Phase 2 Implementation</p>
          </div>
        )
      case "tests":
        return (
          <div className="text-muted-foreground text-center py-12">
            <div className="text-2xl mb-2">🧪 Tests View</div>
            <p className="text-sm max-w-md mx-auto">
              Execute behavioral tests with drill-down into failures.
              Auto-diagnosis explains why unexpected results occurred.
            </p>
            <p className="text-xs mt-4">Phase 2 Implementation</p>
          </div>
        )
      case "checklist":
        return (
          <div className="text-muted-foreground text-center py-12">
            <div className="text-2xl mb-2">✅ Checklist View</div>
            <p className="text-sm max-w-md mx-auto">
              Systematic verification checklist with sign-off tracking.
              Categories: Halachic, Technical, Testing, Quality.
            </p>
            <p className="text-xs mt-4">Phase 3 Implementation</p>
          </div>
        )
      case "coverage":
        return (
          <div className="text-muted-foreground text-center py-12">
            <div className="text-2xl mb-2">📊 Coverage View</div>
            <p className="text-sm max-w-md mx-auto">
              Big-picture view of Shulchan Aruch encoding progress.
              Heatmaps, timelines, and quality metrics.
            </p>
            <p className="text-xs mt-4">Phase 4 Implementation</p>
          </div>
        )
      case "files":
        return (
          <div className="text-muted-foreground text-center py-12">
            <div className="text-2xl mb-2">📁 Files View</div>
            <p className="text-sm max-w-md mx-auto">
              Artifact browser with Monaco editor for HLL/ASP syntax.
              Real-time syntax validation.
            </p>
            <p className="text-xs mt-4">Phase 3 Implementation</p>
          </div>
        )
      case "session":
        return (
          <div className="text-muted-foreground text-center py-12">
            <div className="text-2xl mb-2">📋 Session View</div>
            <p className="text-sm max-w-md mx-auto">
              Track validation session with activity log.
              Resume interrupted sessions, export checkpoints.
            </p>
            <p className="text-xs mt-4">Phase 3 Implementation</p>
          </div>
        )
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
