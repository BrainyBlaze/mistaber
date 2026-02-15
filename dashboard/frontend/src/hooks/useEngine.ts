/**
 * React Query hooks for MistaberEngine API operations.
 *
 * Provides typed hooks for all engine operations with automatic
 * caching, background refresh, and error handling.
 */

import { useQuery, useMutation } from "@tanstack/react-query";
import { api } from "@/lib/api";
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
  TestCase,
  TestSuiteResponse,
  TestResult,
  CorpusReference,
  EncodingResponse,
  SourceTextResponse,
  Session,
} from "@/lib/api";
import { useDashboardStore } from "@/stores/dashboardStore";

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
  });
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
  });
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
  });
}

// =============================================================================
// Mutation Hooks (POST requests)
// =============================================================================

/**
 * Execute a pattern query.
 * Adds successful queries to history.
 */
export function useQueryMutation() {
  const addToHistory = useDashboardStore((state) => state.addToHistory);

  return useMutation<QueryResponse, Error, QueryRequest>({
    mutationFn: (request) => api.query(request),
    onSuccess: (data, variables) => {
      addToHistory({
        pattern: variables.pattern,
        world: variables.world ?? null,
        resultCount: data.count,
      });
    },
  });
}

/**
 * Boolean query - check if an atom holds.
 */
export function useAskMutation() {
  return useMutation<AskResponse, Error, AskRequest>({
    mutationFn: (request) => api.ask(request),
  });
}

/**
 * Compare query results across multiple worlds.
 */
export function useCompareMutation() {
  return useMutation<CompareResponse, Error, CompareRequest>({
    mutationFn: (request) => api.compare(request),
  });
}

/**
 * Analyze a scenario (push mode).
 */
export function useAnalyzeMutation() {
  return useMutation<AnalyzeResponse, Error, AnalyzeRequest>({
    mutationFn: (request) => api.analyze(request),
  });
}

/**
 * Get derivation explanation for an atom.
 */
export function useExplainMutation() {
  return useMutation<ExplainResponse, Error, ExplainRequest>({
    mutationFn: (request) => api.explain(request),
  });
}

// =============================================================================
// Combined Hooks
// =============================================================================

/**
 * Hook providing all query-related mutations with shared state.
 */
export function useQueryOperations() {
  const currentWorld = useDashboardStore((state) => state.currentWorld);

  const queryMutation = useQueryMutation();
  const askMutation = useAskMutation();
  const compareMutation = useCompareMutation();
  const analyzeMutation = useAnalyzeMutation();
  const explainMutation = useExplainMutation();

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
      });
    },
    // Check if any operation is pending
    isPending:
      queryMutation.isPending ||
      askMutation.isPending ||
      compareMutation.isPending ||
      analyzeMutation.isPending ||
      explainMutation.isPending,
  };
}

// =============================================================================
// Artifact Hooks
// =============================================================================

/**
 * Fetch all available corpus references.
 */
export function useArtifacts() {
  return useQuery<CorpusReference[]>({
    queryKey: ["artifacts"],
    queryFn: () => api.listArtifacts(),
    staleTime: 60000,
  });
}

/**
 * Fetch encoding for a specific reference.
 */
export function useEncoding(reference: string | null) {
  return useQuery<EncodingResponse>({
    queryKey: ["encoding", reference],
    queryFn: () => api.getEncoding(reference!),
    enabled: !!reference,
    staleTime: Infinity,
  });
}

/**
 * Fetch source text for a reference.
 */
export function useSourceText(reference: string | null) {
  return useQuery<SourceTextResponse>({
    queryKey: ["sourceText", reference],
    queryFn: () => api.getSourceText(reference!),
    enabled: !!reference,
    staleTime: 60000,
  });
}

// =============================================================================
// Test Hooks
// =============================================================================

/**
 * Fetch available tests.
 */
export function useTests(reference?: string) {
  return useQuery<{ tests: TestCase[]; count: number }>({
    queryKey: ["tests", reference],
    queryFn: () => api.listTests(reference),
    staleTime: 30000,
  });
}

/**
 * Run test suite mutation.
 */
export function useRunTestsMutation() {
  return useMutation<TestSuiteResponse, Error, string | undefined>({
    mutationFn: (reference) => api.runTests(reference),
  });
}

/**
 * Run single test mutation.
 */
export function useRunSingleTestMutation() {
  return useMutation<TestResult, Error, string>({
    mutationFn: (testId) => api.runSingleTest(testId),
  });
}

// =============================================================================
// Session Hooks
// =============================================================================

/**
 * Fetch sessions.
 */
export function useSessions(reference?: string) {
  return useQuery<Session[]>({
    queryKey: ["sessions", reference],
    queryFn: () => api.listSessions(reference),
    staleTime: 30000,
  });
}

/**
 * Fetch single session.
 */
export function useSession(sessionId: string | null) {
  return useQuery<Session>({
    queryKey: ["session", sessionId],
    queryFn: () => api.getSession(sessionId!),
    enabled: !!sessionId,
    staleTime: 10000,
  });
}

/**
 * Create session mutation.
 * Updates lastSavedAt on success since creating a session is a save action.
 */
export function useCreateSessionMutation() {
  const setLastSavedAt = useDashboardStore((state) => state.setLastSavedAt);

  return useMutation<Session, Error, string>({
    mutationFn: (reference) => api.createSession(reference),
    onSuccess: () => {
      setLastSavedAt(Date.now());
    },
  });
}

/**
 * Update checklist item mutation.
 * Updates lastSavedAt on success.
 */
export function useUpdateChecklistMutation() {
  const setLastSavedAt = useDashboardStore((state) => state.setLastSavedAt);

  return useMutation<
    Session,
    Error,
    { sessionId: string; itemId: string; signed: boolean; evidence?: string }
  >({
    mutationFn: ({ sessionId, itemId, signed, evidence }) =>
      api.updateChecklist(sessionId, itemId, signed, evidence),
    onSuccess: () => {
      setLastSavedAt(Date.now());
    },
  });
}

/**
 * Approve session mutation.
 * Updates lastSavedAt on success.
 */
export function useApproveSessionMutation() {
  const setLastSavedAt = useDashboardStore((state) => state.setLastSavedAt);

  return useMutation<Session, Error, { sessionId: string; notes?: string }>({
    mutationFn: ({ sessionId, notes }) => api.approveSession(sessionId, notes),
    onSuccess: () => {
      setLastSavedAt(Date.now());
    },
  });
}

/**
 * Reject session mutation.
 * Updates lastSavedAt on success.
 */
export function useRejectSessionMutation() {
  const setLastSavedAt = useDashboardStore((state) => state.setLastSavedAt);

  return useMutation<Session, Error, { sessionId: string; notes?: string }>({
    mutationFn: ({ sessionId, notes }) => api.rejectSession(sessionId, notes),
    onSuccess: () => {
      setLastSavedAt(Date.now());
    },
  });
}

// =============================================================================
// Coverage Hooks
// =============================================================================

import type {
  OverallProgress,
  SectionProgress,
  SimanDetails,
  HeatmapSiman,
  QualityMetrics,
  TimelineEntry,
} from "@/lib/api";

/**
 * Fetch overall coverage progress.
 */
export function useCoverageProgress() {
  return useQuery<OverallProgress>({
    queryKey: ["coverage", "progress"],
    queryFn: () => api.getCoverageProgress(),
    staleTime: 60000,
  });
}

/**
 * Fetch section-level progress.
 */
export function useCoverageSections() {
  return useQuery<SectionProgress[]>({
    queryKey: ["coverage", "sections"],
    queryFn: () => api.getCoverageSections(),
    staleTime: 60000,
  });
}

/**
 * Fetch siman details.
 */
export function useSimanDetails(siman: number | null) {
  return useQuery<SimanDetails>({
    queryKey: ["coverage", "siman", siman],
    queryFn: () => api.getSimanDetails(siman!),
    enabled: siman !== null,
    staleTime: 30000,
  });
}

/**
 * Fetch heatmap data.
 */
export function useHeatmapData(section?: string) {
  return useQuery<HeatmapSiman[]>({
    queryKey: ["coverage", "heatmap", section],
    queryFn: () => api.getHeatmapData(section),
    staleTime: 60000,
  });
}

/**
 * Fetch quality metrics.
 */
export function useQualityMetrics() {
  return useQuery<QualityMetrics>({
    queryKey: ["coverage", "metrics"],
    queryFn: () => api.getQualityMetrics(),
    staleTime: 60000,
  });
}

/**
 * Fetch activity timeline.
 */
export function useActivityTimeline(days?: number) {
  return useQuery<TimelineEntry[]>({
    queryKey: ["coverage", "timeline", days],
    queryFn: () => api.getActivityTimeline(days),
    staleTime: 60000,
  });
}
