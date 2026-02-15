import {
  BarChart3,
  RefreshCw,
  FileJson,
  FileText,
  Download,
  Circle,
  AlertCircle,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip";
import { cn } from "@/lib/utils";

// =============================================================================
// Types
// =============================================================================

export interface CoverageStats {
  total: number;
  encoded: number;
  approved: number;
  inReview: number;
  inProgress: number;
  notStarted: number;
}

export interface CoverageHeaderProps {
  stats: CoverageStats;
  lastUpdated?: Date;
  onRefresh?: () => void;
  onExport?: (format: "json" | "pdf" | "yaml") => void;
  isRefreshing?: boolean;
}

// =============================================================================
// Constants
// =============================================================================

/**
 * Status colors as defined in the design spec.
 */
const STATUS_COLORS = {
  approved: "#22c55e", // green-500
  inReview: "#a855f7", // purple-500
  inProgress: "#f59e0b", // amber-500
  queued: "#3b82f6", // blue-500 (outline)
  notStarted: "#374151", // gray-700
} as const;

// =============================================================================
// Helpers
// =============================================================================

/**
 * Calculate the encoded percentage from stats.
 */
function calculatePercentage(stats: CoverageStats): number {
  if (stats.total === 0) return 0;
  return (stats.encoded / stats.total) * 100;
}

/**
 * Format a date as relative time (e.g., "2h ago", "3d ago").
 */
function formatRelativeTime(date: Date): string {
  const now = new Date();
  const diffMs = now.getTime() - date.getTime();
  const diffSeconds = Math.floor(diffMs / 1000);
  const diffMinutes = Math.floor(diffSeconds / 60);
  const diffHours = Math.floor(diffMinutes / 60);
  const diffDays = Math.floor(diffHours / 24);

  if (diffDays > 0) {
    return `${diffDays}d ago`;
  }
  if (diffHours > 0) {
    return `${diffHours}h ago`;
  }
  if (diffMinutes > 0) {
    return `${diffMinutes}m ago`;
  }
  return "just now";
}

/**
 * Get the gradient color for a given percentage position.
 * Gradient: red (0%) -> amber (50%) -> green (100%)
 */
function getProgressGradient(): string {
  return "linear-gradient(to right, #ef4444, #f59e0b 50%, #22c55e)";
}

// =============================================================================
// Subcomponents
// =============================================================================

interface StatBadgeProps {
  label: string;
  count: number;
  color: string;
  outline?: boolean;
}

function StatBadge({ label, count, color, outline = false }: StatBadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1.5 rounded-full px-2.5 py-0.5 text-xs font-medium",
        outline ? "border" : "",
      )}
      style={{
        backgroundColor: outline ? "transparent" : `${color}20`,
        borderColor: outline ? color : "transparent",
        color: color,
      }}
    >
      <span
        className="size-2 rounded-full"
        style={{ backgroundColor: color }}
      />
      {count} {label}
    </span>
  );
}

interface SyncIndicatorProps {
  status: "synced" | "syncing" | "error";
  lastUpdated?: Date;
  onRefresh?: () => void;
  isRefreshing?: boolean;
}

function SyncIndicator({
  status,
  lastUpdated,
  onRefresh,
  isRefreshing,
}: SyncIndicatorProps) {
  const getStatusDisplay = () => {
    switch (status) {
      case "synced": {
        const timeText = lastUpdated ? formatRelativeTime(lastUpdated) : "";
        return {
          icon: <Circle className="size-2 fill-green-500 text-green-500" />,
          text: timeText ? `Updated ${timeText}` : "Synced",
        };
      }
      case "syncing":
        return {
          icon: (
            <Circle className="size-2 fill-amber-500 text-amber-500 animate-pulse" />
          ),
          text: "Syncing...",
        };
      case "error":
        return {
          icon: <AlertCircle className="size-3 text-red-500" />,
          text: "Unable to sync",
        };
    }
  };

  const { icon, text } = getStatusDisplay();

  return (
    <div className="flex items-center gap-2">
      <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
        {icon}
        <span>{text}</span>
      </div>
      <Tooltip>
        <TooltipTrigger asChild>
          <Button
            variant="ghost"
            size="icon-xs"
            onClick={onRefresh}
            disabled={isRefreshing}
            aria-label="Refresh data"
          >
            <RefreshCw
              className={cn("size-3.5", isRefreshing && "animate-spin")}
            />
          </Button>
        </TooltipTrigger>
        <TooltipContent>Sync</TooltipContent>
      </Tooltip>
    </div>
  );
}

interface ProgressBarProps {
  percentage: number;
}

function ProgressBar({ percentage }: ProgressBarProps) {
  return (
    <div className="relative w-full h-2 bg-muted rounded-full overflow-hidden">
      <div
        className="absolute inset-y-0 left-0 rounded-full transition-all duration-300"
        style={{
          width: `${Math.min(100, Math.max(0, percentage))}%`,
          background: getProgressGradient(),
        }}
      />
    </div>
  );
}

interface ExportButtonsProps {
  onExport?: (format: "json" | "pdf" | "yaml") => void;
}

function ExportButtons({ onExport }: ExportButtonsProps) {
  const handleExport = (format: "json" | "pdf" | "yaml") => {
    onExport?.(format);
  };

  return (
    <div className="flex items-center gap-1">
      <Tooltip>
        <TooltipTrigger asChild>
          <Button
            variant="ghost"
            size="xs"
            onClick={() => handleExport("json")}
            aria-label="Export as JSON"
          >
            <FileJson className="size-3.5 mr-1" />
            JSON
          </Button>
        </TooltipTrigger>
        <TooltipContent>Export as JSON</TooltipContent>
      </Tooltip>
      <Tooltip>
        <TooltipTrigger asChild>
          <Button
            variant="ghost"
            size="xs"
            onClick={() => handleExport("pdf")}
            aria-label="Export as PDF"
          >
            <FileText className="size-3.5 mr-1" />
            PDF
          </Button>
        </TooltipTrigger>
        <TooltipContent>Export as PDF</TooltipContent>
      </Tooltip>
      <Tooltip>
        <TooltipTrigger asChild>
          <Button
            variant="ghost"
            size="xs"
            onClick={() => handleExport("yaml")}
            aria-label="Export as YAML"
          >
            <Download className="size-3.5 mr-1" />
            YAML
          </Button>
        </TooltipTrigger>
        <TooltipContent>Export as YAML</TooltipContent>
      </Tooltip>
    </div>
  );
}

// =============================================================================
// CoverageHeader Component
// =============================================================================

export function CoverageHeader({
  stats,
  lastUpdated,
  onRefresh,
  onExport,
  isRefreshing = false,
}: CoverageHeaderProps) {
  const percentage = calculatePercentage(stats);
  const syncStatus = isRefreshing ? "syncing" : "synced";

  return (
    <div className="border-b p-4 space-y-3">
      {/* Title row with percentage */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <BarChart3 className="size-5 text-muted-foreground" />
          <h1 className="text-[20px] font-semibold leading-tight">
            Yoreh Deah Coverage
          </h1>
        </div>
        <span className="text-[48px] font-bold tabular-nums leading-none">
          {Math.round(percentage)}%
        </span>
      </div>

      {/* Progress bar */}
      <ProgressBar percentage={percentage} />

      {/* Stats row and actions */}
      <div className="flex items-center justify-between flex-wrap gap-2">
        {/* Status badges */}
        <div className="flex items-center gap-2 flex-wrap">
          <span className="text-sm text-muted-foreground">
            {stats.encoded} seifim encoded
          </span>
          <span className="text-muted-foreground">·</span>
          <StatBadge
            label="approved"
            count={stats.approved}
            color={STATUS_COLORS.approved}
          />
          <span className="text-muted-foreground">·</span>
          <StatBadge
            label="in review"
            count={stats.inReview}
            color={STATUS_COLORS.inReview}
          />
          <span className="text-muted-foreground">·</span>
          <StatBadge
            label="in progress"
            count={stats.inProgress}
            color={STATUS_COLORS.inProgress}
          />
        </div>

        {/* Export buttons and sync indicator */}
        <div className="flex items-center gap-3">
          <ExportButtons onExport={onExport} />
          <div className="h-4 w-px bg-border" />
          <SyncIndicator
            status={syncStatus}
            lastUpdated={lastUpdated}
            onRefresh={onRefresh}
            isRefreshing={isRefreshing}
          />
        </div>
      </div>
    </div>
  );
}
