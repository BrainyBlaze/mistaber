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
 *
 * Data comes from corpus-manifest.yaml via GraphQL backend.
 */

import { useState, useMemo, useCallback } from "react";
import { TooltipProvider } from "@/components/ui/tooltip";
import {
  CoverageHeader,
  SectionChips,
  CoverageHeatmap,
  QualityMetrics,
  ActivityTimeline,
  SeifDetails,
} from "@/components/CoverageView";
import type {
  CoverageStats,
  Section,
  HeatmapRow,
  Seif,
  SeifStatus as HeatmapSeifStatus,
  QualityMetricsData,
  ActivityTimelineData,
  SeifDetailsData,
} from "@/components/CoverageView";
import { useCorpusCoverage, useSessions } from "@/hooks/useGraphQL";
import type {
  CorpusCoverage,
  CorpusSection,
  EncodedSeif,
} from "@/lib/graphql-operations";
import { useDashboardStore } from "@/stores/dashboardStore";
import { PanelSkeleton } from "@/components/skeletons/PanelSkeleton";
import { downloadJson } from "@/lib/download";
import { exportCoveragePDF } from "@/lib/pdf-export";
import { exportAsYAML } from "@/lib/yaml-export";

// =============================================================================
// Data Mapping Helpers (GraphQL to Component Props)
// =============================================================================

/**
 * Map GraphQL corpus coverage to CoverageHeader stats.
 */
function mapCoverageToStats(
  coverage: CorpusCoverage | undefined,
): CoverageStats {
  if (!coverage) {
    return {
      total: 0,
      encoded: 0,
      approved: 0,
      inReview: 0,
      inProgress: 0,
      notStarted: 0,
    };
  }

  const { progress, encodedSeifim } = coverage;
  // Estimate total seifim (rough average of 10 per siman across all sections)
  const estimatedTotal = coverage.sections.reduce(
    (sum, s) => sum + s.totalSeifim,
    0,
  );

  // Count by status from encoded seifim
  const statusCounts = encodedSeifim.reduce(
    (acc, seif) => {
      const status = seif.status.toLowerCase();
      if (status === "complete" || status === "approved") acc.approved++;
      else if (status === "review" || status === "in_review") acc.inReview++;
      else if (status === "active" || status === "in_progress")
        acc.inProgress++;
      return acc;
    },
    { approved: 0, inReview: 0, inProgress: 0 },
  );

  return {
    total: estimatedTotal,
    encoded: progress.totalSeifimEncoded,
    approved: statusCounts.approved,
    inReview: statusCounts.inReview,
    inProgress: statusCounts.inProgress,
    notStarted: estimatedTotal - progress.totalSeifimEncoded,
  };
}

/**
 * Map GraphQL sections to SectionChips sections.
 */
function mapSectionsToChips(sections: CorpusSection[] | undefined): Section[] {
  if (!sections) return [];

  return sections.map((s) => ({
    id: s.id,
    name: s.name,
    hebrewName: s.nameHebrew,
    simanRange: [s.simanStart, s.simanEnd] as [number, number],
  }));
}

/**
 * Build heatmap data from encoded seifim, filtered by section.
 */
function buildHeatmapRows(
  encodedSeifim: EncodedSeif[] | undefined,
  sections: CorpusSection[] | undefined,
  selectedSection: string | null,
): HeatmapRow[] {
  if (!sections || sections.length === 0) {
    return [];
  }

  // Determine siman range based on selected section
  let simanStart = 69;
  let simanEnd = 111;
  if (selectedSection) {
    const section = sections.find((s) => s.id === selectedSection);
    if (section) {
      simanStart = section.simanStart;
      simanEnd = section.simanEnd;
    }
  } else {
    // Use full range from all sections
    simanStart = Math.min(...sections.map((s) => s.simanStart));
    simanEnd = Math.max(...sections.map((s) => s.simanEnd));
  }

  // Build a map of encoded seifim by siman
  const encodedBySiman = new Map<number, Map<number, EncodedSeif>>();
  for (const seif of encodedSeifim ?? []) {
    if (seif.siman >= simanStart && seif.siman <= simanEnd) {
      if (!encodedBySiman.has(seif.siman)) {
        encodedBySiman.set(seif.siman, new Map());
      }
      if (seif.seif !== null) {
        encodedBySiman.get(seif.siman)!.set(seif.seif, seif);
      }
    }
  }

  // Build rows for each siman in range
  const rows: HeatmapRow[] = [];
  for (let siman = simanStart; siman <= simanEnd; siman++) {
    const simanSeifim = encodedBySiman.get(siman) ?? new Map();
    // Estimate 10 seifim per siman (typical average)
    const estimatedSeifCount = 10;
    const seifim: Seif[] = [];

    for (let seif = 1; seif <= estimatedSeifCount; seif++) {
      const encoded = simanSeifim.get(seif);
      let status: HeatmapSeifStatus = "not_started";
      if (encoded) {
        const s = encoded.status.toLowerCase();
        if (s === "complete" || s === "approved") status = "approved";
        else if (s === "review" || s === "in_review") status = "in_review";
        else if (s === "active" || s === "in_progress") status = "in_progress";
        else status = "in_progress"; // Default encoded seifim to in_progress
      }
      seifim.push({
        siman,
        seif,
        status,
        sessionId: encoded?.sessionId ?? undefined,
      });
    }
    rows.push({ siman, seifim });
  }

  return rows;
}

/**
 * Derive quality metrics from encoded seifim.
 */
function deriveQualityMetrics(
  encodedSeifim: EncodedSeif[] | undefined,
): QualityMetricsData | undefined {
  if (!encodedSeifim || encodedSeifim.length === 0) return undefined;

  // Calculate metrics from available data
  let totalTests = 0;
  let seifimWithTests = 0;
  for (const seif of encodedSeifim) {
    if (seif.testsTotal !== null && seif.testsTotal > 0) {
      totalTests += seif.testsTotal;
      seifimWithTests++;
    }
  }

  const avgTestsPerSeif =
    seifimWithTests > 0 ? totalTests / seifimWithTests : 0;

  // Count by status
  const statusCounts = encodedSeifim.reduce(
    (acc, seif) => {
      const status = seif.status.toLowerCase();
      if (status === "complete" || status === "approved") acc.approved++;
      else if (status === "review" || status === "in_review") acc.inReview++;
      else acc.rejected++; // Use rejected for other statuses
      return acc;
    },
    { approved: 0, inReview: 0, rejected: 0 },
  );

  // Calculate test pass rate as "coverage"
  let passed = 0;
  let total = 0;
  for (const seif of encodedSeifim) {
    if (seif.testsPassed !== null && seif.testsTotal !== null) {
      passed += seif.testsPassed;
      total += seif.testsTotal;
    }
  }
  const testCoverage = total > 0 ? (passed / total) * 100 : 0;

  return {
    testCoverage,
    testsPerSeif: avgTestsPerSeif,
    machloketPerSeif: 0, // Not available in manifest
    avgReviewMinutes: 0, // Not available in manifest
    checklistCompletion: statusCounts.approved > 0 ? 100 : 0,
    statusCounts,
  };
}

/**
 * Derive activity timeline from encoded seifim dates.
 */
function deriveTimelineData(
  encodedSeifim: EncodedSeif[] | undefined,
): ActivityTimelineData | undefined {
  if (!encodedSeifim || encodedSeifim.length === 0) return undefined;

  // Group by encoded_date
  const byDate = new Map<string, { created: number; approved: number }>();
  for (const seif of encodedSeifim) {
    if (seif.encodedDate) {
      const date = seif.encodedDate.slice(0, 10); // YYYY-MM-DD
      if (!byDate.has(date)) {
        byDate.set(date, { created: 0, approved: 0 });
      }
      const entry = byDate.get(date)!;
      entry.created++;
      if (
        seif.status.toLowerCase() === "complete" ||
        seif.status.toLowerCase() === "approved"
      ) {
        entry.approved++;
      }
    }
  }

  if (byDate.size === 0) return undefined;

  // Sort by date
  const daily = Array.from(byDate.entries())
    .sort((a, b) => a[0].localeCompare(b[0]))
    .map(([date, counts]) => ({ date, ...counts }));

  const totalCreated = daily.reduce((sum, d) => sum + d.created, 0);
  const avgPerDay = daily.length > 0 ? totalCreated / daily.length : 0;

  // Find peak day
  let peak = { count: 0, date: "" };
  for (const day of daily) {
    const total = day.created + day.approved;
    if (total > peak.count) {
      peak = { count: total, date: day.date };
    }
  }

  return {
    daily,
    avgPerDay,
    peak,
    currentStreak: daily.length, // Simplified: count of days with activity
  };
}

// =============================================================================
// CoverageView Component
// =============================================================================

export function CoverageView() {
  const {
    activeSessionId,
    setCurrentReference,
    selectedCoverageSection,
    setSelectedCoverageSection,
  } = useDashboardStore();
  // Use store's section selection, synced with sidebar navigation
  const selectedSection = selectedCoverageSection;
  const [selectedSeif, setSelectedSeif] = useState<Seif | null>(null);

  // Resolve active session's worktree path
  const { data: sessions } = useSessions();
  const worktreePath =
    sessions?.find((s) => s.id === activeSessionId)?.worktreePath ?? null;

  // Fetch corpus coverage from GraphQL (reads corpus-manifest.yaml)
  const {
    data: coverage,
    isLoading,
    isFetching,
    refetch,
  } = useCorpusCoverage(worktreePath);

  // Check if any data is refreshing
  const isRefreshing = isFetching;

  // Map GraphQL data to component props
  const stats = useMemo(() => mapCoverageToStats(coverage), [coverage]);
  const sectionChips = useMemo(
    () => mapSectionsToChips(coverage?.sections),
    [coverage?.sections],
  );
  const heatmapRows = useMemo(
    () =>
      buildHeatmapRows(
        coverage?.encodedSeifim,
        coverage?.sections,
        selectedSection,
      ),
    [coverage?.encodedSeifim, coverage?.sections, selectedSection],
  );
  const qualityData = useMemo(
    () => deriveQualityMetrics(coverage?.encodedSeifim),
    [coverage?.encodedSeifim],
  );
  const timelineData = useMemo(
    () => deriveTimelineData(coverage?.encodedSeifim),
    [coverage?.encodedSeifim],
  );

  // Map selected seif to SeifDetails data
  const seifDetailsData = useMemo((): SeifDetailsData | null => {
    if (!selectedSeif) return null;

    // Find the encoded seif from coverage data
    const encodedSeif = coverage?.encodedSeifim.find(
      (s) => s.siman === selectedSeif.siman && s.seif === selectedSeif.seif,
    );

    // Build Sefaria reference URL
    const reference = `Shulchan Arukh, Yoreh De'ah ${selectedSeif.siman}:${selectedSeif.seif}`;
    const sefariaUrl = `https://www.sefaria.org/${encodeURIComponent(reference)}`;

    return {
      siman: selectedSeif.siman,
      seif: selectedSeif.seif,
      status: selectedSeif.status,
      sessionId: encodedSeif?.sessionId ?? selectedSeif.sessionId,
      sefariaUrl,
    };
  }, [selectedSeif, coverage?.encodedSeifim]);

  // Handlers
  const handleRefresh = useCallback(() => {
    refetch();
  }, [refetch]);

  const handleExport = useCallback(
    (format: "json" | "pdf" | "yaml") => {
      const exportData = {
        export_type: "coverage",
        export_version: "1.0",
        exported_at: new Date().toISOString(),
        progress: coverage?.progress ?? null,
        sections: coverage?.sections ?? [],
        encodedSeifim: coverage?.encodedSeifim ?? [],
      };
      const timestamp = new Date().toISOString().slice(0, 10);

      switch (format) {
        case "json":
          downloadJson(exportData, `coverage_${timestamp}.json`);
          break;
        case "pdf":
          exportCoveragePDF({
            progress: {
              total_simanim: coverage?.progress.totalSimanimStarted ?? 0,
              encoded_simanim: coverage?.progress.totalSimanimStarted ?? 0,
              total_seifim: stats.total,
              approved_seifim: stats.approved,
              in_review_seifim: stats.inReview,
              in_progress_seifim: stats.inProgress,
            },
            quality_metrics: {
              test_coverage: qualityData?.testCoverage ?? 0,
              avg_tests_per_seif: qualityData?.testsPerSeif ?? 0,
              machloket_per_seif: qualityData?.machloketPerSeif ?? 0,
            },
            sections: (coverage?.sections ?? []).map((s) => ({
              name: s.name,
              range: s.simanRange,
              progress_pct: s.percent,
              siman_count: s.totalSeifim,
            })),
          });
          break;
        case "yaml":
          exportAsYAML(exportData, `coverage-${timestamp}.yaml`);
          break;
      }
    },
    [coverage, stats, qualityData],
  );

  const handleSectionChange = useCallback(
    (sectionId: string | null) => {
      setSelectedCoverageSection(sectionId);
      setSelectedSeif(null); // Clear selection when changing section
    },
    [setSelectedCoverageSection],
  );

  const handleSeifSelect = useCallback((seif: Seif | null) => {
    setSelectedSeif(seif);
  }, []);

  const handleSeifDoubleClick = useCallback(
    (seif: Seif) => {
      // Navigate to the seif reference
      const reference = `YD ${seif.siman}:${seif.seif}`;
      setCurrentReference(reference);
    },
    [setCurrentReference],
  );

  const handleOpenSession = useCallback(
    // eslint-disable-next-line @typescript-eslint/no-unused-vars
    (_sessionId: string) => {
      // Navigate to session - for now, set reference which triggers session view
      if (selectedSeif) {
        const reference = `YD ${selectedSeif.siman}:${selectedSeif.seif}`;
        setCurrentReference(reference);
      }
    },
    [selectedSeif, setCurrentReference],
  );

  const handleOpenSource = useCallback((url: string) => {
    window.open(url, "_blank", "noopener,noreferrer");
  }, []);

  // Loading state
  if (isLoading) {
    return (
      <div className="flex flex-col h-full">
        <PanelSkeleton blocks={1} />
        <div className="flex-1 p-4">
          <PanelSkeleton blocks={3} />
        </div>
      </div>
    );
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
          <SectionChips
            sections={sectionChips}
            selectedSection={selectedSection}
            onSectionChange={handleSectionChange}
          />
        </div>

        {/* Main Content Area */}
        <div className="flex-1 flex flex-col min-h-0 overflow-y-auto">
          {/* Heatmap (Hero) */}
          <div className="flex-1 p-4 overflow-auto min-h-[300px]">
            <CoverageHeatmap
              rows={heatmapRows}
              selectedSeif={
                selectedSeif
                  ? { siman: selectedSeif.siman, seif: selectedSeif.seif }
                  : null
              }
              onSeifSelect={handleSeifSelect}
              onSeifDoubleClick={handleSeifDoubleClick}
            />
          </div>

          {/* Bottom Panel - Three Columns */}
          <div className="border-t grid grid-cols-3 min-h-[280px]">
            {/* Quality Metrics */}
            <div className="border-r">
              <QualityMetrics data={qualityData} />
            </div>

            {/* Activity Timeline */}
            <div className="border-r">
              <ActivityTimeline data={timelineData} />
            </div>

            {/* Seif Details */}
            <div>
              <SeifDetails
                seif={seifDetailsData}
                onOpenSession={handleOpenSession}
                onOpenSource={handleOpenSource}
              />
            </div>
          </div>
        </div>
      </div>
    </TooltipProvider>
  );
}

export default CoverageView;
