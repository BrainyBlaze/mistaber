// dashboard/frontend/src/components/layout/IDELayout.tsx
import { useState, type ReactNode } from 'react'
import {
  Panel,
  PanelGroup,
  PanelResizeHandle,
} from 'react-resizable-panels'
import { ActivityBar, type PanelId } from './ActivityBar'
import { cn } from '@/lib/utils'

interface IDELayoutProps {
  sidebar: ReactNode
  editor: ReactNode
  terminal: ReactNode
  header?: ReactNode
  statusBar?: ReactNode
}

export function IDELayout({
  sidebar,
  editor,
  terminal,
  header,
  statusBar,
}: IDELayoutProps) {
  const [activePanel, setActivePanel] = useState<PanelId | null>('explorer')
  const [sidebarVisible, setSidebarVisible] = useState(true)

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
        <PanelGroup direction="horizontal" className="flex-1">
          {/* Sidebar Panel */}
          {sidebarVisible && (
            <>
              <Panel
                id="sidebar"
                order={1}
                defaultSize={20}
                minSize={15}
                maxSize={40}
                className="bg-muted/20"
              >
                {sidebar}
              </Panel>
              <PanelResizeHandle
                className={cn(
                  'w-1 bg-border hover:bg-primary/50 transition-colors',
                  'data-[resize-handle-state=drag]:bg-primary'
                )}
              />
            </>
          )}

          {/* Editor + Terminal Area */}
          <Panel id="main" order={2} defaultSize={80}>
            <PanelGroup direction="vertical">
              {/* Editor Panel */}
              <Panel
                id="editor"
                order={1}
                defaultSize={70}
                minSize={30}
              >
                {editor}
              </Panel>

              <PanelResizeHandle
                className={cn(
                  'h-1 bg-border hover:bg-primary/50 transition-colors',
                  'data-[resize-handle-state=drag]:bg-primary'
                )}
              />

              {/* Terminal Panel */}
              <Panel
                id="terminal"
                order={2}
                defaultSize={30}
                minSize={10}
                maxSize={60}
                collapsible
              >
                {terminal}
              </Panel>
            </PanelGroup>
          </Panel>
        </PanelGroup>
      </div>

      {statusBar}
    </div>
  )
}
