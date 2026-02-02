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

import { useSession } from '@/hooks/useGraphQL'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { RefreshCw } from 'lucide-react'
import type { Phase } from '@/lib/graphql-operations'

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
  type Artifact,
} from '@/components/SessionDetailView'

// =============================================================================
// Types
// =============================================================================

interface SessionDetailViewProps {
  sessionId: string
}

// =============================================================================
// Helpers
// =============================================================================

/**
 * Map GraphQL checkpoint to PhaseTimeline checkpoint format.
 */
function mapCheckpointToTimeline(
  checkpoint: { phase: Phase; completed: boolean; completedAt: string | null },
  currentPhase: Phase
): TimelineCheckpoint {
  const phaseOrder: Phase[] = ['CORPUS_PREP', 'HLL_ENCODE', 'VALIDATE', 'REVIEW', 'COMMIT']
  const currentIndex = phaseOrder.indexOf(currentPhase)
  const checkpointIndex = phaseOrder.indexOf(checkpoint.phase)

  let status: CheckpointStatus
  if (checkpoint.completed) {
    status = 'approved'
  } else if (checkpoint.phase === currentPhase) {
    status = 'in_progress'
  } else if (checkpointIndex < currentIndex) {
    // Past phase not marked complete - shouldn't happen but handle gracefully
    status = 'approved'
  } else {
    status = 'not_started'
  }

  return {
    phase: checkpoint.phase,
    status,
    completedAt: checkpoint.completedAt ?? undefined,
    // startedAt not available in current GraphQL schema
  }
}

/**
 * Get current phase status.
 */
function getCurrentPhaseStatus(
  phase: Phase,
  checkpoints: { phase: Phase; completed: boolean }[]
): PhaseStatus {
  const checkpoint = checkpoints.find((c) => c.phase === phase)
  if (checkpoint?.completed) {
    return 'approved'
  }
  return 'in_progress'
}

/**
 * Map GraphQL artifact to ArtifactsList format.
 */
function mapArtifact(artifact: { path: string; type: string; size: number }): Artifact {
  const pathParts = artifact.path.split('/')
  const name = pathParts[pathParts.length - 1] || artifact.path

  return {
    path: artifact.path,
    name,
    size: artifact.size,
    exists: true, // Assume exists since returned from API
  }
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
  )
}

// =============================================================================
// Error State
// =============================================================================

interface ErrorStateProps {
  onRetry: () => void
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
  )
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
  } = useSession(sessionId)

  if (isLoading) {
    return <SessionDetailSkeleton />
  }

  if (isError || !session) {
    return <ErrorState onRetry={() => refetch()} />
  }

  // Map data for components
  const timelineCheckpoints: TimelineCheckpoint[] = session.checkpoints.map((cp) =>
    mapCheckpointToTimeline(cp, session.phase)
  )

  const currentPhaseStatus = getCurrentPhaseStatus(session.phase, session.checkpoints)

  const mappedArtifacts: Artifact[] = session.artifacts.map(mapArtifact)

  // Derive sync status from fetching state
  const syncStatus: 'synced' | 'syncing' | 'error' = isFetching
    ? 'syncing'
    : isError
      ? 'error'
      : 'synced'

  const lastUpdated = dataUpdatedAt ? new Date(dataUpdatedAt) : undefined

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
                // metrics not available in current GraphQL schema - omitted for now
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
            // complexity, sourceChain, questions not available in current GraphQL schema
            // Components will show "No data" states
          />

          {/* Bottom row: Dependencies + Notes */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Dependencies */}
            <DependenciesCard
              // dependencies not available in current GraphQL schema
              // Component will show "No dependencies" state
            />

            {/* Notes Log */}
            <NotesLog
              // notes not available in current GraphQL schema
              // Component will show "No notes yet" state
            />
          </div>
        </main>
      </div>
    </div>
  )
}
