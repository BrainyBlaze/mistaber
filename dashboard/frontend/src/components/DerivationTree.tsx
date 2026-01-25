/**
 * Derivation Tree visualization using @xyflow/react.
 * Shows why an atom holds with rule-by-rule explanation.
 *
 * Renders the ASP derivation/justification tree from explain() results,
 * allowing users to trace why a conclusion was reached.
 */

import { useMemo, useCallback } from "react"
import {
  ReactFlow,
  Node,
  Edge,
  Background,
  Controls,
  useNodesState,
  useEdgesState,
  ConnectionMode,
  MarkerType,
} from "@xyflow/react"
import "@xyflow/react/dist/style.css"

interface DerivationNode {
  atom?: string
  conclusion?: string
  rule?: string
  children?: DerivationNode[]
  premises?: DerivationNode[]
}

interface DerivationTreeProps {
  tree: DerivationNode | Record<string, unknown> | null
  atom: string
  method: string
}

/**
 * Custom node colors based on depth and type.
 */
function getNodeStyle(depth: number, isRoot: boolean, hasPremises: boolean) {
  if (isRoot) {
    return {
      background: "#3b82f6", // Blue for root/conclusion
      color: "white",
      border: "2px solid #2563eb",
      borderRadius: 8,
      minWidth: 150,
      padding: "4px 8px",
    }
  }

  if (!hasPremises) {
    // Leaf nodes (facts/axioms)
    return {
      background: "#10b981", // Green for facts
      color: "white",
      border: "1px solid #059669",
      borderRadius: 8,
      minWidth: 120,
      padding: "4px 8px",
    }
  }

  // Intermediate nodes (derived via rules)
  return {
    background: "#2d3748",
    color: "white",
    border: "1px solid #4a5568",
    borderRadius: 8,
    minWidth: 140,
    padding: "4px 8px",
  }
}

/**
 * Parses a derivation tree structure into React Flow nodes and edges.
 * Handles various tree formats from different explanation methods.
 */
function parseTree(tree: DerivationNode | Record<string, unknown>) {
  const nodes: Node[] = []
  const edges: Edge[] = []
  let nodeId = 0

  // Track horizontal positions at each depth level
  const depthCounts: number[] = []

  function traverse(
    node: DerivationNode | Record<string, unknown>,
    parentId: string | null,
    depth: number
  ): string {
    const id = `node-${nodeId++}`

    // Initialize depth counter
    if (depthCounts[depth] === undefined) {
      depthCounts[depth] = 0
    }
    const xPosition = depthCounts[depth]++

    // Extract atom text from various formats
    const atomText =
      (node as DerivationNode).atom ||
      (node as DerivationNode).conclusion ||
      (node as { text?: string }).text ||
      (node as { literal?: string }).literal ||
      String(node)

    const ruleText = (node as DerivationNode).rule
    const children =
      (node as DerivationNode).children ||
      (node as DerivationNode).premises ||
      (node as { support?: unknown[] }).support ||
      []
    const hasPremises = children.length > 0

    nodes.push({
      id,
      position: { x: xPosition * 220, y: depth * 120 },
      data: {
        label: (
          <div className="text-center">
            <div className="font-mono text-xs leading-tight">{atomText}</div>
            {ruleText && (
              <div className="text-xs text-blue-200 mt-1 opacity-80">
                via: {ruleText}
              </div>
            )}
          </div>
        ),
      },
      style: getNodeStyle(depth, depth === 0, hasPremises),
    })

    if (parentId) {
      edges.push({
        id: `edge-${parentId}-${id}`,
        source: parentId,
        target: id,
        type: "smoothstep",
        style: { stroke: "#718096", strokeWidth: 2 },
        markerEnd: {
          type: MarkerType.ArrowClosed,
          color: "#718096",
        },
      })
    }

    // Recursively process children
    if (Array.isArray(children)) {
      for (const child of children) {
        if (child && typeof child === "object") {
          traverse(child as DerivationNode, id, depth + 1)
        }
      }
    }

    return id
  }

  traverse(tree, null, 0)

  // Re-center nodes at each depth
  for (let d = 0; d < depthCounts.length; d++) {
    const nodesAtDepth = nodes.filter((n) => n.position.y === d * 120)
    const totalWidth = (depthCounts[d] - 1) * 220
    const offset = -totalWidth / 2

    for (const node of nodesAtDepth) {
      node.position.x += offset
    }
  }

  return { nodes, edges }
}

export function DerivationTree({ tree, atom, method }: DerivationTreeProps) {
  // Convert tree structure to nodes/edges
  const { initialNodes, initialEdges } = useMemo(() => {
    if (!tree || (typeof tree === "object" && Object.keys(tree).length === 0)) {
      return { initialNodes: [], initialEdges: [] }
    }

    const { nodes, edges } = parseTree(tree as DerivationNode)
    return { initialNodes: nodes, initialEdges: edges }
  }, [tree])

  const [nodes, setNodes, onNodesChange] = useNodesState(initialNodes)
  const [edges, setEdges, onEdgesChange] = useEdgesState(initialEdges)

  // Reset nodes/edges when tree changes
  const resetLayout = useCallback(() => {
    if (tree && typeof tree === "object" && Object.keys(tree).length > 0) {
      const { nodes: newNodes, edges: newEdges } = parseTree(
        tree as DerivationNode
      )
      setNodes(newNodes)
      setEdges(newEdges)
    }
  }, [tree, setNodes, setEdges])

  if (
    !tree ||
    (typeof tree === "object" && Object.keys(tree).length === 0) ||
    initialNodes.length === 0
  ) {
    return (
      <div className="text-center py-8 text-muted-foreground">
        <div className="mb-2">No derivation tree available</div>
        <div className="text-xs">
          Method: {method}
          {atom && <span className="ml-2">| Atom: {atom}</span>}
        </div>
        <div className="text-xs mt-2 opacity-70">
          The explanation method may not support tree visualization, or the atom
          is a base fact.
        </div>
      </div>
    )
  }

  return (
    <div className="h-[350px] border rounded-lg bg-slate-900/50">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        connectionMode={ConnectionMode.Loose}
        fitView
        fitViewOptions={{ padding: 0.2 }}
        minZoom={0.3}
        maxZoom={1.5}
        proOptions={{ hideAttribution: true }}
      >
        <Background color="#4a5568" gap={16} />
        <Controls
          position="bottom-right"
          showInteractive={false}
          className="bg-slate-800 border-slate-700"
        />
      </ReactFlow>

      {/* Legend */}
      <div className="absolute bottom-2 left-2 flex gap-3 text-xs text-muted-foreground bg-background/80 p-2 rounded">
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 rounded bg-blue-500" />
          <span>Conclusion</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 rounded bg-slate-700" />
          <span>Derived</span>
        </div>
        <div className="flex items-center gap-1">
          <div className="w-3 h-3 rounded bg-emerald-500" />
          <span>Fact</span>
        </div>
      </div>
    </div>
  )
}
