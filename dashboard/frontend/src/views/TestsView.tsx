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
import { useQueryClient } from "@tanstack/react-query"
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
import { useDashboardStore } from "@/stores/dashboardStore"
import type { TestResult, TestCase } from "@/lib/api"

// Test category configuration
const CATEGORIES = [
  { id: "positive", label: "Positive", icon: "✅", description: "Expected behaviors" },
  { id: "negative", label: "Negative", icon: "🚫", description: "Should not hold" },
  { id: "edge", label: "Edge Cases", icon: "⚡", description: "Boundary conditions" },
  { id: "machloket", label: "Machloket", icon: "⚖️", description: "Dispute variations" },
  { id: "inheritance", label: "Inheritance", icon: "🔗", description: "World hierarchy" },
]

export function TestsView() {
  const queryClient = useQueryClient()
  const { currentReference, setCurrentReference } = useDashboardStore()

  // State
  const [selectedTest, setSelectedTest] = useState<TestResult | null>(null)
  const [expandedCategories, setExpandedCategories] = useState<Set<string>>(
    new Set(["positive", "negative"])
  )

  // Data fetching
  const { data: artifacts } = useArtifacts()
  const { data: testsData, isLoading: testsLoading } = useTests(currentReference)
  const runTestsMutation = useRunTestsMutation()
  const runSingleTestMutation = useRunSingleTestMutation()

  // Computed values
  const testResults = runTestsMutation.data
  const tests = testsData?.tests ?? []

  // Group tests by category
  const testsByCategory = useMemo(() => {
    const grouped: Record<string, TestCase[]> = {}
    for (const test of tests) {
      const cat = test.category || "positive"
      if (!grouped[cat]) grouped[cat] = []
      grouped[cat].push(test)
    }
    return grouped
  }, [tests])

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

  // Run all tests
  const handleRunAll = () => {
    runTestsMutation.mutate(currentReference || undefined, {
      onSuccess: () => {
        queryClient.invalidateQueries({ queryKey: ["tests"] })
      },
    })
  }

  // Run single test
  const handleRunSingle = (testId: string) => {
    runSingleTestMutation.mutate(testId, {
      onSuccess: (result) => {
        setSelectedTest(result)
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
    const result = resultsById[testId]
    if (!result) return null
    return result.passed ? (
      <Badge className="bg-green-600">PASS</Badge>
    ) : (
      <Badge variant="destructive">FAIL</Badge>
    )
  }

  const isPending = runTestsMutation.isPending || runSingleTestMutation.isPending

  return (
    <div className="flex gap-4 h-full min-h-0">
      {/* Left Panel - Test Suite */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header with controls */}
        <Card className="mb-4 flex-shrink-0">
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
                <span className="text-sm text-muted-foreground">
                  {tests.length} tests available
                </span>
              </div>
              <Button onClick={handleRunAll} disabled={isPending || tests.length === 0}>
                {runTestsMutation.isPending ? "Running..." : "Run All Tests"}
              </Button>
            </div>
          </CardContent>
        </Card>

        {/* Results Summary Dashboard */}
        {testResults && (
          <Card className="mb-4 flex-shrink-0">
            <CardContent className="py-4">
              <div className="grid grid-cols-4 gap-4">
                <div className="text-center p-3 bg-green-600/10 rounded-lg">
                  <div className="text-2xl font-bold text-green-500">
                    {testResults.passed}
                  </div>
                  <div className="text-sm text-muted-foreground">Passed</div>
                </div>
                <div className="text-center p-3 bg-red-600/10 rounded-lg">
                  <div className="text-2xl font-bold text-red-500">
                    {testResults.failed}
                  </div>
                  <div className="text-sm text-muted-foreground">Failed</div>
                </div>
                <div className="text-center p-3 bg-yellow-600/10 rounded-lg">
                  <div className="text-2xl font-bold text-yellow-500">
                    {testResults.skipped}
                  </div>
                  <div className="text-sm text-muted-foreground">Skipped</div>
                </div>
                <div className="text-center p-3 bg-blue-600/10 rounded-lg">
                  <div className="text-2xl font-bold text-blue-500">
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

        {/* Test List by Category */}
        <Card className="flex-1 flex flex-col min-h-0">
          <CardHeader className="pb-2 flex-shrink-0">
            <CardTitle className="text-lg">Test Cases</CardTitle>
          </CardHeader>
          <CardContent className="flex-1 overflow-hidden">
            {testsLoading ? (
              <div className="text-center py-8 text-muted-foreground">
                Loading tests...
              </div>
            ) : tests.length === 0 ? (
              <div className="text-center py-8 text-muted-foreground">
                <div className="mb-2">No tests available</div>
                <div className="text-xs">
                  Add YAML test files to tests/integration/gold_scenarios/
                </div>
              </div>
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
                                      className="text-green-500 border-green-500/50"
                                    >
                                      {passedInCat}✓
                                    </Badge>
                                  )}
                                  {failedInCat > 0 && (
                                    <Badge
                                      variant="outline"
                                      className="text-red-500 border-red-500/50"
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
                            {catTests.map((test) => (
                              <div
                                key={test.id}
                                className={`flex items-center justify-between p-2 rounded cursor-pointer hover:bg-muted/50 transition-colors ${
                                  selectedTest?.test_id === test.id
                                    ? "bg-muted"
                                    : ""
                                }`}
                                onClick={() => {
                                  const result = resultsById[test.id]
                                  if (result) {
                                    setSelectedTest(result)
                                  } else {
                                    handleRunSingle(test.id)
                                  }
                                }}
                              >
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
                            ))}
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
            <CardTitle className="text-lg">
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
                      ? "bg-green-600/10 border border-green-600/30"
                      : "bg-red-600/10 border border-red-600/30"
                  }`}
                >
                  <div className="flex items-center justify-between">
                    <span className="font-mono text-sm">
                      {selectedTest.test_id}
                    </span>
                    {selectedTest.passed ? (
                      <Badge className="bg-green-600">PASSED</Badge>
                    ) : (
                      <Badge variant="destructive">FAILED</Badge>
                    )}
                  </div>
                </div>

                {/* Expected vs Actual */}
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <div className="text-sm font-medium mb-2">Expected</div>
                    <pre className="p-3 bg-muted rounded text-xs overflow-auto max-h-32">
                      {JSON.stringify(selectedTest.expected, null, 2)}
                    </pre>
                  </div>
                  <div>
                    <div className="text-sm font-medium mb-2">Actual</div>
                    <pre className="p-3 bg-muted rounded text-xs overflow-auto max-h-32">
                      {JSON.stringify(selectedTest.actual, null, 2)}
                    </pre>
                  </div>
                </div>

                {/* Auto-Diagnosis */}
                {selectedTest.diagnosis && (
                  <div className="p-4 border border-yellow-600/30 bg-yellow-600/10 rounded-lg">
                    <div className="text-sm font-medium text-yellow-500 mb-2">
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
              <div className="text-center py-12 text-muted-foreground">
                <div className="text-4xl mb-4">🧪</div>
                <div>Select a test to view details</div>
                <div className="text-xs mt-2">
                  Or run all tests to see results
                </div>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  )
}

export default TestsView
