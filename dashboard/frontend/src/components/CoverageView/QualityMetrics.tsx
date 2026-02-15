import { Circle, CircleDot, X } from "lucide-react";
import { Separator } from "@/components/ui/separator";
import { cn } from "@/lib/utils";

// =============================================================================
// Types
// =============================================================================

export interface QualityMetricsData {
  testCoverage: number; // 0-100
  testsPerSeif: number;
  machloketPerSeif: number;
  avgReviewMinutes: number;
  checklistCompletion: number; // 0-100
  statusCounts: {
    approved: number;
    inReview: number;
    rejected: number;
  };
}

export interface QualityMetricsProps {
  data?: QualityMetricsData;
  className?: string;
}

// =============================================================================
// Constants
// =============================================================================

/**
 * Status colors matching the design spec.
 */
const STATUS_COLORS = {
  approved: "#22c55e", // green-500
  inReview: "#a855f7", // purple-500
  rejected: "#ef4444", // red-500
} as const;

/**
 * Default/placeholder data when no data is provided.
 */
const DEFAULT_DATA: QualityMetricsData = {
  testCoverage: 0,
  testsPerSeif: 0,
  machloketPerSeif: 0,
  avgReviewMinutes: 0,
  checklistCompletion: 0,
  statusCounts: {
    approved: 0,
    inReview: 0,
    rejected: 0,
  },
};

// =============================================================================
// Helpers
// =============================================================================

/**
 * Format minutes as a display string (e.g., "23m").
 */
function formatMinutes(minutes: number): string {
  return `${Math.round(minutes)}m`;
}

/**
 * Format a number with one decimal place.
 */
function formatDecimal(value: number): string {
  return value.toFixed(1);
}

/**
 * Format a percentage value.
 */
function formatPercentage(value: number): string {
  return `${Math.round(value)}%`;
}

// =============================================================================
// Subcomponents
// =============================================================================

interface SectionHeaderProps {
  children: React.ReactNode;
}

function SectionHeader({ children }: SectionHeaderProps) {
  return (
    <h3 className="text-[11px] font-medium uppercase tracking-wider text-muted-foreground">
      {children}
    </h3>
  );
}

interface ProgressBarProps {
  value: number;
  label: string;
}

function ProgressBar({ value, label }: ProgressBarProps) {
  const clampedValue = Math.min(100, Math.max(0, value));

  return (
    <div className="space-y-1">
      <div className="flex items-center justify-between">
        <span className="text-sm text-foreground">{label}</span>
        <span className="text-[16px] font-medium tabular-nums">
          {formatPercentage(clampedValue)}
        </span>
      </div>
      <div className="relative h-2 w-full overflow-hidden rounded-full bg-muted">
        <div
          className="absolute inset-y-0 left-0 rounded-full bg-primary transition-all duration-300"
          style={{ width: `${clampedValue}%` }}
        />
      </div>
    </div>
  );
}

interface MetricRowProps {
  label: string;
  value: string;
}

function MetricRow({ label, value }: MetricRowProps) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-sm text-muted-foreground">{label}</span>
      <span className="text-[16px] font-medium tabular-nums">{value}</span>
    </div>
  );
}

interface StatusCountProps {
  icon: React.ReactNode;
  count: number;
  label: string;
  color: string;
}

function StatusCount({ icon, count, label, color }: StatusCountProps) {
  return (
    <div className="flex items-center gap-2">
      <span style={{ color }}>{icon}</span>
      <span className="text-sm">
        <span className="font-medium tabular-nums">{count}</span>{" "}
        <span className="text-muted-foreground">{label}</span>
      </span>
    </div>
  );
}

// =============================================================================
// QualityMetrics Component
// =============================================================================

export function QualityMetrics({ data, className }: QualityMetricsProps) {
  const metrics = data ?? DEFAULT_DATA;

  return (
    <div className={cn("p-3 space-y-3", className)}>
      {/* Section header */}
      <SectionHeader>Quality Metrics</SectionHeader>

      {/* Test coverage progress bar */}
      <ProgressBar value={metrics.testCoverage} label="Test Coverage" />

      {/* Metric rows */}
      <div className="space-y-2">
        <MetricRow
          label="Tests/Seif"
          value={formatDecimal(metrics.testsPerSeif)}
        />
        <MetricRow
          label="Machloket/Seif"
          value={formatDecimal(metrics.machloketPerSeif)}
        />
        <MetricRow
          label="Avg Review"
          value={formatMinutes(metrics.avgReviewMinutes)}
        />
        <MetricRow
          label="Checklist"
          value={formatPercentage(metrics.checklistCompletion)}
        />
      </div>

      {/* Separator */}
      <Separator />

      {/* Status counts */}
      <div className="space-y-1.5">
        <StatusCount
          icon={<Circle className="size-3 fill-current" />}
          count={metrics.statusCounts.approved}
          label="approved"
          color={STATUS_COLORS.approved}
        />
        <StatusCount
          icon={<CircleDot className="size-3" />}
          count={metrics.statusCounts.inReview}
          label="in review"
          color={STATUS_COLORS.inReview}
        />
        <StatusCount
          icon={<X className="size-3" />}
          count={metrics.statusCounts.rejected}
          label="rejected"
          color={STATUS_COLORS.rejected}
        />
      </div>
    </div>
  );
}
