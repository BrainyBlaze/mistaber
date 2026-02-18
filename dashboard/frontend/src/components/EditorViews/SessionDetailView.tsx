/**
 * SessionDetailView - Detailed view of a single encoding session.
 *
 * Redesigned layout with:
 * - SessionHeader: Seif reference, phase, duration, sync status
 * - PhaseTimeline: Left rail showing workflow phases
 * - CurrentPhaseCard: Active phase status and artifacts count
 * - MetricsGrid: Complexity, SourceChain, Questions cards
 * - DependenciesCard: Required/optional dependencies
 * - NotesLog: Timestamped activity notes
 */

import {
  useSession,
  useSyncSession,
  usePublishSession,
  useCommitSession,
  useMergeSession,
  useDeleteSession,
} from "@/hooks/useGraphQL";
import { useEditorStore } from "@/stores/editorStore";
import { useDashboardStore } from "@/stores/dashboardStore";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { RefreshCw } from "lucide-react";
import type {
  Phase,
  CheckpointDetail,
  CheckpointStatusEnum,
} from "@/lib/graphql-operations";

import {
  SessionHeader,
  PhaseTimeline,
  CurrentPhaseCard,
  ArtifactsList,
  MetricsGrid,
  DependenciesCard,
  NotesLog,
  type Checkpoint as TimelineCheckpoint,
  type CheckpointStatus,
  type PhaseStatus,
  type PhaseMetrics,
  type Artifact,
} from "@/components/SessionDetailView";

// =============================================================================
// Types
// =============================================================================

interface SessionDetailViewProps {
  sessionId: string;
}

// =============================================================================
// Helpers
// =============================================================================

/**
 * Map Phase enum to the lowercase phase string used in CheckpointDetail.
 */
const PHASE_TO_STRING: Record<Phase, string> = {
  CORPUS_PREP: "corpus-prep",
  HLL_ENCODE: "hll-encode",
  VALIDATE: "validate",
  REVIEW: "review",
  COMMIT: "commit",
};

/**
 * Map CheckpointStatusEnum (uppercase from GraphQL) to CheckpointStatus (lowercase for timeline).
 * TESTS_PASSED and COMPLETE are mapped to 'approved' since the timeline type does not include them.
 */
function mapStatusEnum(status: CheckpointStatusEnum): CheckpointStatus {
  const mapping: Record<CheckpointStatusEnum, CheckpointStatus> = {
    NOT_STARTED: "not_started",
    IN_PROGRESS: "in_progress",
    PENDING_REVIEW: "pending_review",
    APPROVED: "approved",
    TESTS_FAILED: "tests_failed",
    COMPILE_FAILED: "compile_failed",
    TESTS_PASSED: "approved",
    COMPLETE: "approved",
  };
  return mapping[status] ?? "not_started";
}

/**
 * Find a CheckpointDetail matching a Phase enum value.
 */
function findCheckpointDetail(
  details: CheckpointDetail[],
  phase: Phase,
): CheckpointDetail | undefined {
  const phaseStr = PHASE_TO_STRING[phase];
  return details.find((d) => d.phase === phaseStr);
}

/**
 * Map a Phase to a PhaseTimeline checkpoint using rich CheckpointDetail data.
 * Falls back to old checkpoint data when no matching detail is found.
 */
function mapCheckpointToTimeline(
  phase: Phase,
  details: CheckpointDetail[],
  fallbackCheckpoints: {
    phase: Phase;
    completed: boolean;
    completedAt: string | null;
  }[],
  currentPhase: Phase,
): TimelineCheckpoint {
  const detail = findCheckpointDetail(details, phase);

  if (detail) {
    return {
      phase,
      status: mapStatusEnum(detail.status),
      completedAt: detail.completedAt ?? undefined,
    };
  }

  // Fallback: infer status from old checkpoint data
  const fallback = fallbackCheckpoints.find((c) => c.phase === phase);
  const phaseOrder: Phase[] = [
    "CORPUS_PREP",
    "HLL_ENCODE",
    "VALIDATE",
    "REVIEW",
    "COMMIT",
  ];
  const currentIndex = phaseOrder.indexOf(currentPhase);
  const phaseIndex = phaseOrder.indexOf(phase);

  let status: CheckpointStatus;
  if (fallback?.completed) {
    status = "approved";
  } else if (phase === currentPhase) {
    status = "in_progress";
  } else if (phaseIndex < currentIndex) {
    status = "approved";
  } else {
    status = "not_started";
  }

  return {
    phase,
    status,
    completedAt: fallback?.completedAt ?? undefined,
  };
}

/**
 * Get current phase status from CheckpointDetails, falling back to old checkpoints.
 */
function getCurrentPhaseStatus(
  phase: Phase,
  details: CheckpointDetail[],
  fallbackCheckpoints: { phase: Phase; completed: boolean }[],
): PhaseStatus {
  const detail = findCheckpointDetail(details, phase);
  if (detail) {
    const mapped = mapStatusEnum(detail.status);
    // PhaseStatus is a subset of CheckpointStatus (same values in this case)
    return mapped as PhaseStatus;
  }

  // Fallback
  const checkpoint = fallbackCheckpoints.find((c) => c.phase === phase);
  if (checkpoint?.completed) {
    return "approved";
  }
  return "in_progress";
}

/**
 * Extract PhaseMetrics from a CheckpointDetail for the CurrentPhaseCard.
 */
function extractPhaseMetrics(
  detail: CheckpointDetail | undefined,
): PhaseMetrics | undefined {
  if (!detail) return undefined;

  const metrics: PhaseMetrics = {};
  let hasData = false;

  // Extract test results
  if (detail.testResults && typeof detail.testResults === "object") {
    const tr = detail.testResults as Record<string, unknown>;
    if (typeof tr.passed === "number" || typeof tr.failed === "number") {
      metrics.testResults = {
        passed: (tr.passed as number) ?? 0,
        failed: (tr.failed as number) ?? 0,
        skipped: (tr.skipped as number) ?? 0,
      };
      hasData = true;
    }
  }

  // Extract compile results
  if (detail.compileResults && typeof detail.compileResults === "object") {
    const cr = detail.compileResults as Record<string, unknown>;
    if (cr.status === "SAT" || cr.status === "UNSAT") {
      metrics.compileStatus = cr.status as "SAT" | "UNSAT";
      hasData = true;
    }
  }

  return hasData ? metrics : undefined;
}

/**
 * Map GraphQL artifact to ArtifactsList format.
 */
function mapArtifact(artifact: {
  path: string;
  type: string;
  size: number;
}): Artifact {
  const pathParts = artifact.path.split("/");
  const name = pathParts[pathParts.length - 1] || artifact.path;

  return {
    path: artifact.path,
    name,
    size: artifact.size,
    exists: true, // Assume exists since returned from API
  };
}

// =============================================================================
// Loading Skeleton
// =============================================================================

function SessionDetailSkeleton() {
  return (
    <div className="h-full flex flex-col overflow-hidden">
      {/* Header skeleton */}
      <div className="shrink-0 border-b p-4 flex justify-between items-center">
        <div className="flex flex-col gap-1">
          <Skeleton className="h-6 w-32" />
          <Skeleton className="h-4 w-24" />
        </div>
        <div className="flex items-center gap-4">
          <Skeleton className="h-4 w-20" />
          <Skeleton className="h-4 w-24" />
          <Skeleton className="h-8 w-8 rounded-md" />
        </div>
      </div>

      {/* Content skeleton */}
      <div className="flex-1 flex min-h-0">
        {/* Left rail skeleton */}
        <div className="w-48 border-r p-3 space-y-3">
          {Array.from({ length: 5 }).map((_, i) => (
            <div key={i} className="flex items-start gap-2">
              <Skeleton className="size-4 rounded-full shrink-0" />
              <div className="flex-1 space-y-1">
                <Skeleton className="h-4 w-20" />
                <Skeleton className="h-3 w-12" />
              </div>
            </div>
          ))}
        </div>

        {/* Main content skeleton */}
        <div className="flex-1 p-4 space-y-4 overflow-y-auto">
          {/* Current phase card */}
          <Skeleton className="h-32 w-full" />

          {/* Artifacts */}
          <Skeleton className="h-24 w-full" />

          {/* Metrics grid */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-2">
            <Skeleton className="h-48" />
            <Skeleton className="h-48" />
            <Skeleton className="h-48" />
          </div>

          {/* Bottom row */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-2">
            <Skeleton className="h-40" />
            <Skeleton className="h-40" />
          </div>
        </div>
      </div>
    </div>
  );
}

// =============================================================================
// Error State
// =============================================================================

interface ErrorStateProps {
  onRetry: () => void;
}

function ErrorState({ onRetry }: ErrorStateProps) {
  return (
    <div className="h-full flex items-center justify-center">
      <div className="text-center space-y-4">
        <p className="text-destructive">Failed to load session</p>
        <Button variant="outline" onClick={onRetry}>
          <RefreshCw className="size-4 mr-2" />
          Retry
        </Button>
      </div>
    </div>
  );
}

// =============================================================================
// SessionDetailView Component
// =============================================================================

export function SessionDetailView({ sessionId }: SessionDetailViewProps) {
  const {
    data: session,
    isLoading,
    isError,
    refetch,
    isFetching,
    dataUpdatedAt,
  } = useSession(sessionId);

  const syncMutation = useSyncSession();
  const publishMutation = usePublishSession();
  const commitMutation = useCommitSession();
  const mergeMutation = useMergeSession();
  const deleteMutation = useDeleteSession();

  const closeTab = useEditorStore((s) => s.closeTab);
  const setActiveSessionId = useDashboardStore((s) => s.setActiveSessionId);

  const handleSync = () => syncMutation.mutate(sessionId);

  const handlePublish = () => publishMutation.mutate(sessionId);

  const handleCommit = () => {
    const message = window.prompt("Commit message:");
    if (message) {
      commitMutation.mutate({ sessionId, message });
    }
  };

  const handleMerge = () => {
    const ok = window.confirm(
      "Merge this session branch into main? This cannot be undone.",
    );
    if (ok) {
      mergeMutation.mutate(sessionId);
    }
  };

  const handleDelete = () => {
    const ok = window.confirm(
      "Delete this session? This will remove the worktree, remote branch, and all data.",
    );
    if (ok) {
      deleteMutation.mutate(sessionId, {
        onSuccess: () => {
          closeTab(`session-${sessionId}`);
          setActiveSessionId(null);
        },
      });
    }
  };

  if (isLoading) {
    return <SessionDetailSkeleton />;
  }

  if (isError || !session) {
    return <ErrorState onRetry={() => refetch()} />;
  }

  // Map data for components - prefer checkpointDetails, fall back to old checkpoints
  const phaseOrder: Phase[] = [
    "CORPUS_PREP",
    "HLL_ENCODE",
    "VALIDATE",
    "REVIEW",
    "COMMIT",
  ];
  const timelineCheckpoints: TimelineCheckpoint[] = phaseOrder.map((phase) =>
    mapCheckpointToTimeline(
      phase,
      session.checkpointDetails,
      session.checkpoints,
      session.phase,
    ),
  );

  const currentPhaseStatus = getCurrentPhaseStatus(
    session.phase,
    session.checkpointDetails,
    session.checkpoints,
  );

  // Extract phase metrics from the current phase's checkpoint detail
  const currentPhaseDetail = findCheckpointDetail(
    session.checkpointDetails,
    session.phase,
  );
  const currentPhaseMetrics = extractPhaseMetrics(currentPhaseDetail);

  const mappedArtifacts: Artifact[] = session.artifacts.map(mapArtifact);

  // Derive sync status from fetching state
  const syncStatus: "synced" | "syncing" | "error" = isFetching
    ? "syncing"
    : isError
      ? "error"
      : "synced";

  const lastUpdated = dataUpdatedAt ? new Date(dataUpdatedAt) : undefined;

  return (
    <div className="h-full flex flex-col overflow-hidden">
      {/* Header */}
      <SessionHeader
        session={{
          seif: session.seif,
          phase: session.phase,
          createdAt: session.createdAt,
        }}
        syncStatus={syncStatus}
        lastUpdated={lastUpdated}
        onRefresh={() => refetch()}
        isRefreshing={isFetching}
        actions={{
          onSync: handleSync,
          onPublish: handlePublish,
          onCommit: handleCommit,
          onMerge: handleMerge,
          onDelete: handleDelete,
          isSyncing: syncMutation.isPending,
          isPublishing: publishMutation.isPending,
          isCommitting: commitMutation.isPending,
          isMerging: mergeMutation.isPending,
          isDeleting: deleteMutation.isPending,
        }}
      />

      {/* Main content area with left rail */}
      <div className="flex-1 flex min-h-0">
        {/* Left rail: Phase Timeline */}
        <PhaseTimeline
          currentPhase={session.phase}
          checkpoints={timelineCheckpoints}
        />

        {/* Main content */}
        <main className="flex-1 min-w-0 overflow-y-auto p-4 space-y-4">
          {/* Current Phase Details - unified section with status + artifacts */}
          <article className="rounded-lg border bg-card p-3">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {/* Status and phase-specific metrics */}
              <CurrentPhaseCard
                phase={session.phase}
                status={currentPhaseStatus}
                artifacts={mappedArtifacts.map((a) => a.path)}
                metrics={currentPhaseMetrics}
              />

              {/* Artifacts List */}
              <ArtifactsList
                artifacts={mappedArtifacts}
                showOpenAll={false}
                // onFileOpen not implemented - read-only view
              />
            </div>
          </article>

          {/* Metrics Grid */}
          <MetricsGrid
            complexity={
              session.complexityScore > 0
                ? {
                    score: session.complexityScore,
                    factors: (session.complexityFactors as {
                      machloket: number;
                      depth: number;
                      chain: number;
                      crossRefs: number;
                      novelPredicates: number;
                    } | null) ?? {
                      machloket: 0,
                      depth: 0,
                      chain: 0,
                      crossRefs: 0,
                      novelPredicates: 0,
                    },
                  }
                : undefined
            }
            sourceChain={session.sourceChain?.map((sc) => ({
              timestamp: sc.timestamp,
              reference: sc.reference,
              tool: sc.tool,
            }))}
            questionCounts={
              session.questionsPending > 0 || session.questionsResolved > 0
                ? {
                    pending: session.questionsPending,
                    resolved: session.questionsResolved,
                  }
                : undefined
            }
          />

          {/* Bottom row: Dependencies + Notes */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Dependencies */}
            <DependenciesCard
              dependencies={
                session.dependenciesData
                  ? (
                      ((session.dependenciesData as Record<string, unknown>)
                        ?.required as string[]) ?? []
                    )
                      .map((ref: string) => ({
                        reference: ref,
                        status: "missing" as const,
                        required: true,
                      }))
                      .concat(
                        (
                          ((session.dependenciesData as Record<string, unknown>)
                            ?.optional as string[]) ?? []
                        ).map((ref: string) => ({
                          reference: ref,
                          status: "missing" as const,
                          required: false,
                        })),
                      )
                  : undefined
              }
            />

            {/* Notes Log */}
            <NotesLog
              notes={session.notes?.map((n) => ({
                id: n.id,
                timestamp: n.timestamp,
                text: n.note,
                phase: n.phase,
              }))}
              phases={[
                "corpus-prep",
                "hll-encode",
                "validate",
                "review",
                "commit",
              ]}
            />
          </div>
        </main>
      </div>
    </div>
  );
}
