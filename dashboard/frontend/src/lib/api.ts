/**
 * API client for HsrsEngine dashboard.
 *
 * Provides typed interfaces and methods matching the FastAPI backend.
 */

const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8080/api"

// ============================================================================
// Query Types
// ============================================================================

export interface QueryRequest {
  pattern: string
  world?: string | null
  policy?: Record<string, string> | null
}

export interface QueryResponse {
  results: Record<string, unknown>[]
  count: number
  world?: string | null
}

// ============================================================================
// Compare Types
// ============================================================================

export interface CompareRequest {
  pattern: string
  worlds?: string[] | null
}

export interface CompareResponse {
  results: Record<string, Record<string, unknown>[]>
  pattern: string
}

// ============================================================================
// Analyze Types
// ============================================================================

export interface AnalyzeRequest {
  scenario: string
  world?: string
  filter_pattern?: string | null
}

export interface AnalyzeResponse {
  world: string
  atoms: string[]
  filtered?: string[] | null
  scenario: string
}

// ============================================================================
// Explain Types
// ============================================================================

export interface ExplainRequest {
  atom: string
  world?: string
  additional_facts?: string
}

export interface DerivationNode {
  atom: string
  rule?: string | null
  children: DerivationNode[]
}

export interface ExplainResponse {
  atom: string
  holds: boolean
  world: string
  tree?: Record<string, unknown> | null
  method: string
}

// ============================================================================
// Ask (Boolean Query) Types
// ============================================================================

export interface AskRequest {
  atom: string
  world?: string | null
}

export interface AskResponse {
  atom: string
  holds: boolean
}

// ============================================================================
// World Types
// ============================================================================

export interface World {
  id: string
  name: string
  parent: string | null
  children: string[]
  assertion_count: number
  override_count: number
}

export interface WorldsResponse {
  worlds: World[]
}

// ============================================================================
// Ontology Types
// ============================================================================

export interface Predicate {
  name: string
  arity: number
  category: "normative" | "definitional" | "world" | "metadata"
  signature: string[]
  cwa: boolean
  description: string
}

export interface Sort {
  name: string
  values: string[]
}

export interface PredicatesResponse {
  predicates: Predicate[]
  sorts: Sort[]
}

// ============================================================================
// Health Types
// ============================================================================

export interface HealthResponse {
  status: "ok" | "degraded" | "error"
  service: string
  engine_loaded: boolean
  ontology_path: string | null
  atom_count: number | null
  error: string | null
}

// ============================================================================
// API Error Handling
// ============================================================================

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public detail?: string
  ) {
    super(message)
    this.name = "ApiError"
  }
}

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let detail: string | undefined
    try {
      const body = await res.json()
      detail = body.detail
    } catch {
      // Response body not JSON
    }
    throw new ApiError(
      `API request failed: ${res.status} ${res.statusText}`,
      res.status,
      detail
    )
  }
  return res.json()
}

// ============================================================================
// API Client
// ============================================================================

export const api = {
  /**
   * Execute a pattern query against the ontology.
   *
   * @param request - Query pattern with optional world context and policy
   * @returns Variable bindings for each match
   */
  async query(request: QueryRequest): Promise<QueryResponse> {
    const res = await fetch(`${API_BASE}/query`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    })
    return handleResponse<QueryResponse>(res)
  },

  /**
   * Boolean query - check if an atom holds.
   *
   * @param request - Ground atom to check with optional world
   * @returns Whether the atom holds
   */
  async ask(request: AskRequest): Promise<AskResponse> {
    const res = await fetch(`${API_BASE}/ask`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    })
    return handleResponse<AskResponse>(res)
  },

  /**
   * Compare query results across multiple worlds.
   *
   * @param request - Pattern and optional world list
   * @returns Results grouped by world
   */
  async compare(request: CompareRequest): Promise<CompareResponse> {
    const res = await fetch(`${API_BASE}/compare`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    })
    return handleResponse<CompareResponse>(res)
  },

  /**
   * Analyze a scenario (push mode).
   *
   * @param request - ASP scenario with optional world and filter
   * @returns Derived atoms and optional filtered results
   */
  async analyze(request: AnalyzeRequest): Promise<AnalyzeResponse> {
    const res = await fetch(`${API_BASE}/analyze`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    })
    return handleResponse<AnalyzeResponse>(res)
  },

  /**
   * Get derivation explanation for an atom.
   *
   * @param request - Atom to explain with optional world and facts
   * @returns Explanation with derivation tree if available
   */
  async explain(request: ExplainRequest): Promise<ExplainResponse> {
    const res = await fetch(`${API_BASE}/explain`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(request),
    })
    return handleResponse<ExplainResponse>(res)
  },

  /**
   * Get all worlds with relationships and statistics.
   *
   * @returns World hierarchy with assertion/override counts
   */
  async getWorlds(): Promise<WorldsResponse> {
    const res = await fetch(`${API_BASE}/ontology/worlds`)
    return handleResponse<WorldsResponse>(res)
  },

  /**
   * Get predicate registry with sorts.
   *
   * @returns All predicates and sort definitions
   */
  async getPredicates(): Promise<PredicatesResponse> {
    const res = await fetch(`${API_BASE}/ontology/predicates`)
    return handleResponse<PredicatesResponse>(res)
  },

  /**
   * Health check with detailed engine status.
   *
   * @returns Engine load state, atom count, and any errors
   */
  async health(): Promise<HealthResponse> {
    const res = await fetch(`${API_BASE}/health`)
    return handleResponse<HealthResponse>(res)
  },
}

export default api
