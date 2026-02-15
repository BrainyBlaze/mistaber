/**
 * MetricsGrid - Three compact metric cards in a responsive row.
 *
 * Cards:
 * - ComplexityCard: Score with radar chart and factor breakdown
 * - SourceChainCard: Vertical timeline of Sefaria fetches
 * - QuestionsCard: Pending/resolved questions grouped by phase
 */

import { useState } from "react";
import {
  Clock,
  ExternalLink,
  ChevronDown,
  ChevronRight,
  HelpCircle,
  CheckCircle2,
  AlertCircle,
  Search,
  Link2,
  FileText,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";

// =============================================================================
// Types
// =============================================================================

export interface ComplexityData {
  score: number; // 1-10
  factors: {
    machloket: number; // 0-10
    depth: number;
    chain: number;
    crossRefs: number;
    novelPredicates: number;
  };
}

export interface SourceFetch {
  timestamp: string;
  reference: string;
  tool: string; // 'get_text', 'search', 'get_links', etc.
  url?: string; // Sefaria URL
}

export interface Question {
  id: string;
  text: string;
  context?: string; // snippet of context
  phase: string;
  status: "pending" | "resolved";
  resolvedAt?: string;
}

export interface QuestionCounts {
  pending: number;
  resolved: number;
}

export interface MetricsGridProps {
  complexity?: ComplexityData;
  sourceChain?: SourceFetch[];
  questions?: Question[];
  questionCounts?: QuestionCounts;
  onSefariaLinkClick?: (url: string) => void;
  className?: string;
}

// =============================================================================
// Constants
// =============================================================================

// Complexity score color thresholds
const COMPLEXITY_COLORS = {
  low: "#22c55e", // green-500 (1-4)
  medium: "#eab308", // yellow-500 (5-7)
  high: "#f97316", // orange-500 (8-10)
} as const;

// Tool icons for source chain
const TOOL_ICONS: Record<string, typeof FileText> = {
  get_text: FileText,
  search: Search,
  get_links: Link2,
  default: FileText,
};

// Sefaria link color
const SEFARIA_LINK_COLOR = "#60a5fa"; // blue-400

// =============================================================================
// Helpers
// =============================================================================

/**
 * Get color for complexity score.
 */
function getComplexityColor(score: number): string {
  if (score <= 4) return COMPLEXITY_COLORS.low;
  if (score <= 7) return COMPLEXITY_COLORS.medium;
  return COMPLEXITY_COLORS.high;
}

/**
 * Format timestamp for display.
 */
function formatTimestamp(timestamp: string): string {
  try {
    const date = new Date(timestamp);
    return date.toLocaleTimeString("en-US", {
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    });
  } catch {
    return timestamp;
  }
}

/**
 * Get tool icon component.
 */
function getToolIcon(tool: string) {
  return TOOL_ICONS[tool] ?? TOOL_ICONS.default;
}

// =============================================================================
// Shared Subcomponents
// =============================================================================

interface SectionHeaderProps {
  children: React.ReactNode;
  className?: string;
}

function SectionHeader({ children, className }: SectionHeaderProps) {
  return (
    <h3
      className={cn(
        "text-[11px] uppercase tracking-wide text-muted-foreground font-medium",
        className,
      )}
    >
      {children}
    </h3>
  );
}

interface MetricValueProps {
  children: React.ReactNode;
  className?: string;
  style?: React.CSSProperties;
}

function MetricValue({ children, className, style }: MetricValueProps) {
  return (
    <span
      className={cn(
        "text-[24px] font-medium tabular-nums leading-none",
        className,
      )}
      style={style}
    >
      {children}
    </span>
  );
}

// =============================================================================
// Radar Chart Component
// =============================================================================

interface RadarChartProps {
  factors: ComplexityData["factors"];
  size?: number;
  className?: string;
}

/**
 * Simple 5-axis radar chart using SVG.
 */
function RadarChart({ factors, size = 80, className }: RadarChartProps) {
  const center = size / 2;
  const maxRadius = (size - 16) / 2; // Leave padding
  const factorKeys = [
    "machloket",
    "depth",
    "chain",
    "crossRefs",
    "novelPredicates",
  ] as const;
  const factorLabels = ["M", "D", "C", "X", "N"]; // Short labels

  // Calculate points for each axis (5 axes, 72 degrees apart)
  const angleStep = (2 * Math.PI) / 5;
  const startAngle = -Math.PI / 2; // Start from top

  // Generate axis lines
  const axisLines = factorKeys.map((_, i) => {
    const angle = startAngle + i * angleStep;
    const x = center + maxRadius * Math.cos(angle);
    const y = center + maxRadius * Math.sin(angle);
    return { x, y, angle };
  });

  // Generate grid rings (3 rings at 33%, 66%, 100%)
  const ringRadii = [0.33, 0.66, 1].map((r) => r * maxRadius);

  // Generate data polygon
  const dataPoints = factorKeys.map((key, i) => {
    const value = Math.max(0, Math.min(10, factors[key])) / 10; // Clamp to 0-10 and normalize to 0-1
    const angle = startAngle + i * angleStep;
    const radius = value * maxRadius;
    return {
      x: center + radius * Math.cos(angle),
      y: center + radius * Math.sin(angle),
    };
  });

  const dataPath =
    dataPoints.map((p, i) => `${i === 0 ? "M" : "L"} ${p.x} ${p.y}`).join(" ") +
    " Z";

  return (
    <svg
      width={size}
      height={size}
      viewBox={`0 0 ${size} ${size}`}
      className={className}
    >
      {/* Grid rings */}
      {ringRadii.map((radius, i) => (
        <circle
          key={i}
          cx={center}
          cy={center}
          r={radius}
          fill="none"
          stroke="currentColor"
          strokeOpacity={0.1}
          strokeWidth={1}
        />
      ))}

      {/* Axis lines */}
      {axisLines.map((axis, i) => (
        <line
          key={i}
          x1={center}
          y1={center}
          x2={axis.x}
          y2={axis.y}
          stroke="currentColor"
          strokeOpacity={0.15}
          strokeWidth={1}
        />
      ))}

      {/* Data polygon */}
      <path
        d={dataPath}
        fill="currentColor"
        fillOpacity={0.2}
        stroke="currentColor"
        strokeOpacity={0.6}
        strokeWidth={1.5}
      />

      {/* Data points */}
      {dataPoints.map((point, i) => (
        <circle
          key={i}
          cx={point.x}
          cy={point.y}
          r={2}
          fill="currentColor"
          fillOpacity={0.8}
        />
      ))}

      {/* Axis labels */}
      {axisLines.map((axis, i) => {
        const labelRadius = maxRadius + 8;
        const x = center + labelRadius * Math.cos(axis.angle);
        const y = center + labelRadius * Math.sin(axis.angle);
        return (
          <text
            key={i}
            x={x}
            y={y}
            textAnchor="middle"
            dominantBaseline="middle"
            className="fill-muted-foreground text-[8px] font-medium"
          >
            {factorLabels[i]}
          </text>
        );
      })}
    </svg>
  );
}

// =============================================================================
// ComplexityCard Component
// =============================================================================

interface ComplexityCardProps {
  data?: ComplexityData;
  className?: string;
}

function ComplexityCard({ data, className }: ComplexityCardProps) {
  if (!data) {
    return (
      <div className={cn("rounded-lg border bg-card p-3", className)}>
        <SectionHeader>Complexity</SectionHeader>
        <div className="mt-2 text-[13px] text-muted-foreground">
          No complexity data
        </div>
      </div>
    );
  }

  const scoreColor = getComplexityColor(data.score);
  const factorLabels: Record<keyof ComplexityData["factors"], string> = {
    machloket: "Machloket",
    depth: "Depth",
    chain: "Chain",
    crossRefs: "Cross-refs",
    novelPredicates: "Novel pred.",
  };

  return (
    <div className={cn("rounded-lg border bg-card p-3", className)}>
      <SectionHeader>Complexity</SectionHeader>

      <div className="mt-2 flex items-start gap-3">
        {/* Score */}
        <div className="flex flex-col items-center">
          <MetricValue style={{ color: scoreColor }}>{data.score}</MetricValue>
          <span className="text-[11px] text-muted-foreground">/10</span>
        </div>

        {/* Radar chart */}
        <RadarChart
          factors={data.factors}
          size={80}
          className="text-foreground"
        />
      </div>

      {/* Factor breakdown */}
      <div className="mt-2 grid grid-cols-2 gap-x-3 gap-y-0.5">
        {(Object.keys(data.factors) as (keyof ComplexityData["factors"])[]).map(
          (key) => (
            <div key={key} className="flex items-center justify-between">
              <span className="text-[11px] text-muted-foreground truncate">
                {factorLabels[key]}
              </span>
              <span className="text-[11px] font-mono tabular-nums">
                {data.factors[key]}
              </span>
            </div>
          ),
        )}
      </div>
    </div>
  );
}

// =============================================================================
// SourceChainCard Component
// =============================================================================

interface SourceChainCardProps {
  data?: SourceFetch[];
  onLinkClick?: (url: string) => void;
  className?: string;
}

function SourceChainCard({
  data,
  onLinkClick,
  className,
}: SourceChainCardProps) {
  const hasData = data && data.length > 0;

  return (
    <div className={cn("rounded-lg border bg-card p-3", className)}>
      <SectionHeader>Source Chain</SectionHeader>

      {!hasData ? (
        <div className="mt-2 text-[13px] text-muted-foreground">
          No source fetches
        </div>
      ) : (
        <ScrollArea className="mt-2 h-[140px]">
          <div className="relative pl-4">
            {/* Timeline line */}
            <div className="absolute left-[5px] top-1 bottom-1 w-px bg-border" />

            {/* Timeline items */}
            <div className="space-y-2">
              {data.map((fetch, index) => {
                const Icon = getToolIcon(fetch.tool);

                return (
                  <div key={index} className="relative flex gap-2">
                    {/* Timeline dot */}
                    <div className="absolute left-[-12px] top-1 size-2.5 rounded-full bg-border border-2 border-card" />

                    {/* Content */}
                    <div className="flex-1 min-w-0">
                      {/* Timestamp and tool */}
                      <div className="flex items-center gap-1.5">
                        <span className="text-[11px] font-mono text-muted-foreground">
                          {formatTimestamp(fetch.timestamp)}
                        </span>
                        <Icon className="size-3 text-muted-foreground" />
                        <span className="text-[11px] text-muted-foreground">
                          {fetch.tool}
                        </span>
                      </div>

                      {/* Reference */}
                      {fetch.url && onLinkClick ? (
                        <button
                          type="button"
                          onClick={() => onLinkClick(fetch.url)}
                          aria-label={`Open ${fetch.reference} in Sefaria`}
                          className="flex items-center gap-1 text-[13px] hover:underline mt-0.5 text-left"
                          style={{ color: SEFARIA_LINK_COLOR }}
                        >
                          <span className="truncate">{fetch.reference}</span>
                          <ExternalLink className="size-3 shrink-0" />
                        </button>
                      ) : (
                        <div className="text-[13px] mt-0.5 truncate">
                          {fetch.reference}
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </ScrollArea>
      )}
    </div>
  );
}

// =============================================================================
// QuestionsCard Component
// =============================================================================

interface QuestionsCardProps {
  data?: Question[];
  counts?: QuestionCounts;
  className?: string;
}

interface GroupedQuestions {
  phase: string;
  pending: Question[];
  resolved: Question[];
}

function QuestionsCard({ data, counts, className }: QuestionsCardProps) {
  const [expandedResolved, setExpandedResolved] = useState(false);

  const hasData = data && data.length > 0;
  const hasCounts = counts && (counts.pending > 0 || counts.resolved > 0);

  // Group questions by phase
  const groupedByPhase: GroupedQuestions[] = hasData
    ? Object.entries(
        data.reduce(
          (acc, q) => {
            if (!acc[q.phase]) {
              acc[q.phase] = { pending: [], resolved: [] };
            }
            if (q.status === "pending") {
              acc[q.phase].pending.push(q);
            } else {
              acc[q.phase].resolved.push(q);
            }
            return acc;
          },
          {} as Record<string, { pending: Question[]; resolved: Question[] }>,
        ),
      ).map(([phase, questions]) => ({
        phase,
        ...questions,
      }))
    : [];

  const pendingCount = hasData
    ? (data?.filter((q) => q.status === "pending").length ?? 0)
    : (counts?.pending ?? 0);
  const resolvedCount = hasData
    ? (data?.filter((q) => q.status === "resolved").length ?? 0)
    : (counts?.resolved ?? 0);

  return (
    <div className={cn("rounded-lg border bg-card p-3", className)}>
      <div className="flex items-center justify-between">
        <SectionHeader>Questions</SectionHeader>
        <div className="flex items-center gap-2">
          {pendingCount > 0 && (
            <Badge
              variant="outline"
              className="gap-1 text-[10px]"
              style={{ borderColor: "#f59e0b", color: "#f59e0b" }}
            >
              <AlertCircle className="size-2.5" />
              {pendingCount}
            </Badge>
          )}
          {resolvedCount > 0 && (
            <Badge variant="secondary" className="gap-1 text-[10px]">
              <CheckCircle2 className="size-2.5" />
              {resolvedCount}
            </Badge>
          )}
        </div>
      </div>

      {!hasData && !hasCounts ? (
        <div className="mt-2 text-[13px] text-muted-foreground">
          No questions
        </div>
      ) : !hasData && hasCounts ? (
        <div className="mt-2 space-y-2">
          {pendingCount > 0 && (
            <div className="flex items-center gap-2 rounded-md bg-amber-500/10 px-2 py-1.5">
              <AlertCircle className="size-3.5 text-amber-500 shrink-0" />
              <span className="text-[12px] text-amber-400">
                {pendingCount} pending question{pendingCount !== 1 ? "s" : ""}{" "}
                awaiting review
              </span>
            </div>
          )}
          {resolvedCount > 0 && (
            <div className="flex items-center gap-2 rounded-md bg-muted/50 px-2 py-1.5">
              <CheckCircle2 className="size-3.5 text-green-500 shrink-0" />
              <span className="text-[12px] text-muted-foreground">
                {resolvedCount} question{resolvedCount !== 1 ? "s" : ""}{" "}
                resolved
              </span>
            </div>
          )}
        </div>
      ) : (
        <ScrollArea className="mt-2 h-[140px]">
          <div className="space-y-3">
            {/* Pending questions - always visible with amber background */}
            {groupedByPhase.map(
              (group) =>
                group.pending.length > 0 && (
                  <div key={`pending-${group.phase}`}>
                    <div className="flex items-center gap-1.5 mb-1">
                      <Badge variant="outline" className="text-[10px] py-0">
                        {group.phase}
                      </Badge>
                    </div>
                    <div className="space-y-1.5">
                      {group.pending.map((q) => (
                        <div
                          key={q.id}
                          className="rounded-md p-2"
                          style={{ backgroundColor: "rgba(245, 158, 11, 0.1)" }}
                        >
                          <div className="flex items-start gap-1.5">
                            <HelpCircle
                              className="size-3.5 shrink-0 mt-0.5"
                              style={{ color: "#f59e0b" }}
                            />
                            <div className="flex-1 min-w-0">
                              <div className="text-[13px]">{q.text}</div>
                              {q.context && (
                                <div className="text-[11px] font-mono text-muted-foreground mt-0.5 truncate">
                                  {q.context}
                                </div>
                              )}
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                ),
            )}

            {/* Resolved questions - collapsible */}
            {resolvedCount > 0 && (
              <Collapsible
                open={expandedResolved}
                onOpenChange={setExpandedResolved}
              >
                <CollapsibleTrigger className="flex items-center gap-1.5 text-[11px] text-muted-foreground hover:text-foreground transition-colors w-full">
                  {expandedResolved ? (
                    <ChevronDown className="size-3" />
                  ) : (
                    <ChevronRight className="size-3" />
                  )}
                  <span>
                    {resolvedCount} resolved{" "}
                    {resolvedCount === 1 ? "question" : "questions"}
                  </span>
                </CollapsibleTrigger>
                <CollapsibleContent>
                  <div className="mt-2 space-y-3">
                    {groupedByPhase.map(
                      (group) =>
                        group.resolved.length > 0 && (
                          <div key={`resolved-${group.phase}`}>
                            <div className="flex items-center gap-1.5 mb-1">
                              <Badge
                                variant="outline"
                                className="text-[10px] py-0"
                              >
                                {group.phase}
                              </Badge>
                            </div>
                            <div className="space-y-1.5">
                              {group.resolved.map((q) => (
                                <div
                                  key={q.id}
                                  className="rounded-md p-2 opacity-60"
                                >
                                  <div className="flex items-start gap-1.5">
                                    <CheckCircle2 className="size-3.5 shrink-0 mt-0.5 text-green-500" />
                                    <div className="flex-1 min-w-0">
                                      <div className="text-[13px]">
                                        {q.text}
                                      </div>
                                      {q.context && (
                                        <div className="text-[11px] font-mono text-muted-foreground mt-0.5 truncate">
                                          {q.context}
                                        </div>
                                      )}
                                      {q.resolvedAt && (
                                        <div className="text-[11px] font-mono text-muted-foreground mt-0.5">
                                          <Clock className="size-2.5 inline mr-1" />
                                          {formatTimestamp(q.resolvedAt)}
                                        </div>
                                      )}
                                    </div>
                                  </div>
                                </div>
                              ))}
                            </div>
                          </div>
                        ),
                    )}
                  </div>
                </CollapsibleContent>
              </Collapsible>
            )}
          </div>
        </ScrollArea>
      )}
    </div>
  );
}

// =============================================================================
// MetricsGrid Component
// =============================================================================

export function MetricsGrid({
  complexity,
  sourceChain,
  questions,
  questionCounts,
  onSefariaLinkClick,
  className,
}: MetricsGridProps) {
  return (
    <div className={cn("grid grid-cols-1 md:grid-cols-3 gap-2", className)}>
      <ComplexityCard data={complexity} />
      <SourceChainCard data={sourceChain} onLinkClick={onSefariaLinkClick} />
      <QuestionsCard data={questions} counts={questionCounts} />
    </div>
  );
}

// Export individual cards for potential standalone use
export { ComplexityCard, SourceChainCard, QuestionsCard };
