/**
 * Query Builder View
 *
 * Schema-aware query builder deeply connected to the ontology.
 * Provides visual predicate selection, argument configuration,
 * and multiple query actions (query, compare, analyze, explain).
 */

import { useState, useMemo, useCallback, useEffect } from "react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { Label } from "@/components/ui/label"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Checkbox } from "@/components/ui/checkbox"
import { Textarea } from "@/components/ui/textarea"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  useWorlds,
  usePredicates,
  useQueryMutation,
  useCompareMutation,
  useAnalyzeMutation,
  useExplainMutation,
} from "@/hooks/useEngine"
import { toast } from "sonner"
import { DerivationTree } from "@/components/DerivationTree"
import { OntologyBrowser } from "@/components/OntologyBrowser"
import { ListSkeleton } from "@/components/skeletons/ListSkeleton"
import { useDashboardStore } from "@/stores/dashboardStore"
import { downloadJson } from "@/lib/download"
import { exportQueryPDF } from "@/lib/pdf-export"
import { exportAsYAML } from "@/lib/yaml-export"
import { Copy } from "lucide-react"
import type { Predicate } from "@/lib/api"

// Argument configuration for the query builder
interface ArgConfig {
  isVariable: boolean
  value: string // Variable name or constant value
}

export function QueryView() {
  // Global state
  const { currentWorld, setCurrentWorld, queryHistory } = useDashboardStore()

  // API data
  const { data: worldsData, isLoading: worldsLoading } = useWorlds()
  const { data: predicatesData, isLoading: predicatesLoading } = usePredicates()

  // Mutations
  const queryMutation = useQueryMutation()
  const compareMutation = useCompareMutation()
  const analyzeMutation = useAnalyzeMutation()
  const explainMutation = useExplainMutation()

  // Query builder state
  const [selectedPredicate, setSelectedPredicate] = useState<Predicate | null>(
    null
  )
  const [args, setArgs] = useState<ArgConfig[]>([])
  const [wrapInHolds, setWrapInHolds] = useState(false)
  const [holdsWorldIsVariable, setHoldsWorldIsVariable] = useState(true)
  const [holdsWorldValue, setHoldsWorldValue] = useState("W")

  // Worlds selected for Compare action (empty = compare all worlds)
  const [compareWorlds, setCompareWorlds] = useState<string[]>([])

  // Analyze mode state
  const [scenario, setScenario] = useState("")
  const [filterPattern, setFilterPattern] = useState("")

  // Raw pattern input (for advanced users)
  const [rawPattern, setRawPattern] = useState("world(X)")
  const [useRawPattern, setUseRawPattern] = useState(false)

  // Custom value input state for each argument
  const [customValues, setCustomValues] = useState<Record<number, string>>({})

  // Sort values lookup
  const sortsMap = useMemo(() => {
    const map: Record<string, string[]> = {}
    if (predicatesData?.sorts) {
      for (const sort of predicatesData.sorts) {
        map[sort.name] = sort.values
      }
    }
    return map
  }, [predicatesData])

  // Generate ASP pattern from builder state
  const generatedPattern = useMemo(() => {
    if (useRawPattern) return rawPattern

    if (!selectedPredicate) return ""

    // Build inner atom
    const argStrings = args.map((arg) => {
      if (arg.isVariable) {
        return arg.value || "_"
      }
      return arg.value || "_"
    })

    let pattern = `${selectedPredicate.name}(${argStrings.join(", ")})`

    // Wrap in holds/2 if enabled
    if (wrapInHolds) {
      const worldArg = holdsWorldIsVariable ? holdsWorldValue : `"${holdsWorldValue}"`
      pattern = `holds(${pattern}, ${worldArg})`
    }

    return pattern
  }, [
    useRawPattern,
    rawPattern,
    selectedPredicate,
    args,
    wrapInHolds,
    holdsWorldIsVariable,
    holdsWorldValue,
  ])

  // Handle predicate selection
  const handlePredicateSelect = useCallback(
    (predicate: Predicate) => {
      setSelectedPredicate(predicate)
      // Initialize arguments with variables based on signature
      const newArgs: ArgConfig[] = predicate.signature.map((_, i) => ({
        isVariable: true,
        value: String.fromCharCode(65 + i), // A, B, C, etc.
      }))
      setArgs(newArgs)
      setUseRawPattern(false)
    },
    []
  )

  // Update argument configuration
  const updateArg = useCallback((index: number, config: Partial<ArgConfig>) => {
    setArgs((prev) =>
      prev.map((arg, i) => (i === index ? { ...arg, ...config } : arg))
    )
  }, [])

  // Execute query
  const handleQuery = useCallback(() => {
    if (!generatedPattern) return
    queryMutation.mutate(
      {
        pattern: generatedPattern,
        world: currentWorld,
      },
      {
        onSuccess: (data) => {
          toast.success(`Query returned ${data.count} result${data.count !== 1 ? "s" : ""}`)
        },
        onError: (error) => {
          toast.error("Query failed", { description: error.message })
        },
      }
    )
  }, [generatedPattern, currentWorld, queryMutation])

  // Execute compare across worlds
  const handleCompare = useCallback(() => {
    if (!generatedPattern) return
    compareMutation.mutate(
      {
        pattern: generatedPattern,
        worlds: compareWorlds.length > 0 ? compareWorlds : undefined,
      },
      {
        onSuccess: (data) => {
          const worldCount = Object.keys(data.results).length
          toast.success(`Comparison complete across ${worldCount} world${worldCount !== 1 ? "s" : ""}`)
        },
        onError: (error) => {
          toast.error("Comparison failed", { description: error.message })
        },
      }
    )
  }, [generatedPattern, compareWorlds, compareMutation])

  // Execute analyze (push scenario)
  const handleAnalyze = useCallback(() => {
    if (!scenario) return
    analyzeMutation.mutate(
      {
        scenario,
        world: currentWorld,
        filter_pattern: filterPattern || undefined,
      },
      {
        onSuccess: (data) => {
          toast.success(`Analysis complete: ${data.atoms.length} atom${data.atoms.length !== 1 ? "s" : ""} derived`, {
            description: data.filtered ? `${data.filtered.length} matched filter` : undefined,
          })
        },
        onError: (error) => {
          toast.error("Analysis failed", { description: error.message })
        },
      }
    )
  }, [scenario, currentWorld, filterPattern, analyzeMutation])

  // Execute explain
  const handleExplain = useCallback(() => {
    if (!generatedPattern) return
    explainMutation.mutate(
      {
        atom: generatedPattern,
        world: currentWorld,
      },
      {
        onSuccess: (data) => {
          toast.success(
            data.holds ? "Atom holds" : "Atom does not hold",
            { description: `${data.atom} via ${data.method}` }
          )
        },
        onError: (error) => {
          toast.error("Explanation failed", { description: error.message })
        },
      }
    )
  }, [generatedPattern, currentWorld, explainMutation])

  // Listen for the global "mistaber:run-query" custom event (fired by Ctrl+Enter shortcut)
  useEffect(() => {
    function onRunQuery() {
      handleQuery()
    }
    document.addEventListener("mistaber:run-query", onRunQuery)
    return () => {
      document.removeEventListener("mistaber:run-query", onRunQuery)
    }
  }, [handleQuery])

  const isPending =
    queryMutation.isPending ||
    compareMutation.isPending ||
    analyzeMutation.isPending ||
    explainMutation.isPending

  if (predicatesLoading || worldsLoading) {
    return (
      <ListSkeleton rows={8} showIcon />
    )
  }

  return (
    <div className="flex gap-4 h-full">
      {/* Ontology Browser Sidebar */}
      <Card className="w-72 flex-shrink-0 flex flex-col h-full overflow-hidden">
        <CardHeader className="pb-2 flex-shrink-0">
          <CardTitle className="text-sm font-semibold">
            Ontology Browser
          </CardTitle>
        </CardHeader>
        <CardContent className="p-2 flex-1 overflow-hidden">
          <OntologyBrowser
            predicates={predicatesData?.predicates ?? []}
            sorts={predicatesData?.sorts ?? []}
            onSelectPredicate={handlePredicateSelect}
            selectedPredicate={selectedPredicate}
          />
        </CardContent>
      </Card>

      {/* Main Query Builder Area */}
      <div className="flex-1 space-y-4">
        {/* World Context Selector */}
        <Card className="shadow-none bg-muted/30 border-transparent">
          <CardContent className="py-3">
            <div className="flex items-center gap-4">
              <Label className="whitespace-nowrap">World Context:</Label>
              <Select value={currentWorld} onValueChange={setCurrentWorld}>
                <SelectTrigger className="w-40">
                  <SelectValue />
                </SelectTrigger>
                <SelectContent>
                  {worldsData?.worlds.map((world) => (
                    <SelectItem key={world.id} value={world.id}>
                      {world.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <div className="text-sm text-muted-foreground">
                Queries will use this world as context
              </div>
            </div>
          </CardContent>
        </Card>

        {/* Query Builder Tabs */}
        <Tabs defaultValue="builder" onValueChange={(v) => setUseRawPattern(v === "raw")}>
          <TabsList>
            <TabsTrigger value="builder">Visual Builder</TabsTrigger>
            <TabsTrigger value="raw">Raw Pattern</TabsTrigger>
            <TabsTrigger value="analyze">Analyze (Push)</TabsTrigger>
            <TabsTrigger value="history">History</TabsTrigger>
          </TabsList>

          {/* Visual Query Builder */}
          <TabsContent value="builder" className="space-y-4">
            <Card>
              <CardHeader>
                <CardTitle className="text-sm font-semibold">
                  {selectedPredicate ? (
                    <>
                      <span className="font-mono">{selectedPredicate.name}</span>
                      <span className="text-muted-foreground font-normal">
                        {" "}
                        / arity {selectedPredicate.arity}
                      </span>
                    </>
                  ) : (
                    "Select a Predicate"
                  )}
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {selectedPredicate ? (
                  <>
                    {/* Predicate Info */}
                    <div className="flex gap-4 text-sm">
                      <div>
                        <span className="text-muted-foreground">Category: </span>
                        <Badge variant="secondary">
                          {selectedPredicate.category}
                        </Badge>
                      </div>
                      <div>
                        <span className="text-muted-foreground">CWA: </span>
                        <span>{selectedPredicate.cwa ? "Yes" : "No (OWA)"}</span>
                      </div>
                    </div>
                    <div className="text-sm text-muted-foreground">
                      {selectedPredicate.description}
                    </div>

                    {/* Arguments Configuration */}
                    <div className="space-y-3 pt-2">
                      <div className="text-sm font-medium">Arguments</div>
                      {selectedPredicate.signature.map((sort, i) => (
                        <div
                          key={i}
                          className="flex items-center gap-4 p-3 border rounded-lg"
                        >
                          <div className="w-24">
                            <div className="text-sm font-medium">Arg {i + 1}</div>
                            <div className="text-xs text-muted-foreground">
                              {sort}
                            </div>
                          </div>

                          <div className="flex items-center gap-2">
                            <Checkbox
                              id={`var-${i}`}
                              checked={args[i]?.isVariable}
                              onCheckedChange={(checked) =>
                                updateArg(i, {
                                  isVariable: !!checked,
                                  value: checked ? String.fromCharCode(65 + i) : "",
                                })
                              }
                            />
                            <Label htmlFor={`var-${i}`} className="text-sm">
                              Variable
                            </Label>
                          </div>

                          {args[i]?.isVariable ? (
                            <Input
                              className="w-20 font-mono"
                              value={args[i]?.value || ""}
                              onChange={(e) =>
                                updateArg(i, { value: e.target.value })
                              }
                              placeholder="X"
                            />
                          ) : args[i]?.value === "_custom" ? (
                            <div className="flex gap-2">
                              <Input
                                className="w-32 font-mono"
                                value={customValues[i] || ""}
                                onChange={(e) => {
                                  setCustomValues((prev) => ({
                                    ...prev,
                                    [i]: e.target.value,
                                  }))
                                  updateArg(i, { value: e.target.value || "_custom" })
                                }}
                                placeholder="Enter value"
                                autoFocus
                              />
                              <Button
                                variant="ghost"
                                size="sm"
                                onClick={() => {
                                  updateArg(i, { value: "" })
                                  setCustomValues((prev) => {
                                    const next = { ...prev }
                                    delete next[i]
                                    return next
                                  })
                                }}
                              >
                                ×
                              </Button>
                            </div>
                          ) : (
                            <Select
                              value={args[i]?.value || ""}
                              onValueChange={(value) => {
                                if (value === "_custom") {
                                  updateArg(i, { value: "_custom" })
                                } else {
                                  updateArg(i, { value })
                                }
                              }}
                            >
                              <SelectTrigger className="w-40">
                                <SelectValue placeholder="Select value" />
                              </SelectTrigger>
                              <SelectContent>
                                {(sortsMap[sort] || []).map((val) => (
                                  <SelectItem key={val} value={val}>
                                    {val}
                                  </SelectItem>
                                ))}
                                {/* Allow custom value */}
                                <SelectItem value="_custom">
                                  Custom...
                                </SelectItem>
                              </SelectContent>
                            </Select>
                          )}
                        </div>
                      ))}
                    </div>

                    {/* Holds Wrapper */}
                    <div className="p-3 border rounded-lg space-y-3">
                      <div className="flex items-center gap-2">
                        <Checkbox
                          id="wrap-holds"
                          checked={wrapInHolds}
                          onCheckedChange={(checked) =>
                            setWrapInHolds(!!checked)
                          }
                        />
                        <Label htmlFor="wrap-holds" className="text-sm">
                          Wrap in holds/2
                        </Label>
                      </div>
                      {wrapInHolds && (
                        <div className="flex items-center gap-4 pl-6">
                          <div className="flex items-center gap-2">
                            <Checkbox
                              id="holds-var"
                              checked={holdsWorldIsVariable}
                              onCheckedChange={(checked) =>
                                setHoldsWorldIsVariable(!!checked)
                              }
                            />
                            <Label htmlFor="holds-var" className="text-sm">
                              Variable
                            </Label>
                          </div>
                          {holdsWorldIsVariable ? (
                            <Input
                              className="w-20 font-mono"
                              value={holdsWorldValue}
                              onChange={(e) => setHoldsWorldValue(e.target.value)}
                              placeholder="W"
                            />
                          ) : (
                            <Select
                              value={holdsWorldValue}
                              onValueChange={setHoldsWorldValue}
                            >
                              <SelectTrigger className="w-40">
                                <SelectValue />
                              </SelectTrigger>
                              <SelectContent>
                                {worldsData?.worlds.map((world) => (
                                  <SelectItem key={world.id} value={world.id}>
                                    {world.name}
                                  </SelectItem>
                                ))}
                              </SelectContent>
                            </Select>
                          )}
                        </div>
                      )}
                    </div>
                  </>
                ) : (
                  <div className="text-center py-8 text-muted-foreground">
                    Select a predicate from the ontology browser to build your
                    query
                  </div>
                )}

                {/* Generated Pattern Preview */}
                {generatedPattern && (
                  <div className="p-3 bg-muted rounded-lg">
                    <div className="text-xs text-muted-foreground mb-1">
                      Generated Pattern
                    </div>
                    <code className="text-sm font-mono">{generatedPattern}</code>
                  </div>
                )}
              </CardContent>
            </Card>
          </TabsContent>

          {/* Raw Pattern Input */}
          <TabsContent value="raw">
            <Card>
              <CardHeader>
                <CardTitle className="text-sm font-semibold">Raw ASP Pattern</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <Input
                  className="font-mono"
                  value={rawPattern}
                  onChange={(e) => {
                    setRawPattern(e.target.value)
                    setUseRawPattern(true)
                  }}
                  placeholder="Enter ASP pattern..."
                  onKeyDown={(e) => e.key === "Enter" && handleQuery()}
                />
                <div className="flex gap-2 flex-wrap">
                  <span className="text-sm text-muted-foreground">
                    Quick patterns:
                  </span>
                  {[
                    "world(X)",
                    "holds(sakana(M), W)",
                    "machloket(T, A, B, E)",
                    "accessible(Child, Parent)",
                    "forbidden(W, A, S, C)",
                  ].map((q) => (
                    <Badge
                      key={q}
                      variant="outline"
                      className="cursor-pointer hover:bg-secondary transition-colors"
                      onClick={() => {
                        setRawPattern(q)
                        setUseRawPattern(true)
                      }}
                    >
                      {q}
                    </Badge>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Analyze (Push Mode) */}
          <TabsContent value="analyze">
            <Card>
              <CardHeader>
                <CardTitle className="text-sm font-semibold">Scenario Analysis (Push Mode)</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div>
                  <Label>Scenario Facts (ASP)</Label>
                  <Textarea
                    className="font-mono mt-1"
                    rows={6}
                    value={scenario}
                    onChange={(e) => setScenario(e.target.value)}
                    placeholder="% Enter ASP facts describing the scenario
mixture(m1).
food(m1, basar).
food(m1, dag).
tavlin(m1, false)."
                  />
                </div>
                <div>
                  <Label>Filter Pattern (optional)</Label>
                  <Input
                    className="font-mono mt-1"
                    value={filterPattern}
                    onChange={(e) => setFilterPattern(e.target.value)}
                    placeholder="forbidden(W, A, m1, C)"
                  />
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          {/* Query History */}
          <TabsContent value="history">
            <Card>
              <CardHeader>
                <CardTitle className="text-sm font-semibold">Recent Queries</CardTitle>
              </CardHeader>
              <CardContent>
                {queryHistory.length === 0 ? (
                  <div className="text-center py-8 text-muted-foreground">
                    No queries yet
                  </div>
                ) : (
                  <ScrollArea className="h-[300px]">
                    <div className="space-y-2">
                      {queryHistory.map((item) => (
                        <div
                          key={item.id}
                          className="flex items-center justify-between p-2 hover:bg-muted rounded cursor-pointer transition-colors"
                          onClick={() => {
                            setRawPattern(item.pattern)
                            setUseRawPattern(true)
                          }}
                        >
                          <div>
                            <code className="text-sm">{item.pattern}</code>
                            {item.world && (
                              <span className="text-xs text-muted-foreground ml-2">
                                @ {item.world}
                              </span>
                            )}
                          </div>
                          <Badge variant="secondary">{item.resultCount}</Badge>
                        </div>
                      ))}
                    </div>
                  </ScrollArea>
                )}
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        {/* Action Buttons */}
        <Card>
          <CardContent className="py-3 space-y-3">
            <div className="flex gap-2">
              <Button
                onClick={handleQuery}
                disabled={isPending || !generatedPattern}
              >
                {queryMutation.isPending ? "Querying..." : "Query"}
              </Button>
              <Button
                variant="outline"
                onClick={handleCompare}
                disabled={isPending || !generatedPattern}
              >
                {compareMutation.isPending ? "Comparing..." : "Compare"}
              </Button>
              <Button
                variant="outline"
                onClick={handleAnalyze}
                disabled={isPending || !scenario}
              >
                {analyzeMutation.isPending ? "Analyzing..." : "Analyze"}
              </Button>
              <Button
                variant="outline"
                onClick={handleExplain}
                disabled={isPending || !generatedPattern}
              >
                {explainMutation.isPending ? "Explaining..." : "Explain"}
              </Button>
            </div>

            {/* Compare world selector */}
            {worldsData && (
              <div className="flex items-center gap-3">
                <Label className="text-xs text-muted-foreground whitespace-nowrap">
                  Compare worlds:
                </Label>
                <div className="flex flex-wrap gap-1">
                  {worldsData.worlds.map((world) => {
                    const isSelected = compareWorlds.includes(world.id)
                    return (
                      <Button
                        key={world.id}
                        variant={isSelected ? "default" : "outline"}
                        size="sm"
                        className="h-6 text-xs px-2"
                        onClick={() => {
                          setCompareWorlds((prev) =>
                            isSelected
                              ? prev.filter((w) => w !== world.id)
                              : [...prev, world.id]
                          )
                        }}
                      >
                        {world.name}
                      </Button>
                    )
                  })}
                </div>
                {compareWorlds.length > 0 && (
                  <Button
                    variant="ghost"
                    size="sm"
                    className="h-6 text-xs"
                    onClick={() => setCompareWorlds([])}
                  >
                    Clear
                  </Button>
                )}
                <span className="text-xs text-muted-foreground">
                  {compareWorlds.length === 0
                    ? "(all worlds)"
                    : `(${compareWorlds.length} selected)`}
                </span>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Results Display */}
        {queryMutation.data && (
          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-semibold flex items-center justify-between">
                <span className="flex items-center gap-2">
                  Query Results
                  <Badge variant="secondary">
                    {queryMutation.data.count} results
                  </Badge>
                </span>
                <div className="flex gap-1">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      if (!queryMutation.data) return
                      const text = queryMutation.data.results
                        .map((r) =>
                          Object.entries(r)
                            .map(([k, v]) => `${k}=${String(v)}`)
                            .join(", ")
                        )
                        .join("\n")
                      navigator.clipboard.writeText(text)
                      toast.success("Results copied to clipboard")
                    }}
                  >
                    <Copy className="size-3.5 mr-1" />
                    Copy
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      const exportData = {
                        export_type: "query_results",
                        export_version: "1.0",
                        exported_at: new Date().toISOString(),
                        query: {
                          pattern: generatedPattern,
                          world: currentWorld,
                        },
                        results: queryMutation.data?.results ?? [],
                        count: queryMutation.data?.count ?? 0,
                      }
                      const timestamp = new Date().toISOString().slice(0, 19).replace(/:/g, "-")
                      downloadJson(exportData, `query_results_${timestamp}.json`)
                    }}
                  >
                    JSON
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      if (!queryMutation.data) return
                      exportQueryPDF({
                        pattern: generatedPattern || rawPattern,
                        world: currentWorld,
                        results: queryMutation.data.results,
                        count: queryMutation.data.count,
                        timestamp: new Date().toISOString(),
                      })
                    }}
                  >
                    PDF
                  </Button>
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => {
                      if (!queryMutation.data) return
                      exportAsYAML(
                        {
                          pattern: generatedPattern || rawPattern,
                          world: currentWorld,
                          ...queryMutation.data,
                          exported_at: new Date().toISOString(),
                        },
                        `query-results.yaml`,
                      )
                    }}
                  >
                    YAML
                  </Button>
                </div>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-[300px]">
                <div className="space-y-2">
                  {queryMutation.data.results.map((result, i) => (
                    <div
                      key={i}
                      className="p-2 bg-muted rounded font-mono text-sm"
                    >
                      {Object.entries(result).map(([k, v]) => (
                        <span key={k} className="mr-4">
                          <span className="text-muted-foreground">{k}:</span>{" "}
                          <span>{String(v)}</span>
                        </span>
                      ))}
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        )}

        {/* Compare Results */}
        {compareMutation.data && (
          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-semibold">Compare Results</CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-[300px]">
                <div className="space-y-4">
                  {Object.entries(compareMutation.data.results).map(
                    ([world, results]) => (
                      <div key={world}>
                        <div className="flex items-center gap-2 mb-2">
                          <span className="font-medium">{world}</span>
                          <Badge variant="secondary">
                            {(results as unknown[]).length}
                          </Badge>
                        </div>
                        <div className="pl-4 space-y-1">
                          {(results as Record<string, unknown>[]).map(
                            (result, i) => (
                              <div
                                key={i}
                                className="p-2 bg-muted rounded font-mono text-sm"
                              >
                                {Object.entries(result).map(([k, v]) => (
                                  <span key={k} className="mr-4">
                                    <span className="text-muted-foreground">
                                      {k}:
                                    </span>{" "}
                                    <span>{String(v)}</span>
                                  </span>
                                ))}
                              </div>
                            )
                          )}
                        </div>
                      </div>
                    )
                  )}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        )}

        {/* Analyze Results */}
        {analyzeMutation.data && (
          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-semibold flex items-center justify-between">
                Analyze Results
                <Badge variant="secondary">
                  {analyzeMutation.data.atoms.length} atoms derived
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="text-sm text-muted-foreground mb-2">
                World: {analyzeMutation.data.world}
              </div>
              {analyzeMutation.data.filtered && (
                <div className="mb-3">
                  <div className="text-sm font-medium mb-1">
                    Filtered ({analyzeMutation.data.filtered.length})
                  </div>
                  <div className="space-y-1">
                    {analyzeMutation.data.filtered.map((atom, i) => (
                      <div key={i} className="p-2 bg-primary/10 rounded font-mono text-sm">
                        {atom}
                      </div>
                    ))}
                  </div>
                </div>
              )}
              <ScrollArea className="h-[200px]">
                <div className="space-y-1">
                  {analyzeMutation.data.atoms.map((atom, i) => (
                    <div key={i} className="p-2 bg-muted rounded font-mono text-sm">
                      {atom}
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        )}

        {/* Explain Results */}
        {explainMutation.data && (
          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-semibold flex items-center justify-between">
                Explanation
                <Badge variant={explainMutation.data.holds ? "default" : "secondary"}>
                  {explainMutation.data.holds ? "HOLDS" : "DOES NOT HOLD"}
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-2">
                <div className="text-sm">
                  <span className="text-muted-foreground">Atom:</span>{" "}
                  <code>{explainMutation.data.atom}</code>
                </div>
                <div className="text-sm">
                  <span className="text-muted-foreground">World:</span>{" "}
                  {explainMutation.data.world}
                </div>
                <div className="text-sm">
                  <span className="text-muted-foreground">Method:</span>{" "}
                  {explainMutation.data.method}
                </div>
                {/* Derivation Tree Visualization */}
                <div className="mt-4">
                  <div className="text-sm font-medium mb-2">Derivation Tree</div>
                  <DerivationTree
                    tree={explainMutation.data.tree ?? null}
                    atom={explainMutation.data.atom}
                    method={explainMutation.data.method}
                  />
                </div>
              </div>
            </CardContent>
          </Card>
        )}

        {/* Error Display */}
        {(queryMutation.error ||
          compareMutation.error ||
          analyzeMutation.error ||
          explainMutation.error) && (
          <Card className="border-destructive">
            <CardContent className="pt-4">
              <p className="text-destructive">
                Error:{" "}
                {(
                  queryMutation.error ||
                  compareMutation.error ||
                  analyzeMutation.error ||
                  explainMutation.error
                )?.message}
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  )
}

export default QueryView
