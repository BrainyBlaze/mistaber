/**
 * Resizable multi-panel layout using react-resizable-panels.
 *
 * Provides a sidebar + main workspace layout where the sidebar width
 * is draggable. Also supports an optional bottom panel for output/results
 * that can be toggled and resized vertically.
 */

import { type ReactNode, useCallback } from "react"
import {
  Group,
  Panel,
  Separator,
  type Layout,
} from "react-resizable-panels"
import { useDashboardStore } from "@/stores/dashboardStore"

interface ResizableLayoutProps {
  sidebar: ReactNode
  main: ReactNode
  bottom?: ReactNode
  showBottomPanel?: boolean
}

const SIDEBAR_PANEL_ID = "sidebar"
const MAIN_PANEL_ID = "main-content"
const WORKSPACE_PANEL_ID = "workspace"
const BOTTOM_PANEL_ID = "bottom"

export function ResizableLayout({
  sidebar,
  main,
  bottom,
  showBottomPanel = false,
}: ResizableLayoutProps) {
  const { sidebarSize, setSidebarSize, bottomPanelSize, setBottomPanelSize } =
    useDashboardStore()

  const handleHorizontalLayoutChanged = useCallback(
    (layout: Layout) => {
      const sidebarValue = layout[SIDEBAR_PANEL_ID]
      if (sidebarValue !== undefined) {
        setSidebarSize(sidebarValue)
      }
    },
    [setSidebarSize],
  )

  const handleVerticalLayoutChanged = useCallback(
    (layout: Layout) => {
      const bottomValue = layout[BOTTOM_PANEL_ID]
      if (bottomValue !== undefined) {
        setBottomPanelSize(bottomValue)
      }
    },
    [setBottomPanelSize],
  )

  return (
    <Group
      orientation="horizontal"
      defaultLayout={{
        [SIDEBAR_PANEL_ID]: sidebarSize,
        [MAIN_PANEL_ID]: 100 - sidebarSize,
      }}
      onLayoutChanged={handleHorizontalLayoutChanged}
    >
      {/* Sidebar Panel */}
      <Panel
        id={SIDEBAR_PANEL_ID}
        defaultSize={`${sidebarSize}%`}
        minSize="8%"
        maxSize="25%"
        collapsible
        collapsedSize="0%"
      >
        {sidebar}
      </Panel>

      {/* Resize Handle */}
      <Separator className="w-1.5 bg-border hover:bg-primary/20 active:bg-primary/30 transition-colors relative group">
        <div className="absolute inset-x-0 top-1/2 -translate-y-1/2 flex flex-col items-center gap-0.5 opacity-0 group-hover:opacity-100 transition-opacity">
          <div className="w-0.5 h-0.5 rounded-full bg-muted-foreground/50" />
          <div className="w-0.5 h-0.5 rounded-full bg-muted-foreground/50" />
          <div className="w-0.5 h-0.5 rounded-full bg-muted-foreground/50" />
        </div>
      </Separator>

      {/* Main Content Area */}
      <Panel id={MAIN_PANEL_ID} minSize="50%">
        {showBottomPanel && bottom ? (
          <Group
            orientation="vertical"
            defaultLayout={{
              [WORKSPACE_PANEL_ID]: 100 - bottomPanelSize,
              [BOTTOM_PANEL_ID]: bottomPanelSize,
            }}
            onLayoutChanged={handleVerticalLayoutChanged}
          >
            {/* Main workspace */}
            <Panel
              id={WORKSPACE_PANEL_ID}
              defaultSize={`${100 - bottomPanelSize}%`}
              minSize="30%"
            >
              {main}
            </Panel>

            {/* Vertical Resize Handle */}
            <Separator className="h-1.5 bg-border hover:bg-primary/20 active:bg-primary/30 transition-colors relative group">
              <div className="absolute inset-y-0 left-1/2 -translate-x-1/2 flex items-center gap-0.5 opacity-0 group-hover:opacity-100 transition-opacity">
                <div className="w-0.5 h-0.5 rounded-full bg-muted-foreground/50" />
                <div className="w-0.5 h-0.5 rounded-full bg-muted-foreground/50" />
                <div className="w-0.5 h-0.5 rounded-full bg-muted-foreground/50" />
              </div>
            </Separator>

            {/* Bottom Panel */}
            <Panel
              id={BOTTOM_PANEL_ID}
              defaultSize={`${bottomPanelSize}%`}
              minSize="10%"
              maxSize="60%"
              collapsible
              collapsedSize="0%"
            >
              {bottom}
            </Panel>
          </Group>
        ) : (
          main
        )}
      </Panel>
    </Group>
  )
}
