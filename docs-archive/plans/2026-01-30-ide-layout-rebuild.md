# Mistaber IDE Layout Rebuild Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Transform the current dashboard layout into a VS Code-style IDE with resizable panels, activity bar, explorer sidebar, tabbed editor area, and integrated terminal.

**Architecture:** Replace the current flat layout with `react-resizable-panels` for three-zone layout (Activity Bar + Sidebar | Main Editor | Terminal). The existing `Sidebar/Sidebar.tsx` (Explorer panels) will be wired up properly. Add Monaco editor for ASP files. Fix terminal PTY issues.

**Tech Stack:** react-resizable-panels, @monaco-editor/react, xterm.js (existing), shadcn/ui (existing)

---

## Current State Analysis

**Problem:** Two Sidebar components exist but the wrong one is used:
- `layout/Sidebar.tsx` - Nav buttons only (CURRENTLY USED) ❌
- `Sidebar/Sidebar.tsx` - Explorer/Worlds/Sessions panels (NOT USED) ✓

**Target Layout (VS Code style):**
```
┌─────────────────────────────────────────────────────────────────┐
│  Header (breadcrumbs, world selector)                           │
├────┬──────────────┬─────────────────────────────────────────────┤
│ A  │   Sidebar    │              Editor Area                    │
│ c  │  (Explorer,  │  ┌─────────────────────────────────────┐   │
│ t  │   Worlds,    │  │  [Tab1] [Tab2] [Tab3]               │   │
│ i  │   Sessions,  │  ├─────────────────────────────────────┤   │
│ v  │   Coverage)  │  │                                     │   │
│ i  │              │  │     Monaco Editor / View Content    │   │
│ t  │  Resizable   │  │                                     │   │
│ y  │   ◀──────▶   │  └─────────────────────────────────────┘   │
│    │              │                                             │
│ B  │              ├─────────────────────────────────────────────┤
│ a  │              │  [Terminal] [Output] [Problems]             │
│ r  │              │  ──────────────────────────────────────────│
│    │              │  $ claude                    (Resizable ▲▼) │
│    │              │  Claude Code v2.x                           │
│    │              │  > _                                        │
├────┴──────────────┴─────────────────────────────────────────────┤
│  Status Bar                                                      │
└─────────────────────────────────────────────────────────────────┘
```

**Bottom Panel Tabs:**
- **Terminal** - Interactive bash/Claude Code shell
- **Output** - Test results, query execution results, build logs
- **Problems** - Validation errors, ASP warnings

---

## Task 1: Install Dependencies

**Files:**
- Modify: `dashboard/frontend/package.json`

**Step 1: Add react-resizable-panels and Monaco editor**

```bash
cd /home/dev/prj/hsrs/dashboard/frontend
npm install react-resizable-panels @monaco-editor/react
```

**Step 2: Verify installation**

```bash
npm ls react-resizable-panels @monaco-editor/react
```
Expected: Both packages listed without errors

**Step 3: Commit**

```bash
git add package.json package-lock.json
git commit -m "chore(deps): add react-resizable-panels and monaco-editor"
```

---

## Task 2: Create Activity Bar Component

**Files:**
- Create: `dashboard/frontend/src/components/layout/ActivityBar.tsx`
- Create: `dashboard/frontend/src/components/layout/ActivityBar.test.tsx`

**Step 1: Write the test**

```typescript
// dashboard/frontend/src/components/layout/ActivityBar.test.tsx
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { ActivityBar } from './ActivityBar'

describe('ActivityBar', () => {
  it('renders activity icons', () => {
    render(<ActivityBar activePanel="explorer" onPanelChange={() => {}} />)
    expect(screen.getByRole('button', { name: /explorer/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /search/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /worlds/i })).toBeInTheDocument()
  })

  it('calls onPanelChange when icon clicked', () => {
    const onChange = vi.fn()
    render(<ActivityBar activePanel="explorer" onPanelChange={onChange} />)
    fireEvent.click(screen.getByRole('button', { name: /search/i }))
    expect(onChange).toHaveBeenCalledWith('search')
  })

  it('highlights active panel', () => {
    render(<ActivityBar activePanel="explorer" onPanelChange={() => {}} />)
    const explorerBtn = screen.getByRole('button', { name: /explorer/i })
    expect(explorerBtn).toHaveClass('bg-primary/10')
  })
})
```

**Step 2: Run test to verify it fails**

```bash
cd /home/dev/prj/hsrs/dashboard/frontend
npm test -- --run src/components/layout/ActivityBar.test.tsx
```
Expected: FAIL - module not found

**Step 3: Implement ActivityBar**

```typescript
// dashboard/frontend/src/components/layout/ActivityBar.tsx
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import {
  Files,
  Search,
  Globe,
  FlaskConical,
  BarChart3,
  Settings,
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

export type PanelId = 'explorer' | 'search' | 'worlds' | 'tests' | 'coverage' | 'settings'

interface ActivityItem {
  id: PanelId
  label: string
  icon: LucideIcon
}

const ACTIVITY_ITEMS: ActivityItem[] = [
  { id: 'explorer', label: 'Explorer', icon: Files },
  { id: 'search', label: 'Search', icon: Search },
  { id: 'worlds', label: 'Worlds', icon: Globe },
  { id: 'tests', label: 'Tests', icon: FlaskConical },
  { id: 'coverage', label: 'Coverage', icon: BarChart3 },
]

interface ActivityBarProps {
  activePanel: PanelId | null
  onPanelChange: (panel: PanelId) => void
}

export function ActivityBar({ activePanel, onPanelChange }: ActivityBarProps) {
  return (
    <div className="flex flex-col items-center w-12 bg-muted/30 border-r py-2 gap-1">
      {ACTIVITY_ITEMS.map((item) => {
        const Icon = item.icon
        const isActive = activePanel === item.id
        return (
          <Tooltip key={item.id}>
            <TooltipTrigger asChild>
              <Button
                variant="ghost"
                size="icon"
                aria-label={item.label}
                className={cn(
                  'size-10 rounded-md',
                  isActive
                    ? 'bg-primary/10 text-primary border-l-2 border-primary'
                    : 'text-muted-foreground hover:text-foreground'
                )}
                onClick={() => onPanelChange(item.id)}
              >
                <Icon className="size-5" />
              </Button>
            </TooltipTrigger>
            <TooltipContent side="right">{item.label}</TooltipContent>
          </Tooltip>
        )
      })}

      <div className="flex-1" />

      <Tooltip>
        <TooltipTrigger asChild>
          <Button
            variant="ghost"
            size="icon"
            aria-label="Settings"
            className="size-10 text-muted-foreground hover:text-foreground"
          >
            <Settings className="size-5" />
          </Button>
        </TooltipTrigger>
        <TooltipContent side="right">Settings</TooltipContent>
      </Tooltip>
    </div>
  )
}
```

**Step 4: Run test to verify it passes**

```bash
npm test -- --run src/components/layout/ActivityBar.test.tsx
```
Expected: PASS

**Step 5: Commit**

```bash
git add src/components/layout/ActivityBar.tsx src/components/layout/ActivityBar.test.tsx
git commit -m "feat(layout): add ActivityBar component for VS Code-style navigation"
```

---

## Task 3: Create IDE Layout Shell

**Files:**
- Create: `dashboard/frontend/src/components/layout/IDELayout.tsx`
- Create: `dashboard/frontend/src/components/layout/IDELayout.test.tsx`

**Step 1: Write the test**

```typescript
// dashboard/frontend/src/components/layout/IDELayout.test.tsx
import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { IDELayout } from './IDELayout'

// Mock the panel components
vi.mock('react-resizable-panels', () => ({
  Panel: ({ children }: { children: React.ReactNode }) => <div data-testid="panel">{children}</div>,
  PanelGroup: ({ children }: { children: React.ReactNode }) => <div data-testid="panel-group">{children}</div>,
  PanelResizeHandle: () => <div data-testid="resize-handle" />,
}))

describe('IDELayout', () => {
  it('renders activity bar', () => {
    render(
      <IDELayout
        sidebar={<div>Sidebar</div>}
        editor={<div>Editor</div>}
        terminal={<div>Terminal</div>}
      />
    )
    expect(screen.getByRole('button', { name: /explorer/i })).toBeInTheDocument()
  })

  it('renders all panels', () => {
    render(
      <IDELayout
        sidebar={<div>Sidebar Content</div>}
        editor={<div>Editor Content</div>}
        terminal={<div>Terminal Content</div>}
      />
    )
    expect(screen.getByText('Sidebar Content')).toBeInTheDocument()
    expect(screen.getByText('Editor Content')).toBeInTheDocument()
    expect(screen.getByText('Terminal Content')).toBeInTheDocument()
  })

  it('renders resize handles', () => {
    render(
      <IDELayout
        sidebar={<div>Sidebar</div>}
        editor={<div>Editor</div>}
        terminal={<div>Terminal</div>}
      />
    )
    const handles = screen.getAllByTestId('resize-handle')
    expect(handles.length).toBeGreaterThanOrEqual(2) // sidebar and terminal handles
  })
})
```

**Step 2: Run test to verify it fails**

```bash
npm test -- --run src/components/layout/IDELayout.test.tsx
```
Expected: FAIL - module not found

**Step 3: Implement IDELayout**

```typescript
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
```

**Step 4: Run test to verify it passes**

```bash
npm test -- --run src/components/layout/IDELayout.test.tsx
```
Expected: PASS

**Step 5: Commit**

```bash
git add src/components/layout/IDELayout.tsx src/components/layout/IDELayout.test.tsx
git commit -m "feat(layout): add IDELayout with resizable panels"
```

---

## Task 4: Create Tabbed Editor Container

**Files:**
- Create: `dashboard/frontend/src/components/Editor/EditorTabs.tsx`
- Create: `dashboard/frontend/src/components/Editor/EditorTabs.test.tsx`

**Step 1: Write the test**

```typescript
// dashboard/frontend/src/components/Editor/EditorTabs.test.tsx
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { EditorTabs } from './EditorTabs'

describe('EditorTabs', () => {
  const mockTabs = [
    { id: '1', title: 'file1.lp', content: <div>Content 1</div> },
    { id: '2', title: 'file2.lp', content: <div>Content 2</div> },
  ]

  it('renders tabs', () => {
    render(<EditorTabs tabs={mockTabs} activeTabId="1" onTabChange={() => {}} onTabClose={() => {}} />)
    expect(screen.getByText('file1.lp')).toBeInTheDocument()
    expect(screen.getByText('file2.lp')).toBeInTheDocument()
  })

  it('shows active tab content', () => {
    render(<EditorTabs tabs={mockTabs} activeTabId="1" onTabChange={() => {}} onTabClose={() => {}} />)
    expect(screen.getByText('Content 1')).toBeInTheDocument()
  })

  it('calls onTabChange when tab clicked', () => {
    const onChange = vi.fn()
    render(<EditorTabs tabs={mockTabs} activeTabId="1" onTabChange={onChange} onTabClose={() => {}} />)
    fireEvent.click(screen.getByText('file2.lp'))
    expect(onChange).toHaveBeenCalledWith('2')
  })

  it('calls onTabClose when close button clicked', () => {
    const onClose = vi.fn()
    render(<EditorTabs tabs={mockTabs} activeTabId="1" onTabChange={() => {}} onTabClose={onClose} />)
    const closeButtons = screen.getAllByRole('button', { name: /close/i })
    fireEvent.click(closeButtons[0])
    expect(onClose).toHaveBeenCalledWith('1')
  })
})
```

**Step 2: Run test to verify it fails**

```bash
npm test -- --run src/components/Editor/EditorTabs.test.tsx
```
Expected: FAIL - module not found

**Step 3: Implement EditorTabs**

```typescript
// dashboard/frontend/src/components/Editor/EditorTabs.tsx
import { type ReactNode } from 'react'
import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'
import { ScrollArea, ScrollBar } from '@/components/ui/scroll-area'
import { X, FileCode } from 'lucide-react'

export interface EditorTab {
  id: string
  title: string
  content: ReactNode
  isDirty?: boolean
}

interface EditorTabsProps {
  tabs: EditorTab[]
  activeTabId: string | null
  onTabChange: (tabId: string) => void
  onTabClose: (tabId: string) => void
}

export function EditorTabs({
  tabs,
  activeTabId,
  onTabChange,
  onTabClose,
}: EditorTabsProps) {
  const activeTab = tabs.find((t) => t.id === activeTabId)

  if (tabs.length === 0) {
    return (
      <div className="h-full flex items-center justify-center text-muted-foreground">
        <div className="text-center">
          <FileCode className="size-12 mx-auto mb-2 opacity-50" />
          <p>No files open</p>
          <p className="text-sm">Select a file from the explorer</p>
        </div>
      </div>
    )
  }

  return (
    <div className="h-full flex flex-col">
      {/* Tab Bar */}
      <div className="border-b bg-muted/30">
        <ScrollArea className="w-full">
          <div className="flex">
            {tabs.map((tab) => (
              <div
                key={tab.id}
                className={cn(
                  'group flex items-center gap-1 px-3 py-1.5 border-r cursor-pointer',
                  'text-sm select-none',
                  activeTabId === tab.id
                    ? 'bg-background text-foreground'
                    : 'text-muted-foreground hover:text-foreground hover:bg-muted/50'
                )}
                onClick={() => onTabChange(tab.id)}
              >
                <FileCode className="size-3.5 shrink-0" />
                <span className="truncate max-w-32">{tab.title}</span>
                {tab.isDirty && (
                  <span className="size-2 rounded-full bg-primary" />
                )}
                <Button
                  variant="ghost"
                  size="icon"
                  className="size-4 ml-1 opacity-0 group-hover:opacity-100"
                  onClick={(e) => {
                    e.stopPropagation()
                    onTabClose(tab.id)
                  }}
                  aria-label={`Close ${tab.title}`}
                >
                  <X className="size-3" />
                </Button>
              </div>
            ))}
          </div>
          <ScrollBar orientation="horizontal" />
        </ScrollArea>
      </div>

      {/* Content Area */}
      <div className="flex-1 overflow-hidden">
        {activeTab?.content}
      </div>
    </div>
  )
}
```

**Step 4: Run test to verify it passes**

```bash
npm test -- --run src/components/Editor/EditorTabs.test.tsx
```
Expected: PASS

**Step 5: Commit**

```bash
mkdir -p src/components/Editor
git add src/components/Editor/EditorTabs.tsx src/components/Editor/EditorTabs.test.tsx
git commit -m "feat(editor): add EditorTabs component for tabbed interface"
```

---

## Task 5: Create Monaco Editor Wrapper

**Files:**
- Create: `dashboard/frontend/src/components/Editor/MonacoEditor.tsx`
- Create: `dashboard/frontend/src/components/Editor/MonacoEditor.test.tsx`

**Step 1: Write the test**

```typescript
// dashboard/frontend/src/components/Editor/MonacoEditor.test.tsx
import { describe, it, expect, vi } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MonacoEditor } from './MonacoEditor'

// Mock Monaco Editor
vi.mock('@monaco-editor/react', () => ({
  default: ({ value, onChange, language }: any) => (
    <div data-testid="monaco-editor" data-language={language}>
      <textarea
        value={value}
        onChange={(e) => onChange?.(e.target.value)}
        data-testid="monaco-textarea"
      />
    </div>
  ),
}))

describe('MonacoEditor', () => {
  it('renders monaco editor', () => {
    render(<MonacoEditor value="test" onChange={() => {}} />)
    expect(screen.getByTestId('monaco-editor')).toBeInTheDocument()
  })

  it('displays the value', () => {
    render(<MonacoEditor value="% ASP code" onChange={() => {}} />)
    expect(screen.getByTestId('monaco-textarea')).toHaveValue('% ASP code')
  })

  it('uses clingo language for .lp files', () => {
    render(<MonacoEditor value="" onChange={() => {}} filename="test.lp" />)
    expect(screen.getByTestId('monaco-editor')).toHaveAttribute('data-language', 'clingo')
  })
})
```

**Step 2: Run test to verify it fails**

```bash
npm test -- --run src/components/Editor/MonacoEditor.test.tsx
```
Expected: FAIL - module not found

**Step 3: Implement MonacoEditor**

```typescript
// dashboard/frontend/src/components/Editor/MonacoEditor.tsx
import Editor, { type OnMount } from '@monaco-editor/react'
import { useCallback, useRef } from 'react'
import type { editor } from 'monaco-editor'

interface MonacoEditorProps {
  value: string
  onChange: (value: string) => void
  filename?: string
  readOnly?: boolean
}

// Detect language from filename
function getLanguage(filename?: string): string {
  if (!filename) return 'plaintext'
  if (filename.endsWith('.lp') || filename.endsWith('.asp')) return 'clingo'
  if (filename.endsWith('.yaml') || filename.endsWith('.yml')) return 'yaml'
  if (filename.endsWith('.json')) return 'json'
  if (filename.endsWith('.md')) return 'markdown'
  if (filename.endsWith('.py')) return 'python'
  return 'plaintext'
}

export function MonacoEditor({
  value,
  onChange,
  filename,
  readOnly = false,
}: MonacoEditorProps) {
  const editorRef = useRef<editor.IStandaloneCodeEditor | null>(null)

  const handleMount: OnMount = useCallback((editor, monaco) => {
    editorRef.current = editor

    // Register Clingo/ASP language if not exists
    if (!monaco.languages.getLanguages().some((l) => l.id === 'clingo')) {
      monaco.languages.register({ id: 'clingo' })
      monaco.languages.setMonarchTokensProvider('clingo', {
        tokenizer: {
          root: [
            [/%.*$/, 'comment'],
            [/#[a-z]+/, 'keyword'],
            [/:-|:~|\.|,|;|\|/, 'delimiter'],
            [/not\b/, 'keyword'],
            [/[A-Z][a-zA-Z0-9_]*/, 'variable'],
            [/[a-z][a-zA-Z0-9_]*/, 'identifier'],
            [/\d+/, 'number'],
            [/"[^"]*"/, 'string'],
          ],
        },
      })
    }
  }, [])

  const language = getLanguage(filename)

  return (
    <Editor
      height="100%"
      language={language}
      value={value}
      onChange={(val) => onChange(val ?? '')}
      onMount={handleMount}
      theme="vs-dark"
      options={{
        readOnly,
        minimap: { enabled: false },
        fontSize: 14,
        fontFamily: 'JetBrains Mono, Menlo, Monaco, monospace',
        lineNumbers: 'on',
        scrollBeyondLastLine: false,
        automaticLayout: true,
        tabSize: 2,
      }}
    />
  )
}
```

**Step 4: Run test to verify it passes**

```bash
npm test -- --run src/components/Editor/MonacoEditor.test.tsx
```
Expected: PASS

**Step 5: Commit**

```bash
git add src/components/Editor/MonacoEditor.tsx src/components/Editor/MonacoEditor.test.tsx
git commit -m "feat(editor): add MonacoEditor with ASP/Clingo syntax support"
```

---

## Task 6: Create Explorer Sidebar Panel

**Files:**
- Create: `dashboard/frontend/src/components/Sidebar/ExplorerPanel.tsx`
- Modify: `dashboard/frontend/src/components/Sidebar/FileExplorer.tsx` (wire to real API)

**Step 1: Create ExplorerPanel wrapper**

```typescript
// dashboard/frontend/src/components/Sidebar/ExplorerPanel.tsx
import { ScrollArea } from '@/components/ui/scroll-area'
import { Input } from '@/components/ui/input'
import { Search } from 'lucide-react'
import { FileExplorer } from './FileExplorer'
import { WorldsPanel } from './WorldsPanel'
import { SessionsPanel } from './SessionsPanel'
import { CoverageSummary } from './CoverageSummary'
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from '@/components/ui/collapsible'
import { ChevronDown, FolderOpen, Globe, FileText, BarChart3 } from 'lucide-react'
import { useState } from 'react'
import { cn } from '@/lib/utils'

interface SectionProps {
  title: string
  icon: React.ReactNode
  children: React.ReactNode
  defaultOpen?: boolean
}

function Section({ title, icon, children, defaultOpen = true }: SectionProps) {
  const [isOpen, setIsOpen] = useState(defaultOpen)

  return (
    <Collapsible open={isOpen} onOpenChange={setIsOpen}>
      <CollapsibleTrigger className="flex items-center gap-2 w-full px-3 py-2 text-xs font-semibold uppercase tracking-wider text-muted-foreground hover:text-foreground">
        <ChevronDown className={cn('size-3 transition-transform', !isOpen && '-rotate-90')} />
        {icon}
        <span>{title}</span>
      </CollapsibleTrigger>
      <CollapsibleContent>{children}</CollapsibleContent>
    </Collapsible>
  )
}

interface ExplorerPanelProps {
  onFileSelect?: (path: string) => void
  onSessionSelect?: (sessionId: string) => void
}

export function ExplorerPanel({ onFileSelect, onSessionSelect }: ExplorerPanelProps) {
  const [searchQuery, setSearchQuery] = useState('')

  return (
    <div className="h-full flex flex-col">
      {/* Search */}
      <div className="p-2 border-b">
        <div className="relative">
          <Search className="absolute left-2 top-1/2 -translate-y-1/2 size-3.5 text-muted-foreground" />
          <Input
            type="search"
            placeholder="Search files..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="h-7 pl-7 text-xs"
          />
        </div>
      </div>

      {/* Scrollable sections */}
      <ScrollArea className="flex-1">
        <Section title="Explorer" icon={<FolderOpen className="size-3.5" />}>
          <FileExplorer onFileSelect={onFileSelect} filter={searchQuery} />
        </Section>

        <Section title="Worlds" icon={<Globe className="size-3.5" />}>
          <WorldsPanel />
        </Section>

        <Section title="Sessions" icon={<FileText className="size-3.5" />}>
          <SessionsPanel onSessionSelect={onSessionSelect} />
        </Section>

        <Section title="Coverage" icon={<BarChart3 className="size-3.5" />} defaultOpen={false}>
          <CoverageSummary />
        </Section>
      </ScrollArea>
    </div>
  )
}
```

**Step 2: Update FileExplorer to accept filter prop**

Add `filter?: string` prop to FileExplorer and filter the tree based on it.

**Step 3: Run existing tests**

```bash
npm test -- --run src/components/Sidebar/
```
Expected: PASS

**Step 4: Commit**

```bash
git add src/components/Sidebar/
git commit -m "feat(sidebar): add ExplorerPanel with collapsible sections"
```

---

## Task 7: Create Bottom Panel with Tabs (Terminal/Output/Problems)

**Files:**
- Create: `dashboard/frontend/src/components/BottomPanel/BottomPanel.tsx`
- Create: `dashboard/frontend/src/components/BottomPanel/BottomPanel.test.tsx`
- Create: `dashboard/frontend/src/components/BottomPanel/OutputPanel.tsx`
- Create: `dashboard/frontend/src/components/BottomPanel/ProblemsPanel.tsx`
- Create: `dashboard/frontend/src/stores/outputStore.ts`

**Step 1: Create output store for test/query results**

```typescript
// dashboard/frontend/src/stores/outputStore.ts
import { create } from 'zustand'

export interface OutputEntry {
  id: string
  timestamp: Date
  type: 'query' | 'test' | 'build' | 'info' | 'error'
  title: string
  content: string
  duration?: number
}

export interface Problem {
  id: string
  severity: 'error' | 'warning' | 'info'
  message: string
  file?: string
  line?: number
  column?: number
}

interface OutputState {
  entries: OutputEntry[]
  problems: Problem[]
  addEntry: (entry: Omit<OutputEntry, 'id' | 'timestamp'>) => void
  addProblem: (problem: Omit<Problem, 'id'>) => void
  clearEntries: () => void
  clearProblems: () => void
}

export const useOutputStore = create<OutputState>((set) => ({
  entries: [],
  problems: [],

  addEntry: (entry) =>
    set((state) => ({
      entries: [
        { ...entry, id: crypto.randomUUID(), timestamp: new Date() },
        ...state.entries,
      ].slice(0, 100), // Keep last 100 entries
    })),

  addProblem: (problem) =>
    set((state) => ({
      problems: [{ ...problem, id: crypto.randomUUID() }, ...state.problems],
    })),

  clearEntries: () => set({ entries: [] }),
  clearProblems: () => set({ problems: [] }),
}))
```

**Step 2: Create OutputPanel component**

```typescript
// dashboard/frontend/src/components/BottomPanel/OutputPanel.tsx
import { useOutputStore, type OutputEntry } from '@/stores/outputStore'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Button } from '@/components/ui/button'
import { Trash2, Search, FlaskConical, Zap, Info, AlertCircle } from 'lucide-react'
import { cn } from '@/lib/utils'

function EntryIcon({ type }: { type: OutputEntry['type'] }) {
  switch (type) {
    case 'query':
      return <Search className="size-3.5 text-blue-500" />
    case 'test':
      return <FlaskConical className="size-3.5 text-green-500" />
    case 'build':
      return <Zap className="size-3.5 text-yellow-500" />
    case 'error':
      return <AlertCircle className="size-3.5 text-red-500" />
    default:
      return <Info className="size-3.5 text-muted-foreground" />
  }
}

export function OutputPanel() {
  const { entries, clearEntries } = useOutputStore()

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center justify-between px-3 py-1 border-b">
        <span className="text-xs text-muted-foreground">
          {entries.length} entries
        </span>
        <Button
          variant="ghost"
          size="icon"
          className="size-6"
          onClick={clearEntries}
          title="Clear output"
        >
          <Trash2 className="size-3.5" />
        </Button>
      </div>
      <ScrollArea className="flex-1">
        <div className="p-2 space-y-2 font-mono text-xs">
          {entries.length === 0 ? (
            <p className="text-muted-foreground text-center py-4">
              No output yet. Run a query or test to see results.
            </p>
          ) : (
            entries.map((entry) => (
              <div
                key={entry.id}
                className="border rounded-md p-2 bg-muted/30"
              >
                <div className="flex items-center gap-2 mb-1">
                  <EntryIcon type={entry.type} />
                  <span className="font-medium">{entry.title}</span>
                  {entry.duration && (
                    <span className="text-muted-foreground ml-auto">
                      {entry.duration}ms
                    </span>
                  )}
                </div>
                <pre className="whitespace-pre-wrap text-muted-foreground overflow-x-auto">
                  {entry.content}
                </pre>
              </div>
            ))
          )}
        </div>
      </ScrollArea>
    </div>
  )
}
```

**Step 3: Create ProblemsPanel component**

```typescript
// dashboard/frontend/src/components/BottomPanel/ProblemsPanel.tsx
import { useOutputStore, type Problem } from '@/stores/outputStore'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Button } from '@/components/ui/button'
import { Trash2, AlertCircle, AlertTriangle, Info, FileCode } from 'lucide-react'
import { cn } from '@/lib/utils'

function SeverityIcon({ severity }: { severity: Problem['severity'] }) {
  switch (severity) {
    case 'error':
      return <AlertCircle className="size-4 text-red-500" />
    case 'warning':
      return <AlertTriangle className="size-4 text-yellow-500" />
    default:
      return <Info className="size-4 text-blue-500" />
  }
}

export function ProblemsPanel() {
  const { problems, clearProblems } = useOutputStore()

  const errorCount = problems.filter((p) => p.severity === 'error').length
  const warningCount = problems.filter((p) => p.severity === 'warning').length

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center justify-between px-3 py-1 border-b">
        <div className="flex items-center gap-3 text-xs">
          <span className="flex items-center gap-1">
            <AlertCircle className="size-3.5 text-red-500" />
            {errorCount}
          </span>
          <span className="flex items-center gap-1">
            <AlertTriangle className="size-3.5 text-yellow-500" />
            {warningCount}
          </span>
        </div>
        <Button
          variant="ghost"
          size="icon"
          className="size-6"
          onClick={clearProblems}
          title="Clear problems"
        >
          <Trash2 className="size-3.5" />
        </Button>
      </div>
      <ScrollArea className="flex-1">
        <div className="divide-y">
          {problems.length === 0 ? (
            <p className="text-muted-foreground text-center py-4 text-xs">
              No problems detected.
            </p>
          ) : (
            problems.map((problem) => (
              <button
                key={problem.id}
                className="w-full flex items-start gap-2 px-3 py-2 text-left hover:bg-muted/50 text-xs"
              >
                <SeverityIcon severity={problem.severity} />
                <div className="flex-1 min-w-0">
                  <p className="truncate">{problem.message}</p>
                  {problem.file && (
                    <p className="text-muted-foreground flex items-center gap-1 mt-0.5">
                      <FileCode className="size-3" />
                      {problem.file}
                      {problem.line && `:${problem.line}`}
                      {problem.column && `:${problem.column}`}
                    </p>
                  )}
                </div>
              </button>
            ))
          )}
        </div>
      </ScrollArea>
    </div>
  )
}
```

**Step 4: Create BottomPanel with tabs**

```typescript
// dashboard/frontend/src/components/BottomPanel/BottomPanel.tsx
import { useState } from 'react'
import { Terminal } from '@/components/Terminal/Terminal'
import { OutputPanel } from './OutputPanel'
import { ProblemsPanel } from './ProblemsPanel'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'
import {
  TerminalSquare,
  ScrollText,
  AlertCircle,
  X,
  Maximize2,
  ChevronDown,
  ChevronUp,
} from 'lucide-react'
import { useOutputStore } from '@/stores/outputStore'

type BottomTab = 'terminal' | 'output' | 'problems'

interface BottomPanelProps {
  onClose?: () => void
  onMaximize?: () => void
  isMaximized?: boolean
}

export function BottomPanel({ onClose, onMaximize, isMaximized }: BottomPanelProps) {
  const [activeTab, setActiveTab] = useState<BottomTab>('terminal')
  const { problems } = useOutputStore()

  const errorCount = problems.filter((p) => p.severity === 'error').length
  const warningCount = problems.filter((p) => p.severity === 'warning').length
  const hasProblems = errorCount > 0 || warningCount > 0

  const tabs: { id: BottomTab; label: string; icon: typeof TerminalSquare; badge?: number }[] = [
    { id: 'terminal', label: 'Terminal', icon: TerminalSquare },
    { id: 'output', label: 'Output', icon: ScrollText },
    { id: 'problems', label: 'Problems', icon: AlertCircle, badge: errorCount + warningCount || undefined },
  ]

  return (
    <div className="h-full flex flex-col bg-background">
      {/* Tab Bar */}
      <div className="flex items-center border-b bg-muted/30">
        <div className="flex-1 flex">
          {tabs.map((tab) => {
            const Icon = tab.icon
            return (
              <button
                key={tab.id}
                className={cn(
                  'flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border-b-2 -mb-px',
                  activeTab === tab.id
                    ? 'border-primary text-foreground'
                    : 'border-transparent text-muted-foreground hover:text-foreground'
                )}
                onClick={() => setActiveTab(tab.id)}
              >
                <Icon className="size-3.5" />
                {tab.label}
                {tab.badge && (
                  <span className={cn(
                    'px-1.5 py-0.5 rounded-full text-[10px] font-semibold',
                    tab.id === 'problems' && hasProblems
                      ? 'bg-red-500/20 text-red-500'
                      : 'bg-muted text-muted-foreground'
                  )}>
                    {tab.badge}
                  </span>
                )}
              </button>
            )
          })}
        </div>

        {/* Panel controls */}
        <div className="flex items-center gap-1 px-2">
          <Button
            variant="ghost"
            size="icon"
            className="size-6"
            onClick={onMaximize}
            title={isMaximized ? 'Restore' : 'Maximize'}
          >
            {isMaximized ? (
              <ChevronDown className="size-3.5" />
            ) : (
              <ChevronUp className="size-3.5" />
            )}
          </Button>
          <Button
            variant="ghost"
            size="icon"
            className="size-6"
            onClick={onClose}
            title="Close panel"
          >
            <X className="size-3.5" />
          </Button>
        </div>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-hidden">
        {activeTab === 'terminal' && <Terminal />}
        {activeTab === 'output' && <OutputPanel />}
        {activeTab === 'problems' && <ProblemsPanel />}
      </div>
    </div>
  )
}
```

**Step 5: Write test**

```typescript
// dashboard/frontend/src/components/BottomPanel/BottomPanel.test.tsx
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { BottomPanel } from './BottomPanel'

// Mock Terminal component
vi.mock('@/components/Terminal/Terminal', () => ({
  Terminal: () => <div data-testid="terminal">Terminal</div>,
}))

describe('BottomPanel', () => {
  it('renders tab buttons', () => {
    render(<BottomPanel />)
    expect(screen.getByText('Terminal')).toBeInTheDocument()
    expect(screen.getByText('Output')).toBeInTheDocument()
    expect(screen.getByText('Problems')).toBeInTheDocument()
  })

  it('shows terminal by default', () => {
    render(<BottomPanel />)
    expect(screen.getByTestId('terminal')).toBeInTheDocument()
  })

  it('switches to output tab', () => {
    render(<BottomPanel />)
    fireEvent.click(screen.getByText('Output'))
    expect(screen.getByText(/no output yet/i)).toBeInTheDocument()
  })

  it('switches to problems tab', () => {
    render(<BottomPanel />)
    fireEvent.click(screen.getByText('Problems'))
    expect(screen.getByText(/no problems detected/i)).toBeInTheDocument()
  })

  it('calls onClose when close button clicked', () => {
    const onClose = vi.fn()
    render(<BottomPanel onClose={onClose} />)
    fireEvent.click(screen.getByTitle('Close panel'))
    expect(onClose).toHaveBeenCalled()
  })
})
```

**Step 6: Run tests**

```bash
npm test -- --run src/components/BottomPanel/
```
Expected: PASS

**Step 7: Commit**

```bash
mkdir -p src/components/BottomPanel
git add src/components/BottomPanel/ src/stores/outputStore.ts
git commit -m "feat(bottom-panel): add tabbed panel with Terminal/Output/Problems"
```

---

## Task 8: Wire Up New IDE Layout in App

**Files:**
- Modify: `dashboard/frontend/src/components/layout/AppShell.tsx`
- Create: `dashboard/frontend/src/stores/editorStore.ts`

**Step 1: Create editor store for tabs**

```typescript
// dashboard/frontend/src/stores/editorStore.ts
import { create } from 'zustand'
import type { EditorTab } from '@/components/Editor/EditorTabs'

interface EditorState {
  tabs: EditorTab[]
  activeTabId: string | null
  openFile: (id: string, title: string, content: React.ReactNode) => void
  closeTab: (id: string) => void
  setActiveTab: (id: string) => void
}

export const useEditorStore = create<EditorState>((set, get) => ({
  tabs: [],
  activeTabId: null,

  openFile: (id, title, content) => {
    const { tabs } = get()
    const existing = tabs.find((t) => t.id === id)
    if (existing) {
      set({ activeTabId: id })
    } else {
      set({
        tabs: [...tabs, { id, title, content }],
        activeTabId: id,
      })
    }
  },

  closeTab: (id) => {
    const { tabs, activeTabId } = get()
    const newTabs = tabs.filter((t) => t.id !== id)
    let newActiveId = activeTabId
    if (activeTabId === id) {
      const idx = tabs.findIndex((t) => t.id === id)
      newActiveId = newTabs[idx - 1]?.id ?? newTabs[0]?.id ?? null
    }
    set({ tabs: newTabs, activeTabId: newActiveId })
  },

  setActiveTab: (id) => set({ activeTabId: id }),
}))
```

**Step 2: Rewrite AppShell to use IDELayout**

```typescript
// dashboard/frontend/src/components/layout/AppShell.tsx
import { IDELayout } from './IDELayout'
import { Header } from './Header'
import { StatusBar } from './StatusBar'
import { ConnectionBanner } from '@/components/ConnectionBanner'
import { ExplorerPanel } from '@/components/Sidebar/ExplorerPanel'
import { EditorTabs } from '@/components/Editor/EditorTabs'
import { TerminalPanel } from '@/components/Terminal/TerminalPanel'
import { MonacoEditor } from '@/components/Editor/MonacoEditor'
import { useEditorStore } from '@/stores/editorStore'
import { useDashboardStore } from '@/stores/dashboardStore'
import { KeyboardShortcutsDialog } from '@/components/KeyboardShortcutsDialog'
import { CommandPalette } from '@/components/CommandPalette'
import { useState, useCallback } from 'react'

export function AppShell() {
  const [shortcutsOpen, setShortcutsOpen] = useState(false)
  const [commandPaletteOpen, setCommandPaletteOpen] = useState(false)
  const { currentWorld, setCurrentWorld, currentReference } = useDashboardStore()
  const { tabs, activeTabId, openFile, closeTab, setActiveTab } = useEditorStore()

  const handleFileSelect = useCallback((path: string) => {
    // Open file in editor tab
    openFile(path, path.split('/').pop() ?? path, (
      <MonacoEditor
        value={`% Content of ${path}\n% TODO: Load from API`}
        onChange={() => {}}
        filename={path}
      />
    ))
  }, [openFile])

  return (
    <>
      <IDELayout
        header={
          <>
            <Header
              currentReference={currentReference}
              currentWorld={currentWorld}
              onWorldChange={setCurrentWorld}
              onShowShortcuts={() => setShortcutsOpen(true)}
            />
            <ConnectionBanner />
          </>
        }
        sidebar={
          <ExplorerPanel onFileSelect={handleFileSelect} />
        }
        editor={
          <EditorTabs
            tabs={tabs}
            activeTabId={activeTabId}
            onTabChange={setActiveTab}
            onTabClose={closeTab}
          />
        }
        terminal={<TerminalPanel />}
        statusBar={<StatusBar />}
      />

      <KeyboardShortcutsDialog
        open={shortcutsOpen}
        onOpenChange={setShortcutsOpen}
      />
      <CommandPalette
        open={commandPaletteOpen}
        onOpenChange={setCommandPaletteOpen}
        currentView="query"
        onViewChange={() => {}}
      />
    </>
  )
}
```

**Step 3: Run all tests**

```bash
npm test -- --run
```
Expected: All tests pass

**Step 4: Commit**

```bash
git add src/components/layout/AppShell.tsx src/stores/editorStore.ts
git commit -m "feat(app): wire up new IDE layout with resizable panels"
```

---

## Task 9: Fix Terminal PTY Issues

**Files:**
- Modify: `dashboard/backend/app/services/terminal_manager.py`
- Modify: `dashboard/api/main.py`

**Step 1: Use subprocess with proper TTY handling**

Replace the fork-based PTY with a more robust subprocess approach using `pexpect` or similar.

```python
# dashboard/backend/app/services/terminal_manager.py
import asyncio
import os
import pty
import signal
import struct
import fcntl
import termios
from typing import Optional
from dataclasses import dataclass, field


@dataclass
class TerminalSession:
    pid: int
    master_fd: int
    active: bool = True


class TerminalManager:
    """Manages PTY sessions for embedded terminal."""

    def __init__(self):
        self._sessions: dict[str, TerminalSession] = {}

    def spawn_shell(
        self,
        session_id: str,
        command: str = "bash",
        args: list[str] = None,
        cwd: str = None,
        rows: int = 24,
        cols: int = 80,
        env: dict[str, str] = None
    ) -> TerminalSession:
        """Spawn a new PTY shell session."""
        if args is None:
            args = []

        # Create PTY pair
        master_fd, slave_fd = pty.openpty()

        # Set initial window size
        winsize = struct.pack('HHHH', rows, cols, 0, 0)
        fcntl.ioctl(slave_fd, termios.TIOCSWINSZ, winsize)

        # Build environment
        child_env = os.environ.copy()
        child_env.update({
            'TERM': 'xterm-256color',
            'COLORTERM': 'truecolor',
            'LANG': 'en_US.UTF-8',
            'LC_ALL': 'en_US.UTF-8',
        })
        if env:
            child_env.update(env)

        pid = os.fork()
        if pid == 0:
            # Child process
            os.close(master_fd)
            os.setsid()

            # Make slave the controlling terminal
            fcntl.ioctl(slave_fd, termios.TIOCSCTTY, 0)

            # Redirect stdio
            os.dup2(slave_fd, 0)
            os.dup2(slave_fd, 1)
            os.dup2(slave_fd, 2)

            if slave_fd > 2:
                os.close(slave_fd)

            # Change directory
            if cwd:
                os.chdir(cwd)

            # Execute command
            os.execvpe(command, [command] + args, child_env)
        else:
            # Parent process
            os.close(slave_fd)

            # Make master non-blocking
            flags = fcntl.fcntl(master_fd, fcntl.F_GETFL)
            fcntl.fcntl(master_fd, fcntl.F_SETFL, flags | os.O_NONBLOCK)

            session = TerminalSession(pid=pid, master_fd=master_fd)
            self._sessions[session_id] = session
            return session

    def write(self, session_id: str, data: bytes) -> bool:
        """Write data to terminal session."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return False
        try:
            os.write(session.master_fd, data)
            return True
        except OSError:
            session.active = False
            return False

    def read(self, session_id: str) -> Optional[bytes]:
        """Read available data from terminal (non-blocking)."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return None
        try:
            return os.read(session.master_fd, 65536)
        except BlockingIOError:
            return None
        except OSError:
            session.active = False
            return None

    async def read_async(self, session_id: str) -> Optional[bytes]:
        """Async read from terminal session."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return None

        loop = asyncio.get_running_loop()

        # Use asyncio to wait for data
        try:
            await asyncio.wait_for(
                loop.run_in_executor(None, self._wait_for_data, session.master_fd),
                timeout=0.1
            )
            return self.read(session_id)
        except asyncio.TimeoutError:
            return None

    def _wait_for_data(self, fd: int) -> bool:
        """Block until data is available or timeout."""
        import select
        r, _, _ = select.select([fd], [], [], 0.05)
        return bool(r)

    def resize(self, session_id: str, rows: int, cols: int) -> bool:
        """Resize terminal window."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return False
        try:
            winsize = struct.pack('HHHH', rows, cols, 0, 0)
            fcntl.ioctl(session.master_fd, termios.TIOCSWINSZ, winsize)
            # Send SIGWINCH to notify process of resize
            os.kill(session.pid, signal.SIGWINCH)
            return True
        except Exception:
            return False

    def is_alive(self, session_id: str) -> bool:
        """Check if terminal session process is still alive."""
        session = self._sessions.get(session_id)
        if not session:
            return False
        try:
            pid, status = os.waitpid(session.pid, os.WNOHANG)
            if pid == 0:
                return True
            session.active = False
            return False
        except ChildProcessError:
            session.active = False
            return False

    def kill(self, session_id: str) -> bool:
        """Kill terminal session."""
        session = self._sessions.get(session_id)
        if not session:
            return False
        try:
            if session.active:
                os.kill(session.pid, signal.SIGTERM)
                try:
                    os.waitpid(session.pid, 0)
                except ChildProcessError:
                    pass
            os.close(session.master_fd)
            session.active = False
            del self._sessions[session_id]
            return True
        except Exception:
            return False
```

**Step 2: Update WebSocket handler in main.py**

Simplify the WebSocket handler:

```python
@app.websocket("/ws/terminal")
async def terminal_websocket(websocket: WebSocket):
    """WebSocket endpoint for interactive terminal sessions."""
    await websocket.accept()
    session_id = str(uuid.uuid4())

    try:
        # Spawn bash shell (user can type 'claude' to start Claude Code)
        terminal_manager.spawn_shell(
            session_id,
            "bash",
            args=["--login"],
            cwd=str(REPO_ROOT)
        )

        async def read_loop():
            while terminal_manager.is_alive(session_id):
                data = await terminal_manager.read_async(session_id)
                if data:
                    await websocket.send_bytes(data)
                else:
                    await asyncio.sleep(0.01)

        read_task = asyncio.create_task(read_loop())

        try:
            while True:
                message = await websocket.receive()
                if message["type"] == "websocket.disconnect":
                    break
                if "bytes" in message:
                    terminal_manager.write(session_id, message["bytes"])
                elif "text" in message:
                    text = message["text"]
                    try:
                        ctrl = json.loads(text)
                        if ctrl.get("type") == "resize":
                            terminal_manager.resize(
                                session_id,
                                ctrl.get("rows", 24),
                                ctrl.get("cols", 80)
                            )
                            continue
                    except json.JSONDecodeError:
                        pass
                    terminal_manager.write(session_id, text.encode())
        except WebSocketDisconnect:
            pass
        finally:
            read_task.cancel()
    finally:
        terminal_manager.kill(session_id)
```

**Step 3: Run backend tests**

```bash
cd /home/dev/prj/hsrs/dashboard && make test-backend
```
Expected: All tests pass

**Step 4: Commit**

```bash
git add backend/app/services/terminal_manager.py api/main.py
git commit -m "fix(terminal): improve PTY handling with non-blocking I/O"
```

---

## Task 10: Integration Test & Polish

**Files:**
- Run full test suite
- Manual testing in browser

**Step 1: Run all tests**

```bash
cd /home/dev/prj/hsrs/dashboard && make test
```
Expected: All tests pass

**Step 2: Start dev servers**

```bash
cd /home/dev/prj/hsrs/dashboard && make dev
```

**Step 3: Manual verification checklist**

- [ ] Activity bar shows icons (Explorer, Search, Worlds, Tests, Coverage)
- [ ] Clicking activity icons toggles sidebar visibility
- [ ] Sidebar panels collapse/expand
- [ ] File explorer shows tree structure
- [ ] Clicking file opens tab in editor
- [ ] Monaco editor renders with syntax highlighting
- [ ] Tabs can be switched and closed
- [ ] Bottom panel has Terminal/Output/Problems tabs
- [ ] Terminal tab shows bash prompt
- [ ] Typing in terminal works
- [ ] Output tab shows query/test results
- [ ] Problems tab shows validation errors
- [ ] Resize handles between panels work
- [ ] Claude Code dark theme throughout (#1a1a1a bg)
- [ ] Orange accent matches Claude (#da7756)
- [ ] No theme toggle visible

**Step 4: Final commit**

```bash
git add -A
git commit -m "feat(ide): complete IDE layout rebuild with resizable panels

- Activity bar for panel switching
- Resizable sidebar with Explorer, Worlds, Sessions, Coverage
- Tabbed editor with Monaco and ASP syntax
- Bottom panel with Terminal/Output/Problems tabs
- VS Code-style layout using react-resizable-panels"
```

---

## Task 11: Claude Code Theme (Dark Only)

**Files:**
- Modify: `dashboard/frontend/src/App.tsx`
- Modify: `dashboard/frontend/src/components/layout/Header.tsx`
- Delete: `dashboard/frontend/src/components/ThemeToggle.tsx`
- Modify: `dashboard/frontend/src/index.css`

**Goal:** Remove theme switcher, enforce Claude Code's dark theme aesthetic.

**Claude Code Color Reference:**
- Background: `#1a1a1a` (deep charcoal)
- Foreground: `#d4d4d4` (light gray text)
- Primary accent: `#da7756` (Claude orange/coral)
- Secondary accent: `#6b9ded` (blue for links/actions)
- Success: `#7dcc8a` (green)
- Warning: `#d4a656` (amber)
- Error: `#e06c75` (red)
- Muted: `#6b7280` (gray)
- Border: `#2d2d2d` (subtle dark border)

**Step 1: Update App.tsx to force dark mode**

```typescript
// dashboard/frontend/src/App.tsx
import { ThemeProvider } from 'next-themes'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { TooltipProvider } from '@/components/ui/tooltip'
import { AppShell } from '@/components/layout/AppShell'

const queryClient = new QueryClient()

export default function App() {
  return (
    <ThemeProvider attribute="class" defaultTheme="dark" forcedTheme="dark">
      <QueryClientProvider client={queryClient}>
        <TooltipProvider>
          <AppShell />
        </TooltipProvider>
      </QueryClientProvider>
    </ThemeProvider>
  )
}
```

**Step 2: Remove ThemeToggle from Header**

Edit `Header.tsx` to remove the ThemeToggle import and usage.

**Step 3: Update CSS variables for Claude Code theme**

Update `dashboard/frontend/src/index.css`:

```css
@tailwind base;
@tailwind components;
@tailwind utilities;

:root {
  /* Claude Code Dark Theme */
  --background: 0 0% 10%;           /* #1a1a1a */
  --foreground: 0 0% 83%;           /* #d4d4d4 */

  --card: 0 0% 12%;                 /* #1f1f1f */
  --card-foreground: 0 0% 83%;

  --popover: 0 0% 14%;              /* #242424 */
  --popover-foreground: 0 0% 83%;

  --primary: 15 65% 60%;            /* #da7756 - Claude orange */
  --primary-foreground: 0 0% 10%;

  --secondary: 0 0% 18%;            /* #2d2d2d */
  --secondary-foreground: 0 0% 83%;

  --muted: 0 0% 18%;
  --muted-foreground: 220 9% 46%;   /* #6b7280 */

  --accent: 216 70% 67%;            /* #6b9ded - blue accent */
  --accent-foreground: 0 0% 10%;

  --destructive: 355 65% 65%;       /* #e06c75 */
  --destructive-foreground: 0 0% 100%;

  --border: 0 0% 18%;               /* #2d2d2d */
  --input: 0 0% 14%;
  --ring: 15 65% 60%;               /* Claude orange */

  /* Status colors */
  --status-success: 130 40% 60%;    /* #7dcc8a */
  --status-warning: 38 60% 58%;     /* #d4a656 */
  --status-error: 355 65% 65%;      /* #e06c75 */
  --status-info: 216 70% 67%;       /* #6b9ded */

  /* Terminal specific */
  --terminal-bg: 0 0% 10%;
  --terminal-fg: 0 0% 83%;
  --terminal-cursor: 15 65% 60%;    /* Claude orange cursor */

  --radius: 0.5rem;
}

/* No light theme - Claude Code is dark only */
html {
  color-scheme: dark;
}

body {
  @apply bg-background text-foreground antialiased;
  font-feature-settings: "rlig" 1, "calt" 1;
}

/* Scrollbar styling to match Claude Code */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: hsl(var(--background));
}

::-webkit-scrollbar-thumb {
  background: hsl(var(--border));
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: hsl(var(--muted-foreground));
}

/* Selection color */
::selection {
  background: hsl(var(--primary) / 0.3);
}
```

**Step 4: Update Terminal component to use theme colors**

```typescript
// In Terminal.tsx, update xterm theme:
const term = new XTerm({
  cursorBlink: true,
  fontSize: 14,
  fontFamily: 'JetBrains Mono, Menlo, Monaco, monospace',
  theme: {
    background: '#1a1a1a',
    foreground: '#d4d4d4',
    cursor: '#da7756',        // Claude orange cursor
    cursorAccent: '#1a1a1a',
    selectionBackground: '#da775640',
    black: '#1a1a1a',
    red: '#e06c75',
    green: '#7dcc8a',
    yellow: '#d4a656',
    blue: '#6b9ded',
    magenta: '#c678dd',
    cyan: '#56b6c2',
    white: '#d4d4d4',
    brightBlack: '#5c6370',
    brightRed: '#e06c75',
    brightGreen: '#7dcc8a',
    brightYellow: '#d4a656',
    brightBlue: '#6b9ded',
    brightMagenta: '#c678dd',
    brightCyan: '#56b6c2',
    brightWhite: '#ffffff',
  },
})
```

**Step 5: Delete ThemeToggle component**

```bash
rm src/components/ThemeToggle.tsx
```

**Step 6: Run tests and verify**

```bash
npm test -- --run
npm run dev
```

Verify:
- [ ] No theme toggle visible
- [ ] Background is #1a1a1a (Claude Code dark)
- [ ] Primary accent is Claude orange (#da7756)
- [ ] Terminal colors match Claude Code
- [ ] Cursor is orange
- [ ] Scrollbars are subtle dark
- [ ] Consistent aesthetic with Claude Code TUI

**Step 7: Commit**

```bash
git add -A
git commit -m "style(theme): apply Claude Code dark theme

- Remove ThemeToggle component
- Force dark theme matching Claude Code aesthetic
- Primary: #da7756 (Claude orange)
- Background: #1a1a1a (deep charcoal)
- Terminal colors synced with IDE
- Custom scrollbar styling"
```

---

## Summary

| Task | Component | Description |
|------|-----------|-------------|
| 1 | Dependencies | Add react-resizable-panels, @monaco-editor/react |
| 2 | ActivityBar | VS Code-style icon sidebar |
| 3 | IDELayout | Main layout shell with resizable panels |
| 4 | EditorTabs | Tabbed file editor container |
| 5 | MonacoEditor | Code editor with ASP/Clingo syntax |
| 6 | ExplorerPanel | Sidebar with file tree and sections |
| 7 | BottomPanel | Tabbed panel with Terminal/Output/Problems |
| 8 | AppShell | Wire everything together |
| 9 | Terminal PTY | Fix PTY issues for reliable terminal |
| 10 | Integration | Test and polish |
| 11 | Claude Code Theme | Dark-only theme with Claude orange (#da7756) accent |

**Total estimated tasks:** 11
**Approach:** TDD with tests before implementation
