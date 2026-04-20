/**
 * React Query hooks for GraphQL operations.
 *
 * Provides typed hooks for all GraphQL queries and mutations with automatic
 * caching, background refresh, and error handling.
 */

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { executeQuery } from "@/lib/graphql-client";
import {
  HEALTH_QUERY,
  SESSIONS_QUERY,
  SESSION_QUERY,
  ACTIVE_SESSION_QUERY,
  PREDICATES_QUERY,
  PREDICATE_QUERY,
  COVERAGE_QUERY,
  CORPUS_COVERAGE_QUERY,
  SEFARIA_TEXT_QUERY,
  ONTOLOGY_FILES_QUERY,
  FILE_CONTENT_QUERY,
  TEST_FILES_QUERY,
  TEST_MODULES_QUERY,
  CREATE_SESSION_MUTATION,
  DELETE_SESSION_MUTATION,
  HARD_DELETE_SESSION_MUTATION,
  ADVANCE_PHASE_MUTATION,
  EXECUTE_QUERY_MUTATION,
  EXECUTE_FILE_MUTATION,
  RUN_TEST_MUTATION,
  RUN_TEST_MODULE_MUTATION,
  SESSION_TESTS_QUERY,
  RUN_SESSION_TEST_MUTATION,
  SYNC_SESSION_MUTATION,
  PUBLISH_SESSION_MUTATION,
  COMMIT_SESSION_MUTATION,
  MERGE_SESSION_MUTATION,
  EXPLAIN_ATOM_MUTATION,
  ONTOLOGY_GRAPH_QUERY,
  type HealthQueryResponse,
  type SessionsQueryResponse,
  type SessionQueryResponse,
  type ActiveSessionQueryResponse,
  type PredicatesQueryResponse,
  type PredicateQueryResponse,
  type CoverageQueryResponse,
  type CorpusCoverageQueryResponse,
  type SefariaTextQueryResponse,
  type OntologyFilesQueryResponse,
  type FileContentQueryResponse,
  type TestFilesQueryResponse,
  type TestModulesQueryResponse,
  type CreateSessionMutationResponse,
  type DeleteSessionMutationResponse,
  type HardDeleteSessionMutationResponse,
  type AdvancePhaseMutationResponse,
  type ExecuteQueryMutationResponse,
  type ExecuteFileMutationResponse,
  type RunTestMutationResponse,
  type RunTestModuleMutationResponse,
  type SessionTestsQueryResponse,
  type RunSessionTestMutationResponse,
  type SyncSessionMutationResponse,
  type PublishSessionMutationResponse,
  type CommitSessionMutationResponse,
  type MergeSessionMutationResponse,
  type ExplainAtomMutationResponse,
  type ExplainResult,
  type OntologyGraphQueryResponse,
  type GqlSession,
  type GqlPredicate,
  type CoverageReport,
  type CorpusCoverage,
  type QueryResult,
  type OntologyFile,
  type TestFile,
  type TestResult,
  type TestSuiteResult,
} from "@/lib/graphql-operations";

// =============================================================================
// Query Hooks
// =============================================================================

/**
 * Health check with engine status.
 * Polls every 30 seconds to monitor engine state.
 */
export function useHealth() {
  return useQuery({
    queryKey: ["health"],
    queryFn: () => executeQuery<HealthQueryResponse>(HEALTH_QUERY),
    refetchInterval: 30000,
    select: (data) => data.health,
  });
}

/**
 * Fetch all sessions.
 * Refreshes every 30 seconds.
 */
export function useSessions() {
  return useQuery({
    queryKey: ["sessions"],
    queryFn: () => executeQuery<SessionsQueryResponse>(SESSIONS_QUERY),
    staleTime: 10000,
    refetchInterval: 10000,
    select: (data) => data.sessions,
  });
}

/**
 * Fetch single session by ID.
 */
export function useSession(sessionId: string | null) {
  return useQuery({
    queryKey: ["session", sessionId],
    queryFn: () =>
      executeQuery<SessionQueryResponse>(SESSION_QUERY, { id: sessionId }),
    enabled: !!sessionId,
    staleTime: 5000,
    refetchInterval: (query) => {
      const session = query.state.data?.session;
      if (
        session &&
        session.phase !== "complete" &&
        session.status !== "error"
      ) {
        return 5000; // Poll every 5s for active sessions
      }
      return false; // No polling for completed/errored sessions
    },
    select: (data) => data.session,
  });
}

/**
 * Fetch the active (most recent non-committed) session.
 */
export function useActiveSession() {
  return useQuery({
    queryKey: ["activeSession"],
    queryFn: () =>
      executeQuery<ActiveSessionQueryResponse>(ACTIVE_SESSION_QUERY),
    staleTime: 10000,
    refetchInterval: 10000,
    select: (data) => data.activeSession,
  });
}

/**
 * Fetch predicates from ontology.
 * Supports optional domain and search filters.
 */
export function usePredicates(domain?: string, search?: string) {
  return useQuery({
    queryKey: ["predicates", domain, search],
    queryFn: () =>
      executeQuery<PredicatesQueryResponse>(PREDICATES_QUERY, {
        domain: domain || null,
        search: search || null,
      }),
    staleTime: Infinity, // Predicates rarely change
    select: (data) => data.predicates,
  });
}

/**
 * Fetch single predicate by name.
 */
export function usePredicate(name: string | null) {
  return useQuery({
    queryKey: ["predicate", name],
    queryFn: () =>
      executeQuery<PredicateQueryResponse>(PREDICATE_QUERY, { name }),
    enabled: !!name,
    staleTime: Infinity,
    select: (data) => data.predicate,
  });
}

/**
 * Fetch coverage report.
 * Refreshes every 60 seconds.
 * Pass worktreePath to read from a session's worktree instead of main repo.
 */
export function useCoverage(worktreePath?: string | null) {
  return useQuery({
    queryKey: ["coverage", worktreePath],
    queryFn: () =>
      executeQuery<CoverageQueryResponse>(COVERAGE_QUERY, { worktreePath }),
    staleTime: 60000,
    select: (data) => data.coverage,
  });
}

/**
 * Fetch Sefaria text by reference.
 */
export function useSefariaText(reference: string | null) {
  return useQuery({
    queryKey: ["sefariaText", reference],
    queryFn: () =>
      executeQuery<SefariaTextQueryResponse>(SEFARIA_TEXT_QUERY, { reference }),
    enabled: !!reference,
    staleTime: Infinity, // Sefaria texts don't change
    select: (data) => data.sefariaText,
  });
}

/**
 * Fetch corpus coverage from corpus-manifest.yaml.
 * This is the encoding progress for Shulchan Aruch.
 * Pass worktreePath to read from a session's worktree instead of main repo.
 */
export function useCorpusCoverage(worktreePath?: string | null) {
  return useQuery({
    queryKey: ["corpusCoverage", worktreePath],
    queryFn: () =>
      executeQuery<CorpusCoverageQueryResponse>(CORPUS_COVERAGE_QUERY, {
        worktreePath,
      }),
    staleTime: 60000, // Refresh every minute
    select: (data) => data.corpusCoverage,
  });
}

/**
 * Fetch project files for a specific root.
 * Supports "ontology", "corpus", "dsl", "engine", or "artifacts:<path>".
 */
export function useOntologyFiles(subpath?: string) {
  return useQuery({
    queryKey: ["ontologyFiles", subpath ?? "all"],
    queryFn: () =>
      executeQuery<OntologyFilesQueryResponse>(ONTOLOGY_FILES_QUERY, {
        subpath: subpath || null,
      }),
    staleTime: 15000, // 15 seconds — files may change during encoding
    select: (data) => data.ontologyFiles,
  });
}

/**
 * Fetch content of an ontology file.
 */
export function useFileContent(path: string | null) {
  return useQuery({
    queryKey: ["fileContent", path],
    queryFn: () =>
      executeQuery<FileContentQueryResponse>(FILE_CONTENT_QUERY, { path }),
    enabled: !!path,
    staleTime: 30000,
    select: (data) => data.fileContent,
  });
}

/**
 * Fetch test files from the tests directory.
 * Supports optional module filter.
 */
export function useTestFiles(module?: string) {
  return useQuery({
    queryKey: ["testFiles", module],
    queryFn: () =>
      executeQuery<TestFilesQueryResponse>(TEST_FILES_QUERY, {
        module: module || null,
      }),
    staleTime: 60000,
    select: (data) => data.testFiles,
  });
}

/**
 * Fetch list of test modules.
 */
export function useTestModules() {
  return useQuery({
    queryKey: ["testModules"],
    queryFn: () => executeQuery<TestModulesQueryResponse>(TEST_MODULES_QUERY),
    staleTime: Infinity, // Module list rarely changes
    select: (data) => data.testModules,
  });
}

/**
 * Fetch the full ontology graph for visualization.
 * Cached aggressively — ontology rarely changes.
 * Pass worktreePath to read from a session's worktree instead of main repo.
 */
export function useOntologyGraph(worktreePath?: string | null) {
  return useQuery({
    queryKey: ["ontologyGraph", worktreePath],
    queryFn: () =>
      executeQuery<OntologyGraphQueryResponse>(ONTOLOGY_GRAPH_QUERY, {
        worktreePath,
      }),
    staleTime: 30000, // 30 seconds — shorter for active sessions
    select: (data) => data.ontologyGraph,
  });
}

// =============================================================================
// Mutation Hooks
// =============================================================================

/**
 * Create a new encoding session with git worktree and terminal.
 *
 * This creates:
 * - A git branch for the session
 * - A git worktree in sessions/{name}
 * - A terminal running in the worktree
 * - Claude Code agent in the terminal
 */
export function useCreateSession() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (name: string) =>
      executeQuery<CreateSessionMutationResponse>(CREATE_SESSION_MUTATION, {
        name,
      }),
    onSuccess: () => {
      // Invalidate sessions cache to refetch
      queryClient.invalidateQueries({ queryKey: ["sessions"] });
      queryClient.invalidateQueries({ queryKey: ["activeSession"] });
    },
  });
}

/**
 * Delete a session, cleaning up worktree and terminal.
 */
export function useDeleteSession() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (sessionId: string) =>
      executeQuery<DeleteSessionMutationResponse>(DELETE_SESSION_MUTATION, {
        sessionId,
      }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["sessions"] });
      queryClient.invalidateQueries({ queryKey: ["activeSession"] });
    },
  });
}

/**
 * Permanently hard-delete an unrecoverable (or already-soft-deleted) session.
 * Backend gate refuses the call on healthy/stale/missing_* rows.
 */
export function useHardDeleteSession() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (sessionId: string) =>
      executeQuery<HardDeleteSessionMutationResponse>(
        HARD_DELETE_SESSION_MUTATION,
        { sessionId },
      ),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["sessions"] });
      queryClient.invalidateQueries({ queryKey: ["activeSession"] });
    },
  });
}

/**
 * Sync a session's worktree from remote (fetch + reset).
 */
export function useSyncSession() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (sessionId: string) =>
      executeQuery<SyncSessionMutationResponse>(SYNC_SESSION_MUTATION, {
        sessionId,
      }),
    onSuccess: (_, sessionId) => {
      queryClient.invalidateQueries({ queryKey: ["session", sessionId] });
      queryClient.invalidateQueries({ queryKey: ["sessions"] });
    },
  });
}

/**
 * Publish (push) a session's branch to remote.
 */
export function usePublishSession() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (sessionId: string) =>
      executeQuery<PublishSessionMutationResponse>(PUBLISH_SESSION_MUTATION, {
        sessionId,
      }),
    onSuccess: (_, sessionId) => {
      queryClient.invalidateQueries({ queryKey: ["session", sessionId] });
      queryClient.invalidateQueries({ queryKey: ["sessions"] });
    },
  });
}

/**
 * Commit all changes and push in a session's worktree.
 */
export function useCommitSession() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({
      sessionId,
      message,
    }: {
      sessionId: string;
      message: string;
    }) =>
      executeQuery<CommitSessionMutationResponse>(COMMIT_SESSION_MUTATION, {
        sessionId,
        message,
      }),
    onSuccess: (_, { sessionId }) => {
      queryClient.invalidateQueries({ queryKey: ["session", sessionId] });
      queryClient.invalidateQueries({ queryKey: ["sessions"] });
    },
  });
}

/**
 * Merge a session's branch into main.
 */
export function useMergeSession() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (sessionId: string) =>
      executeQuery<MergeSessionMutationResponse>(MERGE_SESSION_MUTATION, {
        sessionId,
      }),
    onSuccess: (_, sessionId) => {
      queryClient.invalidateQueries({ queryKey: ["session", sessionId] });
      queryClient.invalidateQueries({ queryKey: ["sessions"] });
      queryClient.invalidateQueries({ queryKey: ["activeSession"] });
    },
  });
}

/**
 * Advance session to next phase.
 */
export function useAdvancePhase() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (sessionId: string) =>
      executeQuery<AdvancePhaseMutationResponse>(ADVANCE_PHASE_MUTATION, {
        sessionId,
      }),
    onSuccess: (_, sessionId) => {
      // Invalidate specific session and lists
      queryClient.invalidateQueries({ queryKey: ["session", sessionId] });
      queryClient.invalidateQueries({ queryKey: ["sessions"] });
      queryClient.invalidateQueries({ queryKey: ["activeSession"] });
      // Ontology may have changed after phase advance
      queryClient.invalidateQueries({ queryKey: ["ontologyGraph"] });
      queryClient.invalidateQueries({ queryKey: ["ontologyFiles"] });
      queryClient.invalidateQueries({ queryKey: ["coverage"] });
    },
  });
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
  });
}

/**
 * Execute queries from a .lp file.
 */
export function useExecuteFile() {
  return useMutation({
    mutationFn: (path: string) =>
      executeQuery<ExecuteFileMutationResponse>(EXECUTE_FILE_MUTATION, {
        path,
      }),
  });
}

/**
 * Run a single test file.
 */
export function useRunTest() {
  return useMutation({
    mutationFn: (path: string) =>
      executeQuery<RunTestMutationResponse>(RUN_TEST_MUTATION, { path }),
  });
}

/**
 * Run all tests in a module.
 */
export function useRunTestModule() {
  return useMutation({
    mutationFn: (module: string) =>
      executeQuery<RunTestModuleMutationResponse>(RUN_TEST_MODULE_MUTATION, {
        module,
      }),
  });
}

/**
 * Fetch session test files from .mistaber-artifacts/tests/.
 */
export function useSessionTests(sessionId?: string | null) {
  return useQuery({
    queryKey: ["sessionTests", sessionId],
    queryFn: () =>
      executeQuery<SessionTestsQueryResponse>(SESSION_TESTS_QUERY, {
        sessionId,
      }),
    enabled: !!sessionId,
    staleTime: 30000,
    select: (data) => data.sessionTests,
  });
}

/**
 * Run a session test file (.lp or .py).
 */
export function useRunSessionTest() {
  return useMutation({
    mutationFn: ({
      sessionId,
      filename,
      timeoutSeconds,
    }: {
      sessionId: string;
      filename: string;
      timeoutSeconds?: number;
    }) =>
      executeQuery<RunSessionTestMutationResponse>(RUN_SESSION_TEST_MUTATION, {
        sessionId,
        filename,
        timeoutSeconds,
      }),
  });
}

/**
 * Explain an atom using xclingo derivation traces.
 * Supports session-aware ontology via worktreePath.
 */
export function useExplainAtom() {
  return useMutation({
    mutationFn: ({
      atom,
      world,
      worktreePath,
    }: {
      atom: string;
      world?: string;
      worktreePath?: string;
    }) =>
      executeQuery<ExplainAtomMutationResponse>(EXPLAIN_ATOM_MUTATION, {
        atom,
        world,
        worktreePath,
      }),
  });
}

// =============================================================================
// Convenience Types (re-exported for consumers)
// =============================================================================

export type {
  GqlSession,
  GqlPredicate,
  CoverageReport,
  CorpusCoverage,
  QueryResult,
  OntologyFile,
  TestFile,
  TestResult,
  TestSuiteResult,
  ExplainResult,
};

// Also re-export ontology graph types for the visualizer
export type {
  OntologyGraph,
  OntologySortNode,
  OntologyPredicateNode,
  OntologyEnumNode,
  OntologyConstraintNode,
  OntologyGraphEdge,
  OntologyStatistics,
  OntologyDomainType,
} from "@/lib/graphql-operations";
