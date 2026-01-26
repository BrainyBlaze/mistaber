/**
 * Coverage View - Big-picture view of encoding progress.
 *
 * Provides:
 * - Overall progress (percentage, siman/seif counts)
 * - Section breakdown with progress bars
 * - Siman heatmap visualization
 * - Quality metrics dashboard
 * - Activity timeline
 */

import { useState, useMemo } from "react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Progress } from "@/components/ui/progress"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  Tooltip,
  TooltipContent,
  TooltipProvider,
  TooltipTrigger,
} from "@/components/ui/tooltip"
import {
  useCoverageProgress,
  useCoverageSections,
  useHeatmapData,
  useQualityMetrics,
  useSimanDetails,
  useActivityTimeline,
} from "@/hooks/useEngine"
import { useDashboardStore } from "@/stores/dashboardStore"
import { downloadJson } from "@/lib/download"
import { exportCoveragePDF } from "@/lib/pdf-export"
import { exportAsYAML } from "@/lib/yaml-export"
import type { HeatmapSiman, SeifStatus } from "@/lib/api"

// Status colors for heatmap
const STATUS_COLORS: Record<string, string> = {
  approved: "bg-status-success",
  in_review: "bg-status-warning",
  in_progress: "bg-status-info",
  queued: "bg-status-neutral",
  not_started: "bg-muted",
}

const STATUS_LABELS: Record<string, string> = {
  approved: "Approved",
  in_review: "In Review",
  in_progress: "In Progress",
  queued: "Queued",
  not_started: "Not Started",
}

export function CoverageView() {
  const { setCurrentReference } = useDashboardStore()
  const [selectedSection, setSelectedSection] = useState<string | undefined>()
  const [selectedSiman, setSelectedSiman] = useState<number | null>(null)

  // Fetch coverage data
  const { data: progress } = useCoverageProgress()
  const { data: sections, isLoading: sectionsLoading } = useCoverageSections()
  const { data: heatmap, isLoading: heatmapLoading } = useHeatmapData(selectedSection)
  const { data: metrics, isLoading: metricsLoading } = useQualityMetrics()
  const { data: simanDetails, isLoading: simanLoading } = useSimanDetails(selectedSiman)
  const { data: timeline, isLoading: timelineLoading } = useActivityTimeline(30)

  // Calculate heatmap dimensions
  const heatmapRows = useMemo(() => {
    if (!heatmap) return []

    // Group simanim into rows of ~10
    const rows: HeatmapSiman[][] = []
    let currentRow: HeatmapSiman[] = []

    for (const siman of heatmap) {
      currentRow.push(siman)
      if (currentRow.length >= 10) {
        rows.push(currentRow)
        currentRow = []
      }
    }
    if (currentRow.length > 0) {
      rows.push(currentRow)
    }

    return rows
  }, [heatmap])

  // Handle seif click to navigate
  const handleSeifClick = (seif: SeifStatus) => {
    if (seif.reference) {
      setCurrentReference(seif.reference)
    }
  }

  const handleExportCoverage = () => {
    const exportData = {
      export_type: "coverage",
      export_version: "1.0",
      exported_at: new Date().toISOString(),
      progress: progress ?? null,
      sections: sections ?? [],
      metrics: metrics ?? null,
      heatmap: heatmap ?? [],
      timeline: timeline ?? [],
    }
    const timestamp = new Date().toISOString().slice(0, 10)
    downloadJson(exportData, `coverage_${timestamp}.json`)
  }

  return (
    <div className="space-y-4 h-full">
      {/* Overall Progress Banner */}
      <Card className="shadow-none bg-muted/30 border-transparent">
        <CardContent className="pt-4">
          <div className="flex items-center justify-between mb-2">
            <div>
              <h2 className="text-xl font-bold">Yoreh Deah Encoding Progress</h2>
              <p className="text-muted-foreground text-sm">
                Track encoding and validation progress across Shulchan Aruch
              </p>
            </div>
            <div className="flex items-center gap-4">
              {progress && (
                <div className="text-right">
                  <div className="text-4xl font-bold text-primary">
                    {progress.percent_complete}%
                  </div>
                  <div className="text-sm text-muted-foreground">Complete</div>
                </div>
              )}
              <div className="flex gap-2">
                <Button variant="outline" size="sm" onClick={handleExportCoverage}>
                  JSON
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    exportCoveragePDF({
                      progress: {
                        total_simanim: progress?.simanim_total ?? 0,
                        encoded_simanim: progress?.simanim_encoded ?? 0,
                        total_seifim: progress?.seifim_total ?? 0,
                        approved_seifim: 0,
                        in_review_seifim: 0,
                        in_progress_seifim: 0,
                      },
                      quality_metrics: {
                        test_coverage: metrics?.test_coverage_percent ?? 0,
                        avg_tests_per_seif: metrics?.avg_tests_per_seif ?? 0,
                        machloket_per_seif: metrics?.machloket_per_seif ?? 0,
                      },
                      sections: (sections ?? []).map((s) => ({
                        name: s.name,
                        range: s.siman_range,
                        progress_pct: s.percent,
                        siman_count: 0,
                      })),
                    })
                  }}
                >
                  PDF
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => {
                    exportAsYAML(
                      {
                        export_type: "coverage",
                        export_version: "1.0",
                        exported_at: new Date().toISOString(),
                        progress: progress ?? null,
                        sections: sections ?? [],
                        metrics: metrics ?? null,
                        heatmap: heatmap ?? [],
                        timeline: timeline ?? [],
                      },
                      `coverage-${new Date().toISOString().slice(0, 10)}.yaml`,
                    )
                  }}
                >
                  YAML
                </Button>
              </div>
            </div>
          </div>

          {progress && (
            <>
              <Progress value={progress.percent_complete} className="h-3 mb-3" />
              <div className="flex gap-8 text-sm">
                <div>
                  <span className="font-medium">{progress.simanim_encoded}</span>
                  <span className="text-muted-foreground">/{progress.simanim_total} Simanim</span>
                </div>
                <div>
                  <span className="font-medium">{progress.seifim_encoded}</span>
                  <span className="text-muted-foreground">
                    /{progress.seifim_total} Seifim (est.)
                  </span>
                </div>
              </div>
            </>
          )}
        </CardContent>
      </Card>

      <div className="grid grid-cols-3 gap-4 h-[calc(100%-120px)]">
        {/* Left Column - Section Progress */}
        <div className="space-y-4">
          {/* Section Breakdown */}
          <Card className="h-full">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold">Section Progress</CardTitle>
            </CardHeader>
            <CardContent>
              {sectionsLoading ? (
                <div className="text-center py-8 text-muted-foreground">
                  Loading sections...
                </div>
              ) : sections && sections.length > 0 ? (
                <div className="space-y-4">
                  {sections.map((section) => (
                    <div
                      key={section.id}
                      className={`p-3 border rounded-lg cursor-pointer transition-colors ${
                        selectedSection === section.id
                          ? "ring-2 ring-primary border-primary"
                          : "hover:bg-muted/50"
                      }`}
                      onClick={() =>
                        setSelectedSection(
                          selectedSection === section.id ? undefined : section.id
                        )
                      }
                    >
                      <div className="flex items-center justify-between mb-2">
                        <div>
                          <div className="font-medium">{section.name}</div>
                          <div className="text-xs text-muted-foreground">
                            {section.name_hebrew} ({section.siman_range})
                          </div>
                        </div>
                        <Badge
                          variant={section.percent > 50 ? "default" : "secondary"}
                        >
                          {section.percent}%
                        </Badge>
                      </div>
                      <Progress value={section.percent} className="h-2" />
                      <div className="text-xs text-muted-foreground mt-1">
                        {section.seifim_encoded}/{section.seifim_total} seifim
                      </div>
                    </div>
                  ))}
                </div>
              ) : (
                <div className="text-center py-8 text-muted-foreground">
                  No sections available
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Center Column - Heatmap */}
        <div className="space-y-4">
          <Card className="h-full flex flex-col">
            <CardHeader className="pb-2">
              <CardTitle className="flex items-center justify-between text-sm font-semibold">
                <span>Siman Heatmap</span>
                <Select
                  value={selectedSection || "all"}
                  onValueChange={(v) =>
                    setSelectedSection(v === "all" ? undefined : v)
                  }
                >
                  <SelectTrigger className="w-40">
                    <SelectValue placeholder="All sections" />
                  </SelectTrigger>
                  <SelectContent>
                    <SelectItem value="all">All Sections</SelectItem>
                    {sections?.map((s) => (
                      <SelectItem key={s.id} value={s.id}>
                        {s.name}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </CardTitle>
            </CardHeader>
            <CardContent className="flex-1 overflow-hidden">
              {heatmapLoading ? (
                <div className="text-center py-8 text-muted-foreground">
                  Loading heatmap...
                </div>
              ) : heatmap && heatmap.length > 0 ? (
                <ScrollArea className="h-full">
                  <TooltipProvider>
                    <div className="space-y-1">
                      {heatmapRows.map((row, rowIdx) => (
                        <div key={rowIdx} className="flex gap-1">
                          {row.map((siman) => (
                            <Tooltip key={siman.siman}>
                              <TooltipTrigger asChild>
                                <button
                                  className={`w-8 h-8 rounded text-xs font-medium transition-colors ${
                                    selectedSiman === siman.siman
                                      ? "ring-2 ring-primary"
                                      : ""
                                  } ${
                                    siman.approved_ratio > 0.5
                                      ? "bg-status-success text-white"
                                      : siman.encoded_ratio > 0.5
                                      ? "bg-status-info text-white"
                                      : siman.encoded_ratio > 0
                                      ? "bg-status-info-soft"
                                      : "bg-muted"
                                  }`}
                                  onClick={() =>
                                    setSelectedSiman(
                                      selectedSiman === siman.siman
                                        ? null
                                        : siman.siman
                                    )
                                  }
                                >
                                  {siman.siman}
                                </button>
                              </TooltipTrigger>
                              <TooltipContent>
                                <div>
                                  <div className="font-medium">
                                    Siman {siman.siman}
                                  </div>
                                  <div className="text-xs">
                                    Encoded: {Math.round(siman.encoded_ratio * 100)}%
                                  </div>
                                  <div className="text-xs">
                                    Approved: {Math.round(siman.approved_ratio * 100)}%
                                  </div>
                                </div>
                              </TooltipContent>
                            </Tooltip>
                          ))}
                        </div>
                      ))}
                    </div>
                  </TooltipProvider>

                  {/* Legend */}
                  <div className="flex gap-3 mt-4 pt-4 border-t text-xs">
                    <div className="flex items-center gap-1">
                      <div className="w-3 h-3 rounded bg-status-success" />
                      <span>Approved</span>
                    </div>
                    <div className="flex items-center gap-1">
                      <div className="w-3 h-3 rounded bg-status-info" />
                      <span>Encoded</span>
                    </div>
                    <div className="flex items-center gap-1">
                      <div className="w-3 h-3 rounded bg-muted" />
                      <span>Not Started</span>
                    </div>
                  </div>
                </ScrollArea>
              ) : (
                <div className="text-center py-8 text-muted-foreground">
                  No heatmap data available
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* Right Column - Details & Metrics */}
        <div className="space-y-4 flex flex-col">
          {/* Siman Details */}
          <Card className="flex-1">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold">
                {selectedSiman ? `Siman ${selectedSiman}` : "Siman Details"}
              </CardTitle>
            </CardHeader>
            <CardContent>
              {selectedSiman ? (
                simanLoading ? (
                  <div className="text-center py-4 text-muted-foreground">
                    Loading...
                  </div>
                ) : simanDetails ? (
                  <div className="space-y-3">
                    <div className="flex justify-between text-sm">
                      <span className="text-muted-foreground">Encoded:</span>
                      <span className="font-medium">
                        {simanDetails.encoded_count}/{simanDetails.total_seifim}
                      </span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-muted-foreground">Approved:</span>
                      <span className="font-medium">
                        {simanDetails.approved_count}/{simanDetails.total_seifim}
                      </span>
                    </div>

                    <div className="border-t pt-3">
                      <div className="text-sm font-medium mb-2">Seifim</div>
                      <div className="grid grid-cols-5 gap-1">
                        {simanDetails.seifim.map((seif) => (
                          <TooltipProvider key={seif.seif}>
                            <Tooltip>
                              <TooltipTrigger asChild>
                                <button
                                  className={`w-full aspect-square rounded text-xs font-medium ${STATUS_COLORS[seif.status]}`}
                                  onClick={() => handleSeifClick(seif)}
                                >
                                  {seif.seif}
                                </button>
                              </TooltipTrigger>
                              <TooltipContent>
                                <div>
                                  <div className="font-medium">
                                    {seif.reference}
                                  </div>
                                  <div className="text-xs">
                                    {STATUS_LABELS[seif.status]}
                                  </div>
                                </div>
                              </TooltipContent>
                            </Tooltip>
                          </TooltipProvider>
                        ))}
                      </div>
                    </div>
                  </div>
                ) : (
                  <div className="text-center py-4 text-muted-foreground">
                    No details available
                  </div>
                )
              ) : (
                <div className="text-center py-8 text-muted-foreground">
                  Select a siman from the heatmap
                </div>
              )}
            </CardContent>
          </Card>

          {/* Quality Metrics */}
          <Card className="shadow-none bg-muted/30 border-transparent">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold">Quality Metrics</CardTitle>
            </CardHeader>
            <CardContent>
              {metricsLoading ? (
                <div className="text-center py-4 text-muted-foreground">
                  Loading metrics...
                </div>
              ) : metrics ? (
                <div className="space-y-3">
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-muted-foreground">
                      Test Coverage
                    </span>
                    <Badge
                      variant={
                        metrics.test_coverage_percent > 80
                          ? "default"
                          : "secondary"
                      }
                    >
                      {metrics.test_coverage_percent}%
                    </Badge>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-muted-foreground">
                      Avg Tests/Seif
                    </span>
                    <span className="font-medium">
                      {metrics.avg_tests_per_seif.toFixed(1)}
                    </span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-muted-foreground">
                      Machloket/Seif
                    </span>
                    <span className="font-medium">
                      {metrics.machloket_per_seif.toFixed(2)}
                    </span>
                  </div>
                  <div className="flex justify-between items-center">
                    <span className="text-sm text-muted-foreground">
                      Checklist Completion
                    </span>
                    <span className="font-medium">
                      {metrics.avg_checklist_completion.toFixed(0)}%
                    </span>
                  </div>
                  <div className="border-t pt-3 flex gap-2">
                    <Badge className="bg-status-success">
                      {metrics.total_approved} Approved
                    </Badge>
                    <Badge className="bg-status-info">
                      {metrics.total_in_progress} In Progress
                    </Badge>
                    {metrics.total_rejected > 0 && (
                      <Badge className="bg-status-error">
                        {metrics.total_rejected} Rejected
                      </Badge>
                    )}
                  </div>
                </div>
              ) : (
                <div className="text-center py-4 text-muted-foreground">
                  No metrics available
                </div>
              )}
            </CardContent>
          </Card>

          {/* Activity Timeline */}
          <Card>
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold">Activity Timeline</CardTitle>
            </CardHeader>
            <CardContent>
              {timelineLoading ? (
                <div className="text-center py-4 text-muted-foreground">
                  Loading timeline...
                </div>
              ) : timeline && timeline.length > 0 ? (
                <div className="space-y-2">
                  {/* Bar chart representation */}
                  <div className="flex items-end gap-px h-24">
                    {timeline.map((entry) => {
                      const total = entry.created + entry.approved
                      const maxVal = Math.max(
                        ...timeline.map((e) => e.created + e.approved),
                        1
                      )
                      const heightPercent = (total / maxVal) * 100
                      const approvedPercent =
                        total > 0 ? (entry.approved / total) * 100 : 0
                      return (
                        <TooltipProvider key={entry.date}>
                          <Tooltip>
                            <TooltipTrigger asChild>
                              <div
                                className="flex-1 min-w-[4px] rounded-t flex flex-col justify-end overflow-hidden cursor-default"
                                style={{ height: `${heightPercent}%` }}
                              >
                                {entry.approved > 0 && (
                                  <div
                                    className="bg-status-success"
                                    style={{ height: `${approvedPercent}%` }}
                                  />
                                )}
                                {entry.created > 0 && (
                                  <div
                                    className="bg-status-info"
                                    style={{
                                      height: `${100 - approvedPercent}%`,
                                    }}
                                  />
                                )}
                              </div>
                            </TooltipTrigger>
                            <TooltipContent>
                              <div className="text-xs">
                                <div className="font-medium">{entry.date}</div>
                                <div>Created: {entry.created}</div>
                                <div>Approved: {entry.approved}</div>
                              </div>
                            </TooltipContent>
                          </Tooltip>
                        </TooltipProvider>
                      )
                    })}
                  </div>

                  {/* Legend */}
                  <div className="flex gap-3 text-xs pt-1 border-t">
                    <div className="flex items-center gap-1">
                      <div className="w-3 h-3 rounded bg-status-info" />
                      <span>Created</span>
                    </div>
                    <div className="flex items-center gap-1">
                      <div className="w-3 h-3 rounded bg-status-success" />
                      <span>Approved</span>
                    </div>
                    <span className="ml-auto text-muted-foreground">
                      Last {timeline.length} days
                    </span>
                  </div>
                </div>
              ) : (
                <div className="text-center py-4 text-muted-foreground text-sm">
                  No activity recorded yet
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  )
}
