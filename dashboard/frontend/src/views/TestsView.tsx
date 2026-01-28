/**
 * Tests View - Execute behavioral tests with drill-down into failures.
 *
 * Provides:
 * - Test suite dashboard with pass/fail/skip counts
 * - Categorized test list with collapsible sections
 * - Failure detail panel with auto-diagnosis
 * - Derivation tree for actual results
 */

import { useState, useMemo } from "react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Progress } from "@/components/ui/progress"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible"
import {
  useTests,
  useRunTestsMutation,
  useRunSingleTestMutation,
  useArtifacts,
} from "@/hooks/useEngine"
import { DerivationTree } from "@/components/DerivationTree"
import { toast } from "sonner"
import { FlaskConical, Play, Copy, BookOpen, Download, Search, Loader2, Square, CheckSquare } from "lucide-react"
import { Input } from "@/components/ui/input"
import { Checkbox } from "@/components/ui/checkbox"
import { ViewContextMenu } from "@/components/ViewContextMenu"
import type { ContextAction } from "@/components/ViewContextMenu"
import { EmptyState } from "@/components/EmptyState"
import { ListSkeleton } from "@/components/skeletons/ListSkeleton"
import { useDashboardStore } from "@/stores/dashboardStore"
import { useSSE } from "@/hooks/useSSE"
import { api } from "@/lib/api"
import { exportTestsPDF } from "@/lib/pdf-export"
import type { TestResult, TestCase, TestSuiteResponse, RegressionComparison } from "@/lib/api"

// Test category configuration
const CATEGORIES = [
  { id: "positive", label: "Positive", icon: "✅", description: "Expected behaviors" },
  { id: "negative", label: "Negative", icon: "🚫", description: "Should not hold" },
  { id: "edge", label: "Edge Cases", icon: "⚡", description: "Boundary conditions" },
  { id: "machloket", label: "Machloket", icon: "⚖️", description: "Dispute variations" },
  { id: "inheritance", label: "Inheritance", icon: "🔗", description: "World hierarchy" },
]

export function TestsView() {
  const { currentReference, setCurrentReference } = useDashboardStore()

  // State
  const [selectedTest, setSelectedTest] = useState<TestResult | null>(null)
  const [expandedCategories, setExpandedCategories] = useState<Set<string>>(
    new Set(["positive", "negative"])
  )
  const [searchQuery, setSearchQuery] = useState("")
  const [selectedTests, setSelectedTests] = useState<Set<string>>(new Set())
  const [focusedTestIndex, setFocusedTestIndex] = useState<number>(-1)

  // Data fetching
  const { data: artifacts } = useArtifacts()
  const { data: testsData, isLoading: testsLoading } = useTests(currentReference)
  const runTestsMutation = useRunTestsMutation()
  const runSingleTestMutation = useRunSingleTestMutation()

  // SSE streaming state
  const [streamProgress, setStreamProgress] = useState<{
    index: number
    total: number
    running_passed: number
    running_failed: number
    running_skipped: number
    progress_pct: number
    latest_test: string
    latest_passed: boolean
  } | null>(null)

  const [streamResults, setStreamResults] = useState<TestSuiteResponse | null>(null)
  const [regression, setRegression] = useState<RegressionComparison | null>(null)

  const compareRegression = async (results: TestSuiteResponse) => {
    const ref = currentReference || "all"
    try {
      const comparison = await api.compareWithBaseline(ref, results)
      setRegression(comparison)
      // Save to history automatically
      await api.saveTestResults(ref, results)
    } catch {
      // No baseline yet, that's fine
      setRegression(null)
    }
  }

  const apiBase = import.meta.env.VITE_API_BASE || "http://localhost:8080/api"

  const { isStreaming, start: startSSE, stop: stopSSE } = useSSE<{
    "test:start": { total: number; reference: string | null }
    "test:progress": {
      index: number
      total: number
      test_id: string
      test_name: string
      category: string
      passed: boolean
      diagnosis: string | null
      running_passed: number
      running_failed: number
      running_skipped: number
      progress_pct: number
    }
    "test:complete": {
      total: number
      passed: number
      failed: number
      skipped: number
      pass_rate: number
      results: TestResult[]
    }
    "test:error": { error: string }
  }>({
    url: `${apiBase}/sse/tests/run${currentReference ? `?reference=${encodeURIComponent(currentReference)}` : ""}`,
    handlers: {
      "test:start": (data) => {
        setStreamProgress({
          index: 0,
          total: data.total,
          running_passed: 0,
          running_failed: 0,
          running_skipped: 0,
          progress_pct: 0,
          latest_test: "",
          latest_passed: true,
        })
        setStreamResults(null)
      },
      "test:progress": (data) => {
        setStreamProgress({
          index: data.index + 1,
          total: data.total,
          running_passed: data.running_passed,
          running_failed: data.running_failed,
          running_skipped: data.running_skipped,
          progress_pct: data.progress_pct,
          latest_test: data.test_name,
          latest_passed: data.passed,
        })
      },
      "test:complete": (data) => {
        const results: TestSuiteResponse = {
          total: data.total,
          passed: data.passed,
          failed: data.failed,
          skipped: data.skipped,
          pass_rate: data.pass_rate,
          results: data.results,
        }
        setStreamResults(results)
        setStreamProgress(null)
        stopSSE()
        compareRegression(results)
        if (data.failed > 0) {
          toast.error(`Tests completed: ${data.passed}/${data.total} passed`, {
            description: `${data.failed} failed, ${data.skipped} skipped`,
          })
        } else {
          toast.success(`Tests completed: ${data.passed}/${data.total} passed`, {
            description: data.skipped > 0 ? `${data.skipped} skipped` : undefined,
          })
        }
      },
      "test:error": (data) => {
        console.error("SSE test error:", data.error)
        setStreamProgress(null)
        stopSSE()
        toast.error("Test run failed", { description: data.error })
      },
    },
  })

  // Computed values
  const testResults = streamResults ?? runTestsMutation.data ?? null
  const tests = testsData?.tests ?? []

  // Filter tests by search query
  const filteredTests = useMemo(() => {
    if (!searchQuery.trim()) return tests
    const query = searchQuery.toLowerCase()
    return tests.filter(
      (test) =>
        test.id.toLowerCase().includes(query) ||
        test.name.toLowerCase().includes(query) ||
        (test.reference && test.reference.toLowerCase().includes(query))
    )
  }, [tests, searchQuery])

  // Flat list of all filtered tests for keyboard navigation
  const flatFilteredTests = useMemo(() => {
    return filteredTests
  }, [filteredTests])

  // Group tests by category (using filtered tests)
  const testsByCategory = useMemo(() => {
    const grouped: Record<string, TestCase[]> = {}
    for (const test of filteredTests) {
      const cat = test.category || "positive"
      if (!grouped[cat]) grouped[cat] = []
      grouped[cat].push(test)
    }
    return grouped
  }, [filteredTests])

  // Build result lookup
  const resultsById = useMemo(() => {
    const map: Record<string, TestResult> = {}
    if (testResults?.results) {
      for (const result of testResults.results) {
        map[result.test_id] = result
      }
    }
    return map
  }, [testResults])

  // Run single test
  const handleRunSingle = (testId: string) => {
    runSingleTestMutation.mutate(testId, {
      onSuccess: (result) => {
        setSelectedTest(result)
        if (result.passed) {
          toast.success(`Test passed: ${testId}`)
        } else {
          toast.error(`Test failed: ${testId}`, {
            description: result.diagnosis || undefined,
          })
        }
      },
      onError: (error) => {
        toast.error("Test run failed", { description: error.message })
      },
    })
  }

  // Toggle category expansion
  const toggleCategory = (cat: string) => {
    setExpandedCategories((prev) => {
      const next = new Set(prev)
      if (next.has(cat)) {
        next.delete(cat)
      } else {
        next.add(cat)
      }
      return next
    })
  }

  // Get status badge for test result
  const getStatusBadge = (testId: string) => {
    // Check if this test is currently running (during SSE stream)
    if (streamProgress && streamProgress.latest_test === testId) {
      return (
        <Badge className="bg-status-info animate-pulse">
          <Loader2 className="size-3 mr-1 animate-spin" />
          RUNNING
        </Badge>
      )
    }

    const result = resultsById[testId]
    if (!result) {
      // Show PENDING badge if we have results but this test wasn't run yet
      if (testResults && testResults.results.length > 0) {
        return <Badge variant="outline" className="text-status-neutral border-status-neutral-muted">PENDING</Badge>
      }
      return null
    }
    return result.passed ? (
      <Badge className="bg-status-success">PASS</Badge>
    ) : (
      <Badge variant="destructive">FAIL</Badge>
    )
  }

  // Toggle test selection
  const toggleTestSelection = (testId: string) => {
    setSelectedTests((prev) => {
      const next = new Set(prev)
      if (next.has(testId)) {
        next.delete(testId)
      } else {
        next.add(testId)
      }
      return next
    })
  }

  // Select/deselect all tests
  const toggleAllTests = () => {
    if (selectedTests.size === filteredTests.length) {
      setSelectedTests(new Set())
    } else {
      setSelectedTests(new Set(filteredTests.map((t) => t.id)))
    }
  }

  // Keyboard navigation handler
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (flatFilteredTests.length === 0) return

    if (e.key === "ArrowDown") {
      e.preventDefault()
      setFocusedTestIndex((prev) =>
        prev < flatFilteredTests.length - 1 ? prev + 1 : prev
      )
    } else if (e.key === "ArrowUp") {
      e.preventDefault()
      setFocusedTestIndex((prev) => (prev > 0 ? prev - 1 : prev))
    } else if (e.key === "Enter" && focusedTestIndex >= 0) {
      e.preventDefault()
      const test = flatFilteredTests[focusedTestIndex]
      if (test) {
        const result = resultsById[test.id]
        if (result) {
          setSelectedTest(result)
        } else {
          handleRunSingle(test.id)
        }
      }
    } else if (e.key === " " && focusedTestIndex >= 0) {
      e.preventDefault()
      const test = flatFilteredTests[focusedTestIndex]
      if (test) {
        toggleTestSelection(test.id)
      }
    }
  }

  return (
    <div className="flex gap-4 h-full min-h-0">
      {/* Left Panel - Test Suite */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header with controls */}
        <Card className="mb-3 flex-shrink-0 shadow-none bg-muted/30 border-transparent">
          <CardContent className="py-4">
            <div className="flex items-center justify-between gap-4">
              <div className="flex items-center gap-4">
                <Select
                  value={currentReference || "all"}
                  onValueChange={(v) => setCurrentReference(v === "all" ? "" : v)}
                >
                  <SelectTrigger className="w-40">
                    <SelectValue placeholder="All tests" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All references</SelectItem>
                    {artifacts?.map((ref) => (
                      <SelectItem key={ref.directory} value={ref.reference}>
                        {ref.reference}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <div className="relative">
                  <Search className="absolute left-2 top-1/2 -translate-y-1/2 size-4 text-muted-foreground" />
                  <Input
                    className="pl-8 w-48"
                    placeholder="Search tests..."
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                  />
                </div>
                <span className="text-sm text-muted-foreground">
                  {filteredTests.length === tests.length
                    ? `${tests.length} tests`
                    : `${filteredTests.length}/${tests.length} tests`}
                </span>
              </div>
              <div className="flex gap-2">
                {testResults && (
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      exportTestsPDF({
                        reference: currentReference || null,
                        total: testResults.total,
                        passed: testResults.passed,
                        failed: testResults.failed,
                        skipped: testResults.skipped,
                        pass_rate: testResults.pass_rate,
                        results: testResults.results.map((r) => ({
                          test_id: r.test_id,
                          passed: r.passed,
                          category: tests.find((t) => t.id === r.test_id)?.category,
                          diagnosis: r.diagnosis,
                        })),
                      })
                      toast.success("Report exported", {
                        description: "PDF saved to your downloads folder.",
                      })
                    }}
                  >
                    <Download className="size-3.5" />
                    Export PDF
                  </Button>
                )}
                {selectedTests.size > 0 && (
                  <Button
                    variant="outline"
                    onClick={() => {
                      // Run selected tests one by one
                      for (const testId of selectedTests) {
                        handleRunSingle(testId)
                      }
                      setSelectedTests(new Set())
                    }}
                  >
                    Run Selected ({selectedTests.size})
                  </Button>
                )}
                <Button
                  onClick={() => {
                    if (isStreaming) {
                      stopSSE()
                      setStreamProgress(null)
                    } else {
                      startSSE()
                    }
                  }}
                  disabled={tests.length === 0}
                  variant={isStreaming ? "destructive" : "default"}
                >
                  {isStreaming ? "Stop" : "Run All (Live)"}
                </Button>
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Live Progress Panel */}
        {streamProgress && (
          <Card className="mb-3 flex-shrink-0 border-t-2 border-t-status-info">
            <CardContent className="py-4 space-y-2">
              <div className="flex items-center justify-between text-sm">
                <span>
                  Running test {streamProgress.index}/{streamProgress.total}
                </span>
                <span>{streamProgress.progress_pct}%</span>
              </div>
              <Progress value={streamProgress.progress_pct} />
              <div className="flex gap-3 text-xs text-muted-foreground">
                <span className="text-status-success">
                  Passed: {streamProgress.running_passed}
                </span>
                <span className="text-status-error">
                  Failed: {streamProgress.running_failed}
                </span>
                {streamProgress.latest_test && (
                  <span>
                    Latest:{" "}
                    <span
                      className={
                        streamProgress.latest_passed
                          ? "text-status-success"
                          : "text-status-error"
                      }
                    >
                      {streamProgress.latest_test}
                    </span>
                  </span>
                )}
              </div>
            </CardContent>
          </Card>
        )}

        {/* Results Summary Dashboard */}
        {testResults && (
          <Card className="mb-3 flex-shrink-0 shadow-none bg-muted/30 border-transparent">
            <CardContent className="py-4">
              <div className="grid grid-cols-4 gap-4">
                <div className="text-center p-3 bg-status-success-soft rounded-lg">
                  <div className="text-2xl font-bold text-status-success">
                    {testResults.passed}
                  </div>
                  <div className="text-sm text-muted-foreground">Passed</div>
                </div>
                <div className="text-center p-3 bg-status-error-soft rounded-lg">
                  <div className="text-2xl font-bold text-status-error">
                    {testResults.failed}
                  </div>
                  <div className="text-sm text-muted-foreground">Failed</div>
                </div>
                <div className="text-center p-3 bg-status-warning-soft rounded-lg">
                  <div className="text-2xl font-bold text-status-warning">
                    {testResults.skipped}
                  </div>
                  <div className="text-sm text-muted-foreground">Skipped</div>
                </div>
                <div className="text-center p-3 bg-status-info-soft rounded-lg">
                  <div className="text-2xl font-bold text-status-info">
                    {testResults.pass_rate.toFixed(0)}%
                  </div>
                  <div className="text-sm text-muted-foreground">Pass Rate</div>
                </div>
              </div>
              <Progress
                value={testResults.pass_rate}
                className="mt-4 h-2"
              />
            </CardContent>
          </Card>
        )}

        {/* Regression Analysis */}
        {regression && (
          <Card className={`mb-3 flex-shrink-0 ${regression.has_regressions ? "border-t-2 border-t-status-error" : regression.has_baseline ? "border-t-2 border-t-status-success" : ""}`}>
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center gap-2 text-sm font-semibold">
                Regression Analysis
                {regression.has_regressions ? (
                  <Badge className="bg-status-error">Regressions Detected</Badge>
                ) : regression.has_baseline ? (
                  <Badge className="bg-status-success">No Regressions</Badge>
                ) : (
                  <Badge variant="outline">No Baseline</Badge>
                )}
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {regression.has_baseline ? (
                <>
                  <div className="grid grid-cols-2 gap-4 text-sm">
                    <div>
                      <span className="text-muted-foreground">Baseline: </span>
                      <span className="font-medium">{regression.baseline_pass_rate}%</span>
                      {regression.baseline_timestamp && (
                        <span className="text-xs text-muted-foreground ml-1">
                          ({new Date(regression.baseline_timestamp).toLocaleDateString()})
                        </span>
                      )}
                    </div>
                    <div>
                      <span className="text-muted-foreground">Current: </span>
                      <span className="font-medium">{regression.current_pass_rate}%</span>
                    </div>
                  </div>

                  {regression.new_failures.length > 0 && (
                    <div className="p-2 bg-status-error-soft rounded">
                      <div className="text-sm font-medium text-status-error mb-1">
                        New Failures ({regression.new_failures.length})
                      </div>
                      {regression.new_failures.map((id) => (
                        <div key={id} className="text-xs font-mono text-status-error">
                          {id}
                        </div>
                      ))}
                    </div>
                  )}

                  {regression.new_passes.length > 0 && (
                    <div className="p-2 bg-status-success-soft rounded">
                      <div className="text-sm font-medium text-status-success mb-1">
                        Newly Passing ({regression.new_passes.length})
                      </div>
                      {regression.new_passes.map((id) => (
                        <div key={id} className="text-xs font-mono text-status-success">
                          {id}
                        </div>
                      ))}
                    </div>
                  )}

                  <div className="flex gap-2 pt-2">
                    <Button
                      size="sm"
                      variant="outline"
                      onClick={() => {
                        if (testResults) {
                          api.saveTestBaseline(currentReference || "all", testResults).then(() => {
                            compareRegression(testResults)
                          })
                        }
                      }}
                    >
                      Update Baseline
                    </Button>
                  </div>
                </>
              ) : (
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <span>{regression.message}</span>
                  <Button
                    size="sm"
                    onClick={() => {
                      if (testResults) {
                        api.saveTestBaseline(currentReference || "all", testResults).then(() => {
                          compareRegression(testResults)
                        })
                      }
                    }}
                  >
                    Save as Baseline
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>
        )}

        {/* Test List by Category */}
        <Card className="flex-1 flex flex-col min-h-0" onKeyDown={handleKeyDown} tabIndex={0}>
          <CardHeader className="pb-2 flex-shrink-0">
            <CardTitle className="text-lg flex items-center justify-between">
              <span>Test Cases</span>
              {filteredTests.length > 0 && (
                <Button
                  variant="ghost"
                  size="sm"
                  className="text-xs h-7"
                  onClick={toggleAllTests}
                >
                  {selectedTests.size === filteredTests.length ? (
                    <>
                      <CheckSquare className="size-3.5 mr-1" />
                      Deselect All
                    </>
                  ) : (
                    <>
                      <Square className="size-3.5 mr-1" />
                      Select All
                    </>
                  )}
                </Button>
              )}
            </CardTitle>
          </CardHeader>
          <CardContent className="flex-1 overflow-hidden">
            {testsLoading ? (
              <ListSkeleton rows={6} showIcon showBadge />
            ) : tests.length === 0 ? (
              <EmptyState
                icon={FlaskConical}
                title="No tests available"
                description="Add YAML test files to tests/integration/gold_scenarios/ to begin testing."
                hint="Add YAML files to tests/integration/gold_scenarios/"
              />
            ) : filteredTests.length === 0 ? (
              <EmptyState
                icon={Search}
                title="No matching tests"
                description={`No tests match "${searchQuery}". Try a different search term.`}
              />
            ) : (
              <ScrollArea className="h-full pr-4">
                <div className="space-y-3">
                  {CATEGORIES.map((cat) => {
                    const catTests = testsByCategory[cat.id] || []
                    if (catTests.length === 0) return null

                    const passedInCat = catTests.filter(
                      (t) => resultsById[t.id]?.passed
                    ).length
                    const failedInCat = catTests.filter(
                      (t) => resultsById[t.id] && !resultsById[t.id].passed
                    ).length

                    return (
                      <Collapsible
                        key={cat.id}
                        open={expandedCategories.has(cat.id)}
                        onOpenChange={() => toggleCategory(cat.id)}
                      >
                        <CollapsibleTrigger asChild>
                          <div className="flex items-center justify-between p-3 bg-muted/50 rounded-lg cursor-pointer hover:bg-muted transition-colors">
                            <div className="flex items-center gap-2">
                              <span>{cat.icon}</span>
                              <span className="font-medium">{cat.label}</span>
                              <span className="text-sm text-muted-foreground">
                                ({catTests.length})
                              </span>
                            </div>
                            <div className="flex items-center gap-2">
                              {testResults && (
                                <div className="flex gap-1 text-xs">
                                  {passedInCat > 0 && (
                                    <Badge
                                      variant="outline"
                                      className="text-status-success border-status-success-muted"
                                    >
                                      {passedInCat}✓
                                    </Badge>
                                  )}
                                  {failedInCat > 0 && (
                                    <Badge
                                      variant="outline"
                                      className="text-status-error border-status-error-muted"
                                    >
                                      {failedInCat}✗
                                    </Badge>
                                  )}
                                </div>
                              )}
                              <span className="text-muted-foreground">
                                {expandedCategories.has(cat.id) ? "▼" : "▶"}
                              </span>
                            </div>
                          </div>
                        </CollapsibleTrigger>
                        <CollapsibleContent>
                          <div className="ml-4 mt-2 space-y-1">
                            {catTests.map((test) => {
                              const testIndex = flatFilteredTests.findIndex((t) => t.id === test.id)
                              const isFocused = testIndex === focusedTestIndex
                              const isSelected = selectedTests.has(test.id)
                              const testActions: ContextAction[] = [
                                {
                                  label: "Run This Test",
                                  icon: Play,
                                  onClick: () => handleRunSingle(test.id),
                                },
                                {
                                  label: "Copy Test ID",
                                  icon: Copy,
                                  onClick: () => navigator.clipboard.writeText(test.id),
                                },
                                {
                                  label: "View Source",
                                  icon: BookOpen,
                                  onClick: () => {
                                    if (test.reference) setCurrentReference(test.reference)
                                  },
                                  disabled: !test.reference,
                                  separator: true,
                                },
                              ]
                              return (
                                <ViewContextMenu key={test.id} actions={testActions}>
                                  <div
                                    className={`flex items-center justify-between p-2 rounded cursor-pointer transition-colors ${
                                      selectedTest?.test_id === test.id
                                        ? "bg-muted"
                                        : isFocused
                                        ? "bg-muted/70 ring-1 ring-primary"
                                        : "hover:bg-muted/50"
                                    }`}
                                    onClick={() => {
                                      setFocusedTestIndex(testIndex)
                                      const result = resultsById[test.id]
                                      if (result) {
                                        setSelectedTest(result)
                                      } else {
                                        handleRunSingle(test.id)
                                      }
                                    }}
                                  >
                                    <div className="flex items-center gap-2">
                                      <Checkbox
                                        checked={isSelected}
                                        onCheckedChange={() => toggleTestSelection(test.id)}
                                        onClick={(e) => e.stopPropagation()}
                                        className="flex-shrink-0"
                                      />
                                      <div className="flex-1 min-w-0">
                                        <div className="flex items-center gap-2">
                                          <span className="font-mono text-xs text-muted-foreground">
                                            {test.id}
                                          </span>
                                          {getStatusBadge(test.id)}
                                        </div>
                                        <div className="text-sm truncate">
                                          {test.name}
                                        </div>
                                        {test.reference && (
                                          <div className="text-xs text-muted-foreground">
                                            {test.reference}
                                          </div>
                                        )}
                                      </div>
                                    </div>
                                    <Button
                                      variant="ghost"
                                      size="sm"
                                      className="ml-2 flex-shrink-0"
                                      onClick={(e) => {
                                        e.stopPropagation()
                                        handleRunSingle(test.id)
                                      }}
                                      disabled={runSingleTestMutation.isPending}
                                    >
                                      ▶
                                    </Button>
                                  </div>
                                </ViewContextMenu>
                              )
                            })}
                          </div>
                        </CollapsibleContent>
                      </Collapsible>
                    )
                  })}
                </div>
              </ScrollArea>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Right Panel - Test Detail */}
      <div className="w-[450px] flex-shrink-0">
        <Card className="h-full flex flex-col">
          <CardHeader className="pb-2 flex-shrink-0">
            <CardTitle className="text-sm font-semibold">
              {selectedTest ? "Test Result" : "Select a Test"}
            </CardTitle>
          </CardHeader>
          <CardContent className="flex-1 overflow-auto">
            {runSingleTestMutation.isPending ? (
              <div className="text-center py-8 text-muted-foreground">
                <div className="animate-pulse">Running test...</div>
              </div>
            ) : selectedTest ? (
              <div className="space-y-4">
                {/* Status Header */}
                <div
                  className={`p-4 rounded-lg ${
                    selectedTest.passed
                      ? "bg-status-success-soft border border-status-success-muted"
                      : "bg-status-error-soft border border-status-error-muted"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-sm">
                      {selectedTest.test_id}
                    </span>
                    {selectedTest.passed ? (
                      <Badge className="bg-status-success">PASSED</Badge>
                    ) : (
                      <Badge variant="destructive">FAILED</Badge>
                    )}
                  </div>
                </div>

                {/* Expected vs Actual */}
                <div className="space-y-3">
                  {/* Expected section */}
                  <div>
                    <div className="text-sm font-medium mb-1.5">Expected</div>
                    <div className="p-3 bg-muted rounded text-xs space-y-1.5">
                      {selectedTest.expected.holds && (
                        <div>
                          <span className="text-muted-foreground">Should hold: </span>
                          <span className="font-mono text-status-success">
                            {Array.isArray(selectedTest.expected.holds)
                              ? selectedTest.expected.holds.join(", ")
                              : selectedTest.expected.holds}
                          </span>
                        </div>
                      )}
                      {selectedTest.expected.not_holds && (
                        <div>
                          <span className="text-muted-foreground">Should not hold: </span>
                          <span className="font-mono text-status-error">
                            {Array.isArray(selectedTest.expected.not_holds)
                              ? selectedTest.expected.not_holds.join(", ")
                              : selectedTest.expected.not_holds}
                          </span>
                        </div>
                      )}
                      {selectedTest.expected.count !== undefined && (
                        <div>
                          <span className="text-muted-foreground">Expected matches: </span>
                          <span className="font-mono font-semibold">{selectedTest.expected.count}</span>
                        </div>
                      )}
                    </div>
                  </div>

                  {/* Actual section */}
                  <div>
                    <div className="text-sm font-medium mb-1.5">Actual</div>
                    <div className="p-3 bg-muted rounded text-xs space-y-1.5">
                      {selectedTest.actual.error ? (
                        <div className="text-status-error font-medium">
                          Error: {selectedTest.actual.error}
                        </div>
                      ) : (
                        <>
                          {selectedTest.actual.query_matches && selectedTest.actual.query_matches.length > 0 && (
                            <div>
                              <span className="text-muted-foreground">
                                Query matches ({selectedTest.actual.query_matches.length}):
                              </span>
                              <ScrollArea className="max-h-24 mt-1">
                                <div className="space-y-0.5">
                                  {selectedTest.actual.query_matches.map((match: Record<string, unknown>, i: number) => (
                                    <div key={i} className="font-mono pl-2 border-l-2 border-muted-foreground/20">
                                      {Object.entries(match).map(([k, v]) => (
                                        <span key={k} className="mr-2">
                                          <span className="text-muted-foreground">{k}=</span>
                                          {String(v)}
                                        </span>
                                      ))}
                                    </div>
                                  ))}
                                </div>
                              </ScrollArea>
                            </div>
                          )}
                          {selectedTest.actual.query_error && (
                            <div className="text-status-error">
                              Query error: {selectedTest.actual.query_error}
                            </div>
                          )}
                          {selectedTest.actual.atoms && (
                            <div>
                              <span className="text-muted-foreground">
                                Derived atoms: {selectedTest.actual.atoms.length}
                              </span>
                            </div>
                          )}
                        </>
                      )}
                    </div>
                  </div>
                </div>

                {/* Auto-Diagnosis */}
                {selectedTest.diagnosis && (
                  <div className="p-4 border border-status-warning-muted bg-status-warning-soft rounded-lg">
                    <div className="text-sm font-medium text-status-warning mb-2">
                      Auto-Diagnosis
                    </div>
                    <div className="text-sm">{selectedTest.diagnosis}</div>
                  </div>
                )}

                {/* Derivation Tree */}
                {selectedTest.derivation && (
                  <div>
                    <div className="text-sm font-medium mb-2">
                      Derivation Tree
                    </div>
                    <DerivationTree
                      tree={selectedTest.derivation}
                      atom={selectedTest.test_id}
                      method="test"
                    />
                  </div>
                )}

                {/* Actions */}
                <div className="flex gap-2 pt-4 border-t">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleRunSingle(selectedTest.test_id)}
                  >
                    Re-run Test
                  </Button>
                </div>
              </div>
            ) : (
              <EmptyState
                icon={FlaskConical}
                title="Select a test"
                description="Choose a test from the list or run all tests to see detailed results."
              />
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default TestsView
