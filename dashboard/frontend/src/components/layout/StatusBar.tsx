/**
 * Persistent status bar displayed at the bottom of the application.
 *
 * Shows live engine status, atom count, current world context,
 * current reference, response time, and last save timestamp.
 * Polls engine health every 30s via the useHealth hook.
 */

import { useEffect, useState } from "react"
import { useHealth } from "@/hooks/useGraphQL"
import { useDashboardStore } from "@/stores/dashboardStore"
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip"

// =============================================================================
// Helpers
// =============================================================================

/**
 * Formats a timestamp into a human-readable relative time string.
 *
 * @param timestamp - Unix timestamp in milliseconds
 * @returns Relative time string (e.g., "just now", "5s ago", "3m ago", "2h ago")
 */
function formatTimeAgo(timestamp: number): string {
  const diffMs = Date.now() - timestamp
  const diffS = Math.floor(diffMs / 1000)

  if (diffS < 5) return "just now"
  if (diffS < 60) return `${diffS}s ago`

  const diffM = Math.floor(diffS / 60)
  if (diffM < 60) return `${diffM}m ago`

  const diffH = Math.floor(diffM / 60)
  return `${diffH}h ago`
}

/**
 * Formats an absolute timestamp for display in a tooltip.
 *
 * @param timestamp - Unix timestamp in milliseconds
 * @returns Locale-formatted date/time string
 */
function formatAbsoluteTime(timestamp: number): string {
  return new Date(timestamp).toLocaleString()
}

/**
 * Visual separator between status bar items.
 * Uses a thin pipe character with muted styling.
 */
function StatusSeparator() {
  return (
    <span className="mx-2 text-muted-foreground/30 select-none">│</span>
  )
}

// =============================================================================
// Sub-components
// =============================================================================

/**
 * Engine connection status indicator with colored dot.
 */
function EngineStatusIndicator({
  status,
  tooltipContent,
}: {
  status: "ok" | "degraded" | "error" | "disconnected"
  tooltipContent: string
}) {
  const dotColor =
    status === "ok"
      ? "bg-status-success"
      : status === "degraded"
        ? "bg-status-warning"
        : "bg-status-error"

  const label =
    status === "ok"
      ? "Connected"
      : status === "degraded"
        ? "Degraded"
        : "Disconnected"

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <span className="inline-flex items-center gap-1.5">
          <span className="relative flex size-2" aria-hidden="true">
            {status === "ok" && (
              <span className="absolute inline-flex h-full w-full animate-ping rounded-full bg-status-success opacity-40" />
            )}
            <span className={`relative inline-flex size-2 rounded-full ${dotColor}`} />
          </span>
          <span className="font-medium">Engine: {label}</span>
        </span>
      </TooltipTrigger>
      <TooltipContent side="top">{tooltipContent}</TooltipContent>
    </Tooltip>
  )
}

/**
 * Atom count display with tooltip explanation.
 */
function AtomCount({ count }: { count: number }) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <span>{count.toLocaleString()} atoms</span>
      </TooltipTrigger>
      <TooltipContent side="top">
        Total atoms loaded in the ASP model
      </TooltipContent>
    </Tooltip>
  )
}

/**
 * Current world context indicator.
 */
function WorldIndicator({ world }: { world: string }) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <span>{world}</span>
      </TooltipTrigger>
      <TooltipContent side="top">
        Current world context for queries
      </TooltipContent>
    </Tooltip>
  )
}

/**
 * Current encoding reference indicator.
 */
function ReferenceIndicator({ reference }: { reference: string }) {
  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <span>{reference}</span>
      </TooltipTrigger>
      <TooltipContent side="top">Current encoding reference</TooltipContent>
    </Tooltip>
  )
}

/**
 * Response time indicator showing time since last successful health poll.
 */
function ResponseTime({ dataUpdatedAt }: { dataUpdatedAt: number }) {
  const [elapsed, setElapsed] = useState<number>(0)

  useEffect(() => {
    if (!dataUpdatedAt) return

    // Compute immediately
    setElapsed(Date.now() - dataUpdatedAt)

    // Update every second for live display
    const interval = setInterval(() => {
      setElapsed(Date.now() - dataUpdatedAt)
    }, 1000)

    return () => clearInterval(interval)
  }, [dataUpdatedAt])

  const formatted =
    elapsed < 1000
      ? `${elapsed}ms`
      : `${(elapsed / 1000).toFixed(1)}s`

  return <span>{formatted}</span>
}

/**
 * Last saved indicator showing relative and absolute timestamps.
 */
function LastSaved({ timestamp }: { timestamp: number }) {
  const [, setTick] = useState(0)

  // Re-render every 5 seconds to keep relative time fresh
  useEffect(() => {
    const interval = setInterval(() => {
      setTick((t) => t + 1)
    }, 5000)

    return () => clearInterval(interval)
  }, [])

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <span>Saved {formatTimeAgo(timestamp)}</span>
      </TooltipTrigger>
      <TooltipContent side="top">
        {formatAbsoluteTime(timestamp)}
      </TooltipContent>
    </Tooltip>
  )
}

// =============================================================================
// Main Component
// =============================================================================

export function StatusBar() {
  const { data: health, dataUpdatedAt, isError } = useHealth()
  const currentWorld = useDashboardStore((state) => state.currentWorld)
  const currentReference = useDashboardStore((state) => state.currentReference)
  const lastSavedAt = useDashboardStore((state) => state.lastSavedAt)

  // Determine engine status: if query errored or no data, treat as disconnected
  const engineStatus: "ok" | "degraded" | "error" | "disconnected" = isError
    ? "disconnected"
    : health
      ? health.status === "ok"
        ? "ok"
        : health.status === "degraded"
          ? "degraded"
          : "error"
      : "disconnected"

  // Tooltip content for engine status
  const engineTooltip = isError
    ? "Unable to reach engine"
    : health
      ? health.error
        ? `Error: ${health.error}`
        : health.ontology_path
          ? `Ontology: ${health.ontology_path}`
          : `Service: ${health.service}`
      : "Connecting..."

  return (
    <div
      className="h-7 border-t bg-muted/20 flex items-center px-3 text-[11px] font-mono text-muted-foreground select-none cursor-default shrink-0"
      role="status"
      aria-label="Application status"
    >
      {/* Left-aligned group */}
      <div className="flex items-center min-w-0">
        <EngineStatusIndicator
          status={engineStatus}
          tooltipContent={engineTooltip}
        />

        {health?.atom_count != null && (
          <>
            <StatusSeparator />
            <AtomCount count={health.atom_count} />
          </>
        )}

        <StatusSeparator />
        <WorldIndicator world={currentWorld} />

        <StatusSeparator />
        <ReferenceIndicator reference={currentReference} />
      </div>

      {/* Spacer */}
      <div className="flex-1" />

      {/* Right-aligned group */}
      <div className="flex items-center">
        {dataUpdatedAt > 0 && (
          <ResponseTime dataUpdatedAt={dataUpdatedAt} />
        )}

        {lastSavedAt != null && (
          <>
            <StatusSeparator />
            <LastSaved timestamp={lastSavedAt} />
          </>
        )}
      </div>
    </div>
  )
}
