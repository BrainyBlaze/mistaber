/**
 * GraphQL queries and mutations matching the Strawberry backend schema.
 *
 * Each operation is typed to match the backend GraphQL types.
 */

// =============================================================================
// GraphQL Types (matching backend schema)
// =============================================================================

export type Phase = 'CORPUS_PREP' | 'HLL_ENCODE' | 'VALIDATE' | 'REVIEW' | 'COMMIT'

export interface Checkpoint {
  phase: Phase
  completed: boolean
  completedAt: string | null
}

export interface Artifact {
  path: string
  type: string
  size: number
}

export interface GqlSession {
  id: string
  seif: string
  phase: Phase
  checkpoints: Checkpoint[]
  artifacts: Artifact[]
  createdAt: string
}

export interface GqlPredicate {
  name: string
  arity: number
  domain: string
  signature: string
  description: string | null
}

export interface CoverageMetric {
  percentage: number
  covered: number
  total: number
  uncoveredItems: string[]
}

export interface CoverageReport {
  code: CoverageMetric
  feature: CoverageMetric
  api: CoverageMetric
  aggregate: number
}

export interface HealthStatus {
  status: string
  version: string
}

export interface Atom {
  predicate: string
  arguments: string[]
  world: string | null
}

export interface QueryResult {
  atoms: Atom[]
  groundingTime: number
  solveTime: number
  warnings: string[]
}

export interface SefariaLink {
  targetRef: string
  type: string
  snippet: string | null
}

export interface SefariaText {
  reference: string
  hebrew: string
  english: string | null
  links: SefariaLink[]
}

// =============================================================================
// Queries
// =============================================================================

export const HEALTH_QUERY = `
  query Health {
    health {
      status
      version
    }
  }
`

export const SESSIONS_QUERY = `
  query Sessions {
    sessions {
      id
      seif
      phase
      checkpoints {
        phase
        completed
        completedAt
      }
      artifacts {
        path
        type
        size
      }
      createdAt
    }
  }
`

export const SESSION_QUERY = `
  query Session($id: String!) {
    session(id: $id) {
      id
      seif
      phase
      checkpoints {
        phase
        completed
        completedAt
      }
      artifacts {
        path
        type
        size
      }
      createdAt
    }
  }
`

export const ACTIVE_SESSION_QUERY = `
  query ActiveSession {
    activeSession {
      id
      seif
      phase
      checkpoints {
        phase
        completed
        completedAt
      }
      artifacts {
        path
        type
        size
      }
      createdAt
    }
  }
`

export const PREDICATES_QUERY = `
  query Predicates($domain: String, $search: String) {
    predicates(domain: $domain, search: $search) {
      name
      arity
      domain
      signature
      description
    }
  }
`

export const PREDICATE_QUERY = `
  query Predicate($name: String!) {
    predicate(name: $name) {
      name
      arity
      domain
      signature
      description
    }
  }
`

export const COVERAGE_QUERY = `
  query Coverage {
    coverage {
      code {
        percentage
        covered
        total
        uncoveredItems
      }
      feature {
        percentage
        covered
        total
        uncoveredItems
      }
      api {
        percentage
        covered
        total
        uncoveredItems
      }
      aggregate
    }
  }
`

export const SEFARIA_TEXT_QUERY = `
  query SefariaText($reference: String!) {
    sefariaText(reference: $reference) {
      reference
      hebrew
      english
      links {
        targetRef
        type
        snippet
      }
    }
  }
`

// =============================================================================
// Mutations
// =============================================================================

export const CREATE_SESSION_MUTATION = `
  mutation CreateSession($seif: String!) {
    createSession(seif: $seif) {
      id
      seif
      phase
      checkpoints {
        phase
        completed
        completedAt
      }
      artifacts {
        path
        type
        size
      }
      createdAt
    }
  }
`

export const ADVANCE_PHASE_MUTATION = `
  mutation AdvancePhase($sessionId: String!) {
    advancePhase(sessionId: $sessionId) {
      id
      seif
      phase
      checkpoints {
        phase
        completed
        completedAt
      }
      artifacts {
        path
        type
        size
      }
      createdAt
    }
  }
`

export const EXECUTE_QUERY_MUTATION = `
  mutation ExecuteQuery($pattern: String!, $world: String) {
    executeQuery(pattern: $pattern, world: $world) {
      atoms {
        predicate
        arguments
        world
      }
      groundingTime
      solveTime
      warnings
    }
  }
`

export const EXECUTE_FILE_MUTATION = `
  mutation ExecuteFile($path: String!) {
    executeFile(path: $path) {
      atoms {
        predicate
        arguments
        world
      }
      groundingTime
      solveTime
      warnings
    }
  }
`

// =============================================================================
// Response Types
// =============================================================================

export interface HealthQueryResponse {
  health: HealthStatus
}

export interface SessionsQueryResponse {
  sessions: GqlSession[]
}

export interface SessionQueryResponse {
  session: GqlSession | null
}

export interface ActiveSessionQueryResponse {
  activeSession: GqlSession | null
}

export interface PredicatesQueryResponse {
  predicates: GqlPredicate[]
}

export interface PredicateQueryResponse {
  predicate: GqlPredicate | null
}

export interface CoverageQueryResponse {
  coverage: CoverageReport
}

export interface SefariaTextQueryResponse {
  sefariaText: SefariaText | null
}

export interface CreateSessionMutationResponse {
  createSession: GqlSession
}

export interface AdvancePhaseMutationResponse {
  advancePhase: GqlSession | null
}

export interface ExecuteQueryMutationResponse {
  executeQuery: QueryResult
}

export interface ExecuteFileMutationResponse {
  executeFile: QueryResult
}
