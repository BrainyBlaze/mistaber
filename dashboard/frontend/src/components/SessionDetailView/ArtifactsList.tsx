/**
 * ArtifactsList - Interactive file list for session artifacts.
 *
 * Displays:
 * - File icon by type (md, yaml, mermaid, lp)
 * - File name and size
 * - Click row to open file
 * - Hover for full path tooltip
 * - Optional "Open all" button
 */

import * as React from "react";
import {
  FileText,
  FileCode,
  GitBranch,
  File,
  AlertTriangle,
  ExternalLink,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip";

// =============================================================================
// Types
// =============================================================================

export interface Artifact {
  path: string;
  name: string;
  size?: number; // bytes
  exists?: boolean; // false if file is missing
}

export interface ArtifactsListProps {
  artifacts: Artifact[];
  onFileOpen?: (path: string) => void;
  onOpenAll?: () => void;
  showOpenAll?: boolean;
  className?: string;
}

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
function renderFileIcon(
  fileName: string,
  className?: string,
  exists = true,
): React.ReactElement {
  if (!exists) return <AlertTriangle className={className} />;
  const ext = getExtension(fileName);

  switch (ext) {
    case "md":
      return <FileText className={className} />;
    case "yaml":
    case "yml":
      return <FileCode className={className} />;
    case "mermaid":
      return <GitBranch className={className} />;
    case "lp":
      return <FileCode className={className} />;
    default:
      return <File className={className} />;
  }
}

/**
 * Format file size in human-readable format.
 */
function formatFileSize(bytes: number | undefined): string {
  if (bytes === undefined || bytes === null) {
    return "";
  }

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

// =============================================================================
// Subcomponents
// =============================================================================

interface SectionHeaderProps {
  children: React.ReactNode;
  action?: React.ReactNode;
  className?: string;
}

function SectionHeader({ children, action, className }: SectionHeaderProps) {
  return (
    <div className={cn("flex items-center justify-between", className)}>
      <h3 className="text-[11px] uppercase tracking-wide text-muted-foreground font-medium">
        {children}
      </h3>
      {action}
    </div>
  );
}

interface ArtifactRowProps {
  artifact: Artifact;
  onClick?: (path: string) => void;
}

function ArtifactRow({ artifact, onClick }: ArtifactRowProps) {
  const { path, name, size, exists = true } = artifact;
  const isClickable = exists && onClick;

  const handleClick = () => {
    if (isClickable) {
      onClick(path);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (isClickable && (e.key === "Enter" || e.key === " ")) {
      e.preventDefault();
      onClick(path);
    }
  };

  const content = (
    <div
      role={isClickable ? "button" : undefined}
      tabIndex={isClickable ? 0 : undefined}
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      className={cn(
        "flex items-center gap-2 py-1.5 px-2 rounded-md transition-colors",
        isClickable && "cursor-pointer hover:bg-accent/50",
        !exists && "opacity-60",
      )}
    >
      {/* File icon */}
      {renderFileIcon(
        name,
        cn(
          "size-4 shrink-0",
          exists ? "text-muted-foreground" : "text-amber-500",
        ),
        exists,
      )}

      {/* File name and size */}
      <div className="flex-1 min-w-0 flex items-baseline gap-2">
        <span
          className={cn(
            "text-[13px] truncate",
            !exists && "text-muted-foreground",
          )}
        >
          {exists ? name : "File not found"}
        </span>
        {exists && size !== undefined && (
          <span className="text-[11px] font-mono text-muted-foreground shrink-0">
            {formatFileSize(size)}
          </span>
        )}
      </div>
    </div>
  );

  // Wrap with tooltip for full path
  if (exists) {
    return (
      <Tooltip>
        <TooltipTrigger asChild>{content}</TooltipTrigger>
        <TooltipContent side="top" className="font-mono text-[11px]">
          {path}
        </TooltipContent>
      </Tooltip>
    );
  }

  // Missing file - show path in tooltip
  return (
    <Tooltip>
      <TooltipTrigger asChild>{content}</TooltipTrigger>
      <TooltipContent side="top" className="font-mono text-[11px]">
        Missing: {path}
      </TooltipContent>
    </Tooltip>
  );
}

// =============================================================================
// ArtifactsList Component
// =============================================================================

export function ArtifactsList({
  artifacts,
  onFileOpen,
  onOpenAll,
  showOpenAll = true,
  className,
}: ArtifactsListProps) {
  const existingArtifacts = artifacts.filter((a) => a.exists !== false);
  const hasArtifacts = artifacts.length > 0;
  const canOpenAll = showOpenAll && onOpenAll && existingArtifacts.length > 1;

  return (
    <div className={cn("space-y-2", className)}>
      <SectionHeader
        action={
          canOpenAll && (
            <Button
              variant="ghost"
              size="xs"
              onClick={onOpenAll}
              className="gap-1 text-muted-foreground hover:text-foreground"
              aria-label="Open all artifacts"
            >
              <ExternalLink className="size-3" />
              Open all
            </Button>
          )
        }
      >
        Artifacts
      </SectionHeader>

      {hasArtifacts ? (
        <div className="space-y-0.5">
          {artifacts.map((artifact) => (
            <ArtifactRow
              key={artifact.path}
              artifact={artifact}
              onClick={onFileOpen}
            />
          ))}
        </div>
      ) : (
        <p className="text-[13px] text-muted-foreground py-2">
          No artifacts yet
        </p>
      )}
    </div>
  );
}
