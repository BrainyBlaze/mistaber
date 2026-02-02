/**
 * Coverage View - Big-picture view of encoding progress.
 *
 * Provides:
 * - Overall progress (percentage, siman/seif counts)
 * - Section filter chips
 * - Full-width heatmap grid (hero component)
 * - Quality metrics panel
 * - Activity timeline
 * - Selected seif details
 */

import { useState, useMemo, useCallback } from "react"
import { TooltipProvider } from "@/components/ui/tooltip"
import {
  CoverageHeader,
  SectionChips,
  CoverageHeatmap,
  QualityMetrics,
  ActivityTimeline,
  SeifDetails,
} from "@/components/CoverageView"
import type {
  CoverageStats,
  Section,
  HeatmapRow,
  Seif,
  SeifStatus as HeatmapSeifStatus,
  QualityMetricsData,
  ActivityTimelineData,
  SeifDetailsData,
} from "@/components/CoverageView"
import {
  useCoverageProgress,
  useCoverageSections,
  useHeatmapData,
  useQualityMetrics,
  useSimanDetails,
  useActivityTimeline,
} from "@/hooks/useEngine"
import { useDashboardStore } from "@/stores/dashboardStore"
import { ListSkeleton } from "@/components/skeletons/ListSkeleton"
import { PanelSkeleton } from "@/components/skeletons/PanelSkeleton"
import { downloadJson } from "@/lib/download"
import { exportCoveragePDF } from "@/lib/pdf-export"
import { exportAsYAML } from "@/lib/yaml-export"
import type { HeatmapSiman, SectionProgress, TimelineEntry } from "@/lib/api"

// =============================================================================
// Data Mapping Helpers
// =============================================================================

/**
 * Map API progress data to CoverageHeader stats.
 */
function mapProgressToStats(
  progress: { simanim_encoded: number; simanim_total: number; seifim_encoded: number; seifim_total: number } | undefined,
  metrics: { total_approved: number; total_in_progress: number; total_rejected: number } | undefined
): CoverageStats {
  if (!progress) {
    return {
      total: 0,
      encoded: 0,
      approved: 0,
      inReview: metrics?.total_rejected ?? 0, // rejected serves as "in review" in the current API
      inProgress: metrics?.total_in_progress ?? 0,
      notStarted: 0,
    }
  }

  return {
    total: progress.seifim_total,
    encoded: progress.seifim_encoded,
    approved: metrics?.total_approved ?? 0,
    inReview: metrics?.total_rejected ?? 0,
    inProgress: metrics?.total_in_progress ?? 0,
    notStarted: progress.seifim_total - progress.seifim_encoded,
  }
}

/**
 * Map API sections to SectionChips sections.
 */
function mapSectionsToChips(sections: SectionProgress[] | undefined): Section[] {
  if (!sections) return []

  return sections.map((s) => {
    // Parse siman_range like "69-111" into tuple
    const rangeParts = s.siman_range.split("-").map((n) => parseInt(n.trim(), 10))
    const simanRange: [number, number] = [rangeParts[0] || 0, rangeParts[1] || rangeParts[0] || 0]

    return {
      id: s.id,
      name: s.name,
      hebrewName: s.name_hebrew,
      simanRange,
    }
  })
}

/**
 * Map API heatmap data to CoverageHeatmap rows.
 */
function mapHeatmapToRows(heatmap: HeatmapSiman[] | undefined): HeatmapRow[] {
  if (!heatmap) return []

  return heatmap.map((siman) => ({
    siman: siman.siman,
    seifim: siman.seifim.map((s) => ({
      siman: siman.siman,
      seif: s.seif,
      status: s.status as HeatmapSeifStatus,
      sessionId: undefined, // API doesn't provide this at heatmap level
    })),
  }))
}

/**
 * Map API quality metrics to QualityMetrics data.
 */
function mapQualityMetrics(
  metrics: {
    test_coverage_percent: number
    avg_tests_per_seif: number
    machloket_per_seif: number
    avg_review_time_min: number
    avg_checklist_completion: number
    total_approved: number
    total_in_progress: number
    total_rejected: number
  } | undefined
): QualityMetricsData | undefined {
  if (!metrics) return undefined

  return {
    testCoverage: metrics.test_coverage_percent,
    testsPerSeif: metrics.avg_tests_per_seif,
    machloketPerSeif: metrics.machloket_per_seif,
    avgReviewMinutes: metrics.avg_review_time_min,
    checklistCompletion: metrics.avg_checklist_completion,
    statusCounts: {
      approved: metrics.total_approved,
      inReview: metrics.total_in_progress, // Map in_progress to inReview for display
      rejected: metrics.total_rejected,
    },
  }
}

/**
 * Map API timeline data to ActivityTimeline data.
 */
function mapTimelineData(timeline: TimelineEntry[] | undefined): ActivityTimelineData | undefined {
  if (!timeline || timeline.length === 0) return undefined

  const daily = timeline.map((e) => ({
    date: e.date,
    created: e.created,
    approved: e.approved,
  }))

  // Calculate stats
  const totalCreated = daily.reduce((sum, d) => sum + d.created, 0)
  const avgPerDay = daily.length > 0 ? totalCreated / daily.length : 0

  // Find peak day
  let peak = { count: 0, date: "" }
  for (const day of daily) {
    const total = day.created + day.approved
    if (total > peak.count) {
      peak = { count: total, date: day.date }
    }
  }

  // Calculate streak (consecutive days with activity from most recent)
  let currentStreak = 0
  for (let i = daily.length - 1; i >= 0; i--) {
    if (daily[i].created + daily[i].approved > 0) {
      currentStreak++
    } else {
      break
    }
  }

  return {
    daily,
    avgPerDay,
    peak,
    currentStreak,
  }
}

// =============================================================================
// CoverageView Component
// =============================================================================

export function CoverageView() {
  const { setCurrentReference } = useDashboardStore()
  const [selectedSection, setSelectedSection] = useState<string | null>(null)
  const [selectedSeif, setSelectedSeif] = useState<Seif | null>(null)

  // Fetch coverage data
  const { data: progress, refetch: refetchProgress, isFetching: isProgressFetching } = useCoverageProgress()
  const { data: sections, isLoading: sectionsLoading, refetch: refetchSections } = useCoverageSections()
  const { data: heatmap, isLoading: heatmapLoading, refetch: refetchHeatmap } = useHeatmapData(selectedSection ?? undefined)
  const { data: metrics, isLoading: metricsLoading, refetch: refetchMetrics } = useQualityMetrics()
  const { data: simanDetails, isLoading: simanLoading } = useSimanDetails(selectedSeif?.siman ?? null)
  const { data: timeline, isLoading: timelineLoading, refetch: refetchTimeline } = useActivityTimeline(30)

  // Check if any data is refreshing
  const isRefreshing = isProgressFetching

  // Map data to component props
  const stats = useMemo(() => mapProgressToStats(progress, metrics), [progress, metrics])
  const sectionChips = useMemo(() => mapSectionsToChips(sections), [sections])
  const heatmapRows = useMemo(() => mapHeatmapToRows(heatmap), [heatmap])
  const qualityData = useMemo(() => mapQualityMetrics(metrics), [metrics])
  const timelineData = useMemo(() => mapTimelineData(timeline), [timeline])

  // Map selected seif to SeifDetails data
  const seifDetailsData = useMemo((): SeifDetailsData | null => {
    if (!selectedSeif) return null

    // Get additional data from simanDetails if available
    const seifInfo = simanDetails?.seifim.find((s) => s.seif === selectedSeif.seif)

    return {
      siman: selectedSeif.siman,
      seif: selectedSeif.seif,
      status: selectedSeif.status,
      sessionId: seifInfo?.session_id ?? selectedSeif.sessionId,
      sefariaUrl: seifInfo?.reference ? `https://www.sefaria.org/${encodeURIComponent(seifInfo.reference)}` : undefined,
    }
  }, [selectedSeif, simanDetails])

  // Handlers
  const handleRefresh = useCallback(() => {
    refetchProgress()
    refetchSections()
    refetchHeatmap()
    refetchMetrics()
    refetchTimeline()
  }, [refetchProgress, refetchSections, refetchHeatmap, refetchMetrics, refetchTimeline])

  const handleExport = useCallback(
    (format: "json" | "pdf" | "yaml") => {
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

      switch (format) {
        case "json":
          downloadJson(exportData, `coverage_${timestamp}.json`)
          break
        case "pdf":
          exportCoveragePDF({
            progress: {
              total_simanim: progress?.simanim_total ?? 0,
              encoded_simanim: progress?.simanim_encoded ?? 0,
              total_seifim: progress?.seifim_total ?? 0,
              approved_seifim: metrics?.total_approved ?? 0,
              in_review_seifim: metrics?.total_rejected ?? 0,
              in_progress_seifim: metrics?.total_in_progress ?? 0,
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
              siman_count: s.seifim_total ?? 0,
            })),
          })
          break
        case "yaml":
          exportAsYAML(exportData, `coverage-${timestamp}.yaml`)
          break
      }
    },
    [progress, sections, metrics, heatmap, timeline]
  )

  const handleSectionChange = useCallback((sectionId: string | null) => {
    setSelectedSection(sectionId)
    setSelectedSeif(null) // Clear selection when changing section
  }, [])

  const handleSeifSelect = useCallback((seif: Seif | null) => {
    setSelectedSeif(seif)
  }, [])

  const handleSeifDoubleClick = useCallback(
    (seif: Seif) => {
      // Navigate to the seif reference
      const reference = `YD ${seif.siman}:${seif.seif}`
      setCurrentReference(reference)
    },
    [setCurrentReference]
  )

  const handleOpenSession = useCallback(
    (sessionId: string) => {
      // Navigate to session - for now, set reference which triggers session view
      if (selectedSeif) {
        const reference = `YD ${selectedSeif.siman}:${selectedSeif.seif}`
        setCurrentReference(reference)
      }
    },
    [selectedSeif, setCurrentReference]
  )

  const handleOpenSource = useCallback((url: string) => {
    window.open(url, "_blank", "noopener,noreferrer")
  }, [])

  // Loading state
  const isInitialLoading = sectionsLoading && heatmapLoading && metricsLoading && timelineLoading

  if (isInitialLoading) {
    return (
      <div className="flex flex-col h-full">
        <PanelSkeleton blocks={1} />
        <div className="flex-1 p-4">
          <PanelSkeleton blocks={3} />
        </div>
      </div>
    )
  }

  return (
    <TooltipProvider>
      <div className="flex flex-col h-full">
        {/* Header */}
        <CoverageHeader
          stats={stats}
          onRefresh={handleRefresh}
          onExport={handleExport}
          isRefreshing={isRefreshing}
        />

        {/* Section Chips */}
        <div className="px-4 py-3 border-b">
          {sectionsLoading ? (
            <ListSkeleton rows={1} />
          ) : (
            <SectionChips
              sections={sectionChips}
              selectedSection={selectedSection}
              onSectionChange={handleSectionChange}
            />
          )}
        </div>

        {/* Main Content Area */}
        <div className="flex-1 flex flex-col min-h-0 overflow-y-auto">
          {/* Heatmap (Hero) */}
          <div className="flex-1 p-4 overflow-auto min-h-[300px]">
            {heatmapLoading ? (
              <PanelSkeleton blocks={3} />
            ) : (
              <CoverageHeatmap
                rows={heatmapRows}
                selectedSeif={selectedSeif ? { siman: selectedSeif.siman, seif: selectedSeif.seif } : null}
                onSeifSelect={handleSeifSelect}
                onSeifDoubleClick={handleSeifDoubleClick}
              />
            )}
          </div>

          {/* Bottom Panel - Three Columns */}
          <div className="border-t grid grid-cols-3 min-h-[280px]">
            {/* Quality Metrics */}
            <div className="border-r">
              {metricsLoading ? (
                <div className="p-3">
                  <ListSkeleton rows={5} />
                </div>
              ) : (
                <QualityMetrics data={qualityData} />
              )}
            </div>

            {/* Activity Timeline */}
            <div className="border-r">
              {timelineLoading ? (
                <div className="p-3">
                  <PanelSkeleton blocks={1} />
                </div>
              ) : (
                <ActivityTimeline data={timelineData} />
              )}
            </div>

            {/* Seif Details */}
            <div>
              {simanLoading && selectedSeif ? (
                <div className="p-3">
                  <ListSkeleton rows={4} />
                </div>
              ) : (
                <SeifDetails
                  seif={seifDetailsData}
                  onOpenSession={handleOpenSession}
                  onOpenSource={handleOpenSource}
                />
              )}
            </div>
          </div>
        </div>
      </div>
    </TooltipProvider>
  )
}

export default CoverageView
