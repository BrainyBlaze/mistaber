import { useMemo } from "react"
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
import { useWorlds } from "@/hooks/useEngine"

// Layout positions for Kripke hierarchy
const POSITIONS: Record<string, { x: number; y: number }> = {
  base: { x: 250, y: 0 },
  mechaber: { x: 100, y: 120 },
  rema: { x: 250, y: 120 },
  gra: { x: 400, y: 120 },
  sefardi_yo: { x: 100, y: 240 },
  ashk_mb: { x: 250, y: 240 },
  ashk_ah: { x: 400, y: 240 },
}

export function WorldsView() {
  const { data, isLoading, error } = useWorlds()

  const { nodes, edges } = useMemo(() => {
    if (!data?.worlds) return { nodes: [], edges: [] }

    const nodes: Node[] = data.worlds.map((world) => ({
      id: world.id,
      position: POSITIONS[world.id] || { x: 0, y: 0 },
      data: {
        label: (
          <div className="text-center">
            <div className="font-semibold">{world.name}</div>
            <div className="text-xs text-muted-foreground">
              {world.children.length} children
            </div>
          </div>
        ),
      },
      style: {
        background: world.id === "base" ? "#4a5568" : "#2d3748",
        color: "white",
        border: "1px solid #718096",
        borderRadius: 8,
        padding: 10,
        minWidth: 100,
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
        style: { stroke: "#718096" },
      }))

    return { nodes, edges }
  }, [data])

  const [nodesState, setNodes, onNodesChange] = useNodesState(nodes)
  const [edgesState, setEdges, onEdgesChange] = useEdgesState(edges)

  // Update nodes when data changes
  useMemo(() => {
    setNodes(nodes)
    setEdges(edges)
  }, [nodes, edges, setNodes, setEdges])

  if (isLoading) {
    return <div className="text-center py-12">Loading worlds...</div>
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
    <div className="space-y-4">
      <Card>
        <CardHeader>
          <CardTitle>Kripke World Hierarchy</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="h-[400px] border rounded-lg">
            <ReactFlow
              nodes={nodesState}
              edges={edgesState}
              onNodesChange={onNodesChange}
              onEdgesChange={onEdgesChange}
              fitView
            >
              <Background />
              <Controls />
              <MiniMap />
            </ReactFlow>
          </div>
        </CardContent>
      </Card>

      <Card>
        <CardHeader>
          <CardTitle>World Details</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 gap-4">
            {data?.worlds.map((world) => (
              <div
                key={world.id}
                className="p-3 border rounded-lg hover:bg-muted cursor-pointer"
              >
                <div className="font-semibold">{world.name}</div>
                <div className="text-sm text-muted-foreground">
                  Parent: {world.parent || "none"}
                </div>
                <div className="text-sm text-muted-foreground">
                  Children: {world.children.join(", ") || "none"}
                </div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    </div>
  )
}
