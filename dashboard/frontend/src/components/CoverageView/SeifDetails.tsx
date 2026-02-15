/**
 * SeifDetails - Panel showing details for a selected seif in the coverage heatmap.
 *
 * Displays:
 * - Selected seif reference (e.g., "YD 87:3")
 * - Status badge with color
 * - Metadata: approved date, reviewer, session ID
 * - "Open Session" primary button
 * - "View Artifacts" and "Source" secondary buttons
 * - Artifacts list with file icons and sizes
 * - Empty state when no seif is selected
 */

import * as React from "react";
import {
  FileText,
  FileCode,
  File,
  Play,
  FolderOpen,
  BookOpen,
  Circle,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";

// =============================================================================
// Types
// =============================================================================

export type SeifStatus =
  | "approved"
  | "in_review"
  | "in_progress"
  | "queued"
  | "not_started";

export interface SeifDetailsData {
  siman: number;
  seif: number;
  status: SeifStatus;
  approvedAt?: string;
  reviewer?: string;
  sessionId?: string;
  artifacts?: { name: string; size: number; path: string }[];
  sefariaUrl?: string;
}

export interface SeifDetailsProps {
  seif?: SeifDetailsData | null;
  onOpenSession?: (sessionId: string) => void;
  onViewArtifacts?: () => void;
  onOpenSource?: (url: string) => void;
  onArtifactClick?: (path: string) => void;
  className?: string;
}

// =============================================================================
// Constants
// =============================================================================

/**
 * Status colors matching the design spec.
 */
const STATUS_COLORS: Record<SeifStatus, string> = {
  approved: "#22c55e", // green-500
  in_review: "#a855f7", // purple-500
  in_progress: "#f59e0b", // amber-500
  queued: "#3b82f6", // blue-500
  not_started: "#374151", // gray-700
};

/**
 * Status labels for display.
 */
const STATUS_LABELS: Record<SeifStatus, string> = {
  approved: "Approved",
  in_review: "In Review",
  in_progress: "In Progress",
  queued: "Queued",
  not_started: "Not Started",
};

// =============================================================================
// Helpers
// =============================================================================

/**
 * Get the file extension from a file name.
 */
function getExtension(fileName: string): string {
  const parts = fileName.split(".");
  return parts.length > 1 ? parts[parts.length - 1].toLowerCase() : "";
}

/**
 * Render the appropriate icon for a file type.
 */
function renderFileIcon(fileName: string, className?: string) {
  const ext = getExtension(fileName);

  switch (ext) {
    case "md":
      return <FileText className={className} />;
    case "yaml":
    case "yml":
    case "lp":
      return <FileCode className={className} />;
    default:
      return <File className={className} />;
  }
}

/**
 * Format file size in human-readable format (e.g., "4KB").
 */
function formatFileSize(bytes: number): string {
  if (bytes === 0) {
    return "0B";
  }

  const units = ["B", "KB", "MB", "GB"];
  const k = 1024;
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  const size = bytes / Math.pow(k, i);

  // Show decimal for KB and above if not a whole number
  if (i >= 1 && size % 1 !== 0) {
    return `${size.toFixed(1)}${units[i]}`;
  }

  return `${Math.round(size)}${units[i]}`;
}

/**
 * Format a date string for display (e.g., "Jan 28, 2026").
 */
function formatDate(dateString: string): string {
  const date = new Date(dateString);
  return date.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

/**
 * Truncate session ID for display (first 8 chars).
 */
function formatSessionId(sessionId: string): string {
  return sessionId.slice(0, 8);
}

// =============================================================================
// Subcomponents
// =============================================================================

interface SectionHeaderProps {
  children: React.ReactNode;
}

function SectionHeader({ children }: SectionHeaderProps) {
  return (
    <h3 className="text-[11px] font-medium uppercase tracking-wider text-muted-foreground">
      {children}
    </h3>
  );
}

interface StatusBadgeProps {
  status: SeifStatus;
}

function StatusBadge({ status }: StatusBadgeProps) {
  const color = STATUS_COLORS[status];
  const label = STATUS_LABELS[status];

  return (
    <div className="flex items-center gap-2">
      <span className="text-sm text-muted-foreground">Status:</span>
      <Badge
        variant="outline"
        className="gap-1.5 py-0.5"
        style={{ borderColor: color }}
      >
        <Circle className="size-2 fill-current" style={{ color }} />
        <span>{label}</span>
      </Badge>
    </div>
  );
}

interface MetadataRowProps {
  label: string;
  value: string;
}

function MetadataRow({ label, value }: MetadataRowProps) {
  return (
    <div className="flex items-center gap-2 text-sm">
      <span className="text-muted-foreground">{label}:</span>
      <span className="font-mono">{value}</span>
    </div>
  );
}

interface ArtifactRowProps {
  artifact: { name: string; size: number; path: string };
  onClick?: (path: string) => void;
}

function ArtifactRow({ artifact, onClick }: ArtifactRowProps) {
  const { name, size, path } = artifact;
  const handleClick = () => {
    onClick?.(path);
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (onClick && (e.key === "Enter" || e.key === " ")) {
      e.preventDefault();
      onClick(path);
    }
  };

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <div
          role={onClick ? "button" : undefined}
          tabIndex={onClick ? 0 : undefined}
          onClick={handleClick}
          onKeyDown={handleKeyDown}
          className={cn(
            "flex items-center gap-2 py-1 px-2 rounded-md transition-colors",
            onClick && "cursor-pointer hover:bg-accent/50",
          )}
        >
          {renderFileIcon(name, "size-4 shrink-0 text-muted-foreground")}
          <span className="text-[13px] truncate flex-1">{name}</span>
          <span className="text-[11px] font-mono text-muted-foreground shrink-0">
            {formatFileSize(size)}
          </span>
        </div>
      </TooltipTrigger>
      <TooltipContent side="top" className="font-mono text-[11px]">
        {path}
      </TooltipContent>
    </Tooltip>
  );
}

function EmptyState() {
  return (
    <div className="flex flex-col items-center justify-center h-full py-8 text-center">
      <div className="size-12 rounded-full border-2 border-dashed border-muted-foreground/30 flex items-center justify-center mb-3">
        <Circle className="size-4 text-muted-foreground/50" />
      </div>
      <p className="text-sm text-muted-foreground">Click a cell to see</p>
      <p className="text-sm text-muted-foreground">seif details</p>
    </div>
  );
}

// =============================================================================
// SeifDetails Component
// =============================================================================

export function SeifDetails({
  seif,
  onOpenSession,
  onViewArtifacts,
  onOpenSource,
  onArtifactClick,
  className,
}: SeifDetailsProps) {
  if (!seif) {
    return (
      <div className={cn("p-3", className)}>
        <SectionHeader>Selected</SectionHeader>
        <EmptyState />
      </div>
    );
  }

  const reference = `YD ${seif.siman}:${seif.seif}`;
  const hasSession = !!seif.sessionId;
  const hasArtifacts = seif.artifacts && seif.artifacts.length > 0;
  const hasSource = !!seif.sefariaUrl;

  return (
    <div className={cn("p-3 space-y-3", className)}>
      {/* Section header */}
      <SectionHeader>Selected</SectionHeader>

      {/* Reference display */}
      <div className="text-[18px] font-mono font-bold">{reference}</div>

      {/* Status badge */}
      <StatusBadge status={seif.status} />

      {/* Metadata */}
      <div className="space-y-1">
        {seif.approvedAt && (
          <MetadataRow label="Approved" value={formatDate(seif.approvedAt)} />
        )}
        {seif.reviewer && (
          <MetadataRow label="Reviewer" value={seif.reviewer} />
        )}
        {seif.sessionId && (
          <MetadataRow
            label="Session"
            value={formatSessionId(seif.sessionId)}
          />
        )}
      </div>

      <Separator />

      {/* Open Session button */}
      {hasSession && (
        <Button
          variant="outline"
          className="w-full justify-start gap-2"
          onClick={() => onOpenSession?.(seif.sessionId!)}
        >
          <Play className="size-4" />
          Open Session
        </Button>
      )}

      {/* Secondary action buttons */}
      <div className="flex gap-2">
        {hasArtifacts && (
          <Button
            variant="ghost"
            size="sm"
            className="flex-1 gap-1.5"
            onClick={onViewArtifacts}
          >
            <FolderOpen className="size-3.5" />
            View Artifacts
          </Button>
        )}
        {hasSource && (
          <Button
            variant="ghost"
            size="sm"
            className="flex-1 gap-1.5"
            onClick={() => onOpenSource?.(seif.sefariaUrl!)}
          >
            <BookOpen className="size-3.5" />
            Source
          </Button>
        )}
      </div>

      {/* Artifacts list */}
      {hasArtifacts && (
        <div className="space-y-2">
          <div className="text-[11px] font-medium uppercase tracking-wider text-muted-foreground">
            Artifacts:
          </div>
          <div className="space-y-0.5">
            {seif.artifacts!.map((artifact) => (
              <ArtifactRow
                key={artifact.path}
                artifact={artifact}
                onClick={onArtifactClick}
              />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
