import {
  RefreshCw,
  Circle,
  AlertCircle,
  Upload,
  GitCommit,
  GitMerge,
  Trash2,
  Loader2,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import type { Phase } from "@/lib/graphql-operations";

// =============================================================================
// Types
// =============================================================================

export interface SessionActionProps {
  onSync: () => void;
  onPublish: () => void;
  onCommit: () => void;
  onMerge: () => void;
  onDelete: () => void;
  isSyncing?: boolean;
  isPublishing?: boolean;
  isCommitting?: boolean;
  isMerging?: boolean;
  isDeleting?: boolean;
}

export interface SessionHeaderProps {
  session: {
    seif: string;
    phase: Phase;
    createdAt: string;
  };
  syncStatus: "synced" | "syncing" | "error";
  lastUpdated?: Date;
  onRefresh: () => void;
  isRefreshing?: boolean;
  actions?: SessionActionProps;
}

// =============================================================================
// Helpers
// =============================================================================

/**
 * Convert Phase enum to human-readable label.
 */
const PHASE_LABELS: Record<Phase, string> = {
  CORPUS_PREP: "Corpus Prep",
  HLL_ENCODE: "HLL Encode",
  VALIDATE: "Validate",
  REVIEW: "Review",
  COMMIT: "Commit",
};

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
 * Format seconds as relative time.
 */
function formatSecondsAgo(seconds: number): string {
  if (seconds < 60) {
    return `${seconds}s ago`;
  }
  const minutes = Math.floor(seconds / 60);
  if (minutes < 60) {
    return `${minutes}m ago`;
  }
  const hours = Math.floor(minutes / 60);
  return `${hours}h ago`;
}

// =============================================================================
// Subcomponents
// =============================================================================

interface SyncIndicatorProps {
  status: "synced" | "syncing" | "error";
  lastUpdated?: Date;
}

function SyncIndicator({ status, lastUpdated }: SyncIndicatorProps) {
  const getStatusDisplay = () => {
    switch (status) {
      case "synced": {
        const secondsAgo = lastUpdated
          ? // eslint-disable-next-line react-hooks/purity -- Date.now() for display is harmless
            Math.floor((Date.now() - lastUpdated.getTime()) / 1000)
          : 0;
        return {
          icon: <Circle className="size-2 fill-green-500 text-green-500" />,
          text: `Updated ${formatSecondsAgo(secondsAgo)}`,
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
    <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
      {icon}
      <span>{text}</span>
    </div>
  );
}

/**
 * Small action button with icon, label, and loading state.
 */
function ActionButton({
  icon: Icon,
  label,
  onClick,
  isLoading,
  variant = "outline",
  className,
}: {
  icon: React.ComponentType<{ className?: string }>;
  label: string;
  onClick: () => void;
  isLoading?: boolean;
  variant?: "outline" | "destructive";
  className?: string;
}) {
  const anyLoading = isLoading;
  return (
    <Button
      variant={variant}
      size="sm"
      onClick={onClick}
      disabled={anyLoading}
      className={cn("h-7 gap-1.5 px-2.5 text-xs", className)}
    >
      {isLoading ? (
        <Loader2 className="size-3.5 animate-spin" />
      ) : (
        <Icon className="size-3.5" />
      )}
      {label}
    </Button>
  );
}

// =============================================================================
// SessionHeader Component
// =============================================================================

export function SessionHeader({
  session,
  syncStatus,
  lastUpdated,
  onRefresh,
  isRefreshing = false,
  actions,
}: SessionHeaderProps) {
  const createdAt = new Date(session.createdAt);
  const phaseLabel = PHASE_LABELS[session.phase];
  const duration = formatRelativeTime(createdAt);

  return (
    <div className="shrink-0 border-b">
      {/* Row 1: Seif reference + Phase + Sync status */}
      <div className="flex justify-between items-center p-4 pb-2">
        {/* Left side: Seif reference + Phase */}
        <div className="flex flex-col gap-0.5">
          <h1 className="text-[20px] font-mono font-semibold leading-tight">
            {session.seif}
          </h1>
          <span className="text-sm text-muted-foreground">{phaseLabel}</span>
        </div>

        {/* Right side: Duration + Sync indicator + Refresh button */}
        <div className="flex items-center gap-4">
          {/* Duration */}
          <span className="text-sm text-muted-foreground">
            Started: {duration}
          </span>

          {/* Sync indicator */}
          <SyncIndicator status={syncStatus} lastUpdated={lastUpdated} />

          {/* Refresh button */}
          <Button
            variant="ghost"
            size="icon-sm"
            onClick={onRefresh}
            disabled={isRefreshing}
            aria-label="Refresh session"
          >
            <RefreshCw
              className={cn("size-4", isRefreshing && "animate-spin")}
            />
          </Button>
        </div>
      </div>

      {/* Row 2: Action bar */}
      {actions && (
        <div className="flex items-center gap-2 px-4 pb-3">
          <ActionButton
            icon={RefreshCw}
            label="Sync"
            onClick={actions.onSync}
            isLoading={actions.isSyncing}
          />
          <ActionButton
            icon={Upload}
            label="Publish"
            onClick={actions.onPublish}
            isLoading={actions.isPublishing}
          />
          <ActionButton
            icon={GitCommit}
            label="Commit"
            onClick={actions.onCommit}
            isLoading={actions.isCommitting}
          />
          <ActionButton
            icon={GitMerge}
            label="Merge"
            onClick={actions.onMerge}
            isLoading={actions.isMerging}
          />
          <div className="ml-auto">
            <ActionButton
              icon={Trash2}
              label="Delete"
              onClick={actions.onDelete}
              isLoading={actions.isDeleting}
              variant="destructive"
            />
          </div>
        </div>
      )}
    </div>
  );
}
