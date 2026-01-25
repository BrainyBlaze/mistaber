const API_BASE = "http://localhost:8080/api"

export interface QueryRequest {
  pattern: string
}

export interface QueryResponse {
  results: Record<string, unknown>[]
  count: number
}

export interface World {
  id: string
  name: string
  parent: string | null
  children: string[]
}

export interface Predicate {
  name: string
  arity: number
  category: string
  signature: string[]
  cwa: boolean
  description: string
}

export interface Sort {
  name: string
  values: string[]
}

export const api = {
  async query(request: QueryRequest): Promise<QueryResponse> {
    const res = await fetch(`${API_BASE}/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    })
    if (!res.ok) throw new Error(`Query failed: ${res.statusText}`)
    return res.json()
  },

  async getWorlds(): Promise<{ worlds: World[] }> {
    const res = await fetch(`${API_BASE}/ontology/worlds`)
    if (!res.ok) throw new Error(`Failed to fetch worlds: ${res.statusText}`)
    return res.json()
  },

  async getPredicates(): Promise<{ predicates: Predicate[]; sorts: Sort[] }> {
    const res = await fetch(`${API_BASE}/ontology/predicates`)
    if (!res.ok) throw new Error(`Failed to fetch predicates: ${res.statusText}`)
    return res.json()
  },

  async compare(pattern: string, worlds: string[]): Promise<{ results: Record<string, unknown[]> }> {
    const res = await fetch(`${API_BASE}/compare`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ pattern, worlds }),
    })
    if (!res.ok) throw new Error(`Compare failed: ${res.statusText}`)
    return res.json()
  },

  async health(): Promise<{ status: string }> {
    const res = await fetch(`${API_BASE}/health`)
    return res.json()
  },
}
