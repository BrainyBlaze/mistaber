/**
 * SessionDetailView - Detailed view of a single encoding session.
 *
 * Shows full session information including:
 * - Phase progress timeline
 * - Checkpoint status
 * - Artifacts list
 * - Session metadata
 */

import { useSession, useAdvancePhase } from '@/hooks/useGraphQL'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Badge } from '@/components/ui/badge'
import { Button } from '@/components/ui/button'
import { Progress } from '@/components/ui/progress'
import { Skeleton } from '@/components/ui/skeleton'
import { Separator } from '@/components/ui/separator'
import {
  RefreshCw,
  CheckCircle,
  Circle,
  Clock,
  FileText,
  ChevronRight,
  Play,
  Folder,
  Calendar,
  Hash,
} from 'lucide-react'
import { cn } from '@/lib/utils'
import type { Phase, GqlSession } from '@/lib/graphql-operations'

const PHASE_ORDER: Phase[] = ['CORPUS_PREP', 'HLL_ENCODE', 'VALIDATE', 'REVIEW', 'COMMIT']

const PHASE_LABELS: Record<Phase, string> = {
  CORPUS_PREP: 'Corpus Prep',
  HLL_ENCODE: 'HLL Encode',
  VALIDATE: 'Validate',
  REVIEW: 'Review',
  COMMIT: 'Commit',
}

const PHASE_DESCRIPTIONS: Record<Phase, string> = {
  CORPUS_PREP: 'Prepare source texts and references from Sefaria',
  HLL_ENCODE: 'Encode halachic logic in ASP format',
  VALIDATE: 'Run validation tests against known cases',
  REVIEW: 'Human review of encoded rules',
  COMMIT: 'Commit validated encoding to repository',
}

function getPhaseProgress(phase: Phase): number {
  const index = PHASE_ORDER.indexOf(phase)
  return ((index + 1) / PHASE_ORDER.length) * 100
}

interface SessionDetailViewProps {
  sessionId: string
}

export function SessionDetailView({ sessionId }: SessionDetailViewProps) {
  const { data: session, isLoading, isError, refetch } = useSession(sessionId)
  const advancePhase = useAdvancePhase()

  if (isLoading) {
    return (
      <div className="h-full p-6 space-y-4">
        <div className="flex items-center justify-between">
          <Skeleton className="h-8 w-48" />
          <Skeleton className="h-9 w-24" />
        </div>
        <div className="grid gap-4 md:grid-cols-2">
          <Skeleton className="h-64" />
          <Skeleton className="h-64" />
        </div>
      </div>
    )
  }

  if (isError || !session) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center space-y-4">
          <p className="text-destructive">Failed to load session</p>
          <Button variant="outline" onClick={() => refetch()}>
            <RefreshCw className="size-4 mr-2" />
            Retry
          </Button>
        </div>
      </div>
    )
  }

  const progress = getPhaseProgress(session.phase)
  const completedCheckpoints = session.checkpoints.filter(c => c.completed).length
  const canAdvance = session.phase !== 'COMMIT'

  const handleAdvancePhase = () => {
    advancePhase.mutate(session.id)
  }

  return (
    <div className="h-full flex flex-col overflow-hidden">
      {/* Header */}
      <div className="shrink-0 p-4 border-b flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold font-mono">{session.seif}</h2>
          <p className="text-sm text-muted-foreground">
            Session {session.id.slice(0, 8)}
          </p>
        </div>
        <div className="flex items-center gap-2">
          {canAdvance && (
            <Button
              variant="default"
              size="sm"
              onClick={handleAdvancePhase}
              disabled={advancePhase.isPending}
            >
              <Play className="size-4 mr-2" />
              Advance Phase
            </Button>
          )}
          <Button variant="outline" size="sm" onClick={() => refetch()}>
            <RefreshCw className="size-4 mr-2" />
            Refresh
          </Button>
        </div>
      </div>

      <div className="flex-1 min-h-0 overflow-y-auto">
        <div className="p-4 space-y-6 max-w-4xl">
          {/* Progress Overview */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base">Phase Progress</CardTitle>
              <CardDescription>
                Currently in {PHASE_LABELS[session.phase]} phase
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-2xl font-bold">{Math.round(progress)}%</span>
                <Badge variant={session.phase === 'COMMIT' ? 'default' : 'secondary'}>
                  {PHASE_LABELS[session.phase]}
                </Badge>
              </div>
              <Progress value={progress} className="h-2" />

              {/* Phase Timeline */}
              <div className="mt-6 space-y-3">
                {PHASE_ORDER.map((phase, idx) => {
                  const checkpoint = session.checkpoints.find(c => c.phase === phase)
                  const isComplete = checkpoint?.completed
                  const isCurrent = session.phase === phase
                  const isPast = PHASE_ORDER.indexOf(session.phase) > idx

                  return (
                    <div key={phase} className="flex items-start gap-3">
                      <div className="flex flex-col items-center">
                        <div
                          className={cn(
                            'size-6 rounded-full flex items-center justify-center',
                            isComplete ? 'bg-green-500 text-white' :
                            isCurrent ? 'bg-primary text-primary-foreground animate-pulse' :
                            'bg-muted text-muted-foreground'
                          )}
                        >
                          {isComplete ? (
                            <CheckCircle className="size-4" />
                          ) : isCurrent ? (
                            <Play className="size-3" />
                          ) : (
                            <Circle className="size-3" />
                          )}
                        </div>
                        {idx < PHASE_ORDER.length - 1 && (
                          <div
                            className={cn(
                              'w-0.5 h-8 mt-1',
                              isPast || isComplete ? 'bg-green-500' : 'bg-muted'
                            )}
                          />
                        )}
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2">
                          <span className={cn(
                            'font-medium',
                            isCurrent && 'text-primary'
                          )}>
                            {PHASE_LABELS[phase]}
                          </span>
                          {checkpoint?.completedAt && (
                            <span className="text-xs text-muted-foreground">
                              {new Date(checkpoint.completedAt).toLocaleDateString()}
                            </span>
                          )}
                        </div>
                        <p className="text-sm text-muted-foreground">
                          {PHASE_DESCRIPTIONS[phase]}
                        </p>
                      </div>
                    </div>
                  )
                })}
              </div>
            </CardContent>
          </Card>

          {/* Session Info Grid */}
          <div className="grid gap-4 md:grid-cols-2">
            {/* Metadata */}
            <Card>
              <CardHeader>
                <CardTitle className="text-base flex items-center gap-2">
                  <Hash className="size-4" />
                  Session Info
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-3">
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">Session ID</span>
                  <code className="text-sm font-mono">{session.id.slice(0, 12)}...</code>
                </div>
                <Separator />
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground">Seif Reference</span>
                  <span className="text-sm font-mono">{session.seif}</span>
                </div>
                <Separator />
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground flex items-center gap-1">
                    <Calendar className="size-3" />
                    Created
                  </span>
                  <span className="text-sm">
                    {new Date(session.createdAt).toLocaleDateString()}
                  </span>
                </div>
                <Separator />
                <div className="flex items-center justify-between">
                  <span className="text-sm text-muted-foreground flex items-center gap-1">
                    <Clock className="size-3" />
                    Checkpoints
                  </span>
                  <span className="text-sm">
                    {completedCheckpoints} / {session.checkpoints.length}
                  </span>
                </div>
              </CardContent>
            </Card>

            {/* Artifacts */}
            <Card>
              <CardHeader>
                <CardTitle className="text-base flex items-center gap-2">
                  <Folder className="size-4" />
                  Artifacts
                </CardTitle>
                <CardDescription>
                  {session.artifacts.length} file{session.artifacts.length !== 1 ? 's' : ''} generated
                </CardDescription>
              </CardHeader>
              <CardContent>
                {session.artifacts.length === 0 ? (
                  <div className="text-center py-4 text-muted-foreground">
                    <FileText className="size-8 mx-auto mb-2 opacity-50" />
                    <p className="text-sm">No artifacts yet</p>
                  </div>
                ) : (
                  <div className="space-y-2">
                    {session.artifacts.map((artifact, idx) => (
                      <div
                        key={idx}
                        className="flex items-center gap-2 p-2 rounded-md bg-muted/50"
                      >
                        <FileText className="size-4 text-muted-foreground shrink-0" />
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-mono truncate">
                            {artifact.path.split('/').pop()}
                          </p>
                          <p className="text-xs text-muted-foreground">
                            {artifact.type} - {(artifact.size / 1024).toFixed(1)} KB
                          </p>
                        </div>
                        <ChevronRight className="size-4 text-muted-foreground" />
                      </div>
                    ))}
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}
