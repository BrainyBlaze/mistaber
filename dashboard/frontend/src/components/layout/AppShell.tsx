/**
 * Main application shell layout.
 *
 * Uses the new IDE-style layout with resizable panels:
 * - ActivityBar (integrated in IDELayout)
 * - ExplorerPanel sidebar
 * - EditorTabs with Monaco editor
 * - BottomPanel with Terminal/Output/Problems
 */

import { IDELayout } from './IDELayout'
import { Header } from './Header'
import { StatusBar } from './StatusBar'
import { ConnectionBanner } from '@/components/ConnectionBanner'
import { ExplorerPanel } from '@/components/Sidebar/ExplorerPanel'
import { EditorTabs } from '@/components/Editor/EditorTabs'
import { BottomPanel } from '@/components/BottomPanel/BottomPanel'
import { MonacoEditor } from '@/components/Editor/MonacoEditor'
import { useEditorStore } from '@/stores/editorStore'
import { useDashboardStore } from '@/stores/dashboardStore'
import { KeyboardShortcutsDialog } from '@/components/KeyboardShortcutsDialog'
import { CommandPalette } from '@/components/CommandPalette'
import { useState, useCallback, useMemo } from 'react'
import { useKeyboardShortcuts } from '@/hooks/useKeyboardShortcuts'
import type { ShortcutAction } from '@/hooks/useKeyboardShortcuts'

type View =
  | 'sources'
  | 'query'
  | 'tests'
  | 'worlds'
  | 'checklist'
  | 'coverage'
  | 'files'
  | 'session'

/**
 * Ordered list of views corresponding to Alt+1 through Alt+8 shortcuts.
 */
const VIEW_ORDER: View[] = [
  'sources',
  'query',
  'tests',
  'worlds',
  'checklist',
  'coverage',
  'files',
  'session',
]

export function AppShell() {
  const [currentView, setCurrentView] = useState<View>('query')
  const [shortcutsOpen, setShortcutsOpen] = useState(false)
  const [commandPaletteOpen, setCommandPaletteOpen] = useState(false)
  const { currentWorld, setCurrentWorld, currentReference, terminalCollapsed } = useDashboardStore()
  const { tabs, activeTabId, openFile, closeTab, setActiveTab } = useEditorStore()

  const handleFileSelect = useCallback(
    (path: string) => {
      // Open file in editor tab
      openFile(
        path,
        path.split('/').pop() ?? path,
        <MonacoEditor
          value={`% Content of ${path}\n% TODO: Load from API`}
          onChange={() => {}}
          filename={path}
        />
      )
    },
    [openFile]
  )

  const handleShowShortcuts = useCallback(() => {
    setShortcutsOpen(true)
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
        category: 'navigation',
        handler: () => setCurrentView(view),
      })
    }

    // Ctrl+Enter: Run query via custom DOM event
    actions.push({
      key: 'ctrl+enter',
      label: 'Run query',
      category: 'query',
      handler: () => {
        document.dispatchEvent(new CustomEvent('mistaber:run-query'))
      },
    })

    // Ctrl+K: Open command palette
    actions.push({
      key: 'ctrl+k',
      label: 'Open command palette',
      category: 'global',
      handler: () => setCommandPaletteOpen(true),
    })

    // Ctrl+B: Toggle sidebar
    actions.push({
      key: 'ctrl+b',
      label: 'Toggle sidebar',
      category: 'global',
      handler: () => useDashboardStore.getState().toggleSidebar(),
    })

    // Shift+?: Show keyboard shortcuts help
    actions.push({
      key: 'shift+?',
      label: 'Show keyboard shortcuts',
      category: 'global',
      handler: () => setShortcutsOpen(true),
    })

    // Ctrl+`: Toggle terminal
    actions.push({
      key: 'ctrl+`',
      label: 'Toggle terminal',
      category: 'global',
      handler: () => useDashboardStore.getState().toggleTerminal(),
    })

    return actions
  }, [])

  useKeyboardShortcuts(shortcuts)

  return (
    <>
      <IDELayout
        header={
          <>
            <Header
              currentReference={currentReference}
              currentWorld={currentWorld}
              onWorldChange={setCurrentWorld}
              onShowShortcuts={handleShowShortcuts}
            />
            <ConnectionBanner />
          </>
        }
        sidebar={<ExplorerPanel onFileSelect={handleFileSelect} />}
        editor={
          <EditorTabs
            tabs={tabs}
            activeTabId={activeTabId}
            onTabChange={setActiveTab}
            onTabClose={closeTab}
          />
        }
        terminal={<BottomPanel />}
        statusBar={<StatusBar />}
        terminalCollapsed={terminalCollapsed}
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
  )
}
