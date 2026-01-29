/**
 * SessionsPanel - Shows active sessions with phase badges.
 *
 * Displays session list with encoding reference and current phase.
 */

import { Badge } from "@/components/ui/badge"
import { cn } from "@/lib/utils"
import { Play, Pause, CheckCircle } from "lucide-react"

type SessionPhase = "encoding" | "review" | "complete"

interface Session {
  id: string
  reference: string
  phase: SessionPhase
  isActive?: boolean
}

// Mock sessions data - will be replaced with API call
const MOCK_SESSIONS: Session[] = [
  { id: "1", reference: "YD 89:1", phase: "review", isActive: true },
  { id: "2", reference: "YD 87:3", phase: "encoding", isActive: false },
  { id: "3", reference: "YD 91:2", phase: "complete", isActive: false },
]

function getPhaseIcon(phase: SessionPhase) {
  switch (phase) {
    case "encoding":
      return <Pause className="size-3" />
    case "review":
      return <Play className="size-3" />
    case "complete":
      return <CheckCircle className="size-3" />
  }
}

function getPhaseVariant(phase: SessionPhase): "default" | "secondary" | "outline" {
  switch (phase) {
    case "review":
      return "default"
    case "encoding":
      return "secondary"
    case "complete":
      return "outline"
  }
}

interface SessionsPanelProps {
  onSessionSelect?: (sessionId: string) => void
  className?: string
}

export function SessionsPanel({ onSessionSelect, className }: SessionsPanelProps) {
  return (
    <div className={cn("py-1 px-2 space-y-1", className)}>
      {MOCK_SESSIONS.map((session) => (
        <button
          key={session.id}
          onClick={() => onSessionSelect?.(session.id)}
          className={cn(
            "flex items-center gap-2 w-full px-2 py-1.5 rounded-sm text-left",
            "hover:bg-accent",
            session.isActive && "bg-accent"
          )}
        >
          {getPhaseIcon(session.phase)}
          <span className="flex-1 text-xs truncate">{session.reference}</span>
          <Badge
            variant={getPhaseVariant(session.phase)}
            className="text-[10px] px-1.5 py-0"
          >
            {session.phase}
          </Badge>
        </button>
      ))}
    </div>
  )
}
