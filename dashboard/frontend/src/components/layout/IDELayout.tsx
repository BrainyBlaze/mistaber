// dashboard/frontend/src/components/layout/IDELayout.tsx
import { useState, useEffect, useRef, type ReactNode } from 'react'
import {
  Panel,
  Group,
  Separator,
  usePanelRef,
} from 'react-resizable-panels'
import { ActivityBar, type PanelId } from './ActivityBar'
import { cn } from '@/lib/utils'

interface IDELayoutProps {
  sidebar: ReactNode
  editor: ReactNode
  terminal: ReactNode
  header?: ReactNode
  statusBar?: ReactNode
  terminalCollapsed?: boolean
}

export function IDELayout({
  sidebar,
  editor,
  terminal,
  header,
  statusBar,
  terminalCollapsed = false,
}: IDELayoutProps) {
  const [activePanel, setActivePanel] = useState<PanelId | null>('explorer')
  const [sidebarVisible, setSidebarVisible] = useState(true)
  const terminalPanelRef = usePanelRef()
  const sidebarPanelRef = usePanelRef()

  // Sync terminal collapsed state with panel (skip initial mount)
  const terminalInitialized = useRef(false)
  useEffect(() => {
    if (!terminalInitialized.current) {
      terminalInitialized.current = true
      return
    }
    if (terminalPanelRef.current) {
      if (terminalCollapsed) {
        terminalPanelRef.current.collapse()
      } else {
        terminalPanelRef.current.expand()
      }
    }
  }, [terminalCollapsed])

  // Sync sidebar visibility with panel (skip initial mount)
  const sidebarInitialized = useRef(false)
  useEffect(() => {
    if (!sidebarInitialized.current) {
      sidebarInitialized.current = true
      return
    }
    if (sidebarPanelRef.current) {
      if (sidebarVisible) {
        sidebarPanelRef.current.expand()
      } else {
        sidebarPanelRef.current.collapse()
      }
    }
  }, [sidebarVisible])

  const handlePanelChange = (panel: PanelId) => {
    if (activePanel === panel) {
      // Toggle sidebar visibility if clicking same panel
      setSidebarVisible(!sidebarVisible)
    } else {
      setActivePanel(panel)
      setSidebarVisible(true)
    }
  }

  return (
    <div className="h-screen flex flex-col bg-background">
      {header}

      <div className="flex-1 flex overflow-hidden">
        {/* Activity Bar */}
        <ActivityBar
          activePanel={sidebarVisible ? activePanel : null}
          onPanelChange={handlePanelChange}
        />

        {/* Main Content Area */}
        <Group id="main-horizontal" orientation="horizontal" className="flex-1">
          {/* Sidebar Panel - always render, use collapse/expand for visibility */}
          <Panel
            panelRef={sidebarPanelRef}
            id="sidebar"
            defaultSize="20%"
            minSize="15%"
            maxSize="40%"
            collapsible
            collapsedSize="0%"
            className="bg-muted/20"
          >
            {sidebar}
          </Panel>
          <Separator
            className={cn(
              'w-1 bg-border hover:bg-primary/50 transition-colors cursor-col-resize',
              'data-[separator=active]:bg-primary'
            )}
          />

          {/* Editor + Terminal Area */}
          <Panel id="main" defaultSize="80%">
            <Group id="editor-terminal" orientation="vertical">
              {/* Editor Panel */}
              <Panel
                id="editor"
                defaultSize="70%"
                minSize="30%"
              >
                {editor}
              </Panel>

              <Separator
                className={cn(
                  'h-1 bg-border hover:bg-primary/50 transition-colors cursor-row-resize',
                  'data-[separator=active]:bg-primary'
                )}
              />

              {/* Terminal Panel */}
              <Panel
                panelRef={terminalPanelRef}
                id="terminal"
                defaultSize="30%"
                minSize="10%"
                maxSize="60%"
                collapsible
              >
                {terminal}
              </Panel>
            </Group>
          </Panel>
        </Group>
      </div>

      {statusBar}
    </div>
  )
}
