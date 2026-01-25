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
import { useWorlds, useQueryMutation, useCompareMutation } from "@/hooks/useEngine"
import { useDashboardStore } from "@/stores/dashboardStore"
import type { World } from "@/lib/api"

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
  const { data, isLoading, error } = useWorlds()
  const queryMutation = useQueryMutation()
  const compareMutation = useCompareMutation()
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
              <div className="text-xs text-yellow-300">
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
      queryMutation.mutate({
        pattern: `holds(P, ${worldId})`,
        world: worldId,
      })
    },
    [queryMutation]
  )

  // Query assertions in a world
  const queryAssertions = useCallback(
    (worldId: string) => {
      queryMutation.mutate({
        pattern: `asserts(${worldId}, P)`,
        world: worldId,
      })
    },
    [queryMutation]
  )

  // Compare two worlds
  const handleCompare = useCallback(() => {
    if (!compareWorld1 || !compareWorld2) return
    compareMutation.mutate({
      pattern: "holds(P, W)",
      worlds: [compareWorld1, compareWorld2],
    })
  }, [compareWorld1, compareWorld2, compareMutation])

  if (isLoading) {
    return (
      <div className="text-center py-12 text-muted-foreground">
        Loading worlds...
      </div>
    )
  }

  if (error) {
    return (
      <Card className="border-destructive">
        <CardContent className="pt-4">
          <p className="text-destructive">
            Error loading worlds: {(error as Error).message}
          </p>
        </CardContent>
      </Card>
    )
  }

  return (
    <div className="flex gap-4 h-full">
      {/* Kripke Graph */}
      <div className="flex-1 space-y-4">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="flex items-center justify-between">
              <span>Kripke World Hierarchy</span>
              <div className="flex gap-2 text-sm font-normal">
                <Badge variant="outline" className="bg-blue-600/20">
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
            <CardTitle>All Worlds</CardTitle>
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
                      ? "ring-2 ring-green-500"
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
                      <span className="text-yellow-600 ml-2">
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
                  <CardTitle className="text-lg">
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
                <CardContent className="py-8 text-center text-muted-foreground">
                  Select a world from the graph or grid to see details
                </CardContent>
              </Card>
            )}
          </TabsContent>

          {/* Compare Tab */}
          <TabsContent value="compare">
            <Card>
              <CardHeader>
                <CardTitle className="text-lg">Compare Worlds</CardTitle>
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
                    compareMutation.isPending
                  }
                >
                  {compareMutation.isPending ? "Comparing..." : "Compare"}
                </Button>
              </CardContent>
            </Card>
          </TabsContent>
        </Tabs>

        {/* Query Results */}
        {queryMutation.data && (
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm flex items-center justify-between">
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

        {/* Compare Results */}
        {compareMutation.data && (
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm">Comparison Results</CardTitle>
            </CardHeader>
            <CardContent>
              <ScrollArea className="h-[200px]">
                <div className="space-y-3">
                  {Object.entries(compareMutation.data.results).map(
                    ([world, results]) => (
                      <div key={world}>
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-sm font-medium">
                            {WORLD_NAMES[world] || world}
                          </span>
                          <Badge variant="secondary">
                            {(results as unknown[]).length}
                          </Badge>
                        </div>
                        <div className="space-y-1 pl-2">
                          {(results as Record<string, unknown>[])
                            .slice(0, 5)
                            .map((result, i) => (
                              <div
                                key={i}
                                className="p-1 bg-muted rounded text-xs font-mono"
                              >
                                {Object.entries(result).map(([k, v]) => (
                                  <span key={k} className="mr-2">
                                    {String(v)}
                                  </span>
                                ))}
                              </div>
                            ))}
                          {(results as unknown[]).length > 5 && (
                            <div className="text-xs text-muted-foreground">
                              ... and {(results as unknown[]).length - 5} more
                            </div>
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

        {/* Error Display */}
        {(queryMutation.error || compareMutation.error) && (
          <Card className="border-destructive">
            <CardContent className="py-3">
              <p className="text-sm text-destructive">
                {(queryMutation.error || compareMutation.error)?.message}
              </p>
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  )
}
