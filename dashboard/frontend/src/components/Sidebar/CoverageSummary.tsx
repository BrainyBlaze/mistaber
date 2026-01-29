/**
 * CoverageSummary - Mini progress bars for coverage metrics.
 *
 * Shows Code, Feature, and API coverage at a glance.
 */

import { Progress } from "@/components/ui/progress"
import { cn } from "@/lib/utils"

interface CoverageMetric {
  label: string
  value: number
  color?: string
}

// Mock coverage data - will be replaced with API call
const MOCK_COVERAGE: CoverageMetric[] = [
  { label: "Code", value: 98 },
  { label: "Feature", value: 85 },
  { label: "API", value: 100 },
]

function formatPercent(value: number): string {
  return `${value}%`
}

interface CoverageSummaryProps {
  className?: string
}

export function CoverageSummary({ className }: CoverageSummaryProps) {
  return (
    <div className={cn("py-2 px-3 space-y-2", className)}>
      {MOCK_COVERAGE.map((metric) => (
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
