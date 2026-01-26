/**
 * Worlds View - Interactive Kripke Hierarchy Visualization
 *
 * Provides:
 * - Interactive DAG visualization of the 7-world Kripke hierarchy
 * - World detail panel with statistics, assertions, relationships
 * - World comparison tool
 * - "What holds here" query capability
 */

import { useMemo, useState, useCallback } from "react"
import {
  ReactFlow,
  Background,
  Controls,
  MiniMap,
  useNodesState,
  useEdgesState,
} from "@xyflow/react"
import type { Node, Edge } from "@xyflow/react"
import "@xyflow/react/dist/style.css"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { toast } from "sonner"
import { Network } from "lucide-react"
import { EmptyState } from "@/components/EmptyState"
import { ErrorState } from "@/components/ErrorState"
import { CardSkeleton } from "@/components/skeletons/CardSkeleton"
import { useWorlds, useQueryMutation } from "@/hooks/useEngine"
import { useDashboardStore } from "@/stores/dashboardStore"
import { useMutation } from "@tanstack/react-query"
import { api } from "@/lib/api"
import type { World } from "@/lib/api"
import { WorldDiff } from "@/components/WorldDiff"

// Layout positions for Kripke hierarchy
const POSITIONS: Record<string, { x: number; y: number }> = {
  base: { x: 250, y: 0 },
  mechaber: { x: 100, y: 150 },
  rema: { x: 250, y: 150 },
  gra: { x: 400, y: 150 },
  sefardi_yo: { x: 50, y: 300 },
  ashk_mb: { x: 250, y: 300 },
  ashk_ah: { x: 400, y: 300 },
}

// World display names
const WORLD_NAMES: Record<string, string> = {
  base: "Base (שולחן ערוך)",
  mechaber: "Mechaber (מחבר)",
  rema: "Rema (רמ״א)",
  gra: "Gra (גר״א)",
  sefardi_yo: "Sefardi/YO",
  ashk_mb: "Ashkenazi MB",
  ashk_ah: "Ashkenazi AH",
}

export function WorldsView() {
  const { data, isLoading, error, refetch } = useWorlds()
  const queryMutation = useQueryMutation()
  const diffMutation = useMutation({
    mutationFn: ({ worldA, worldB }: { worldA: string; worldB: string }) =>
      api.diffWorlds(worldA, worldB),
    onSuccess: () => {
      toast.success("World comparison complete")
    },
    onError: (error: Error) => {
      toast.error("Comparison failed", { description: error.message })
    },
  })
  const { currentWorld, setCurrentWorld } = useDashboardStore()

  // Selected world for detail panel
  const [selectedWorld, setSelectedWorld] = useState<World | null>(null)

  // Comparison mode
  const [compareWorld1, setCompareWorld1] = useState<string>("")
  const [compareWorld2, setCompareWorld2] = useState<string>("")

  // Build React Flow nodes and edges
  const { nodes, edges } = useMemo(() => {
    if (!data?.worlds) return { nodes: [], edges: [] }

    const nodes: Node[] = data.worlds.map((world) => ({
      id: world.id,
      position: POSITIONS[world.id] || { x: 0, y: 0 },
      data: {
        label: (
          <div
            className="text-center cursor-pointer"
            onClick={() => setSelectedWorld(world)}
          >
            <div className="font-semibold text-sm">
              {WORLD_NAMES[world.id] || world.name}
            </div>
            <div className="text-xs opacity-80 mt-1">
              {world.assertion_count} assertions
            </div>
            {world.override_count > 0 && (
              <div className="text-xs text-status-warning">
                {world.override_count} overrides
              </div>
            )}
          </div>
        ),
      },
      style: {
        background:
          world.id === currentWorld
            ? "#3b82f6"
            : world.id === "base"
            ? "#4a5568"
            : "#2d3748",
        color: "white",
        border: world.id === selectedWorld?.id ? "2px solid #10b981" : "1px solid #718096",
        borderRadius: 8,
        padding: 12,
        minWidth: 120,
      },
    }))

    const edges: Edge[] = data.worlds
      .filter((w) => w.parent)
      .map((world) => ({
        id: `${world.parent}-${world.id}`,
        source: world.parent!,
        target: world.id,
        type: "smoothstep",
        animated: true,
        style: { stroke: "#718096", strokeWidth: 2 },
        markerEnd: {
          type: "arrowclosed" as const,
          color: "#718096",
        },
      }))

    return { nodes, edges }
  }, [data, currentWorld, selectedWorld])

  const [nodesState, setNodes, onNodesChange] = useNodesState(nodes)
  const [edgesState, setEdges, onEdgesChange] = useEdgesState(edges)

  // Update nodes when data changes
  useMemo(() => {
    setNodes(nodes)
    setEdges(edges)
  }, [nodes, edges, setNodes, setEdges])

  // Query what holds in a specific world
  const queryHoldsInWorld = useCallback(
    (worldId: string) => {
      queryMutation.mutate(
        {
          pattern: `holds(P, ${worldId})`,
          world: worldId,
        },
        {
          onSuccess: (data) => {
            toast.success(`Query returned ${data.count} result${data.count !== 1 ? "s" : ""}`, {
              description: `holds(P, ${worldId})`,
            })
          },
          onError: (error) => {
            toast.error("Query failed", { description: error.message })
          },
        }
      )
    },
    [queryMutation]
  )

  // Query assertions in a world
  const queryAssertions = useCallback(
    (worldId: string) => {
      queryMutation.mutate(
        {
          pattern: `asserts(${worldId}, P)`,
          world: worldId,
        },
        {
          onSuccess: (data) => {
            toast.success(`Query returned ${data.count} result${data.count !== 1 ? "s" : ""}`, {
              description: `asserts(${worldId}, P)`,
            })
          },
          onError: (error) => {
            toast.error("Query failed", { description: error.message })
          },
        }
      )
    },
    [queryMutation]
  )

  // Compare two worlds
  const handleCompare = useCallback(() => {
    if (!compareWorld1 || !compareWorld2) return
    diffMutation.mutate({ worldA: compareWorld1, worldB: compareWorld2 })
  }, [compareWorld1, compareWorld2, diffMutation])

  if (isLoading) {
    return (
      <CardSkeleton count={4} lines={2} />
    )
  }

  if (error) {
    return (
      <ErrorState
        message="Failed to load world data. Check that the engine is running."
        onRetry={() => refetch()}
        hint="Check: mistaber serve is running"
      />
    )
  }

  return (
    <div className="flex gap-4 h-full">
      {/* Kripke Graph */}
      <div className="flex-1 space-y-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-semibold flex items-center justify-between">
              <span>Kripke World Hierarchy</span>
              <div className="flex gap-2 text-sm font-normal">
                <Badge variant="outline" className="bg-status-info-soft">
                  Current: {WORLD_NAMES[currentWorld] || currentWorld}
                </Badge>
                <Badge variant="secondary">
                  {data?.worlds.length || 0} worlds
                </Badge>
              </div>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <div className="h-[400px] border rounded-lg">
              <ReactFlow
                nodes={nodesState}
                edges={edgesState}
                onNodesChange={onNodesChange}
                onEdgesChange={onEdgesChange}
                fitView
                proOptions={{ hideAttribution: true }}
              >
                <Background />
                <Controls />
                <MiniMap
                  nodeColor={(node) =>
                    node.id === currentWorld ? "#3b82f6" : "#4a5568"
                  }
                />
              </ReactFlow>
            </div>
            <div className="mt-2 text-xs text-muted-foreground text-center">
              Click a world node to see details. Arrows show inheritance (child
              inherits from parent).
            </div>
          </CardContent>
        </Card>

        {/* World Grid */}
        <Card>
          <CardHeader>
            <CardTitle className="text-sm font-semibold">All Worlds</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-3">
              {data?.worlds.map((world) => (
                <div
                  key={world.id}
                  className={`p-3 border rounded-lg cursor-pointer transition-colors ${
                    world.id === currentWorld
                      ? "bg-primary/10 border-primary"
                      : "hover:bg-muted"
                  } ${
                    world.id === selectedWorld?.id
                      ? "ring-2 ring-status-success"
                      : ""
                  }`}
                  onClick={() => setSelectedWorld(world)}
                  onDoubleClick={() => setCurrentWorld(world.id)}
                >
                  <div className="font-semibold text-sm">
                    {WORLD_NAMES[world.id] || world.name}
                  </div>
                  <div className="text-xs text-muted-foreground mt-1">
                    {world.assertion_count} assertions
                    {world.override_count > 0 && (
                      <span className="text-status-warning ml-2">
                        +{world.override_count} overrides
                      </span>
                    )}
                  </div>
                  <div className="text-xs text-muted-foreground">
                    Parent: {world.parent || "none"}
                  </div>
                </div>
              ))}
            </div>
            <div className="mt-2 text-xs text-muted-foreground">
              Double-click to set as current world context
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Right Panel */}
      <div className="w-96 space-y-4">
        <Tabs defaultValue="detail">
          <TabsList className="w-full">
            <TabsTrigger value="detail" className="flex-1">
              Detail
            </TabsTrigger>
            <TabsTrigger value="compare" className="flex-1">
              Compare
            </TabsTrigger>
          </TabsList>

          {/* World Detail Tab */}
          <TabsContent value="detail">
            {selectedWorld ? (
              <Card>
                <CardHeader>
                  <CardTitle className="text-sm font-semibold">
                    {WORLD_NAMES[selectedWorld.id] || selectedWorld.name}
                  </CardTitle>
                </CardHeader>
                <CardContent className="space-y-4">
                  {/* Statistics */}
                  <div className="grid grid-cols-2 gap-3">
                    <div className="p-3 bg-muted rounded-lg text-center">
                      <div className="text-2xl font-bold">
                        {selectedWorld.assertion_count}
                      </div>
                      <div className="text-xs text-muted-foreground">
                        Direct Assertions
                      </div>
                    </div>
                    <div className="p-3 bg-muted rounded-lg text-center">
                      <div className="text-2xl font-bold">
                        {selectedWorld.override_count}
                      </div>
                      <div className="text-xs text-muted-foreground">
                        Overrides
                      </div>
                    </div>
                  </div>

                  {/* Relationships */}
                  <div className="space-y-2">
                    <div className="text-sm">
                      <span className="text-muted-foreground">Parent: </span>
                      {selectedWorld.parent ? (
                        <span
                          className="text-primary cursor-pointer hover:underline"
                          onClick={() => {
                            const parent = data?.worlds.find(
                              (w) => w.id === selectedWorld.parent
                            )
                            if (parent) setSelectedWorld(parent)
                          }}
                        >
                          {WORLD_NAMES[selectedWorld.parent] ||
                            selectedWorld.parent}
                        </span>
                      ) : (
                        <span className="text-muted-foreground">
                          none (root)
                        </span>
                      )}
                    </div>
                    <div className="text-sm">
                      <span className="text-muted-foreground">Children: </span>
                      {selectedWorld.children.length > 0 ? (
                        <span>
                          {selectedWorld.children.map((childId, i) => (
                            <span key={childId}>
                              {i > 0 && ", "}
                              <span
                                className="text-primary cursor-pointer hover:underline"
                                onClick={() => {
                                  const child = data?.worlds.find(
                                    (w) => w.id === childId
                                  )
                                  if (child) setSelectedWorld(child)
                                }}
                              >
                                {WORLD_NAMES[childId] || childId}
                              </span>
                            </span>
                          ))}
                        </span>
                      ) : (
                        <span className="text-muted-foreground">
                          none (leaf)
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Actions */}
                  <div className="space-y-2 pt-2">
                    <Button
                      className="w-full"
                      size="sm"
                      onClick={() => setCurrentWorld(selectedWorld.id)}
                    >
                      Set as Current World
                    </Button>
                    <Button
                      variant="outline"
                      className="w-full"
                      size="sm"
                      onClick={() => queryHoldsInWorld(selectedWorld.id)}
                      disabled={queryMutation.isPending}
                    >
                      {queryMutation.isPending
                        ? "Querying..."
                        : "What Holds Here?"}
                    </Button>
                    <Button
                      variant="outline"
                      className="w-full"
                      size="sm"
                      onClick={() => queryAssertions(selectedWorld.id)}
                      disabled={queryMutation.isPending}
                    >
                      Show Assertions
                    </Button>
                  </div>
                </CardContent>
              </Card>
            ) : (
              <Card>
                <CardContent className="py-8">
                  <EmptyState
                    icon={Network}
                    title="Select a world"
                    description="Click a world from the graph or grid to see its details."
                  />
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* Compare Tab */}
          <TabsContent value="compare">
            <Card>
              <CardHeader>
                <CardTitle className="text-sm font-semibold">Compare Worlds</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <label className="text-sm text-muted-foreground">
                    World 1
                  </label>
                  <Select value={compareWorld1} onValueChange={setCompareWorld1}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select world" />
                    </SelectTrigger>
                    <SelectContent>
                      {data?.worlds.map((world) => (
                        <SelectItem key={world.id} value={world.id}>
                          {WORLD_NAMES[world.id] || world.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <div className="space-y-2">
                  <label className="text-sm text-muted-foreground">
                    World 2
                  </label>
                  <Select value={compareWorld2} onValueChange={setCompareWorld2}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select world" />
                    </SelectTrigger>
                    <SelectContent>
                      {data?.worlds.map((world) => (
                        <SelectItem key={world.id} value={world.id}>
                          {WORLD_NAMES[world.id] || world.name}
                        </SelectItem>
                      ))}
                    </SelectContent>
                  </Select>
                </div>

                <Button
                  className="w-full"
                  onClick={handleCompare}
                  disabled={
                    !compareWorld1 ||
                    !compareWorld2 ||
                    compareWorld1 === compareWorld2 ||
                    diffMutation.isPending
                  }
                >
                  {diffMutation.isPending ? "Comparing..." : "Compare"}
                </Button>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        {/* Query Results */}
        {queryMutation.data && (
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold flex items-center justify-between">
                Query Results
                <Badge variant="secondary">{queryMutation.data.count}</Badge>
              </CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-[200px]">
                <div className="space-y-1">
                  {queryMutation.data.results.map((result, i) => (
                    <div
                      key={i}
                      className="p-2 bg-muted rounded text-xs font-mono"
                    >
                      {Object.entries(result).map(([k, v]) => (
                        <span key={k} className="mr-2">
                          <span className="text-muted-foreground">{k}:</span>{" "}
                          {String(v)}
                        </span>
                      ))}
                    </div>
                  ))}
                </div>
              </ScrollArea>
            </CardContent>
          </Card>
        )}

        {/* Diff Results */}
        {diffMutation.data && (
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold">World Diff</CardTitle>
            </CardHeader>
            <CardContent>
              <WorldDiff
                data={diffMutation.data}
                worldNames={WORLD_NAMES}
              />
            </CardContent>
          </Card>
        )}

        {/* Error Display */}
        {(queryMutation.error || diffMutation.error) && (
          <Card className="border-destructive">
            <CardContent className="py-3">
              <p className="text-sm text-destructive">
                {(queryMutation.error || diffMutation.error)?.message}
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  )
}

export default WorldsView
