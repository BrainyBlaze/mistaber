/**
 * Main application shell layout.
 *
 * Uses the new IDE-style layout with resizable panels:
 * - ActivityBar (integrated in IDELayout)
 * - ExplorerPanel sidebar
 * - EditorTabs with Monaco editor
 * - BottomPanel with Terminal/Output/Problems
 */

import { IDELayout } from "./IDELayout";
import { Header } from "./Header";
import { StatusBar } from "./StatusBar";
import { ConnectionBanner } from "@/components/ConnectionBanner";
import {
  FileExplorer,
  useExpandCollapse,
} from "@/components/Sidebar/FileExplorer";
import { ChevronsUpDown, ChevronsDownUp, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { SessionsPanel } from "@/components/Sidebar/SessionsPanel";
import { CoverageSummary } from "@/components/Sidebar/CoverageSummary";
import { CoverageNavigation } from "@/components/Sidebar/CoverageNavigation";
import { SidebarSection } from "@/components/Sidebar/SidebarSection";
import { OntologySidebarPanel } from "@/components/Sidebar/OntologySidebarPanel";
import { TestsPanel } from "@/components/Sidebar/TestsPanel";
import { EditorTabs } from "@/components/Editor/EditorTabs";
import { BottomPanel } from "@/components/BottomPanel/BottomPanel";
import { EditorContent } from "@/components/Editor/EditorContent";
import {
  SessionView,
  SessionDetailView,
  OntologyView,
  SettingsView,
} from "@/components/EditorViews";
import { CoverageView } from "@/views/CoverageView";
import type { GqlSession } from "@/lib/graphql-operations";
import { useEditorStore } from "@/stores/editorStore";
import { useDashboardStore } from "@/stores/dashboardStore";
import { KeyboardShortcutsDialog } from "@/components/KeyboardShortcutsDialog";
import { CommandPalette } from "@/components/CommandPalette";
import { useSessions } from "@/hooks/useGraphQL";
import { useQueryClient } from "@tanstack/react-query";
import { useState, useCallback, useMemo, useEffect } from "react";
import { useKeyboardShortcuts } from "@/hooks/useKeyboardShortcuts";
import type { ShortcutAction } from "@/hooks/useKeyboardShortcuts";
import type { PanelId } from "./ActivityBar";

type View =
  | "sources"
  | "query"
  | "tests"
  | "worlds"
  | "checklist"
  | "coverage"
  | "files"
  | "session";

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
];

export function AppShell() {
  const [currentView, setCurrentView] = useState<View>("query");
  const [shortcutsOpen, setShortcutsOpen] = useState(false);
  const [commandPaletteOpen, setCommandPaletteOpen] = useState(false);
  const [activePanel, setActivePanel] = useState<PanelId>("session");
  const {
    terminalCollapsed,
    terminalMaximized,
    toggleTerminalMaximize,
    activeSessionId,
    setActiveSessionId,
  } = useDashboardStore();
  const { tabs, activeTabId, openFile, closeTab, setActiveTab } =
    useEditorStore();
  const { signal: expandSignal, expandAll, collapseAll } = useExpandCollapse();
  const queryClient = useQueryClient();
  const { data: sessions } = useSessions();

  const handleRefreshExplorer = useCallback(() => {
    queryClient.invalidateQueries({ queryKey: ["ontologyFiles"] });
    queryClient.invalidateQueries({ queryKey: ["ontologyGraph"] });
    queryClient.invalidateQueries({ queryKey: ["coverage"] });
  }, [queryClient]);

  // Clear activeSessionId if the session no longer exists (e.g., deleted on backend)
  useEffect(() => {
    if (activeSessionId && sessions) {
      const sessionExists = sessions.some((s) => s.id === activeSessionId);
      if (!sessionExists) {
        setActiveSessionId(null);
      }
    }
  }, [activeSessionId, sessions, setActiveSessionId]);

  const activeSession = useMemo(() => {
    if (!activeSessionId || !sessions) return null;
    return sessions.find((s) => s.id === activeSessionId) ?? null;
  }, [activeSessionId, sessions]);

  const activeWorktreePath = activeSession?.worktreePath ?? null;

  const handleFileSelect = useCallback(
    (path: string) => {
      openFile(
        path,
        path.split("/").pop() ?? path,
        <EditorContent filePath={path} />,
      );
    },
    [openFile],
  );

  const handleShowShortcuts = useCallback(() => {
    setShortcutsOpen(true);
  }, []);

  // Open editor view when panel changes (for panels that have main views)
  const handlePanelChange = useCallback(
    (panel: PanelId) => {
      setActivePanel(panel);

      // Open corresponding editor view for panels that have them
      const viewConfigs: Partial<
        Record<PanelId, { id: string; title: string; content: React.ReactNode }>
      > = {
        session: {
          id: "session-view",
          title: "Sessions",
          content: <SessionView />,
        },
        coverage: {
          id: "coverage-view",
          title: "Coverage",
          content: <CoverageView />,
        },
        ontology: {
          id: "ontology-view",
          title: "Ontology",
          content: <OntologyView />,
        },
      };

      const config = viewConfigs[panel];
      if (config) {
        openFile(config.id, config.title, config.content);
      }
    },
    [openFile],
  );

  // Open settings view
  const handleOpenSettings = useCallback(() => {
    openFile("settings-view", "Settings", <SettingsView />);
  }, [openFile]);

  // Open session detail view when a session is selected from sidebar
  const handleSessionSelect = useCallback(
    (session: GqlSession) => {
      // Open the session detail view
      openFile(
        `session-${session.id}`,
        session.seif,
        <SessionDetailView sessionId={session.id} />,
      );
      // Set active session for terminal connection
      setActiveSessionId(session.id);
    },
    [openFile, setActiveSessionId],
  );

  // Build the keyboard shortcuts array with handlers
  const shortcuts = useMemo<ShortcutAction[]>(() => {
    const actions: ShortcutAction[] = [];

    // Alt+1..8: Navigate to views
    for (let i = 0; i < VIEW_ORDER.length; i++) {
      const view = VIEW_ORDER[i];
      actions.push({
        key: `alt+${i + 1}`,
        label: `Go to ${view.charAt(0).toUpperCase() + view.slice(1)}`,
        category: "navigation",
        handler: () => setCurrentView(view),
      });
    }

    // Ctrl+Enter: Run query via custom DOM event
    actions.push({
      key: "ctrl+enter",
      label: "Run query",
      category: "query",
      handler: () => {
        document.dispatchEvent(new CustomEvent("mistaber:run-query"));
      },
    });

    // Ctrl+K: Open command palette
    actions.push({
      key: "ctrl+k",
      label: "Open command palette",
      category: "global",
      handler: () => setCommandPaletteOpen(true),
    });

    // Ctrl+B: Toggle sidebar
    actions.push({
      key: "ctrl+b",
      label: "Toggle sidebar",
      category: "global",
      handler: () => useDashboardStore.getState().toggleSidebar(),
    });

    // Shift+?: Show keyboard shortcuts help
    actions.push({
      key: "shift+?",
      label: "Show keyboard shortcuts",
      category: "global",
      handler: () => setShortcutsOpen(true),
    });

    // Ctrl+`: Toggle terminal
    actions.push({
      key: "ctrl+`",
      label: "Toggle terminal",
      category: "global",
      handler: () => useDashboardStore.getState().toggleTerminal(),
    });

    return actions;
  }, []);

  useKeyboardShortcuts(shortcuts);

  // Sidebar content for each panel - all use consistent SidebarSection pattern
  const sidebarContent: Partial<Record<PanelId, React.ReactNode>> = {
    explorer: (
      <SidebarSection
        title="Explorer"
        action={
          <div className="flex items-center gap-0.5">
            <Button
              variant="ghost"
              size="sm"
              className="h-5 w-5 p-0"
              title="Refresh files"
              onClick={handleRefreshExplorer}
            >
              <RefreshCw className="size-3.5" />
            </Button>
            <Button
              variant="ghost"
              size="sm"
              className="h-5 w-5 p-0"
              title="Expand all"
              onClick={expandAll}
            >
              <ChevronsUpDown className="size-3.5" />
            </Button>
            <Button
              variant="ghost"
              size="sm"
              className="h-5 w-5 p-0"
              title="Collapse all"
              onClick={collapseAll}
            >
              <ChevronsDownUp className="size-3.5" />
            </Button>
          </div>
        }
      >
        <FileExplorer
          onFileSelect={handleFileSelect}
          expandSignal={expandSignal}
        />
      </SidebarSection>
    ),
    tests: (
      <TestsPanel
        sessionId={activeSessionId}
        worktreePath={activeWorktreePath}
        onFileSelect={handleFileSelect}
      />
    ),
    session: <SessionsPanel onSessionSelect={handleSessionSelect} />,
    coverage: (
      <div className="flex flex-col h-full">
        {/* Navigation section */}
        <SidebarSection
          title="Coverage"
          className="flex-1 min-h-0"
          action={
            <Button
              variant="ghost"
              size="sm"
              className="h-5 w-5 p-0"
              title="Refresh coverage"
              onClick={() => {
                queryClient.invalidateQueries({ queryKey: ["corpusCoverage"] });
                queryClient.invalidateQueries({ queryKey: ["sessions"] });
              }}
            >
              <RefreshCw className="size-3.5" />
            </Button>
          }
        >
          <CoverageNavigation />
        </SidebarSection>
        {/* Summary section */}
        <div className="shrink-0 border-t">
          <div className="p-3 border-b">
            <h3 className="text-sm font-semibold">Quick Stats</h3>
          </div>
          <CoverageSummary />
        </div>
      </div>
    ),
    ontology: (
      <SidebarSection title="Ontology">
        <OntologySidebarPanel />
      </SidebarSection>
    ),
  };

  return (
    <>
      <IDELayout
        header={
          <>
            <Header onShowShortcuts={handleShowShortcuts} />
            <ConnectionBanner />
          </>
        }
        sidebarContent={sidebarContent}
        activePanel={activePanel}
        onPanelChange={handlePanelChange}
        onSettingsClick={handleOpenSettings}
        editor={
          <EditorTabs
            tabs={tabs}
            activeTabId={activeTabId}
            onTabChange={setActiveTab}
            onTabClose={closeTab}
          />
        }
        terminal={
          <BottomPanel
            onMaximize={toggleTerminalMaximize}
            isMaximized={terminalMaximized}
            sessionId={activeSessionId}
            sessionName={activeSession?.name ?? null}
          />
        }
        statusBar={<StatusBar />}
        terminalCollapsed={terminalCollapsed}
        terminalMaximized={terminalMaximized}
      />

      <KeyboardShortcutsDialog
        open={shortcutsOpen}
        onOpenChange={setShortcutsOpen}
      />
      <CommandPalette
        open={commandPaletteOpen}
        onOpenChange={setCommandPaletteOpen}
        currentView={currentView}
        onViewChange={setCurrentView}
      />
    </>
  );
}
