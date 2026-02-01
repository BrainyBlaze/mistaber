/**
 * SessionsPanel - Shows active sessions with phase badges.
 *
 * Displays session list with encoding reference and current phase.
 * Fetches sessions from API via useSessions hook.
 * Maps API status to display phase based on checklist completion.
 */

import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import { cn } from "@/lib/utils"
import { useSessions } from "@/hooks/useEngine"
import { Play, Pause, CheckCircle, XCircle, AlertCircle, RefreshCw } from "lucide-react"
import type { Session } from "@/lib/api"

type DisplayPhase = "encoding" | "review" | "complete" | "rejected"

/**
 * Derives the display phase from API session status and checklist state.
 *
 * Mapping logic:
 * - "in_progress" with all checklist items signed -> "review"
 * - "in_progress" with incomplete checklist -> "encoding"
 * - "approved" -> "complete"
 * - "rejected" -> "rejected"
 */
function getDisplayPhase(session: Session): DisplayPhase {
  if (session.status === "approved") {
    return "complete"
  }

  if (session.status === "rejected") {
    return "rejected"
  }

  // status is "in_progress" - check checklist completion
  const checklist = session.checklist ?? []
  const allSigned = checklist.length > 0 && checklist.every((item) => item.signed)

  return allSigned ? "review" : "encoding"
}

function getPhaseIcon(phase: DisplayPhase) {
  switch (phase) {
    case "encoding":
      return <Pause className="size-3" />
    case "review":
      return <Play className="size-3" />
    case "complete":
      return <CheckCircle className="size-3" />
    case "rejected":
      return <XCircle className="size-3" />
  }
}

function getPhaseVariant(
  phase: DisplayPhase
): "default" | "secondary" | "outline" | "destructive" {
  switch (phase) {
    case "review":
      return "default"
    case "encoding":
      return "secondary"
    case "complete":
      return "outline"
    case "rejected":
      return "destructive"
  }
}

interface SessionsPanelProps {
  activeSessionId?: string | null
  onSessionSelect?: (sessionId: string) => void
  className?: string
}

export function SessionsPanel({ activeSessionId, onSessionSelect, className }: SessionsPanelProps) {
  const { data: sessions, isLoading, isError, refetch } = useSessions()

  if (isLoading) {
    return (
      <div className={cn("py-1 px-2 space-y-1", className)}>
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
    )
  }

  if (isError) {
    return (
      <div className={cn("py-2 px-2", className)}>
        <div className="flex flex-col items-center gap-2 text-center py-2">
          <AlertCircle className="size-5 text-destructive" />
          <p className="text-xs text-muted-foreground">Failed to load sessions</p>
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
    )
  }

  const sessionList = sessions ?? []

  if (sessionList.length === 0) {
    return (
      <div className={cn("py-2 px-2", className)}>
        <p className="text-xs text-muted-foreground text-center py-2">
          No sessions available
        </p>
      </div>
    )
  }

  return (
    <div className={cn("py-1 px-2 space-y-1", className)}>
      {sessionList.map((session, index) => {
        const phase = getDisplayPhase(session)
        const isActive = session.id === activeSessionId

        return (
          <button
            key={session.id}
            onClick={() => onSessionSelect?.(session.id)}
            className={cn(
              "flex items-center gap-2 w-full px-2 py-1.5 rounded-sm text-left",
              "hover:bg-accent",
              isActive && "bg-accent"
            )}
          >
            {getPhaseIcon(phase)}
            <span className="flex-1 text-xs truncate">{session.reference}</span>
            <Badge
              variant={getPhaseVariant(phase)}
              className="text-[10px] px-1.5 py-0"
            >
              {phase}
            </Badge>
          </button>
        )
      })}
    </div>
  )
}
