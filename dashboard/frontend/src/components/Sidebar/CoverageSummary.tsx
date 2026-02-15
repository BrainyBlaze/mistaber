/**
 * CoverageSummary - Mini progress bars for coverage metrics.
 *
 * Shows Encoding, Tests, and Approval coverage at a glance.
 * Data comes from corpus-manifest.yaml via GraphQL.
 */

import { useMemo } from "react";
import { Progress } from "@/components/ui/progress";
import { Skeleton } from "@/components/ui/skeleton";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import { useCorpusCoverage, useSessions } from "@/hooks/useGraphQL";
import { useDashboardStore } from "@/stores/dashboardStore";

interface CoverageMetric {
  label: string;
  value: number;
}

function formatPercent(value: number): string {
  return `${Math.round(value)}%`;
}

interface CoverageSummaryProps {
  className?: string;
}

export function CoverageSummary({ className }: CoverageSummaryProps) {
  const { activeSessionId } = useDashboardStore();
  const { data: sessions } = useSessions();
  const worktreePath =
    sessions?.find((s) => s.id === activeSessionId)?.worktreePath ?? null;
  const {
    data: coverage,
    isLoading,
    isError,
    refetch,
  } = useCorpusCoverage(worktreePath);

  // Derive metrics from corpus coverage
  const metrics = useMemo((): CoverageMetric[] => {
    if (!coverage) {
      return [
        { label: "Encoding", value: 0 },
        { label: "Tests", value: 0 },
        { label: "Approval", value: 0 },
      ];
    }

    // Encoding progress
    const encodingPercent = coverage.progress.percentComplete;

    // Test pass rate from encoded seifim
    let testsPassed = 0;
    let testsTotal = 0;
    let approved = 0;
    for (const seif of coverage.encodedSeifim) {
      if (seif.testsPassed !== null && seif.testsTotal !== null) {
        testsPassed += seif.testsPassed;
        testsTotal += seif.testsTotal;
      }
      const status = seif.status.toLowerCase();
      if (status === "complete" || status === "approved") {
        approved++;
      }
    }
    const testPercent = testsTotal > 0 ? (testsPassed / testsTotal) * 100 : 0;

    // Approval rate
    const totalEncoded = coverage.encodedSeifim.length;
    const approvalPercent =
      totalEncoded > 0 ? (approved / totalEncoded) * 100 : 0;

    return [
      { label: "Encoding", value: encodingPercent },
      { label: "Tests", value: testPercent },
      { label: "Approval", value: approvalPercent },
    ];
  }, [coverage]);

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
    );
  }

  if (isError) {
    return (
      <div className={cn("py-2 px-3 space-y-2", className)}>
        <p className="text-xs text-destructive">Failed to load coverage</p>
        <Button variant="ghost" size="xs" onClick={() => refetch()}>
          Retry
        </Button>
      </div>
    );
  }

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
                metric.value >= 70 &&
                  metric.value < 90 &&
                  "text-yellow-600 dark:text-yellow-400",
                metric.value < 70 && "text-red-600 dark:text-red-400",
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
              metric.value >= 70 &&
                metric.value < 90 &&
                "[&>div]:bg-yellow-500",
              metric.value < 70 && "[&>div]:bg-red-500",
            )}
          />
        </div>
      ))}
    </div>
  );
}
