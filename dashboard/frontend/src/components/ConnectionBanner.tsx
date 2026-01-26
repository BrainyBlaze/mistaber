/**
 * Dismissible connection status banner.
 *
 * Renders between the Header and the main content area when the engine
 * is disconnected (fetch error) or reports a degraded status.  The user
 * can dismiss the banner via an X button or retry the health check.
 */

import { useState } from "react"
import { WifiOff, AlertTriangle, RefreshCw, X } from "lucide-react"
import { useHealth } from "@/hooks/useEngine"
import { Button } from "@/components/ui/button"

export function ConnectionBanner() {
  const { data: health, isError, isRefetching, refetch } = useHealth()
  const [dismissed, setDismissed] = useState(false)

  const isDisconnected = isError
  const isDegraded = !isError && health?.status === "degraded"

  // Nothing to show when healthy or dismissed
  if ((!isDisconnected && !isDegraded) || dismissed) {
    return null
  }

  const colorClasses = isDisconnected
    ? "bg-status-error-soft border-status-error/20 text-status-error"
    : "bg-status-warning-soft border-status-warning/20 text-status-warning"

  const Icon = isDisconnected ? WifiOff : AlertTriangle

  const message = isDisconnected
    ? "Engine disconnected \u2014 start the backend with mistaber serve to enable validation features."
    : `Engine degraded: ${health?.error || "Some services unavailable"}`

  return (
    <div
      role="alert"
      className={`flex items-center gap-2 border-b px-4 py-2 text-sm ${colorClasses}`}
    >
      <Icon className="size-4 shrink-0" />
      <span className="flex-1">{message}</span>

      <Button
        variant="ghost"
        size="xs"
        onClick={() => refetch()}
        disabled={isRefetching}
        className="gap-1"
      >
        <RefreshCw
          className={`size-3 ${isRefetching ? "animate-spin" : ""}`}
        />
        Retry
      </Button>

      <Button
        variant="ghost"
        size="icon-xs"
        onClick={() => setDismissed(true)}
        aria-label="Dismiss"
      >
        <X className="size-3" />
      </Button>
    </div>
  )
}
