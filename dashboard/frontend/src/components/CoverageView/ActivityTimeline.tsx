import { cn } from "@/lib/utils";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";

// =============================================================================
// Types
// =============================================================================

export interface DailyActivity {
  date: string; // ISO date
  created: number;
  approved: number;
}

export interface ActivityTimelineData {
  daily: DailyActivity[]; // 30 days
  avgPerDay: number;
  peak: { count: number; date: string };
  currentStreak: number;
}

export interface ActivityTimelineProps {
  data?: ActivityTimelineData;
  className?: string;
}

// =============================================================================
// Constants
// =============================================================================

/**
 * Colors for the stacked bar chart.
 */
const COLORS = {
  created: "#3b82f6", // blue-500
  approved: "#22c55e", // green-500
} as const;

/**
 * Chart dimensions.
 */
const CHART_CONFIG = {
  height: 100,
  barGap: 2,
  minBarHeight: 2,
} as const;

/**
 * Default/placeholder data when no data is provided.
 */
const DEFAULT_DATA: ActivityTimelineData = {
  daily: [],
  avgPerDay: 0,
  peak: { count: 0, date: "" },
  currentStreak: 0,
};

// =============================================================================
// Helpers
// =============================================================================

/**
 * Format an ISO date string for display.
 */
function formatDate(isoDate: string): string {
  const date = new Date(isoDate);
  return date.toLocaleDateString("en-US", { month: "short", day: "numeric" });
}

/**
 * Format a date for the tooltip (more detailed).
 */
function formatDateFull(isoDate: string): string {
  const date = new Date(isoDate);
  return date.toLocaleDateString("en-US", {
    weekday: "short",
    month: "short",
    day: "numeric",
  });
}

/**
 * Calculate the maximum total activity for scaling bars.
 */
function getMaxActivity(daily: DailyActivity[]): number {
  if (daily.length === 0) return 1;
  const max = Math.max(...daily.map((d) => d.created + d.approved));
  return max || 1; // Avoid division by zero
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

interface StackedBarProps {
  day: DailyActivity;
  maxValue: number;
  barWidth: number;
  index: number;
}

function StackedBar({ day, maxValue, barWidth, index }: StackedBarProps) {
  const total = day.created + day.approved;
  const totalHeight =
    total > 0
      ? Math.max(
          (total / maxValue) * CHART_CONFIG.height,
          CHART_CONFIG.minBarHeight,
        )
      : CHART_CONFIG.minBarHeight;

  const createdHeight =
    total > 0
      ? (day.created / total) * totalHeight
      : CHART_CONFIG.minBarHeight / 2;
  const approvedHeight = total > 0 ? (day.approved / total) * totalHeight : 0;

  const x = index * (barWidth + CHART_CONFIG.barGap);
  const baseY = CHART_CONFIG.height;

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <g className="cursor-pointer">
          {/* Created (blue) - bottom portion */}
          <rect
            x={x}
            y={baseY - createdHeight}
            width={barWidth}
            height={createdHeight}
            fill={COLORS.created}
            className="transition-opacity hover:opacity-80"
            rx={1}
          />
          {/* Approved (green) - top portion */}
          {approvedHeight > 0 && (
            <rect
              x={x}
              y={baseY - createdHeight - approvedHeight}
              width={barWidth}
              height={approvedHeight}
              fill={COLORS.approved}
              className="transition-opacity hover:opacity-80"
              rx={1}
            />
          )}
        </g>
      </TooltipTrigger>
      <TooltipContent side="top" sideOffset={4}>
        <div className="text-center">
          <div className="font-medium">{formatDateFull(day.date)}</div>
          <div className="mt-1 space-y-0.5 text-left">
            <div className="flex items-center gap-1.5">
              <span
                className="inline-block size-2 rounded-sm"
                style={{ backgroundColor: COLORS.created }}
              />
              <span>Created: {day.created}</span>
            </div>
            <div className="flex items-center gap-1.5">
              <span
                className="inline-block size-2 rounded-sm"
                style={{ backgroundColor: COLORS.approved }}
              />
              <span>Approved: {day.approved}</span>
            </div>
          </div>
        </div>
      </TooltipContent>
    </Tooltip>
  );
}

interface BarChartProps {
  daily: DailyActivity[];
}

function BarChart({ daily }: BarChartProps) {
  const maxValue = getMaxActivity(daily);
  const barCount = daily.length || 30;

  // Calculate bar width based on available space
  // Total width = barCount * barWidth + (barCount - 1) * gap
  // We want the total to fit in ~280px (accounting for padding)
  const totalWidth = 280;
  const barWidth = Math.max(
    4,
    (totalWidth - (barCount - 1) * CHART_CONFIG.barGap) / barCount,
  );
  const svgWidth =
    barCount * (barWidth + CHART_CONFIG.barGap) - CHART_CONFIG.barGap;

  if (daily.length === 0) {
    return (
      <div className="flex h-[100px] items-center justify-center text-sm text-muted-foreground">
        No activity data
      </div>
    );
  }

  const firstDate = daily[0]?.date;
  const lastDate = daily[daily.length - 1]?.date;

  return (
    <div className="space-y-1">
      <svg
        width="100%"
        height={CHART_CONFIG.height}
        viewBox={`0 0 ${svgWidth} ${CHART_CONFIG.height}`}
        preserveAspectRatio="xMidYMax meet"
        className="overflow-visible"
      >
        {daily.map((day, index) => (
          <StackedBar
            key={day.date}
            day={day}
            maxValue={maxValue}
            barWidth={barWidth}
            index={index}
          />
        ))}
      </svg>

      {/* X-axis labels */}
      <div className="flex justify-between text-[10px] text-muted-foreground">
        <span>{firstDate ? formatDate(firstDate) : ""}</span>
        <span>{lastDate ? formatDate(lastDate) : ""}</span>
      </div>
    </div>
  );
}

function Legend() {
  return (
    <div className="flex items-center gap-4 text-xs">
      <div className="flex items-center gap-1.5">
        <span
          className="inline-block size-2.5 rounded-sm"
          style={{ backgroundColor: COLORS.created }}
        />
        <span className="text-muted-foreground">Created</span>
      </div>
      <div className="flex items-center gap-1.5">
        <span
          className="inline-block size-2.5 rounded-sm"
          style={{ backgroundColor: COLORS.approved }}
        />
        <span className="text-muted-foreground">Approved</span>
      </div>
    </div>
  );
}

interface StatRowProps {
  label: string;
  value: string;
}

function StatRow({ label, value }: StatRowProps) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-sm text-muted-foreground">{label}</span>
      <span className="text-[16px] font-medium tabular-nums">{value}</span>
    </div>
  );
}

// =============================================================================
// ActivityTimeline Component
// =============================================================================

export function ActivityTimeline({ data, className }: ActivityTimelineProps) {
  const timeline = data ?? DEFAULT_DATA;

  const avgDisplay = `${timeline.avgPerDay.toFixed(1)} / day`;
  const peakDisplay = timeline.peak.date
    ? `${timeline.peak.count} (${formatDate(timeline.peak.date)})`
    : "0";
  const streakDisplay = `${timeline.currentStreak} days`;

  return (
    <div className={cn("space-y-2 p-3", className)}>
      {/* Section header */}
      <SectionHeader>Activity</SectionHeader>

      {/* Stacked bar chart */}
      <BarChart daily={timeline.daily} />

      {/* Legend */}
      <Legend />

      {/* Stats */}
      <div className="space-y-1 pt-1">
        <StatRow label="Avg" value={avgDisplay} />
        <StatRow label="Peak" value={peakDisplay} />
        <StatRow label="Streak" value={streakDisplay} />
      </div>
    </div>
  );
}
