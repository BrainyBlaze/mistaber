# Ontology Visualizer Frontend Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build a D3.js force-directed ontology graph visualizer with sidebar filters/details, replacing the current predicate browser OntologyView.

**Architecture:** The backend pipeline (meta.lp generator, Clingo extractor, GraphQL types/resolvers) is complete. This plan covers the frontend only: GraphQL query + React hook → D3 force graph in editor area, with filter/stats/details in the ontology sidebar panel. Also removes obsolete @xyflow/react dependency and dead view components.

**Tech Stack:** D3.js (d3-force, d3-selection, d3-zoom, d3-drag), React 18, TypeScript, Zustand, React Query, shadcn/ui

**Design doc:** `docs/plans/2026-02-02-asp-ontology-visualizer-design.md`

---

### Task 1: Remove obsolete dependencies and dead code

Delete `@xyflow/react` and all dead view components that are not used in the current IDE layout (AppShell).

**Files:**
- Delete: `dashboard/frontend/src/views/WorldsView.tsx`
- Delete: `dashboard/frontend/src/views/QueryView.tsx`
- Delete: `dashboard/frontend/src/views/TestsView.tsx`
- Delete: `dashboard/frontend/src/components/DerivationTree.tsx`
- Delete: `dashboard/frontend/src/components/WorldDiff.tsx`
- Modify: `dashboard/frontend/package.json` — remove `@xyflow/react`

**Step 1: Delete the dead files**

```bash
rm dashboard/frontend/src/views/WorldsView.tsx
rm dashboard/frontend/src/views/QueryView.tsx
rm dashboard/frontend/src/views/TestsView.tsx
rm dashboard/frontend/src/components/DerivationTree.tsx
rm dashboard/frontend/src/components/WorldDiff.tsx
```

**Step 2: Remove @xyflow/react from package.json**

Remove the line `"@xyflow/react": "^12.10.0"` from dependencies.

**Step 3: Install d3 and its types**

```bash
cd dashboard/frontend && npm install d3 && npm install -D @types/d3
```

**Step 4: Verify build still compiles**

```bash
cd dashboard/frontend && npx tsc --noEmit 2>&1 | head -20
```

If there are import errors in test files referencing deleted components, delete or fix those test files too.

**Step 5: Commit**

```bash
git add -A && git commit -m "chore: remove @xyflow/react, dead views, install d3"
```

---

### Task 2: Add GraphQL query and frontend types for ontology graph

The backend already serves `ontologyGraph` via GraphQL. Add the frontend query string and TypeScript types.

**Files:**
- Modify: `dashboard/frontend/src/lib/graphql-operations.ts`
- Modify: `dashboard/frontend/src/hooks/useGraphQL.ts`

**Step 1: Add TypeScript types to graphql-operations.ts**

Add after the `SessionTestFile` interface (around line 257):

```typescript
// =============================================================================
// Ontology Graph Types (for Visualizer)
// =============================================================================

export type OntologyDomainType = 'physical' | 'normative' | 'classification'

export interface OntologySortNode {
  id: string
  name: string
  domain: string
  iri: string | null
  description: string | null
  parent: string | null
  cwa: boolean
}

export interface OntologyPredicateNode {
  id: string
  name: string
  arity: number
  signature: string[]
  cwa: boolean
  isFunctional: boolean
  worldSensitive: boolean
  description: string | null
  domainSort: string
  rangeSorts: string[]
}

export interface OntologyEnumNode {
  id: string
  name: string
  values: string[]
  parentSort: string | null
}

export interface OntologyConstraintNode {
  id: string
  name: string
  constraintType: string
  description: string | null
}

export interface OntologyGraphEdge {
  source: string
  target: string
  edgeType: string
  label: string | null
}

export interface OntologyStatistics {
  sortCount: number
  predicateCount: number
  enumTypeCount: number
  enumValueCount: number
  constraintCount: number
  edgeCount: number
}

export interface OntologyGraph {
  sorts: OntologySortNode[]
  predicates: OntologyPredicateNode[]
  enums: OntologyEnumNode[]
  constraints: OntologyConstraintNode[]
  edges: OntologyGraphEdge[]
  vizHints: Record<string, Record<string, string>>
  statistics: OntologyStatistics
  version: string
}
```

**Step 2: Add the GraphQL query string**

Add after `SESSION_TESTS_QUERY`:

```typescript
export const ONTOLOGY_GRAPH_QUERY = `
  query OntologyGraph {
    ontologyGraph {
      sorts {
        id
        name
        domain
        iri
        description
        parent
        cwa
      }
      predicates {
        id
        name
        arity
        signature
        cwa
        isFunctional
        worldSensitive
        description
        domainSort
        rangeSorts
      }
      enums {
        id
        name
        values
        parentSort
      }
      constraints {
        id
        name
        constraintType
        description
      }
      edges {
        source
        target
        edgeType
        label
      }
      vizHints
      statistics {
        sortCount
        predicateCount
        enumTypeCount
        enumValueCount
        constraintCount
        edgeCount
      }
      version
    }
  }
`
```

**Step 3: Add response type**

Add to the response types section:

```typescript
export interface OntologyGraphQueryResponse {
  ontologyGraph: OntologyGraph
}
```

**Step 4: Add the React Query hook in useGraphQL.ts**

Add import for `OntologyGraphQueryResponse` and `ONTOLOGY_GRAPH_QUERY`, then add:

```typescript
/**
 * Fetch the full ontology graph for visualization.
 * Cached aggressively — ontology rarely changes.
 */
export function useOntologyGraph() {
  return useQuery({
    queryKey: ['ontologyGraph'],
    queryFn: () => executeQuery<OntologyGraphQueryResponse>(ONTOLOGY_GRAPH_QUERY),
    staleTime: Infinity,
    select: (data) => data.ontologyGraph,
  })
}
```

**Step 5: Verify TypeScript compiles**

```bash
cd dashboard/frontend && npx tsc --noEmit 2>&1 | head -20
```

**Step 6: Commit**

```bash
git add dashboard/frontend/src/lib/graphql-operations.ts dashboard/frontend/src/hooks/useGraphQL.ts
git commit -m "feat: add ontology graph GraphQL query and types"
```

---

### Task 3: Build the ForceGraph D3 component

The core visualization — an SVG-based D3 force-directed graph rendered inside React.

**Files:**
- Create: `dashboard/frontend/src/components/ontology-visualizer/ForceGraph.tsx`
- Create: `dashboard/frontend/src/components/ontology-visualizer/types.ts`
- Create: `dashboard/frontend/src/components/ontology-visualizer/visualVocabulary.ts`

**Step 1: Create the types file**

`types.ts` — D3-compatible node/link types:

```typescript
import type {
  OntologySortNode,
  OntologyPredicateNode,
  OntologyEnumNode,
  OntologyGraphEdge,
  OntologyGraph,
} from '@/lib/graphql-operations'

export type GraphNodeType = 'sort' | 'predicate' | 'enum'

export interface GraphNode {
  id: string
  label: string
  nodeType: GraphNodeType
  domain?: string
  color: string
  radius: number
  // Original data for detail panel
  sortData?: OntologySortNode
  predicateData?: OntologyPredicateNode
  enumData?: OntologyEnumNode
  // D3 simulation fields (mutated by d3-force)
  x?: number
  y?: number
  fx?: number | null
  fy?: number | null
  vx?: number
  vy?: number
  index?: number
}

export interface GraphLink {
  source: string | GraphNode
  target: string | GraphNode
  edgeType: string
  label: string | null
}

export interface ForceGraphData {
  nodes: GraphNode[]
  links: GraphLink[]
}

export type SelectedElement =
  | { type: 'sort'; data: OntologySortNode }
  | { type: 'predicate'; data: OntologyPredicateNode }
  | { type: 'enum'; data: OntologyEnumNode }
  | { type: 'edge'; data: OntologyGraphEdge }
  | null
```

**Step 2: Create the visual vocabulary**

`visualVocabulary.ts` — color/size mappings matching the design doc:

```typescript
import type { OntologyGraph, OntologyGraphEdge } from '@/lib/graphql-operations'
import type { ForceGraphData, GraphNode, GraphLink } from './types'

// Domain colors from design doc
const DOMAIN_COLORS: Record<string, string> = {
  physical: '#aaccff',
  normative: '#c4e0a5',
  classification: '#ffc',
}

const PREDICATE_COLOR = '#69c'
const ENUM_COLOR = '#fc9'
const DEFAULT_COLOR = '#eee'

// Node sizes
const SORT_RADIUS = 28
const PREDICATE_RADIUS = 20
const ENUM_RADIUS = 14

export function getNodeColor(nodeType: string, domain?: string, vizHints?: Record<string, Record<string, string>>): string {
  if (nodeType === 'predicate') return PREDICATE_COLOR
  if (nodeType === 'enum') return ENUM_COLOR
  if (domain) {
    return DOMAIN_COLORS[domain] ?? DEFAULT_COLOR
  }
  return DEFAULT_COLOR
}

export function getNodeRadius(nodeType: string): number {
  if (nodeType === 'sort') return SORT_RADIUS
  if (nodeType === 'predicate') return PREDICATE_RADIUS
  return ENUM_RADIUS
}

// Edge style config
export const EDGE_STYLES: Record<string, { stroke: string; strokeWidth: number; dasharray: string; opacity: number }> = {
  subsort:         { stroke: '#888', strokeWidth: 2.5, dasharray: '',      opacity: 0.8 },
  predicate:       { stroke: '#69c', strokeWidth: 1.5, dasharray: '',      opacity: 0.5 },
  enum_membership: { stroke: '#fc9', strokeWidth: 1,   dasharray: '4 3',  opacity: 0.4 },
  ordering:        { stroke: '#888', strokeWidth: 1,   dasharray: '6 3',  opacity: 0.5 },
  constraint:      { stroke: '#e55', strokeWidth: 1,   dasharray: '3 3',  opacity: 0.5 },
}

/**
 * Transform GraphQL OntologyGraph into D3-compatible nodes and links.
 */
export function transformGraphData(graph: OntologyGraph): ForceGraphData {
  const nodes: GraphNode[] = []
  const links: GraphLink[] = []
  const nodeIds = new Set<string>()

  // Add sort nodes
  for (const sort of graph.sorts) {
    nodeIds.add(sort.id)
    nodes.push({
      id: sort.id,
      label: sort.name,
      nodeType: 'sort',
      domain: sort.domain,
      color: getNodeColor('sort', sort.domain, graph.vizHints),
      radius: SORT_RADIUS,
      sortData: sort,
    })
  }

  // Add predicate nodes
  for (const pred of graph.predicates) {
    nodeIds.add(pred.id)
    nodes.push({
      id: pred.id,
      label: `${pred.name}/${pred.arity}`,
      nodeType: 'predicate',
      color: PREDICATE_COLOR,
      radius: PREDICATE_RADIUS,
      predicateData: pred,
    })
  }

  // Add enum nodes (one per enum type, not per value)
  for (const enumNode of graph.enums) {
    nodeIds.add(enumNode.id)
    nodes.push({
      id: enumNode.id,
      label: enumNode.name,
      nodeType: 'enum',
      color: ENUM_COLOR,
      radius: ENUM_RADIUS,
      enumData: enumNode,
    })
  }

  // Add edges (only if both source and target exist)
  for (const edge of graph.edges) {
    if (nodeIds.has(edge.source) && nodeIds.has(edge.target)) {
      links.push({
        source: edge.source,
        target: edge.target,
        edgeType: edge.edgeType,
        label: edge.label,
      })
    }
  }

  return { nodes, links }
}
```

**Step 3: Create the ForceGraph component**

`ForceGraph.tsx` — D3 force simulation rendered in SVG:

```tsx
import { useRef, useEffect, useCallback } from 'react'
import * as d3 from 'd3'
import type { GraphNode, GraphLink, ForceGraphData, SelectedElement } from './types'
import { EDGE_STYLES } from './visualVocabulary'

interface ForceGraphProps {
  data: ForceGraphData
  width: number
  height: number
  selectedId: string | null
  onSelect: (element: SelectedElement) => void
  domainFilter: Set<string>
  searchQuery: string
}

export function ForceGraph({
  data,
  width,
  height,
  selectedId,
  onSelect,
  domainFilter,
  searchQuery,
}: ForceGraphProps) {
  const svgRef = useRef<SVGSVGElement>(null)
  const simulationRef = useRef<d3.Simulation<GraphNode, GraphLink> | null>(null)

  // Filter nodes based on domain filter and search
  const filteredData = useCallback((): ForceGraphData => {
    const search = searchQuery.toLowerCase()
    const filteredNodes = data.nodes.filter((n) => {
      // Domain filter: sorts and enums check domain, predicates always pass
      if (n.nodeType === 'sort' && n.domain && !domainFilter.has(n.domain)) return false
      if (n.nodeType === 'enum') {
        // Enum nodes pass if classification is enabled
        if (!domainFilter.has('classification')) return false
      }
      // Search filter
      if (search && !n.label.toLowerCase().includes(search)) return false
      return true
    })

    const nodeIds = new Set(filteredNodes.map((n) => n.id))
    const filteredLinks = data.links.filter((l) => {
      const sourceId = typeof l.source === 'string' ? l.source : l.source.id
      const targetId = typeof l.target === 'string' ? l.target : l.target.id
      return nodeIds.has(sourceId) && nodeIds.has(targetId)
    })

    return { nodes: filteredNodes, links: filteredLinks }
  }, [data, domainFilter, searchQuery])

  useEffect(() => {
    if (!svgRef.current || width === 0 || height === 0) return

    const svg = d3.select(svgRef.current)
    svg.selectAll('*').remove()

    const { nodes, links } = filteredData()
    if (nodes.length === 0) return

    // Container group for zoom/pan
    const g = svg.append('g')

    // Zoom behavior
    const zoom = d3.zoom<SVGSVGElement, unknown>()
      .scaleExtent([0.1, 4])
      .on('zoom', (event) => {
        g.attr('transform', event.transform)
      })
    svg.call(zoom)

    // Arrow marker for directed edges
    svg.append('defs')
      .append('marker')
      .attr('id', 'arrowhead')
      .attr('viewBox', '0 -5 10 10')
      .attr('refX', 20)
      .attr('refY', 0)
      .attr('markerWidth', 6)
      .attr('markerHeight', 6)
      .attr('orient', 'auto')
      .append('path')
      .attr('d', 'M0,-5L10,0L0,5')
      .attr('fill', '#888')

    // Force simulation
    const simulation = d3.forceSimulation<GraphNode>(nodes)
      .force('link', d3.forceLink<GraphNode, GraphLink>(links)
        .id((d) => d.id)
        .distance(100))
      .force('charge', d3.forceManyBody().strength(-300))
      .force('center', d3.forceCenter(width / 2, height / 2))
      .force('collide', d3.forceCollide<GraphNode>().radius((d) => d.radius + 10))

    simulationRef.current = simulation

    // Draw edges
    const link = g.append('g')
      .selectAll('line')
      .data(links)
      .join('line')
      .attr('stroke', (d) => EDGE_STYLES[d.edgeType]?.stroke ?? '#888')
      .attr('stroke-width', (d) => EDGE_STYLES[d.edgeType]?.strokeWidth ?? 1)
      .attr('stroke-dasharray', (d) => EDGE_STYLES[d.edgeType]?.dasharray ?? '')
      .attr('stroke-opacity', (d) => EDGE_STYLES[d.edgeType]?.opacity ?? 0.5)
      .attr('marker-end', (d) => d.edgeType === 'predicate' ? 'url(#arrowhead)' : '')

    // Draw nodes
    const node = g.append('g')
      .selectAll<SVGGElement, GraphNode>('g')
      .data(nodes)
      .join('g')
      .attr('cursor', 'pointer')

    // Node shapes
    node.each(function (d) {
      const el = d3.select(this)
      if (d.nodeType === 'predicate') {
        // Rhombus (rotated square)
        const size = d.radius * 1.4
        el.append('rect')
          .attr('width', size)
          .attr('height', size)
          .attr('x', -size / 2)
          .attr('y', -size / 2)
          .attr('transform', 'rotate(45)')
          .attr('fill', d.color)
          .attr('stroke', '#fff')
          .attr('stroke-width', 1.5)
          .attr('rx', 2)
      } else {
        // Circle for sorts and enums
        el.append('circle')
          .attr('r', d.radius)
          .attr('fill', d.color)
          .attr('stroke', '#fff')
          .attr('stroke-width', 1.5)
      }
    })

    // Node labels
    node.append('text')
      .text((d) => d.label)
      .attr('text-anchor', 'middle')
      .attr('dy', (d) => d.nodeType === 'predicate' ? d.radius + 14 : d.radius + 14)
      .attr('font-size', (d) => d.nodeType === 'enum' ? '9px' : '11px')
      .attr('fill', 'currentColor')
      .attr('class', 'select-none pointer-events-none')

    // Click handler
    node.on('click', (event, d) => {
      event.stopPropagation()
      if (d.sortData) onSelect({ type: 'sort', data: d.sortData })
      else if (d.predicateData) onSelect({ type: 'predicate', data: d.predicateData })
      else if (d.enumData) onSelect({ type: 'enum', data: d.enumData })
    })

    // Hover: highlight neighbors
    node.on('mouseenter', (_, d) => {
      const connectedIds = new Set<string>()
      connectedIds.add(d.id)
      links.forEach((l) => {
        const sid = typeof l.source === 'string' ? l.source : (l.source as GraphNode).id
        const tid = typeof l.target === 'string' ? l.target : (l.target as GraphNode).id
        if (sid === d.id) connectedIds.add(tid)
        if (tid === d.id) connectedIds.add(sid)
      })
      node.style('opacity', (n) => connectedIds.has(n.id) ? 1 : 0.15)
      link.style('stroke-opacity', (l) => {
        const sid = typeof l.source === 'string' ? l.source : (l.source as GraphNode).id
        const tid = typeof l.target === 'string' ? l.target : (l.target as GraphNode).id
        return sid === d.id || tid === d.id ? 0.8 : 0.05
      })
    })

    node.on('mouseleave', () => {
      node.style('opacity', 1)
      link.style('stroke-opacity', (d) => EDGE_STYLES[d.edgeType]?.opacity ?? 0.5)
    })

    // Click background to deselect
    svg.on('click', () => onSelect(null))

    // Drag behavior
    const drag = d3.drag<SVGGElement, GraphNode>()
      .on('start', (event, d) => {
        if (!event.active) simulation.alphaTarget(0.3).restart()
        d.fx = d.x
        d.fy = d.y
      })
      .on('drag', (event, d) => {
        d.fx = event.x
        d.fy = event.y
      })
      .on('end', (event, d) => {
        if (!event.active) simulation.alphaTarget(0)
        d.fx = null
        d.fy = null
      })

    node.call(drag)

    // Highlight selected node
    node.select('circle, rect')
      .attr('stroke', (d) => d.id === selectedId ? '#f59e0b' : '#fff')
      .attr('stroke-width', (d) => d.id === selectedId ? 3 : 1.5)

    // Tick
    simulation.on('tick', () => {
      link
        .attr('x1', (d) => (d.source as GraphNode).x ?? 0)
        .attr('y1', (d) => (d.source as GraphNode).y ?? 0)
        .attr('x2', (d) => (d.target as GraphNode).x ?? 0)
        .attr('y2', (d) => (d.target as GraphNode).y ?? 0)

      node.attr('transform', (d) => `translate(${d.x ?? 0},${d.y ?? 0})`)
    })

    // Fit to view after simulation settles
    simulation.on('end', () => {
      const bounds = (g.node() as SVGGElement)?.getBBox()
      if (bounds) {
        const padding = 40
        const fullWidth = bounds.width + padding * 2
        const fullHeight = bounds.height + padding * 2
        const scale = Math.min(width / fullWidth, height / fullHeight, 1)
        const tx = (width - bounds.width * scale) / 2 - bounds.x * scale
        const ty = (height - bounds.height * scale) / 2 - bounds.y * scale
        svg.transition().duration(500).call(
          zoom.transform,
          d3.zoomIdentity.translate(tx, ty).scale(scale)
        )
      }
    })

    return () => {
      simulation.stop()
    }
  }, [filteredData, width, height, selectedId, onSelect])

  return (
    <svg
      ref={svgRef}
      width={width}
      height={height}
      className="bg-background"
    />
  )
}
```

**Step 4: Commit**

```bash
git add dashboard/frontend/src/components/ontology-visualizer/
git commit -m "feat: add ForceGraph D3 component with visual vocabulary"
```

---

### Task 4: Build OntologyView (main editor area)

Rewrite the OntologyView editor component to show the D3 force graph with a toolbar and legend.

**Files:**
- Rewrite: `dashboard/frontend/src/components/EditorViews/OntologyView.tsx`
- Create: `dashboard/frontend/src/components/ontology-visualizer/OntologyToolbar.tsx`
- Create: `dashboard/frontend/src/components/ontology-visualizer/OntologyLegend.tsx`
- Create: `dashboard/frontend/src/components/ontology-visualizer/index.ts`

**Step 1: Create OntologyToolbar.tsx**

```tsx
import { Button } from '@/components/ui/button'
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from '@/components/ui/tooltip'
import { Maximize2, ZoomIn, ZoomOut, RotateCcw, Download } from 'lucide-react'

interface OntologyToolbarProps {
  onFitView: () => void
  onResetLayout: () => void
  onZoomIn: () => void
  onZoomOut: () => void
  onExportSvg: () => void
}

export function OntologyToolbar({
  onFitView,
  onResetLayout,
  onZoomIn,
  onZoomOut,
  onExportSvg,
}: OntologyToolbarProps) {
  const buttons = [
    { icon: Maximize2, label: 'Fit to view', onClick: onFitView },
    { icon: ZoomIn, label: 'Zoom in', onClick: onZoomIn },
    { icon: ZoomOut, label: 'Zoom out', onClick: onZoomOut },
    { icon: RotateCcw, label: 'Reset layout', onClick: onResetLayout },
    { icon: Download, label: 'Export SVG', onClick: onExportSvg },
  ]

  return (
    <div className="flex items-center gap-1 p-1 bg-muted/50 rounded-md border">
      {buttons.map(({ icon: Icon, label, onClick }) => (
        <Tooltip key={label}>
          <TooltipTrigger asChild>
            <Button variant="ghost" size="icon-xs" onClick={onClick} aria-label={label}>
              <Icon className="size-3.5" />
            </Button>
          </TooltipTrigger>
          <TooltipContent side="bottom">{label}</TooltipContent>
        </Tooltip>
      ))}
    </div>
  )
}
```

**Step 2: Create OntologyLegend.tsx**

```tsx
const LEGEND_ITEMS = [
  { label: 'Physical sort', shape: 'circle' as const, color: '#aaccff' },
  { label: 'Normative sort', shape: 'circle' as const, color: '#c4e0a5' },
  { label: 'Classification sort', shape: 'circle' as const, color: '#ffc' },
  { label: 'Predicate', shape: 'diamond' as const, color: '#69c' },
  { label: 'Enum type', shape: 'circle' as const, color: '#fc9' },
]

const EDGE_LEGEND = [
  { label: 'Subsort', style: 'solid', color: '#888' },
  { label: 'Predicate', style: 'solid', color: '#69c' },
  { label: 'Enum', style: 'dotted', color: '#fc9' },
  { label: 'Ordering', style: 'dashed', color: '#888' },
]

export function OntologyLegend() {
  return (
    <div className="flex items-center gap-4 px-3 py-1.5 bg-muted/50 rounded-md border text-xs text-muted-foreground">
      {LEGEND_ITEMS.map(({ label, shape, color }) => (
        <div key={label} className="flex items-center gap-1.5">
          {shape === 'diamond' ? (
            <div
              className="size-3 rotate-45 rounded-[1px]"
              style={{ backgroundColor: color }}
            />
          ) : (
            <div
              className="size-3 rounded-full"
              style={{ backgroundColor: color }}
            />
          )}
          <span>{label}</span>
        </div>
      ))}
      <div className="w-px h-4 bg-border" />
      {EDGE_LEGEND.map(({ label, style, color }) => (
        <div key={label} className="flex items-center gap-1.5">
          <div
            className="w-4 h-0"
            style={{
              borderTop: `2px ${style} ${color}`,
            }}
          />
          <span>{label}</span>
        </div>
      ))}
    </div>
  )
}
```

**Step 3: Create index.ts barrel export**

```typescript
export { ForceGraph } from './ForceGraph'
export { OntologyToolbar } from './OntologyToolbar'
export { OntologyLegend } from './OntologyLegend'
export { transformGraphData } from './visualVocabulary'
export type { SelectedElement, ForceGraphData } from './types'
```

**Step 4: Rewrite OntologyView.tsx**

Replace the entire file. This component fills the editor area with the D3 graph, toolbar, and legend. Selection state is shared with the sidebar via a Zustand store slice or via the `useDashboardStore`.

```tsx
import { useMemo, useCallback, useRef, useState } from 'react'
import { useOntologyGraph } from '@/hooks/useGraphQL'
import { ForceGraph, OntologyToolbar, OntologyLegend, transformGraphData } from '@/components/ontology-visualizer'
import type { SelectedElement } from '@/components/ontology-visualizer'
import { useDashboardStore } from '@/stores/dashboardStore'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { RefreshCw, Network } from 'lucide-react'
import { useResizeObserver } from '@/hooks/useResizeObserver'

export function OntologyView() {
  const { data: graph, isLoading, isError, refetch } = useOntologyGraph()
  const containerRef = useRef<HTMLDivElement>(null)
  const { width, height } = useResizeObserver(containerRef)
  const [forceKey, setForceKey] = useState(0)

  const ontologySelection = useDashboardStore((s) => s.ontologySelection)
  const setOntologySelection = useDashboardStore((s) => s.setOntologySelection)
  const ontologyDomainFilter = useDashboardStore((s) => s.ontologyDomainFilter)
  const ontologySearchQuery = useDashboardStore((s) => s.ontologySearchQuery)

  const graphData = useMemo(() => {
    if (!graph) return null
    return transformGraphData(graph)
  }, [graph])

  const handleSelect = useCallback((element: SelectedElement) => {
    setOntologySelection(element)
  }, [setOntologySelection])

  const handleFitView = useCallback(() => {
    // Re-render force graph to trigger fit
    setForceKey((k) => k + 1)
  }, [])

  const handleResetLayout = useCallback(() => {
    setForceKey((k) => k + 1)
  }, [])

  const handleZoomIn = useCallback(() => {
    // TODO: expose zoom API from ForceGraph
  }, [])

  const handleZoomOut = useCallback(() => {
    // TODO: expose zoom API from ForceGraph
  }, [])

  const handleExportSvg = useCallback(() => {
    if (!containerRef.current) return
    const svg = containerRef.current.querySelector('svg')
    if (!svg) return
    const serializer = new XMLSerializer()
    const source = serializer.serializeToString(svg)
    const blob = new Blob([source], { type: 'image/svg+xml' })
    const url = URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = 'ontology-graph.svg'
    a.click()
    URL.revokeObjectURL(url)
  }, [])

  if (isLoading) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="space-y-4 text-center">
          <Skeleton className="h-64 w-96 mx-auto" />
          <p className="text-sm text-muted-foreground">Loading ontology graph...</p>
        </div>
      </div>
    )
  }

  if (isError) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center space-y-4">
          <Network className="size-12 mx-auto text-muted-foreground/50" />
          <p className="text-destructive">Failed to load ontology graph</p>
          <Button variant="outline" onClick={() => refetch()}>
            <RefreshCw className="size-4 mr-2" /> Retry
          </Button>
        </div>
      </div>
    )
  }

  if (!graphData || graphData.nodes.length === 0) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center">
          <Network className="size-12 mx-auto text-muted-foreground/50 mb-2" />
          <p className="text-muted-foreground">No ontology data available</p>
        </div>
      </div>
    )
  }

  return (
    <div className="h-full flex flex-col">
      {/* Toolbar */}
      <div className="p-2 border-b flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Network className="size-4 text-muted-foreground" />
          <span className="text-sm font-medium">Ontology Graph</span>
          <span className="text-xs text-muted-foreground">
            {graphData.nodes.length} nodes · {graphData.links.length} edges
          </span>
        </div>
        <OntologyToolbar
          onFitView={handleFitView}
          onResetLayout={handleResetLayout}
          onZoomIn={handleZoomIn}
          onZoomOut={handleZoomOut}
          onExportSvg={handleExportSvg}
        />
      </div>

      {/* Graph canvas */}
      <div ref={containerRef} className="flex-1 min-h-0 relative">
        <ForceGraph
          key={forceKey}
          data={graphData}
          width={width}
          height={height}
          selectedId={ontologySelection?.data
            ? ('id' in ontologySelection.data ? ontologySelection.data.id : null)
            : null}
          onSelect={handleSelect}
          domainFilter={ontologyDomainFilter}
          searchQuery={ontologySearchQuery}
        />

        {/* Legend overlay */}
        <div className="absolute bottom-3 left-3">
          <OntologyLegend />
        </div>
      </div>
    </div>
  )
}
```

**Step 5: Create useResizeObserver hook** (if it doesn't already exist)

Check if `dashboard/frontend/src/hooks/useResizeObserver.ts` exists. If not, create it:

```typescript
import { useState, useEffect, type RefObject } from 'react'

export function useResizeObserver(ref: RefObject<HTMLElement | null>) {
  const [size, setSize] = useState({ width: 0, height: 0 })

  useEffect(() => {
    const element = ref.current
    if (!element) return

    const observer = new ResizeObserver((entries) => {
      for (const entry of entries) {
        const { width, height } = entry.contentRect
        setSize({ width, height })
      }
    })

    observer.observe(element)
    return () => observer.disconnect()
  }, [ref])

  return size
}
```

**Step 6: Commit**

```bash
git add dashboard/frontend/src/components/ontology-visualizer/ dashboard/frontend/src/components/EditorViews/OntologyView.tsx dashboard/frontend/src/hooks/useResizeObserver.ts
git commit -m "feat: rewrite OntologyView with D3 force graph visualizer"
```

---

### Task 5: Add ontology state to dashboardStore

The ontology selection, domain filter, and search state need to be shared between the graph (editor area) and the sidebar panel.

**Files:**
- Modify: `dashboard/frontend/src/stores/dashboardStore.ts`

**Step 1: Add ontology state and actions**

Import the `SelectedElement` type from the ontology-visualizer types, and add to the store interface:

```typescript
// Ontology visualizer state
ontologySelection: SelectedElement
setOntologySelection: (element: SelectedElement) => void
ontologyDomainFilter: Set<string>
setOntologyDomainFilter: (filter: Set<string>) => void
ontologySearchQuery: string
setOntologySearchQuery: (query: string) => void
```

Add defaults and actions in the store create:

```typescript
ontologySelection: null,
setOntologySelection: (element) => set({ ontologySelection: element }),
ontologyDomainFilter: new Set(['physical', 'normative', 'classification']),
setOntologyDomainFilter: (filter) => set({ ontologyDomainFilter: filter }),
ontologySearchQuery: '',
setOntologySearchQuery: (query) => set({ ontologySearchQuery: query }),
```

**Note on persistence:** These should NOT be persisted — they're transient UI state. If the store uses `persist` middleware, exclude these fields from `partialize`.

**Step 2: Commit**

```bash
git add dashboard/frontend/src/stores/dashboardStore.ts
git commit -m "feat: add ontology visualizer state to dashboard store"
```

---

### Task 6: Build OntologySidebarPanel

The sidebar panel for the Ontology activity bar tab. Three sections: Filters, Stats, Selection Details.

**Files:**
- Create: `dashboard/frontend/src/components/Sidebar/OntologySidebarPanel.tsx`
- Modify: `dashboard/frontend/src/components/layout/AppShell.tsx`

**Step 1: Create OntologySidebarPanel.tsx**

```tsx
import { useCallback } from 'react'
import { useDashboardStore } from '@/stores/dashboardStore'
import { useOntologyGraph } from '@/hooks/useGraphQL'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Badge } from '@/components/ui/badge'
import { Separator } from '@/components/ui/separator'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Search, Network, GitBranch, Hash, Link2 } from 'lucide-react'

const DOMAIN_OPTIONS = [
  { id: 'physical', label: 'Physical', color: '#aaccff' },
  { id: 'normative', label: 'Normative', color: '#c4e0a5' },
  { id: 'classification', label: 'Classification', color: '#ffc' },
]

export function OntologySidebarPanel() {
  const { data: graph } = useOntologyGraph()
  const ontologySelection = useDashboardStore((s) => s.ontologySelection)
  const domainFilter = useDashboardStore((s) => s.ontologyDomainFilter)
  const setDomainFilter = useDashboardStore((s) => s.setOntologyDomainFilter)
  const searchQuery = useDashboardStore((s) => s.ontologySearchQuery)
  const setSearchQuery = useDashboardStore((s) => s.setOntologySearchQuery)

  const toggleDomain = useCallback((domain: string) => {
    const next = new Set(domainFilter)
    if (next.has(domain)) {
      next.delete(domain)
    } else {
      next.add(domain)
    }
    setDomainFilter(next)
  }, [domainFilter, setDomainFilter])

  return (
    <ScrollArea className="h-full">
      <div className="p-3 space-y-4">

        {/* ── Filters ─────────────────────────────── */}
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">
            Filters
          </h3>
          <div className="relative mb-2">
            <Search className="absolute left-2 top-1/2 -translate-y-1/2 size-3.5 text-muted-foreground" />
            <Input
              placeholder="Search nodes..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-7 h-8 text-xs"
            />
          </div>
          <div className="space-y-1.5">
            {DOMAIN_OPTIONS.map(({ id, label, color }) => (
              <label
                key={id}
                className="flex items-center gap-2 text-xs cursor-pointer hover:bg-accent px-1.5 py-1 rounded-sm"
              >
                <input
                  type="checkbox"
                  checked={domainFilter.has(id)}
                  onChange={() => toggleDomain(id)}
                  className="rounded border-muted-foreground/40"
                />
                <div
                  className="size-2.5 rounded-full"
                  style={{ backgroundColor: color }}
                />
                <span>{label}</span>
              </label>
            ))}
          </div>
        </div>

        <Separator />

        {/* ── Statistics ───────────────────────────── */}
        {graph?.statistics && (
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">
              Statistics
            </h3>
            <div className="grid grid-cols-2 gap-1.5">
              {[
                { icon: Network, label: 'Sorts', value: graph.statistics.sortCount },
                { icon: GitBranch, label: 'Predicates', value: graph.statistics.predicateCount },
                { icon: Hash, label: 'Enums', value: graph.statistics.enumTypeCount },
                { icon: Link2, label: 'Edges', value: graph.statistics.edgeCount },
              ].map(({ icon: Icon, label, value }) => (
                <div key={label} className="flex items-center gap-1.5 text-xs text-muted-foreground">
                  <Icon className="size-3" />
                  <span>{value} {label}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        <Separator />

        {/* ── Selection Details ────────────────────── */}
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground mb-2">
            Details
          </h3>
          {!ontologySelection ? (
            <p className="text-xs text-muted-foreground">
              Click a node in the graph to see details
            </p>
          ) : ontologySelection.type === 'sort' ? (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono text-sm font-medium">{ontologySelection.data.name}</span>
                <Badge variant="outline" className="text-[10px]">{ontologySelection.data.domain}</Badge>
              </div>
              {ontologySelection.data.description && (
                <p className="text-xs text-muted-foreground">{ontologySelection.data.description}</p>
              )}
              <div className="text-xs space-y-1">
                <div><span className="text-muted-foreground">CWA:</span> {ontologySelection.data.cwa ? 'yes' : 'no'}</div>
                {ontologySelection.data.parent && (
                  <div><span className="text-muted-foreground">Parent:</span> {ontologySelection.data.parent}</div>
                )}
                {ontologySelection.data.iri && (
                  <div><span className="text-muted-foreground">IRI:</span> <span className="font-mono break-all">{ontologySelection.data.iri}</span></div>
                )}
              </div>
            </div>
          ) : ontologySelection.type === 'predicate' ? (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono text-sm font-medium">
                  {ontologySelection.data.name}/{ontologySelection.data.arity}
                </span>
                <Badge variant="outline" className="text-[10px]">predicate</Badge>
              </div>
              {ontologySelection.data.description && (
                <p className="text-xs text-muted-foreground">{ontologySelection.data.description}</p>
              )}
              <div className="text-xs space-y-1">
                <div><span className="text-muted-foreground">Signature:</span></div>
                <div className="font-mono bg-muted rounded px-2 py-1 text-[11px]">
                  {ontologySelection.data.name}({ontologySelection.data.signature.join(', ')})
                </div>
                <div><span className="text-muted-foreground">CWA:</span> {ontologySelection.data.cwa ? 'yes' : 'no'}</div>
                {ontologySelection.data.worldSensitive && (
                  <div className="text-amber-500">World-sensitive</div>
                )}
              </div>
            </div>
          ) : ontologySelection.type === 'enum' ? (
            <div className="space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono text-sm font-medium">{ontologySelection.data.name}</span>
                <Badge variant="outline" className="text-[10px]">enum</Badge>
              </div>
              <div className="text-xs space-y-1">
                <div><span className="text-muted-foreground">Values ({ontologySelection.data.values.length}):</span></div>
                <div className="flex flex-wrap gap-1">
                  {ontologySelection.data.values.map((v) => (
                    <Badge key={v} variant="secondary" className="text-[10px] font-mono">{v}</Badge>
                  ))}
                </div>
              </div>
            </div>
          ) : null}
        </div>
      </div>
    </ScrollArea>
  )
}
```

**Step 2: Wire up in AppShell.tsx**

Replace the ontology sidebar placeholder:

```typescript
// Import at top
import { OntologySidebarPanel } from '@/components/Sidebar/OntologySidebarPanel'

// Replace the ontology entry in sidebarContent:
ontology: (
  <SidebarSection title="Ontology">
    <OntologySidebarPanel />
  </SidebarSection>
),
```

**Step 3: Commit**

```bash
git add dashboard/frontend/src/components/Sidebar/OntologySidebarPanel.tsx dashboard/frontend/src/components/layout/AppShell.tsx
git commit -m "feat: add ontology sidebar panel with filters, stats, and details"
```

---

### Task 7: Integration testing and polish

Verify everything works end-to-end and fix any issues.

**Steps:**

1. Restart the backend server (to ensure ontologyGraph resolver is live)
2. Open the dashboard in browser
3. Click the Ontology icon in the activity bar
4. Verify:
   - The D3 force graph renders with sorts (circles), predicates (rhombuses)
   - Nodes are colored by domain (blue/green/yellow)
   - Edges connect related nodes
   - Hovering highlights neighbors
   - Clicking a node shows details in sidebar
   - Domain filter checkboxes hide/show nodes
   - Search box filters nodes
   - Toolbar buttons work (fit, reset, export SVG)
   - Legend shows at bottom of graph
5. Fix any TypeScript errors, missing imports, or runtime bugs
6. Final commit

```bash
git add -A && git commit -m "feat: complete ontology visualizer integration"
```
