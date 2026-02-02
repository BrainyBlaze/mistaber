/**
 * CurrentPhaseCard - Prominent card showing active phase details.
 *
 * Displays:
 * - Status badge with color
 * - Artifacts count
 * - Phase-specific metrics:
 *   - VALIDATE: test results (passed/failed/skipped), compile status
 *   - REVIEW: checklist progress
 *   - HLL_ENCODE: rules count, worlds list
 *   - CORPUS_PREP: sources info
 */

import { cn } from '@/lib/utils'
import { Badge } from '@/components/ui/badge'
import { Progress } from '@/components/ui/progress'
import type { Phase } from '@/lib/graphql-operations'

// =============================================================================
// Types
// =============================================================================

export type PhaseStatus =
  | 'not_started'
  | 'in_progress'
  | 'pending_review'
  | 'approved'
  | 'tests_failed'
  | 'compile_failed'

export interface TestResults {
  passed: number
  failed: number
  skipped: number
}

export interface ChecklistProgress {
  completed: number
  total: number
}

export interface PhaseMetrics {
  // VALIDATE phase
  testResults?: TestResults
  compileStatus?: 'SAT' | 'UNSAT' | null

  // HLL_ENCODE phase
  rulesCount?: number
  worlds?: string[]

  // REVIEW phase
  checklistProgress?: ChecklistProgress

  // CORPUS_PREP phase
  sourcesFetched?: number
  sourcesTotal?: number
}

export interface CurrentPhaseCardProps {
  phase: Phase
  status: PhaseStatus
  artifacts?: string[]
  metrics?: PhaseMetrics
  onArtifactsClick?: () => void
  className?: string
}

// =============================================================================
// Constants
// =============================================================================

const PHASE_LABELS: Record<Phase, string> = {
  CORPUS_PREP: 'Corpus Prep',
  HLL_ENCODE: 'HLL Encode',
  VALIDATE: 'Validate',
  REVIEW: 'Review',
  COMMIT: 'Commit',
}

// Status colors matching the design spec
const STATUS_COLORS: Record<PhaseStatus, string> = {
  approved: '#22c55e',       // green-500
  in_progress: '#f59e0b',    // amber-500
  pending_review: '#a855f7', // purple-500
  not_started: '#6b7280',    // gray-500
  tests_failed: '#ef4444',   // red-500
  compile_failed: '#ef4444', // red-500
}

const STATUS_LABELS: Record<PhaseStatus, string> = {
  approved: 'Approved',
  in_progress: 'In Progress',
  pending_review: 'Pending Review',
  not_started: 'Not Started',
  tests_failed: 'Tests Failed',
  compile_failed: 'Compile Failed',
}

// =============================================================================
// Subcomponents
// =============================================================================

interface SectionHeaderProps {
  children: React.ReactNode
  className?: string
}

function SectionHeader({ children, className }: SectionHeaderProps) {
  return (
    <h3
      className={cn(
        'text-[11px] uppercase tracking-wide text-muted-foreground font-medium',
        className
      )}
    >
      {children}
    </h3>
  )
}

interface MetricValueProps {
  children: React.ReactNode
  className?: string
}

function MetricValue({ children, className }: MetricValueProps) {
  return (
    <span
      className={cn(
        'text-[24px] font-medium tabular-nums leading-none',
        className
      )}
    >
      {children}
    </span>
  )
}

interface StatusBadgeProps {
  status: PhaseStatus
}

function StatusBadge({ status }: StatusBadgeProps) {
  const color = STATUS_COLORS[status]
  const label = STATUS_LABELS[status]

  return (
    <Badge
      variant="outline"
      className="gap-1.5"
      style={{
        borderColor: color,
        color: color,
      }}
    >
      <span
        className={cn(
          'size-2 rounded-full',
          status === 'in_progress' && 'animate-pulse'
        )}
        style={{ backgroundColor: color }}
      />
      {label}
    </Badge>
  )
}

// =============================================================================
// Phase-specific Metrics Components
// =============================================================================

interface ValidateMetricsProps {
  testResults?: TestResults
  compileStatus?: 'SAT' | 'UNSAT' | null
}

function ValidateMetrics({ testResults, compileStatus }: ValidateMetricsProps) {
  const totalTests = testResults
    ? testResults.passed + testResults.failed + testResults.skipped
    : 0

  return (
    <div className="space-y-3">
      {testResults && (
        <div>
          <SectionHeader>Test Results</SectionHeader>
          <div className="flex items-baseline gap-4 mt-1">
            <div className="flex items-baseline gap-1">
              <MetricValue className="text-green-500">
                {testResults.passed}
              </MetricValue>
              <span className="text-[13px] text-muted-foreground">passed</span>
            </div>
            <div className="flex items-baseline gap-1">
              <MetricValue className="text-red-500">
                {testResults.failed}
              </MetricValue>
              <span className="text-[13px] text-muted-foreground">failed</span>
            </div>
            {testResults.skipped > 0 && (
              <div className="flex items-baseline gap-1">
                <MetricValue className="text-gray-500">
                  {testResults.skipped}
                </MetricValue>
                <span className="text-[13px] text-muted-foreground">skipped</span>
              </div>
            )}
          </div>
          {totalTests > 0 && (
            <Progress
              value={(testResults.passed / totalTests) * 100}
              className="h-1.5 mt-2"
            />
          )}
        </div>
      )}

      {compileStatus !== undefined && (
        <div>
          <SectionHeader>Compile Status</SectionHeader>
          <div className="mt-1">
            {compileStatus === null ? (
              <span className="text-[13px] text-muted-foreground">
                Not yet compiled
              </span>
            ) : (
              <Badge
                variant={compileStatus === 'SAT' ? 'default' : 'destructive'}
                className="text-[13px]"
              >
                {compileStatus}
              </Badge>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

interface ReviewMetricsProps {
  checklistProgress?: ChecklistProgress
}

function ReviewMetrics({ checklistProgress }: ReviewMetricsProps) {
  if (!checklistProgress) return null

  const percentage =
    checklistProgress.total > 0
      ? (checklistProgress.completed / checklistProgress.total) * 100
      : 0

  return (
    <div>
      <SectionHeader>Checklist Progress</SectionHeader>
      <div className="flex items-baseline gap-2 mt-1">
        <MetricValue>{checklistProgress.completed}</MetricValue>
        <span className="text-[13px] text-muted-foreground">
          / {checklistProgress.total} items
        </span>
      </div>
      <Progress value={percentage} className="h-1.5 mt-2" />
    </div>
  )
}

interface EncodeMetricsProps {
  rulesCount?: number
  worlds?: string[]
}

function EncodeMetrics({ rulesCount, worlds }: EncodeMetricsProps) {
  return (
    <div className="space-y-3">
      {rulesCount !== undefined && (
        <div>
          <SectionHeader>Rules</SectionHeader>
          <div className="flex items-baseline gap-1 mt-1">
            <MetricValue>{rulesCount}</MetricValue>
            <span className="text-[13px] text-muted-foreground">rules encoded</span>
          </div>
        </div>
      )}

      {worlds && worlds.length > 0 && (
        <div>
          <SectionHeader>Worlds</SectionHeader>
          <div className="flex flex-wrap gap-1.5 mt-1">
            {worlds.map((world) => (
              <Badge key={world} variant="secondary" className="text-[13px]">
                {world}
              </Badge>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

interface CorpusPrepMetricsProps {
  sourcesFetched?: number
  sourcesTotal?: number
}

function CorpusPrepMetrics({ sourcesFetched, sourcesTotal }: CorpusPrepMetricsProps) {
  if (sourcesFetched === undefined) return null

  const percentage =
    sourcesTotal && sourcesTotal > 0 ? (sourcesFetched / sourcesTotal) * 100 : 0

  return (
    <div>
      <SectionHeader>Sources</SectionHeader>
      <div className="flex items-baseline gap-2 mt-1">
        <MetricValue>{sourcesFetched}</MetricValue>
        {sourcesTotal !== undefined && (
          <span className="text-[13px] text-muted-foreground">
            / {sourcesTotal} fetched
          </span>
        )}
      </div>
      {sourcesTotal !== undefined && sourcesTotal > 0 && (
        <Progress value={percentage} className="h-1.5 mt-2" />
      )}
    </div>
  )
}

// =============================================================================
// CurrentPhaseCard Component
// =============================================================================

export function CurrentPhaseCard({
  phase,
  status,
  artifacts = [],
  metrics,
  onArtifactsClick,
  className,
}: CurrentPhaseCardProps) {
  const phaseLabel = PHASE_LABELS[phase]
  const artifactsCount = artifacts.length

  const renderPhaseMetrics = () => {
    if (!metrics) return null

    switch (phase) {
      case 'VALIDATE':
        return (
          <ValidateMetrics
            testResults={metrics.testResults}
            compileStatus={metrics.compileStatus}
          />
        )
      case 'REVIEW':
        return <ReviewMetrics checklistProgress={metrics.checklistProgress} />
      case 'HLL_ENCODE':
        return (
          <EncodeMetrics rulesCount={metrics.rulesCount} worlds={metrics.worlds} />
        )
      case 'CORPUS_PREP':
        return (
          <CorpusPrepMetrics
            sourcesFetched={metrics.sourcesFetched}
            sourcesTotal={metrics.sourcesTotal}
          />
        )
      case 'COMMIT':
        return null
      default:
        return null
    }
  }

  return (
    <article
      className={cn(
        'rounded-lg border bg-card text-card-foreground p-3',
        className
      )}
    >
      {/* Header: Phase name and status badge */}
      <header className="flex items-center justify-between gap-2">
        <h2 className="text-base font-semibold">{phaseLabel}</h2>
        <StatusBadge status={status} />
      </header>

      {/* Content */}
      <div className="mt-3 space-y-3">
        {/* Artifacts count */}
        <div>
          <SectionHeader>Artifacts</SectionHeader>
          <button
            type="button"
            onClick={onArtifactsClick}
            disabled={!onArtifactsClick || artifactsCount === 0}
            className={cn(
              'flex items-baseline gap-1 mt-1',
              onArtifactsClick &&
                artifactsCount > 0 &&
                'hover:text-primary cursor-pointer transition-colors'
            )}
          >
            <MetricValue>{artifactsCount}</MetricValue>
            <span className="text-[13px] text-muted-foreground">
              {artifactsCount === 1 ? 'file' : 'files'}
            </span>
          </button>
        </div>

        {/* Phase-specific metrics */}
        {renderPhaseMetrics()}
      </div>
    </article>
  )
}
