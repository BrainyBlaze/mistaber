/**
 * PhaseTimeline - Vertical timeline showing encoding workflow phases.
 *
 * Displays the 5-phase workflow with status indicators:
 * - Corpus Prep
 * - HLL Encode
 * - Validate
 * - Review
 * - Commit
 *
 * Status indicators show completion state via colored circles.
 * Time spent is calculated from startedAt/completedAt timestamps.
 */

import { cn } from "@/lib/utils";
import type { Phase } from "@/lib/graphql-operations";

// =============================================================================
// Types
// =============================================================================

export type CheckpointStatus =
  | "not_started"
  | "in_progress"
  | "pending_review"
  | "approved"
  | "tests_failed"
  | "compile_failed";

export interface Checkpoint {
  phase: Phase;
  status: CheckpointStatus;
  completedAt?: string;
  startedAt?: string;
}

export interface PhaseTimelineProps {
  currentPhase: Phase;
  checkpoints: Checkpoint[];
  onPhaseClick?: (phase: Phase) => void;
}

// =============================================================================
// Constants
// =============================================================================

const PHASE_ORDER: Phase[] = [
  "CORPUS_PREP",
  "HLL_ENCODE",
  "VALIDATE",
  "REVIEW",
  "COMMIT",
];

const PHASE_LABELS: Record<Phase, string> = {
  CORPUS_PREP: "Corpus Prep",
  HLL_ENCODE: "HLL Encode",
  VALIDATE: "Validate",
  REVIEW: "Review",
  COMMIT: "Commit",
};

// Status colors matching the design spec
const STATUS_COLORS: Record<CheckpointStatus, string> = {
  approved: "#22c55e", // green-500
  in_progress: "#f59e0b", // amber-500
  pending_review: "#a855f7", // purple-500
  not_started: "#6b7280", // gray-500
  tests_failed: "#ef4444", // red-500
  compile_failed: "#ef4444", // red-500
};

// =============================================================================
// Helpers
// =============================================================================

/**
 * Calculate time spent in a phase from startedAt and completedAt timestamps.
 * Returns a formatted duration string (e.g., "45m", "1h 23m").
 */
function calculateTimeSpent(
  startedAt?: string,
  completedAt?: string,
): string | null {
  if (!startedAt) return null;

  const start = new Date(startedAt);
  const end = completedAt ? new Date(completedAt) : new Date();
  const diffMs = end.getTime() - start.getTime();

  if (diffMs < 0) return null;

  const totalMinutes = Math.floor(diffMs / 60000);
  const hours = Math.floor(totalMinutes / 60);
  const minutes = totalMinutes % 60;

  if (hours === 0) {
    return `${minutes}m`;
  }
  if (minutes === 0) {
    return `${hours}h`;
  }
  return `${hours}h ${minutes}m`;
}

/**
 * Calculate total duration from all checkpoints.
 */
function calculateTotalDuration(checkpoints: Checkpoint[]): string | null {
  // Find the earliest startedAt
  const startTimes = checkpoints
    .filter((c) => c.startedAt)
    .map((c) => new Date(c.startedAt!).getTime());

  if (startTimes.length === 0) return null;

  const earliestStart = Math.min(...startTimes);

  // Find the latest completedAt or use current time
  const completedCheckpoints = checkpoints.filter((c) => c.completedAt);
  const latestEnd =
    completedCheckpoints.length > 0
      ? Math.max(
          ...completedCheckpoints.map((c) =>
            new Date(c.completedAt!).getTime(),
          ),
        )
      : Date.now();

  const diffMs = latestEnd - earliestStart;
  const totalMinutes = Math.floor(diffMs / 60000);
  const hours = Math.floor(totalMinutes / 60);
  const minutes = totalMinutes % 60;

  if (hours === 0) {
    return `${minutes}m`;
  }
  if (minutes === 0) {
    return `${hours}h`;
  }
  return `${hours}h ${minutes}m`;
}

/**
 * Find checkpoint for a given phase.
 */
function findCheckpoint(
  checkpoints: Checkpoint[],
  phase: Phase,
): Checkpoint | undefined {
  return checkpoints.find((c) => c.phase === phase);
}

/**
 * Determine if a phase is completed (approved status).
 */
function isPhaseCompleted(checkpoint?: Checkpoint): boolean {
  return checkpoint?.status === "approved";
}

// =============================================================================
// Status Indicator Component
// =============================================================================

interface StatusIndicatorProps {
  status: CheckpointStatus;
  className?: string;
}

function StatusIndicator({ status, className }: StatusIndicatorProps) {
  const color = STATUS_COLORS[status];
  const isError = status === "tests_failed" || status === "compile_failed";
  const isInProgress = status === "in_progress";
  const isPendingReview = status === "pending_review";
  const isNotStarted = status === "not_started";
  const isApproved = status === "approved";

  return (
    <svg
      width="16"
      height="16"
      viewBox="0 0 16 16"
      className={cn(isInProgress && "animate-pulse", className)}
      aria-hidden="true"
    >
      {isApproved && (
        // Filled circle for approved
        <circle cx="8" cy="8" r="6" fill={color} />
      )}

      {isInProgress && (
        // Half-fill circle (left half filled) with pulse for in_progress
        <>
          <circle
            cx="8"
            cy="8"
            r="5.5"
            fill="none"
            stroke={color}
            strokeWidth="1"
          />
          <path d="M8 2.5 A5.5 5.5 0 0 0 8 13.5 L8 2.5" fill={color} />
        </>
      )}

      {isPendingReview && (
        // Half-fill circle (right half filled) for pending_review
        <>
          <circle
            cx="8"
            cy="8"
            r="5.5"
            fill="none"
            stroke={color}
            strokeWidth="1"
          />
          <path d="M8 2.5 A5.5 5.5 0 0 1 8 13.5 L8 2.5" fill={color} />
        </>
      )}

      {isNotStarted && (
        // Outline circle for not_started
        <circle
          cx="8"
          cy="8"
          r="5.5"
          fill="none"
          stroke={color}
          strokeWidth="1.5"
        />
      )}

      {isError && (
        // Circle with X for failed states
        <>
          <circle
            cx="8"
            cy="8"
            r="5.5"
            fill="none"
            stroke={color}
            strokeWidth="1.5"
          />
          <path
            d="M5.5 5.5 L10.5 10.5 M10.5 5.5 L5.5 10.5"
            stroke={color}
            strokeWidth="1.5"
            strokeLinecap="round"
          />
        </>
      )}
    </svg>
  );
}

// =============================================================================
// Phase Item Component
// =============================================================================

interface PhaseItemProps {
  phase: Phase;
  checkpoint?: Checkpoint;
  isLast: boolean;
  nextPhaseCompleted: boolean;
  onClick?: () => void;
}

function PhaseItem({ phase, checkpoint, isLast, onClick }: PhaseItemProps) {
  const status = checkpoint?.status ?? "not_started";
  const timeSpent = calculateTimeSpent(
    checkpoint?.startedAt,
    checkpoint?.completedAt,
  );
  const isCompleted = isPhaseCompleted(checkpoint);

  // Connecting line color: green if this phase is completed, gray otherwise
  const lineColor = isCompleted ? "#22c55e" : "#6b7280";

  return (
    <div className="relative">
      {/* Phase row */}
      <button
        type="button"
        onClick={onClick}
        disabled={!onClick}
        className={cn(
          "flex items-start gap-2 w-full text-left py-1.5 px-1",
          "rounded-sm transition-colors",
          onClick && "hover:bg-accent cursor-pointer",
          !onClick && "cursor-default",
        )}
      >
        {/* Status indicator */}
        <StatusIndicator status={status} className="shrink-0 mt-0.5" />

        {/* Phase label and time */}
        <div className="flex-1 min-w-0">
          <span className="text-sm font-medium leading-tight block">
            {PHASE_LABELS[phase]}
          </span>
          {timeSpent && (
            <span className="text-xs text-muted-foreground block mt-0.5">
              {timeSpent}
            </span>
          )}
        </div>
      </button>

      {/* Connecting line to next phase */}
      {!isLast && (
        <div
          className="absolute left-[7.5px] w-[1px] h-3"
          style={{
            top: timeSpent ? "44px" : "32px",
            backgroundColor: lineColor,
          }}
        />
      )}
    </div>
  );
}

// =============================================================================
// PhaseTimeline Component
// =============================================================================

export function PhaseTimeline({
  checkpoints,
  onPhaseClick,
}: PhaseTimelineProps) {
  const totalDuration = calculateTotalDuration(checkpoints);

  return (
    <div
      className={cn(
        "w-48 h-full",
        "border-r bg-background",
        "sticky top-0",
        "flex flex-col",
      )}
    >
      {/* Phase list */}
      <div className="flex-1 p-3 space-y-1">
        {PHASE_ORDER.map((phase, idx) => {
          const checkpoint = findCheckpoint(checkpoints, phase);
          const isLast = idx === PHASE_ORDER.length - 1;
          const nextCheckpoint = !isLast
            ? findCheckpoint(checkpoints, PHASE_ORDER[idx + 1])
            : undefined;
          const nextPhaseCompleted = isPhaseCompleted(nextCheckpoint);

          return (
            <PhaseItem
              key={phase}
              phase={phase}
              checkpoint={checkpoint}
              isLast={isLast}
              nextPhaseCompleted={nextPhaseCompleted}
              onClick={onPhaseClick ? () => onPhaseClick(phase) : undefined}
            />
          );
        })}
      </div>

      {/* Total duration footer */}
      {totalDuration && (
        <div className="border-t p-3">
          <div className="text-xs text-muted-foreground">
            Total: {totalDuration}
          </div>
        </div>
      )}
    </div>
  );
}
