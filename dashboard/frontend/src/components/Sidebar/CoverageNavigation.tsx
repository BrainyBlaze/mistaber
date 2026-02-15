/**
 * CoverageNavigation - Hierarchical navigation for Shulchan Aruch coverage.
 *
 * Shows a collapsible tree structure matching FileExplorer styling:
 * - ALL (top-level, shows all coverage)
 * - Yoreh De'ah (volume)
 *   - Sections (Dam, Melicha, Basar Bechalav, Taaruvot, etc.)
 *
 * Uses GraphQL sessions data to derive coverage information.
 */

import { useState, useMemo } from "react";
import {
  ChevronRight,
  ChevronDown,
  BookOpen,
  FolderOpen,
  Folder,
  FileText,
  RefreshCw,
} from "lucide-react";
import { cn } from "@/lib/utils";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { useCorpusCoverage, useSessions } from "@/hooks/useGraphQL";
import { useDashboardStore } from "@/stores/dashboardStore";

// =============================================================================
// Types
// =============================================================================

interface CoverageNode {
  id: string;
  name: string;
  nameHebrew?: string;
  type: "volume" | "section" | "all";
  simanRange?: string;
  encodedCount?: number;
  totalCount?: number;
  percent?: number;
  children?: CoverageNode[];
}

// =============================================================================
// Tree Node Component
// =============================================================================

interface CoverageNodeItemProps {
  node: CoverageNode;
  depth: number;
  isSelected: boolean;
  onSelect: (id: string) => void;
}

function CoverageNodeItem({
  node,
  depth,
  isSelected,
  onSelect,
}: CoverageNodeItemProps) {
  const hasChildren = node.children && node.children.length > 0;
  const initialOpen = depth === 0 || node.type === "all";
  const [isOpen, setIsOpen] = useState(initialOpen);

  const handleClick = () => {
    onSelect(node.id);
  };

  // Use percent from API or calculate from counts
  const progress =
    node.percent !== undefined
      ? Math.round(node.percent)
      : node.totalCount && node.encodedCount !== undefined
        ? Math.round((node.encodedCount / node.totalCount) * 100)
        : undefined;

  // Icon based on node type
  const getIcon = () => {
    if (node.type === "all") {
      return isOpen ? (
        <FolderOpen className="size-3.5 shrink-0 text-amber-500" />
      ) : (
        <Folder className="size-3.5 shrink-0 text-amber-500" />
      );
    }
    if (node.type === "volume") {
      return <BookOpen className="size-3.5 shrink-0 text-blue-500" />;
    }
    return <FileText className="size-3.5 shrink-0 text-muted-foreground" />;
  };

  if (!hasChildren) {
    // Leaf node (section)
    return (
      <button
        onClick={handleClick}
        className={cn(
          "flex items-center gap-1.5 w-full px-2 py-1 text-xs rounded-sm",
          "hover:bg-accent hover:text-accent-foreground",
          "text-left",
          isSelected
            ? "bg-accent text-accent-foreground font-medium"
            : "text-muted-foreground",
        )}
        style={{ paddingLeft: `${depth * 12 + 8}px` }}
      >
        {getIcon()}
        <span className="truncate flex-1">{node.name}</span>
        {node.nameHebrew && (
          <span
            className="text-[10px] text-muted-foreground opacity-70"
            dir="rtl"
          >
            {node.nameHebrew}
          </span>
        )}
        {node.simanRange && (
          <span className="text-[10px] text-muted-foreground tabular-nums">
            {node.simanRange}
          </span>
        )}
        {progress !== undefined && (
          <span
            className={cn(
              "text-[10px] tabular-nums",
              progress >= 50
                ? "text-green-500"
                : progress > 0
                  ? "text-yellow-500"
                  : "text-muted-foreground",
            )}
          >
            {progress}%
          </span>
        )}
      </button>
    );
  }

  // Parent node (collapsible)
  return (
    <Collapsible open={isOpen} onOpenChange={setIsOpen}>
      <CollapsibleTrigger asChild>
        <button
          onClick={handleClick}
          className={cn(
            "flex items-center gap-1.5 w-full px-2 py-1 text-xs rounded-sm",
            "hover:bg-accent hover:text-accent-foreground",
            "text-left font-medium",
            isSelected && "bg-accent",
          )}
          style={{ paddingLeft: `${depth * 12 + 8}px` }}
        >
          {isOpen ? (
            <ChevronDown className="size-3 shrink-0" />
          ) : (
            <ChevronRight className="size-3 shrink-0" />
          )}
          {getIcon()}
          <span className="truncate flex-1">{node.name}</span>
          {node.nameHebrew && (
            <span
              className="text-[10px] text-muted-foreground opacity-70"
              dir="rtl"
            >
              {node.nameHebrew}
            </span>
          )}
          {progress !== undefined && (
            <span
              className={cn(
                "text-[10px] tabular-nums",
                progress >= 50
                  ? "text-green-500"
                  : progress > 0
                    ? "text-yellow-500"
                    : "text-muted-foreground",
              )}
            >
              {progress}%
            </span>
          )}
        </button>
      </CollapsibleTrigger>
      <CollapsibleContent>
        {node.children?.map((child) => (
          <CoverageNodeItem
            key={child.id}
            node={child}
            depth={depth + 1}
            isSelected={false}
            onSelect={onSelect}
          />
        ))}
      </CollapsibleContent>
    </Collapsible>
  );
}

// =============================================================================
// Loading Skeleton
// =============================================================================

function LoadingSkeleton() {
  return (
    <div className="py-1 px-2 space-y-1">
      {[1, 2, 3, 4].map((i) => (
        <div
          key={i}
          data-testid="coverage-skeleton"
          className="flex items-center gap-1.5 px-2 py-1"
        >
          <Skeleton className="size-3 shrink-0" />
          <Skeleton className="size-3.5 shrink-0" />
          <Skeleton className="h-4 flex-1" />
        </div>
      ))}
    </div>
  );
}

// =============================================================================
// CoverageNavigation Component
// =============================================================================

interface CoverageNavigationProps {
  className?: string;
}

export function CoverageNavigation({ className }: CoverageNavigationProps) {
  const {
    activeSessionId,
    selectedCoverageSection,
    setSelectedCoverageSection,
  } = useDashboardStore();
  const { data: sessions } = useSessions();
  const worktreePath =
    sessions?.find((s) => s.id === activeSessionId)?.worktreePath ?? null;
  const {
    data: corpusCoverage,
    isLoading,
    isError,
    refetch,
  } = useCorpusCoverage(worktreePath);

  // Build tree from corpus coverage data
  const tree = useMemo((): CoverageNode[] => {
    const progress = corpusCoverage?.progress;
    const sections = corpusCoverage?.sections ?? [];

    // Map sections from API to tree nodes
    const sectionNodes: CoverageNode[] = sections.map((section) => ({
      id: section.id,
      name: section.name,
      nameHebrew: section.nameHebrew,
      type: "section",
      simanRange: section.simanRange,
      encodedCount: section.encodedSeifim,
      totalCount: section.totalSeifim,
      percent: section.percent,
    }));

    const percentComplete = progress?.percentComplete ?? 0;

    return [
      {
        id: "all",
        name: "All Coverage",
        type: "all",
        percent: percentComplete,
        children: [
          {
            id: "yd",
            name: "Yoreh De'ah",
            nameHebrew: "יורה דעה",
            type: "volume",
            percent: percentComplete,
            children: sectionNodes,
          },
        ],
      },
    ];
  }, [corpusCoverage]);

  const handleSelect = (nodeId: string) => {
    // 'all' and 'yd' show everything, section IDs filter
    const sectionId = nodeId === "all" || nodeId === "yd" ? null : nodeId;
    setSelectedCoverageSection(sectionId);
  };

  if (isLoading) {
    return <LoadingSkeleton />;
  }

  // Note: We still show the tree even if sessions fail to load
  // Just with 0% progress everywhere - better UX than blocking navigation

  return (
    <nav className={cn("py-1", className)} aria-label="Coverage navigation">
      {tree.map((node) => (
        <CoverageNodeItem
          key={node.id}
          node={node}
          depth={0}
          isSelected={
            selectedCoverageSection === null
              ? node.id === "all"
              : selectedCoverageSection === node.id
          }
          onSelect={handleSelect}
        />
      ))}
      {isError && (
        <div className="px-2 py-2 border-t mt-2">
          <Button
            variant="ghost"
            size="sm"
            onClick={() => refetch()}
            className="w-full h-7 text-xs gap-1 text-muted-foreground"
          >
            <RefreshCw className="size-3" />
            Reconnect
          </Button>
        </div>
      )}
    </nav>
  );
}
