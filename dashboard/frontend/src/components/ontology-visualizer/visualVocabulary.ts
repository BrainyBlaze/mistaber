import type { OntologyGraph } from '@/lib/graphql-operations'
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

// Node sizes (kept small so 100+ node graphs fit in compact viewports)
const SORT_RADIUS = 18
const PREDICATE_RADIUS = 13
const ENUM_RADIUS = 9

export function getNodeColor(nodeType: string, domain?: string): string {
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
      color: getNodeColor('sort', sort.domain),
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
