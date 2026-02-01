/**
 * CoverageSummary - Mini progress bars for coverage metrics.
 *
 * Shows Encoding, Tests, and Approval coverage at a glance.
 * Data is fetched from the coverage API endpoints.
 */

import { Progress } from "@/components/ui/progress"
import { Skeleton } from "@/components/ui/skeleton"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"
import { useQualityMetrics, useCoverageProgress } from "@/hooks/useEngine"

interface CoverageMetric {
  label: string
  value: number
}

function formatPercent(value: number): string {
  return `${Math.round(value)}%`
}

function calculateApprovalRate(
  approved: number,
  inProgress: number,
  rejected: number
): number {
  const total = approved + inProgress + rejected
  if (total === 0) return 0
  return (approved / total) * 100
}

interface CoverageSummaryProps {
  className?: string
}

export function CoverageSummary({ className }: CoverageSummaryProps) {
  const qualityMetrics = useQualityMetrics()
  const coverageProgress = useCoverageProgress()

  const isLoading = qualityMetrics.isLoading || coverageProgress.isLoading
  const isError = qualityMetrics.isError || coverageProgress.isError

  const handleRetry = () => {
    qualityMetrics.refetch()
    coverageProgress.refetch()
  }

  if (isLoading) {
    return (
      <div className={cn("py-2 px-3 space-y-2", className)}>
        {[1, 2, 3].map((i) => (
          <div key={i} className="space-y-1" data-testid="coverage-skeleton">
            <div className="flex items-center justify-between">
              <Skeleton className="h-3 w-16" />
              <Skeleton className="h-3 w-8" />
            </div>
            <Skeleton className="h-1.5 w-full" />
          </div>
        ))}
      </div>
    )
  }

  if (isError) {
    return (
      <div className={cn("py-2 px-3 space-y-2", className)}>
        <p className="text-xs text-destructive">Failed to load coverage</p>
        <Button variant="ghost" size="xs" onClick={handleRetry}>
          Retry
        </Button>
      </div>
    )
  }

  const metrics: CoverageMetric[] = [
    {
      label: "Encoding",
      value: coverageProgress.data?.percent_complete ?? 0,
    },
    {
      label: "Tests",
      value: qualityMetrics.data?.test_coverage_percent ?? 0,
    },
    {
      label: "Approval",
      value: calculateApprovalRate(
        qualityMetrics.data?.total_approved ?? 0,
        qualityMetrics.data?.total_in_progress ?? 0,
        qualityMetrics.data?.total_rejected ?? 0
      ),
    },
  ]

  return (
    <div className={cn("py-2 px-3 space-y-2", className)}>
      {metrics.map((metric) => (
        <div key={metric.label} className="space-y-1">
          <div className="flex items-center justify-between text-xs">
            <span className="text-muted-foreground">{metric.label}:</span>
            <span
              className={cn(
                "tabular-nums font-medium",
                metric.value >= 90 && "text-green-600 dark:text-green-400",
                metric.value >= 70 && metric.value < 90 && "text-yellow-600 dark:text-yellow-400",
                metric.value < 70 && "text-red-600 dark:text-red-400"
              )}
            >
              {formatPercent(metric.value)}
            </span>
          </div>
          <Progress
            value={metric.value}
            className={cn(
              "h-1.5",
              metric.value >= 90 && "[&>div]:bg-green-500",
              metric.value >= 70 && metric.value < 90 && "[&>div]:bg-yellow-500",
              metric.value < 70 && "[&>div]:bg-red-500"
            )}
          />
        </div>
      ))}
    </div>
  )
}
