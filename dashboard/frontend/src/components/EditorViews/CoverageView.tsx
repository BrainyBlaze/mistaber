import { useCoverage } from '@/hooks/useGraphQL'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Progress } from '@/components/ui/progress'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Skeleton } from '@/components/ui/skeleton'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import {
  RefreshCw,
  CheckCircle,
  AlertTriangle,
  XCircle,
  BarChart3,
  Code,
  Layers,
  Plug,
} from 'lucide-react'

function getStatusIcon(value: number) {
  if (value >= 80) return <CheckCircle className="size-5 text-green-500" />
  if (value >= 50) return <AlertTriangle className="size-5 text-yellow-500" />
  return <XCircle className="size-5 text-red-500" />
}

function getStatusColor(value: number): string {
  if (value >= 80) return 'text-green-500'
  if (value >= 50) return 'text-yellow-500'
  return 'text-red-500'
}

function getProgressColor(value: number): string {
  if (value >= 80) return 'bg-green-500'
  if (value >= 50) return 'bg-yellow-500'
  return 'bg-red-500'
}

interface MetricCardProps {
  title: string
  description: string
  icon: typeof Code
  percentage: number
  covered: number
  total: number
  uncoveredItems: string[]
}

function MetricCard({
  title,
  description,
  icon: Icon,
  percentage,
  covered,
  total,
  uncoveredItems,
}: MetricCardProps) {
  return (
    <Card>
      <CardHeader className="pb-2">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Icon className="size-4 text-muted-foreground" />
            <CardTitle className="text-base">{title}</CardTitle>
          </div>
          {getStatusIcon(percentage)}
        </div>
        <CardDescription>{description}</CardDescription>
      </CardHeader>
      <CardContent>
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className={`text-3xl font-bold ${getStatusColor(percentage)}`}>
              {percentage.toFixed(1)}%
            </span>
            <span className="text-sm text-muted-foreground">
              {covered} / {total}
            </span>
          </div>
          <Progress value={percentage} className={getProgressColor(percentage)} />

          {uncoveredItems.length > 0 && (
            <div className="mt-3 pt-3 border-t">
              <p className="text-xs text-muted-foreground mb-2">
                Uncovered ({uncoveredItems.length}):
              </p>
              <div className="flex flex-wrap gap-1">
                {uncoveredItems.slice(0, 5).map((item) => (
                  <Badge key={item} variant="outline" className="text-xs font-mono">
                    {item}
                  </Badge>
                ))}
                {uncoveredItems.length > 5 && (
                  <Badge variant="secondary" className="text-xs">
                    +{uncoveredItems.length - 5} more
                  </Badge>
                )}
              </div>
            </div>
          )}
        </div>
      </CardContent>
    </Card>
  )
}

export function CoverageView() {
  const { data: coverage, isLoading, isError, refetch } = useCoverage()

  if (isLoading) {
    return (
      <div className="h-full p-6 space-y-4">
        <div className="flex items-center justify-between">
          <Skeleton className="h-8 w-48" />
          <Skeleton className="h-9 w-24" />
        </div>
        <div className="grid gap-4 md:grid-cols-3">
          {[1, 2, 3].map((i) => (
            <Skeleton key={i} className="h-48" />
          ))}
        </div>
      </div>
    )
  }

  if (isError) {
    return (
      <div className="h-full flex items-center justify-center">
        <div className="text-center space-y-4">
          <p className="text-destructive">Failed to load coverage data</p>
          <Button variant="outline" onClick={() => refetch()}>
            <RefreshCw className="size-4 mr-2" />
            Retry
          </Button>
        </div>
      </div>
    )
  }

  if (!coverage) {
    return (
      <div className="h-full flex items-center justify-center text-muted-foreground">
        <div className="text-center">
          <BarChart3 className="size-12 mx-auto mb-2 opacity-50" />
          <p>No coverage data available</p>
        </div>
      </div>
    )
  }

  return (
    <div className="h-full flex flex-col">
      <div className="p-4 border-b flex items-center justify-between">
        <div>
          <h2 className="text-lg font-semibold">Coverage Dashboard</h2>
          <p className="text-sm text-muted-foreground">
            Code, feature, and API coverage metrics
          </p>
        </div>
        <Button variant="outline" size="sm" onClick={() => refetch()}>
          <RefreshCw className="size-4 mr-2" />
          Refresh
        </Button>
      </div>

      <ScrollArea className="flex-1 p-4">
        <div className="space-y-6">
          {/* Aggregate score */}
          <Card className="bg-muted/30">
            <CardContent className="pt-6">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-muted-foreground">Aggregate Coverage</p>
                  <p className={`text-4xl font-bold ${getStatusColor(coverage.aggregate)}`}>
                    {coverage.aggregate.toFixed(1)}%
                  </p>
                </div>
                <div className="size-20 relative">
                  <svg className="size-20 -rotate-90" viewBox="0 0 100 100">
                    <circle
                      cx="50"
                      cy="50"
                      r="45"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="10"
                      className="text-muted"
                    />
                    <circle
                      cx="50"
                      cy="50"
                      r="45"
                      fill="none"
                      stroke="currentColor"
                      strokeWidth="10"
                      strokeDasharray={`${(coverage.aggregate / 100) * 283} 283`}
                      strokeLinecap="round"
                      className={getStatusColor(coverage.aggregate)}
                    />
                  </svg>
                  <span className="absolute inset-0 flex items-center justify-center text-sm font-medium">
                    {Math.round(coverage.aggregate)}%
                  </span>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Individual metrics */}
          <div className="grid gap-4 md:grid-cols-3">
            <MetricCard
              title="Code Coverage"
              description="Lines and branches covered by tests"
              icon={Code}
              percentage={coverage.code.percentage}
              covered={coverage.code.covered}
              total={coverage.code.total}
              uncoveredItems={coverage.code.uncoveredItems}
            />
            <MetricCard
              title="Feature Coverage"
              description="Features validated by test cases"
              icon={Layers}
              percentage={coverage.feature.percentage}
              covered={coverage.feature.covered}
              total={coverage.feature.total}
              uncoveredItems={coverage.feature.uncoveredItems}
            />
            <MetricCard
              title="API Coverage"
              description="API endpoints with integration tests"
              icon={Plug}
              percentage={coverage.api.percentage}
              covered={coverage.api.covered}
              total={coverage.api.total}
              uncoveredItems={coverage.api.uncoveredItems}
            />
          </div>

          {/* Summary */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center gap-2 text-base">
                <BarChart3 className="size-4" />
                Coverage Summary
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                {[
                  { label: 'Code', value: coverage.code.percentage },
                  { label: 'Feature', value: coverage.feature.percentage },
                  { label: 'API', value: coverage.api.percentage },
                ].map(({ label, value }) => (
                  <div key={label} className="flex items-center gap-3">
                    <span className="w-16 text-sm text-muted-foreground">{label}</span>
                    <div className="flex-1 h-2 bg-muted rounded-full overflow-hidden">
                      <div
                        className={`h-full transition-all ${getProgressColor(value)}`}
                        style={{ width: `${value}%` }}
                      />
                    </div>
                    <span className={`w-14 text-right text-sm font-medium ${getStatusColor(value)}`}>
                      {value.toFixed(1)}%
                    </span>
                  </div>
                ))}
              </div>
            </CardContent>
          </Card>
        </div>
      </ScrollArea>
    </div>
  )
}
