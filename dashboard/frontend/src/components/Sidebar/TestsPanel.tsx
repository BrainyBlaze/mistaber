/**
 * TestsPanel - Session-aware test & query file browser.
 *
 * Shows .lp (queries) and .py (tests) from the active session's
 * .mistaber-artifacts/tests/ directory. Each file has a run button.
 * Results are displayed inline and pushed to the output store.
 */

import { useState, useMemo } from "react"
import { cn } from "@/lib/utils"
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import {
  ChevronRight,
  ChevronDown,
  Play,
  CheckCircle,
  XCircle,
  AlertCircle,
  RefreshCw,
  Loader2,
  FileCode,
  TestTube,
} from "lucide-react"
import { useSessionTests, useRunSessionTest } from "@/hooks/useGraphQL"
import { useOutputStore } from "@/stores/outputStore"
import { useSettingsStore } from "@/stores/settingsStore"
import { useDashboardStore } from "@/stores/dashboardStore"
import { useQueryClient } from "@tanstack/react-query"
import type { SessionTestFile } from "@/lib/graphql-operations"

// =============================================================================
// Test File Node
// =============================================================================

interface TestFileNodeProps {
  file: SessionTestFile
  isRunning: boolean
  onRun: () => void
  onSelect: () => void
}

function TestFileNode({ file, isRunning, onRun, onSelect }: TestFileNodeProps) {
  const getStatusIcon = () => {
    if (isRunning) {
      return <Loader2 className="size-3.5 shrink-0 animate-spin text-blue-500" />
    }
    if (file.lastResult) {
      return file.lastResult.passed ? (
        <CheckCircle className="size-3.5 shrink-0 text-green-500" />
      ) : (
        <XCircle className="size-3.5 shrink-0 text-red-500" />
      )
    }
    return file.type === 'QUERY' ? (
      <FileCode className="size-3.5 shrink-0 text-muted-foreground" />
    ) : (
      <TestTube className="size-3.5 shrink-0 text-muted-foreground" />
    )
  }

  const duration = file.lastResult?.durationMs
    ? `${(file.lastResult.durationMs / 1000).toFixed(1)}s`
    : null

  return (
    <div
      className={cn(
        "flex items-center gap-1.5 w-full px-2 py-1 text-xs rounded-sm",
        "hover:bg-accent group"
      )}
    >
      {getStatusIcon()}
      <button
        className="flex-1 truncate text-muted-foreground text-left hover:text-foreground hover:underline"
        onClick={onSelect}
        title={`Open ${file.filename}`}
      >
        {file.filename}
      </button>
      {duration && (
        <span className="text-[10px] text-muted-foreground">{duration}</span>
      )}
      <Button
        variant="ghost"
        size="icon-xs"
        className="opacity-0 group-hover:opacity-100 transition-opacity"
        onClick={onRun}
        disabled={isRunning}
        title={`Run ${file.filename}`}
      >
        <Play className="size-3" />
      </Button>
    </div>
  )
}

// =============================================================================
// Type Section (Queries or Tests)
// =============================================================================

interface TypeSectionProps {
  label: string
  files: SessionTestFile[]
  runningFiles: Set<string>
  onRun: (filename: string) => void
  onFileSelect: (filename: string) => void
}

function TypeSection({ label, files, runningFiles, onRun, onFileSelect }: TypeSectionProps) {
  const [isOpen, setIsOpen] = useState(true)

  if (files.length === 0) return null

  const passedCount = files.filter(f => f.lastResult?.passed).length
  const failedCount = files.filter(f => f.lastResult && !f.lastResult.passed).length

  return (
    <Collapsible open={isOpen} onOpenChange={setIsOpen}>
      <CollapsibleTrigger asChild>
        <button
          className={cn(
            "flex items-center gap-1.5 w-full px-2 py-1.5 text-xs rounded-sm",
            "hover:bg-accent hover:text-accent-foreground",
            "text-left font-semibold uppercase tracking-wider text-muted-foreground"
          )}
        >
          {isOpen ? <ChevronDown className="size-3 shrink-0" /> : <ChevronRight className="size-3 shrink-0" />}
          <span className="flex-1">{label}</span>
          <span className="text-[10px]">{files.length}</span>
          {passedCount > 0 && (
            <span className="text-[10px] text-green-500">{passedCount}p</span>
          )}
          {failedCount > 0 && (
            <span className="text-[10px] text-red-500">{failedCount}f</span>
          )}
        </button>
      </CollapsibleTrigger>
      <CollapsibleContent>
        <div className="pl-2">
          {files.map((file) => (
            <TestFileNode
              key={file.filename}
              file={file}
              isRunning={runningFiles.has(file.filename)}
              onRun={() => onRun(file.filename)}
              onSelect={() => onFileSelect(file.filename)}
            />
          ))}
        </div>
      </CollapsibleContent>
    </Collapsible>
  )
}

// =============================================================================
// Main TestsPanel
// =============================================================================

interface TestsPanelProps {
  sessionId?: string | null
  worktreePath?: string | null
  onFileSelect?: (path: string) => void
  className?: string
}

export function TestsPanel({ sessionId, worktreePath, onFileSelect, className }: TestsPanelProps) {
  const { data: files, isLoading, isError, refetch } = useSessionTests(sessionId)
  const runTest = useRunSessionTest()
  const { addEntry, clearEntries } = useOutputStore()
  const setActiveBottomTab = useDashboardStore((s) => s.setActiveBottomTab)
  const queryClient = useQueryClient()
  const [runningFiles, setRunningFiles] = useState<Set<string>>(new Set())

  const { queries, tests } = useMemo(() => {
    if (!files) return { queries: [], tests: [] }
    return {
      queries: files.filter(f => f.type === 'QUERY'),
      tests: files.filter(f => f.type === 'TEST'),
    }
  }, [files])

  const handleFileSelect = (filename: string) => {
    if (!sessionId || !onFileSelect) return
    // Construct absolute path so get_file_content can resolve the file.
    // Session test files live in <worktree>/.mistaber-artifacts/tests/
    if (worktreePath) {
      onFileSelect(`${worktreePath}/.mistaber-artifacts/tests/${filename}`)
    }
  }

  const handleRun = async (filename: string) => {
    if (!sessionId) return
    clearEntries()
    setRunningFiles(prev => new Set(prev).add(filename))
    setActiveBottomTab('output')

    const { lpTimeout, pyTimeout } = useSettingsStore.getState().testRunner
    const timeoutSeconds = filename.endsWith('.lp') ? lpTimeout : pyTimeout

    try {
      const response = await runTest.mutateAsync({ sessionId, filename, timeoutSeconds })
      const result = response.runSessionTest

      // Push to output store
      addEntry({
        type: result.passed ? 'test' : 'error',
        title: filename,
        content: result.output || result.error || 'No output',
        duration: result.durationMs,
      })

      // Invalidate to refresh last results
      queryClient.invalidateQueries({ queryKey: ['sessionTests', sessionId] })
    } catch (error) {
      addEntry({
        type: 'error',
        title: filename,
        content: error instanceof Error ? error.message : 'Unknown error',
      })
    } finally {
      setRunningFiles(prev => {
        const next = new Set(prev)
        next.delete(filename)
        return next
      })
    }
  }

  const handleRunAll = async () => {
    if (!files || !sessionId) return
    for (const file of files) {
      await handleRun(file.filename)
    }
  }

  if (!sessionId) {
    return (
      <div className={cn("py-4 px-2", className)}>
        <p className="text-xs text-muted-foreground text-center">
          Select a session to see tests
        </p>
      </div>
    )
  }

  if (isLoading) {
    return (
      <div className="py-1 px-2 space-y-1">
        {[1, 2, 3].map((i) => (
          <div key={i} className="flex items-center gap-1.5 px-2 py-1">
            <Skeleton className="size-3.5 shrink-0" />
            <Skeleton className="h-4 flex-1" />
          </div>
        ))}
      </div>
    )
  }

  if (isError) {
    return (
      <div className={cn("py-2 px-2", className)}>
        <div className="flex flex-col items-center gap-2 text-center py-2">
          <AlertCircle className="size-5 text-destructive" />
          <p className="text-xs text-muted-foreground">Failed to load tests</p>
          <Button variant="outline" size="sm" onClick={() => refetch()} className="h-7 text-xs gap-1">
            <RefreshCw className="size-3" /> Retry
          </Button>
        </div>
      </div>
    )
  }

  if (!files || files.length === 0) {
    return (
      <div className={cn("py-4 px-2", className)}>
        <p className="text-xs text-muted-foreground text-center">
          No tests in session artifacts
        </p>
      </div>
    )
  }

  return (
    <div className={cn("py-1", className)}>
      <TypeSection
        label="Queries"
        files={queries}
        runningFiles={runningFiles}
        onRun={handleRun}
        onFileSelect={handleFileSelect}
      />
      <TypeSection
        label="Tests"
        files={tests}
        runningFiles={runningFiles}
        onRun={handleRun}
        onFileSelect={handleFileSelect}
      />
    </div>
  )
}
