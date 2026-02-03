/**
 * TestsPanel - Shows test files organized by module with run capability.
 *
 * Lists test files from the mistaber/tests directory via GraphQL.
 * Supports filtering by module and running individual tests.
 */

import { useState, useMemo } from "react"
import { cn } from "@/lib/utils"
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Skeleton } from "@/components/ui/skeleton"
import {
  ChevronRight,
  ChevronDown,
  TestTube,
  Play,
  CheckCircle,
  XCircle,
  AlertCircle,
  RefreshCw,
  Loader2,
} from "lucide-react"
import { useTestFiles, useTestModules, useRunTest } from "@/hooks/useGraphQL"
import type { TestFile, TestResult } from "@/lib/graphql-operations"

interface TestNodeProps {
  test: TestFile
  result?: TestResult
  isRunning: boolean
  onRun: (path: string) => void
}

function TestNode({ test, result, isRunning, onRun }: TestNodeProps) {
  const getStatusIcon = () => {
    if (isRunning) {
      return <Loader2 className="size-3.5 shrink-0 animate-spin text-blue-500" />
    }
    if (result) {
      return result.passed ? (
        <CheckCircle className="size-3.5 shrink-0 text-green-500" />
      ) : (
        <XCircle className="size-3.5 shrink-0 text-red-500" />
      )
    }
    return <TestTube className="size-3.5 shrink-0 text-muted-foreground" />
  }

  return (
    <div
      className={cn(
        "flex items-center gap-1.5 w-full px-2 py-1 text-xs rounded-sm",
        "hover:bg-accent group"
      )}
    >
      {getStatusIcon()}
      <span className="flex-1 truncate text-muted-foreground">{test.name}</span>
      {test.testCount !== null && (
        <Badge variant="secondary" className="text-[10px] px-1 py-0">
          {test.testCount}
        </Badge>
      )}
      <Button
        variant="ghost"
        size="icon-xs"
        className="opacity-0 group-hover:opacity-100 transition-opacity"
        onClick={() => onRun(test.path)}
        disabled={isRunning}
        title="Run test"
      >
        <Play className="size-3" />
      </Button>
    </div>
  )
}

interface ModuleGroupProps {
  module: string
  tests: TestFile[]
  results: Map<string, TestResult>
  runningTests: Set<string>
  onRunTest: (path: string) => void
}

function ModuleGroup({ module, tests, results, runningTests, onRunTest }: ModuleGroupProps) {
  const [isOpen, setIsOpen] = useState(true)

  const passedCount = tests.filter(t => results.get(t.path)?.passed).length
  const failedCount = tests.filter(t => results.get(t.path) && !results.get(t.path)?.passed).length

  return (
    <Collapsible open={isOpen} onOpenChange={setIsOpen}>
      <CollapsibleTrigger asChild>
        <button
          className={cn(
            "flex items-center gap-1.5 w-full px-2 py-1.5 text-xs rounded-sm",
            "hover:bg-accent hover:text-accent-foreground",
            "text-left font-medium"
          )}
        >
          {isOpen ? (
            <ChevronDown className="size-3 shrink-0" />
          ) : (
            <ChevronRight className="size-3 shrink-0" />
          )}
          <span className="flex-1 capitalize">{module}</span>
          <span className="text-muted-foreground text-[10px]">{tests.length}</span>
          {passedCount > 0 && (
            <Badge variant="outline" className="text-[10px] px-1 py-0 text-green-500 border-green-500">
              {passedCount}
            </Badge>
          )}
          {failedCount > 0 && (
            <Badge variant="outline" className="text-[10px] px-1 py-0 text-red-500 border-red-500">
              {failedCount}
            </Badge>
          )}
        </button>
      </CollapsibleTrigger>
      <CollapsibleContent>
        <div className="pl-4">
          {tests.map((test) => (
            <TestNode
              key={test.id}
              test={test}
              result={results.get(test.path)}
              isRunning={runningTests.has(test.path)}
              onRun={onRunTest}
            />
          ))}
        </div>
      </CollapsibleContent>
    </Collapsible>
  )
}

function LoadingSkeleton() {
  return (
    <div className="py-1 px-2 space-y-1">
      {[1, 2, 3, 4].map((i) => (
        <div
          key={i}
          data-testid="test-skeleton"
          className="flex items-center gap-1.5 px-2 py-1"
        >
          <Skeleton className="size-3.5 shrink-0" />
          <Skeleton className="h-4 flex-1" />
          <Skeleton className="h-4 w-8" />
        </div>
      ))}
    </div>
  )
}

interface TestsPanelProps {
  className?: string
}

export function TestsPanel({ className }: TestsPanelProps) {
  const { data: testFiles, isLoading, isError, refetch } = useTestFiles()
  const { data: modules } = useTestModules()
  const runTest = useRunTest()

  const [results, setResults] = useState<Map<string, TestResult>>(new Map())
  const [runningTests, setRunningTests] = useState<Set<string>>(new Set())

  // Group tests by module
  const groupedTests = useMemo(() => {
    if (!testFiles) return new Map<string, TestFile[]>()

    const groups = new Map<string, TestFile[]>()
    for (const test of testFiles) {
      const existing = groups.get(test.module) ?? []
      groups.set(test.module, [...existing, test])
    }
    return groups
  }, [testFiles])

  const handleRunTest = async (path: string) => {
    setRunningTests(prev => new Set(prev).add(path))

    try {
      const response = await runTest.mutateAsync(path)
      setResults(prev => {
        const next = new Map(prev)
        next.set(path, response.runTest)
        return next
      })
    } catch (error) {
      // Handle error - create failed result
      setResults(prev => {
        const next = new Map(prev)
        next.set(path, {
          testId: path,
          name: path,
          passed: false,
          durationMs: 0,
          errorMessage: error instanceof Error ? error.message : 'Unknown error',
          output: null,
        })
        return next
      })
    } finally {
      setRunningTests(prev => {
        const next = new Set(prev)
        next.delete(path)
        return next
      })
    }
  }

  if (isLoading) {
    return <LoadingSkeleton />
  }

  if (isError) {
    return (
      <div className={cn("py-2 px-2", className)}>
        <div className="flex flex-col items-center gap-2 text-center py-2">
          <AlertCircle className="size-5 text-destructive" />
          <p className="text-xs text-muted-foreground">Failed to load tests</p>
          <Button
            variant="outline"
            size="sm"
            onClick={() => refetch()}
            className="h-7 text-xs gap-1"
          >
            <RefreshCw className="size-3" />
            Retry
          </Button>
        </div>
      </div>
    )
  }

  if (!testFiles || testFiles.length === 0) {
    return (
      <div className={cn("py-2 px-2", className)}>
        <p className="text-xs text-muted-foreground text-center py-2">
          No tests found
        </p>
      </div>
    )
  }

  // Sort modules in a logical order
  const moduleOrder = ['cli', 'dsl', 'engine', 'ontology', 'integration']
  const sortedModules = Array.from(groupedTests.keys()).sort((a, b) => {
    const aIdx = moduleOrder.indexOf(a)
    const bIdx = moduleOrder.indexOf(b)
    if (aIdx === -1 && bIdx === -1) return a.localeCompare(b)
    if (aIdx === -1) return 1
    if (bIdx === -1) return -1
    return aIdx - bIdx
  })

  return (
    <div className={cn("py-1", className)}>
      {sortedModules.map((module) => (
        <ModuleGroup
          key={module}
          module={module}
          tests={groupedTests.get(module) ?? []}
          results={results}
          runningTests={runningTests}
          onRunTest={handleRunTest}
        />
      ))}
    </div>
  )
}
