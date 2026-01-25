import { useState } from "react"
import { Header } from "./Header"
import { Sidebar } from "./Sidebar"
import { QueryView } from "@/views/QueryView"
import { WorldsView } from "@/views/WorldsView"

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
  const [currentWorld, setCurrentWorld] = useState("mechaber")
  const currentReference = "YD 87:3"

  const renderView = () => {
    switch (currentView) {
      case "query":
        return <QueryView />
      case "worlds":
        return <WorldsView />
      default:
        return (
          <div className="text-muted-foreground text-center py-12">
            {currentView.charAt(0).toUpperCase() + currentView.slice(1)} View
            <br />
            <span className="text-sm">Coming soon...</span>
          </div>
        )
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

        <main className="flex-1 overflow-auto p-4">
          {renderView()}
        </main>
      </div>
    </div>
  )
}
