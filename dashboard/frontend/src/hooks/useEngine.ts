/**
 * React Query hooks for HsrsEngine API operations.
 *
 * Provides typed hooks for all engine operations with automatic
 * caching, background refresh, and error handling.
 */

import { useQuery, useMutation } from "@tanstack/react-query"
import { api } from "@/lib/api"
import type {
  QueryRequest,
  QueryResponse,
  AskRequest,
  AskResponse,
  CompareRequest,
  CompareResponse,
  AnalyzeRequest,
  AnalyzeResponse,
  ExplainRequest,
  ExplainResponse,
  WorldsResponse,
  PredicatesResponse,
  HealthResponse,
} from "@/lib/api"
import { useDashboardStore } from "@/stores/dashboardStore"

// =============================================================================
// Query Hooks (GET requests with caching)
// =============================================================================

/**
 * Fetch all worlds with relationships and statistics.
 * Refreshes every 60 seconds to catch ontology changes.
 */
export function useWorlds() {
  return useQuery<WorldsResponse>({
    queryKey: ["worlds"],
    queryFn: () => api.getWorlds(),
    staleTime: 60000,
  })
}

/**
 * Fetch predicate registry with sorts.
 * Cached indefinitely as predicates rarely change.
 */
export function usePredicates() {
  return useQuery<PredicatesResponse>({
    queryKey: ["predicates"],
    queryFn: () => api.getPredicates(),
    staleTime: Infinity,
  })
}

/**
 * Health check with detailed engine status.
 * Polls every 30 seconds to monitor engine state.
 */
export function useHealth() {
  return useQuery<HealthResponse>({
    queryKey: ["health"],
    queryFn: () => api.health(),
    refetchInterval: 30000,
  })
}

// =============================================================================
// Mutation Hooks (POST requests)
// =============================================================================

/**
 * Execute a pattern query.
 * Adds successful queries to history.
 */
export function useQueryMutation() {
  const addToHistory = useDashboardStore((state) => state.addToHistory)

  return useMutation<QueryResponse, Error, QueryRequest>({
    mutationFn: (request) => api.query(request),
    onSuccess: (data, variables) => {
      addToHistory({
        pattern: variables.pattern,
        world: variables.world ?? null,
        resultCount: data.count,
      })
    },
  })
}

/**
 * Boolean query - check if an atom holds.
 */
export function useAskMutation() {
  return useMutation<AskResponse, Error, AskRequest>({
    mutationFn: (request) => api.ask(request),
  })
}

/**
 * Compare query results across multiple worlds.
 */
export function useCompareMutation() {
  return useMutation<CompareResponse, Error, CompareRequest>({
    mutationFn: (request) => api.compare(request),
  })
}

/**
 * Analyze a scenario (push mode).
 */
export function useAnalyzeMutation() {
  return useMutation<AnalyzeResponse, Error, AnalyzeRequest>({
    mutationFn: (request) => api.analyze(request),
  })
}

/**
 * Get derivation explanation for an atom.
 */
export function useExplainMutation() {
  return useMutation<ExplainResponse, Error, ExplainRequest>({
    mutationFn: (request) => api.explain(request),
  })
}

// =============================================================================
// Combined Hooks
// =============================================================================

/**
 * Hook providing all query-related mutations with shared state.
 */
export function useQueryOperations() {
  const currentWorld = useDashboardStore((state) => state.currentWorld)

  const queryMutation = useQueryMutation()
  const askMutation = useAskMutation()
  const compareMutation = useCompareMutation()
  const analyzeMutation = useAnalyzeMutation()
  const explainMutation = useExplainMutation()

  return {
    currentWorld,
    query: queryMutation,
    ask: askMutation,
    compare: compareMutation,
    analyze: analyzeMutation,
    explain: explainMutation,
    // Convenience method to run query with current world
    runQuery: (pattern: string, options?: Partial<QueryRequest>) => {
      queryMutation.mutate({
        pattern,
        world: currentWorld,
        ...options,
      })
    },
    // Check if any operation is pending
    isPending:
      queryMutation.isPending ||
      askMutation.isPending ||
      compareMutation.isPending ||
      analyzeMutation.isPending ||
      explainMutation.isPending,
  }
}
