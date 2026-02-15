// dashboard/frontend/src/components/layout/IDELayout.tsx
import { useState, useEffect, useRef, type ReactNode } from "react";
import { Panel, Group, Separator, usePanelRef } from "react-resizable-panels";
import { ActivityBar, type PanelId } from "./ActivityBar";
import { cn } from "@/lib/utils";

interface IDELayoutProps {
  sidebarContent: Partial<Record<PanelId, ReactNode>>;
  editor: ReactNode;
  terminal: ReactNode;
  header?: ReactNode;
  statusBar?: ReactNode;
  terminalCollapsed?: boolean;
  terminalMaximized?: boolean;
  activePanel?: PanelId;
  onPanelChange?: (panel: PanelId) => void;
  onSettingsClick?: () => void;
}

export function IDELayout({
  sidebarContent,
  editor,
  terminal,
  header,
  statusBar,
  terminalCollapsed = false,
  terminalMaximized = false,
  activePanel: controlledActivePanel,
  onPanelChange,
  onSettingsClick,
}: IDELayoutProps) {
  const [internalActivePanel, setInternalActivePanel] =
    useState<PanelId | null>("explorer");
  const activePanel = controlledActivePanel ?? internalActivePanel;
  const [sidebarVisible, setSidebarVisible] = useState(true);
  const terminalPanelRef = usePanelRef();
  const sidebarPanelRef = usePanelRef();

  // Sync terminal collapsed state with panel (skip initial mount)
  const terminalInitialized = useRef(false);
  useEffect(() => {
    if (!terminalInitialized.current) {
      terminalInitialized.current = true;
      return;
    }
    if (terminalPanelRef.current) {
      if (terminalCollapsed) {
        terminalPanelRef.current.collapse();
      } else {
        terminalPanelRef.current.expand();
      }
    }
  }, [terminalCollapsed, terminalPanelRef]);

  // Sync sidebar visibility with panel (skip initial mount)
  const sidebarInitialized = useRef(false);
  useEffect(() => {
    if (!sidebarInitialized.current) {
      sidebarInitialized.current = true;
      return;
    }
    if (sidebarPanelRef.current) {
      if (sidebarVisible) {
        sidebarPanelRef.current.expand();
      } else {
        sidebarPanelRef.current.collapse();
      }
    }
  }, [sidebarVisible, sidebarPanelRef]);

  const handlePanelChange = (panel: PanelId) => {
    if (activePanel === panel) {
      // Toggle sidebar visibility if clicking same panel
      setSidebarVisible(!sidebarVisible);
    } else {
      if (onPanelChange) {
        onPanelChange(panel);
      } else {
        setInternalActivePanel(panel);
      }
      setSidebarVisible(true);
    }
  };

  return (
    <div className="h-screen flex flex-col bg-background">
      {header}

      <div className="flex-1 flex overflow-hidden">
        {/* Activity Bar */}
        <ActivityBar
          activePanel={sidebarVisible ? activePanel : null}
          onPanelChange={handlePanelChange}
          onSettingsClick={onSettingsClick}
        />

        {/* Main Content Area */}
        <Group id="main-horizontal" orientation="horizontal" className="flex-1">
          {/* Sidebar Panel - always render, use collapse/expand for visibility */}
          <Panel
            panelRef={sidebarPanelRef}
            id="sidebar"
            defaultSize="15%"
            minSize="12%"
            maxSize="35%"
            collapsible
            collapsedSize="0%"
            className="bg-muted/20"
          >
            {activePanel && sidebarContent[activePanel]}
          </Panel>
          <Separator
            className={cn(
              "w-1 bg-border hover:bg-primary/50 transition-colors cursor-col-resize",
              "data-[separator=active]:bg-primary",
            )}
          />

          {/* Editor + Terminal Area */}
          <Panel
            id="main"
            defaultSize="85%"
            className="relative overflow-hidden"
          >
            <Group id="editor-terminal" orientation="vertical">
              {/* Editor Panel - hidden when terminal maximized */}
              <Panel
                id="editor"
                defaultSize="70%"
                minSize="10%"
                className={cn(terminalMaximized && "invisible")}
              >
                {editor}
              </Panel>

              <Separator
                className={cn(
                  "h-1 bg-border hover:bg-primary/50 transition-colors cursor-row-resize",
                  "data-[separator=active]:bg-primary",
                  terminalMaximized && "hidden",
                )}
              />

              {/* Terminal Panel */}
              <Panel
                panelRef={terminalPanelRef}
                id="terminal"
                defaultSize="30%"
                minSize="10%"
                maxSize="90%"
                collapsible
              >
                {/* When maximized, terminal fills the main panel area only */}
                <div
                  className={cn(
                    "h-full",
                    terminalMaximized && "absolute inset-0 z-50 bg-background",
                  )}
                >
                  {terminal}
                </div>
              </Panel>
            </Group>
          </Panel>
        </Group>
      </div>

      {statusBar}
    </div>
  );
}
