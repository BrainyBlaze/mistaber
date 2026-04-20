/**
 * SessionsPanel - Sidebar panel showing session list with create button.
 *
 * Displays session list with name, phase, and status indicators.
 * Sessions have their own git worktree, terminal, and Claude Code agent.
 * Uses GraphQL via useSessions hook.
 * Clicking a session opens it in the editor area.
 */

import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { ScrollArea } from "@/components/ui/scroll-area";
import { cn } from "@/lib/utils";
import {
  useSessions,
  useCreateSession,
  useHardDeleteSession,
} from "@/hooks/useGraphQL";
import type { GqlSession, Phase } from "@/lib/graphql-operations";
import {
  Play,
  Pause,
  CheckCircle,
  Clock,
  RefreshCw,
  AlertCircle,
  AlertTriangle,
  Plus,
  FileText,
  Terminal,
  GitBranch,
  Loader2,
  Trash2,
} from "lucide-react";

const PHASE_CONFIG: Record<
  Phase,
  { icon: typeof Play; color: string; label: string }
> = {
  CORPUS_PREP: { icon: Clock, color: "text-slate-400", label: "Prep" },
  HLL_ENCODE: { icon: Play, color: "text-yellow-500", label: "Encode" },
  VALIDATE: { icon: Play, color: "text-blue-500", label: "Validate" },
  REVIEW: { icon: Pause, color: "text-purple-500", label: "Review" },
  COMMIT: { icon: CheckCircle, color: "text-green-500", label: "Done" },
};

function getPhaseVariant(
  phase: Phase,
): "default" | "secondary" | "outline" | "destructive" {
  switch (phase) {
    case "COMMIT":
      return "outline";
    case "REVIEW":
      return "default";
    case "VALIDATE":
      return "secondary";
    default:
      return "secondary";
  }
}

type Health = GqlSession["health"];

const HEALTH_CONFIG: Record<
  Health,
  { bg: string; label: string; tone: "ok" | "warn" | "bad" | "neutral" }
> = {
  HEALTHY: { bg: "bg-green-500", label: "healthy", tone: "ok" },
  STALE: { bg: "bg-yellow-500", label: "stale", tone: "warn" },
  MISSING_WORKTREE: {
    bg: "bg-yellow-600",
    label: "no worktree",
    tone: "warn",
  },
  MISSING_BRANCH: { bg: "bg-yellow-600", label: "no branch", tone: "warn" },
  UNRECOVERABLE: { bg: "bg-red-600", label: "unrecoverable", tone: "bad" },
  DELETED: { bg: "bg-gray-500", label: "deleted", tone: "neutral" },
};

function HealthBadge({
  health,
  detail,
}: {
  health: Health;
  detail?: string | null;
}) {
  const cfg = HEALTH_CONFIG[health] ?? HEALTH_CONFIG.HEALTHY;
  return (
    <span
      className={cn(
        "inline-block rounded px-1.5 py-0 text-[10px] font-medium text-white",
        cfg.bg,
      )}
      title={detail ?? cfg.label}
    >
      {cfg.label}
    </span>
  );
}

interface SessionsPanelProps {
  activeSessionId?: string | null;
  onSessionSelect?: (session: GqlSession) => void;
  className?: string;
}

export function SessionsPanel({
  activeSessionId,
  onSessionSelect,
  className,
}: SessionsPanelProps) {
  const { data: sessions, isLoading, isError, refetch } = useSessions();
  const createSession = useCreateSession();
  const hardDeleteSession = useHardDeleteSession();

  const handleCreateSession = () => {
    const name = prompt("Enter session name:");
    if (name && name.trim()) {
      createSession.mutate(name.trim());
    }
  };

  const handleHardDelete = (session: GqlSession) => {
    const confirmed = window.confirm(
      `Permanently delete session "${session.name}"?\n\n` +
        "This removes the row from the database and cannot be undone. " +
        "Only unrecoverable or already-deleted sessions can be hard-deleted.",
    );
    if (confirmed) {
      hardDeleteSession.mutate(session.id);
    }
  };

  return (
    <div className={cn("h-full flex flex-col", className)}>
      {/* Header with title and create button */}
      <div className="p-3 border-b flex items-center justify-between">
        <h3 className="text-sm font-semibold">Sessions</h3>
        <Button
          variant="ghost"
          size="icon-xs"
          onClick={handleCreateSession}
          disabled={createSession.isPending}
          title="Create new session"
        >
          <Plus className="size-4" />
        </Button>
      </div>

      {/* Session list */}
      <ScrollArea className="flex-1">
        {isLoading ? (
          <div className="py-2 px-3 space-y-1">
            {[1, 2, 3].map((i) => (
              <div
                key={i}
                data-testid="session-skeleton"
                className="flex items-center gap-2 px-2 py-1.5"
              >
                <Skeleton className="size-3 rounded" />
                <Skeleton className="h-4 flex-1" />
                <Skeleton className="h-4 w-12 rounded-full" />
              </div>
            ))}
          </div>
        ) : isError ? (
          <div className="py-4 px-3">
            <div className="flex flex-col items-center gap-2 text-center">
              <AlertCircle className="size-5 text-destructive" />
              <p className="text-xs text-muted-foreground">
                Failed to load sessions
              </p>
              <Button
                variant="outline"
                size="sm"
                onClick={() => refetch()}
                className="h-7 text-xs gap-1"
              >
                <RefreshCw className="size-3" />
                Retry
              </Button>
            </div>
          </div>
        ) : !sessions || sessions.length === 0 ? (
          <div className="py-8 px-3">
            <div className="flex flex-col items-center gap-2 text-center text-muted-foreground">
              <FileText className="size-8 opacity-50" />
              <p className="text-xs">No sessions available</p>
              <p className="text-xs">Click + to create one</p>
            </div>
          </div>
        ) : (
          <div className="py-1 px-2 space-y-0.5">
            {sessions.map((session) => {
              const phaseConfig = PHASE_CONFIG[session.phase];
              const PhaseIcon = phaseConfig.icon;
              const isActive = session.id === activeSessionId;
              const hasError = session.status === "ERROR";
              const isInitializing = session.status === "INITIALIZING";

              const isUnrecoverable = session.health === "UNRECOVERABLE";

              return (
                <div
                  key={session.id}
                  role="button"
                  tabIndex={isUnrecoverable ? -1 : 0}
                  onClick={
                    isUnrecoverable
                      ? undefined
                      : () => onSessionSelect?.(session)
                  }
                  onKeyDown={
                    isUnrecoverable
                      ? undefined
                      : (e) => {
                          if (e.key === "Enter" || e.key === " ") {
                            e.preventDefault();
                            onSessionSelect?.(session);
                          }
                        }
                  }
                  className={cn(
                    "flex flex-col gap-1 w-full px-2 py-2 rounded-sm text-left",
                    "hover:bg-accent transition-colors",
                    isActive && "bg-accent",
                    hasError && "border-l-2 border-red-500",
                    isUnrecoverable && "opacity-60 cursor-not-allowed",
                    !isUnrecoverable && "cursor-pointer",
                  )}
                >
                  {/* Top row: name, health, phase badge, and unrecoverable-only delete */}
                  <div className="flex items-center gap-2 w-full">
                    {isInitializing ? (
                      <Loader2 className="size-3.5 shrink-0 text-yellow-500 animate-spin" />
                    ) : (
                      <PhaseIcon
                        className={cn("size-3.5 shrink-0", phaseConfig.color)}
                      />
                    )}
                    <span className="flex-1 text-xs truncate font-medium">
                      {session.name}
                    </span>
                    <HealthBadge
                      health={session.health}
                      detail={session.healthDetail}
                    />
                    <Badge
                      variant={
                        hasError
                          ? "destructive"
                          : getPhaseVariant(session.phase)
                      }
                      className="text-[10px] px-1.5 py-0"
                    >
                      {hasError ? "Error" : phaseConfig.label}
                    </Badge>
                    {isUnrecoverable && (
                      <button
                        type="button"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleHardDelete(session);
                        }}
                        disabled={hardDeleteSession.isPending}
                        className="pointer-events-auto cursor-pointer rounded p-0.5 text-red-600 hover:bg-red-100 dark:hover:bg-red-900/30 disabled:opacity-50"
                        title="Permanently delete from database"
                      >
                        <Trash2 className="size-3.5" />
                      </button>
                    )}
                  </div>

                  {/* Bottom row: status indicators */}
                  <div className="flex items-center gap-2 pl-5 text-[10px] text-muted-foreground">
                    {session.branchName && (
                      <span
                        className="flex items-center gap-0.5"
                        title={session.branchName}
                      >
                        <GitBranch className="size-2.5" />
                        <span className="truncate max-w-16">
                          {session.branchName.replace("session/", "")}
                        </span>
                      </span>
                    )}
                    {session.terminalActive && (
                      <span
                        className="flex items-center gap-0.5 text-green-500"
                        title="Terminal active"
                      >
                        <Terminal className="size-2.5" />
                      </span>
                    )}
                    {session.errorMessage && (
                      <span
                        className="flex items-center gap-0.5 text-red-500"
                        title={session.errorMessage}
                      >
                        <AlertCircle className="size-2.5" />
                      </span>
                    )}
                    {session.health === "MISSING_WORKTREE" && (
                      <span
                        className="flex items-center gap-0.5 text-blue-500 cursor-pointer"
                        onClick={(e) => {
                          e.stopPropagation();
                          // Placeholder — a later task will wire this to the
                          // syncSession mutation. For now, selecting the
                          // session lands the user where they can click the
                          // existing sync button.
                          onSessionSelect?.(session);
                        }}
                        title="Restore from remote"
                      >
                        <AlertTriangle className="size-2.5" />
                        <span>Restore</span>
                      </span>
                    )}
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </ScrollArea>

      {/* Footer stats */}
      {sessions && sessions.length > 0 && (
        <div className="p-2 border-t text-xs text-muted-foreground text-center">
          {sessions.length} session{sessions.length !== 1 ? "s" : ""}
        </div>
      )}
    </div>
  );
}
