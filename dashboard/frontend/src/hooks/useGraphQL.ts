/**
 * React Query hooks for GraphQL operations.
 *
 * Provides typed hooks for all GraphQL queries and mutations with automatic
 * caching, background refresh, and error handling.
 */

import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import { executeQuery } from '@/lib/graphql-client'
import {
  HEALTH_QUERY,
  SESSIONS_QUERY,
  SESSION_QUERY,
  ACTIVE_SESSION_QUERY,
  PREDICATES_QUERY,
  PREDICATE_QUERY,
  COVERAGE_QUERY,
  SEFARIA_TEXT_QUERY,
  CREATE_SESSION_MUTATION,
  ADVANCE_PHASE_MUTATION,
  EXECUTE_QUERY_MUTATION,
  EXECUTE_FILE_MUTATION,
  type HealthQueryResponse,
  type SessionsQueryResponse,
  type SessionQueryResponse,
  type ActiveSessionQueryResponse,
  type PredicatesQueryResponse,
  type PredicateQueryResponse,
  type CoverageQueryResponse,
  type SefariaTextQueryResponse,
  type CreateSessionMutationResponse,
  type AdvancePhaseMutationResponse,
  type ExecuteQueryMutationResponse,
  type ExecuteFileMutationResponse,
  type GqlSession,
  type GqlPredicate,
  type CoverageReport,
  type QueryResult,
} from '@/lib/graphql-operations'

// =============================================================================
// Query Hooks
// =============================================================================

/**
 * Health check with engine status.
 * Polls every 30 seconds to monitor engine state.
 */
export function useHealth() {
  return useQuery({
    queryKey: ['health'],
    queryFn: () => executeQuery<HealthQueryResponse>(HEALTH_QUERY),
    refetchInterval: 30000,
    select: (data) => data.health,
  })
}

/**
 * Fetch all sessions.
 * Refreshes every 30 seconds.
 */
export function useSessions() {
  return useQuery({
    queryKey: ['sessions'],
    queryFn: () => executeQuery<SessionsQueryResponse>(SESSIONS_QUERY),
    staleTime: 30000,
    select: (data) => data.sessions,
  })
}

/**
 * Fetch single session by ID.
 */
export function useSession(sessionId: string | null) {
  return useQuery({
    queryKey: ['session', sessionId],
    queryFn: () =>
      executeQuery<SessionQueryResponse>(SESSION_QUERY, { id: sessionId }),
    enabled: !!sessionId,
    staleTime: 10000,
    select: (data) => data.session,
  })
}

/**
 * Fetch the active (most recent non-committed) session.
 */
export function useActiveSession() {
  return useQuery({
    queryKey: ['activeSession'],
    queryFn: () => executeQuery<ActiveSessionQueryResponse>(ACTIVE_SESSION_QUERY),
    staleTime: 10000,
    select: (data) => data.activeSession,
  })
}

/**
 * Fetch predicates from ontology.
 * Supports optional domain and search filters.
 */
export function usePredicates(domain?: string, search?: string) {
  return useQuery({
    queryKey: ['predicates', domain, search],
    queryFn: () =>
      executeQuery<PredicatesQueryResponse>(PREDICATES_QUERY, {
        domain: domain || null,
        search: search || null,
      }),
    staleTime: Infinity, // Predicates rarely change
    select: (data) => data.predicates,
  })
}

/**
 * Fetch single predicate by name.
 */
export function usePredicate(name: string | null) {
  return useQuery({
    queryKey: ['predicate', name],
    queryFn: () =>
      executeQuery<PredicateQueryResponse>(PREDICATE_QUERY, { name }),
    enabled: !!name,
    staleTime: Infinity,
    select: (data) => data.predicate,
  })
}

/**
 * Fetch coverage report.
 * Refreshes every 60 seconds.
 */
export function useCoverage() {
  return useQuery({
    queryKey: ['coverage'],
    queryFn: () => executeQuery<CoverageQueryResponse>(COVERAGE_QUERY),
    staleTime: 60000,
    select: (data) => data.coverage,
  })
}

/**
 * Fetch Sefaria text by reference.
 */
export function useSefariaText(reference: string | null) {
  return useQuery({
    queryKey: ['sefariaText', reference],
    queryFn: () =>
      executeQuery<SefariaTextQueryResponse>(SEFARIA_TEXT_QUERY, { reference }),
    enabled: !!reference,
    staleTime: Infinity, // Sefaria texts don't change
    select: (data) => data.sefariaText,
  })
}

// =============================================================================
// Mutation Hooks
// =============================================================================

/**
 * Create a new encoding session.
 */
export function useCreateSession() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (seif: string) =>
      executeQuery<CreateSessionMutationResponse>(CREATE_SESSION_MUTATION, { seif }),
    onSuccess: () => {
      // Invalidate sessions cache to refetch
      queryClient.invalidateQueries({ queryKey: ['sessions'] })
      queryClient.invalidateQueries({ queryKey: ['activeSession'] })
    },
  })
}

/**
 * Advance session to next phase.
 */
export function useAdvancePhase() {
  const queryClient = useQueryClient()

  return useMutation({
    mutationFn: (sessionId: string) =>
      executeQuery<AdvancePhaseMutationResponse>(ADVANCE_PHASE_MUTATION, { sessionId }),
    onSuccess: (_, sessionId) => {
      // Invalidate specific session and lists
      queryClient.invalidateQueries({ queryKey: ['session', sessionId] })
      queryClient.invalidateQueries({ queryKey: ['sessions'] })
      queryClient.invalidateQueries({ queryKey: ['activeSession'] })
    },
  })
}

/**
 * Execute an ASP query pattern.
 */
export function useExecuteQuery() {
  return useMutation({
    mutationFn: ({ pattern, world }: { pattern: string; world?: string }) =>
      executeQuery<ExecuteQueryMutationResponse>(EXECUTE_QUERY_MUTATION, {
        pattern,
        world: world || null,
      }),
  })
}

/**
 * Execute queries from a .lp file.
 */
export function useExecuteFile() {
  return useMutation({
    mutationFn: (path: string) =>
      executeQuery<ExecuteFileMutationResponse>(EXECUTE_FILE_MUTATION, { path }),
  })
}

// =============================================================================
// Convenience Types (re-exported for consumers)
// =============================================================================

export type { GqlSession, GqlPredicate, CoverageReport, QueryResult }
