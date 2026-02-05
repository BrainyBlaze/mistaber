import type {
  OntologySortNode,
  OntologyPredicateNode,
  OntologyEnumNode,
  OntologyGraphEdge,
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
