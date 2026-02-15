/**
 * Interactive proof tree view for visualizing logical derivations.
 *
 * Displays a hierarchical tree structure showing how a goal is proved
 * through rules, subgoals, facts, and source attributions. Supports
 * expand/collapse functionality and source text tooltips.
 */

import { useState, useCallback, useEffect, useMemo } from "react";
import {
  ChevronDown,
  ChevronRight,
  Target,
  ScrollText,
  Check,
  BookOpen,
  AlertCircle,
  RefreshCw,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Checkbox } from "@/components/ui/checkbox";
import { Label } from "@/components/ui/label";
import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";
import { useExplainAtom } from "@/hooks/useGraphQL";

export interface ProofNode {
  type: "goal" | "rule" | "fact" | "source";
  text: string;
  children?: ProofNode[];
  source?: string;
  proved?: boolean;
}

interface ProofViewProps {
  atom: string | null;
  world?: string;
  worktreePath?: string;
}

function LoadingSkeleton() {
  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center gap-4 p-3 border-b">
        <Skeleton className="h-6 w-64" data-testid="proof-skeleton" />
      </div>
      <div className="flex items-center gap-4 p-2 border-b bg-muted/30">
        <Skeleton className="h-9 w-24" data-testid="proof-skeleton" />
        <Skeleton className="h-9 w-24" data-testid="proof-skeleton" />
        <Skeleton className="h-5 w-32" data-testid="proof-skeleton" />
      </div>
      <div className="flex-1 p-4">
        <div className="space-y-3">
          <Skeleton className="h-8 w-full" data-testid="proof-skeleton" />
          <Skeleton className="h-8 w-11/12 ml-6" data-testid="proof-skeleton" />
          <Skeleton
            className="h-8 w-10/12 ml-12"
            data-testid="proof-skeleton"
          />
          <Skeleton className="h-8 w-9/12 ml-18" data-testid="proof-skeleton" />
        </div>
      </div>
      <div className="flex items-center gap-6 p-2 border-t">
        <Skeleton className="h-4 w-16" data-testid="proof-skeleton" />
        <Skeleton className="h-4 w-16" data-testid="proof-skeleton" />
        <Skeleton className="h-4 w-16" data-testid="proof-skeleton" />
        <Skeleton className="h-4 w-16" data-testid="proof-skeleton" />
      </div>
    </div>
  );
}

interface ErrorStateProps {
  onRetry: () => void;
}

function ErrorState({ onRetry }: ErrorStateProps) {
  return (
    <div className="flex flex-col items-center justify-center h-full gap-4 p-8 text-center">
      <AlertCircle className="size-12 text-destructive" />
      <div className="space-y-2">
        <h3 className="font-semibold text-lg">Failed to load derivation</h3>
        <p className="text-sm text-muted-foreground">
          Unable to explain the atom. Please try again.
        </p>
      </div>
      <Button variant="outline" onClick={onRetry}>
        <RefreshCw className="size-4 mr-2" />
        Retry
      </Button>
    </div>
  );
}

function SelectAtomState() {
  return (
    <div className="flex flex-col items-center justify-center h-full gap-4 p-8 text-center">
      <div className="text-muted-foreground">
        <h3 className="font-semibold text-lg">Enter an Atom</h3>
        <p className="text-sm">
          Enter an atom to explore its derivation tree and see how it is proved.
        </p>
      </div>
    </div>
  );
}

function NoDerivationState({ holds }: { holds: boolean }) {
  return (
    <div className="flex flex-col items-center justify-center h-full gap-4 p-8 text-center">
      <div className="text-muted-foreground">
        <h3 className="font-semibold text-lg">
          {holds ? "No Derivation Available" : "Atom Does Not Hold"}
        </h3>
        <p className="text-sm">
          {holds
            ? "The atom holds but no derivation tree was returned."
            : "The atom does not hold in the current world."}
        </p>
      </div>
    </div>
  );
}

/**
 * Transform API tree response to ProofNode format.
 */
function transformApiTree(apiNode: Record<string, unknown>): ProofNode {
  const type = (apiNode.type as ProofNode["type"]) || "goal";
  const text = (apiNode.atom as string) || (apiNode.text as string) || "";
  const source = apiNode.source as string | undefined;
  const proved = apiNode.proved as boolean | undefined;
  const children = apiNode.children as Record<string, unknown>[] | undefined;

  return {
    type,
    text,
    source,
    proved,
    children: children?.map(transformApiTree),
  };
}

// Icons for each node type
const nodeIcons: Record<ProofNode["type"], React.ReactNode> = {
  goal: <Target className="h-4 w-4 text-blue-500" />,
  rule: <ScrollText className="h-4 w-4 text-amber-500" />,
  fact: <Check className="h-4 w-4 text-green-500" />,
  source: <BookOpen className="h-4 w-4 text-purple-500" />,
};

// Collect all node IDs recursively for expand/collapse all
function collectNodeIds(node: ProofNode, path: string = "0"): string[] {
  const ids = [path];
  if (node.children) {
    node.children.forEach((child, index) => {
      ids.push(...collectNodeIds(child, `${path}-${index}`));
    });
  }
  return ids;
}

// Recursive tree node component
interface TreeNodeProps {
  node: ProofNode;
  path: string;
  depth: number;
  expandedNodes: Set<string>;
  showSources: boolean;
  onToggle: (path: string) => void;
}

function TreeNode({
  node,
  path,
  depth,
  expandedNodes,
  showSources,
  onToggle,
}: TreeNodeProps) {
  const isExpanded = expandedNodes.has(path);
  const hasChildren = node.children && node.children.length > 0;

  // Filter out source nodes if showSources is false
  const visibleChildren = showSources
    ? node.children
    : node.children?.filter((child) => child.type !== "source");

  // Don't render source nodes when showSources is false
  if (node.type === "source" && !showSources) {
    return null;
  }

  const handleToggle = () => {
    if (hasChildren) {
      onToggle(path);
    }
  };

  const renderNodeContent = () => {
    const content = (
      <div
        className={cn(
          "flex items-center gap-2 py-1.5 px-2 rounded-md transition-colors",
          hasChildren && "cursor-pointer hover:bg-muted/50",
          node.proved === true &&
            node.type === "fact" &&
            "bg-green-50 dark:bg-green-950/30",
        )}
        onClick={handleToggle}
        role={hasChildren ? "button" : undefined}
        aria-expanded={hasChildren ? isExpanded : undefined}
      >
        {/* Expand/collapse indicator */}
        <span className="w-4 flex-shrink-0">
          {hasChildren ? (
            isExpanded ? (
              <ChevronDown className="h-4 w-4 text-muted-foreground" />
            ) : (
              <ChevronRight className="h-4 w-4 text-muted-foreground" />
            )
          ) : null}
        </span>

        {/* Node type icon */}
        <span className="flex-shrink-0">{nodeIcons[node.type]}</span>

        {/* Node text */}
        <span
          className={cn(
            "font-mono text-sm",
            node.type === "source" &&
              "font-sans italic text-purple-700 dark:text-purple-300",
            node.type === "fact" &&
              node.proved &&
              "text-green-700 dark:text-green-300",
          )}
        >
          {node.text}
        </span>

        {/* Proved checkmark for facts */}
        {node.type === "fact" && node.proved && (
          <Check className="h-4 w-4 text-green-500 ml-1" />
        )}
      </div>
    );

    // Wrap source nodes with tooltip showing Hebrew text
    if (node.type === "source" && node.source) {
      return (
        <Tooltip>
          <TooltipTrigger asChild>{content}</TooltipTrigger>
          <TooltipContent side="right" className="max-w-xs">
            <div className="text-right" dir="rtl">
              {node.source}
            </div>
          </TooltipContent>
        </Tooltip>
      );
    }

    return content;
  };

  return (
    <div className="select-none">
      {/* Tree connector lines */}
      <div
        className="flex items-start"
        style={{ paddingLeft: `${depth * 24}px` }}
      >
        {depth > 0 && (
          <div className="flex items-center mr-1">
            <span className="text-muted-foreground/50 mr-1">|</span>
            <span className="text-muted-foreground/50">--</span>
          </div>
        )}
        {renderNodeContent()}
      </div>

      {/* Children */}
      {isExpanded && visibleChildren && visibleChildren.length > 0 && (
        <div>
          {visibleChildren.map((child, index) => (
            <TreeNode
              key={`${path}-${index}`}
              node={child}
              path={`${path}-${index}`}
              depth={depth + 1}
              expandedNodes={expandedNodes}
              showSources={showSources}
              onToggle={onToggle}
            />
          ))}
        </div>
      )}
    </div>
  );
}

export function ProofView({ atom, world, worktreePath }: ProofViewProps) {
  const { mutate, isPending, isError, data, reset } = useExplainAtom();

  // Fetch data on mount and when atom changes
  useEffect(() => {
    if (atom) {
      mutate({ atom, world, worktreePath });
    }
  }, [atom, world, worktreePath, mutate]);

  // Unwrap the GraphQL response
  const explainData = data?.explainAtom;

  // Compute tree and all node IDs
  const tree = useMemo(() => {
    if (!explainData?.tree) return null;
    return transformApiTree(explainData.tree as Record<string, unknown>);
  }, [explainData]);

  const allNodeIds = useMemo(() => {
    if (!tree) return [];
    return collectNodeIds(tree);
  }, [tree]);

  // Create stable key for the tree to reset state when data changes
  const treeKey = useMemo(() => {
    return explainData?.tree
      ? JSON.stringify(explainData.tree).slice(0, 100)
      : "";
  }, [explainData]);

  return (
    <ProofViewContent
      key={treeKey}
      atom={atom}
      world={world}
      worktreePath={worktreePath}
      tree={tree}
      allNodeIds={allNodeIds}
      explainData={explainData}
      isPending={isPending}
      isError={isError}
      reset={reset}
      mutate={mutate}
    />
  );
}

interface ProofViewContentProps {
  atom: string | null;
  world?: string;
  worktreePath?: string;
  tree: ProofNode | null;
  allNodeIds: string[];
  explainData:
    | { holds: boolean; method: string; error: string | null }
    | undefined;
  isPending: boolean;
  isError: boolean;
  reset: ReturnType<typeof useExplainAtom>["reset"];
  mutate: ReturnType<typeof useExplainAtom>["mutate"];
}

function ProofViewContent({
  atom,
  world,
  worktreePath,
  tree,
  allNodeIds,
  explainData,
  isPending,
  isError,
  reset,
  mutate,
}: ProofViewContentProps) {
  const [showSources, setShowSources] = useState(true);
  // Initialize expanded with all nodes expanded
  const [expandedNodes, setExpandedNodes] = useState<Set<string>>(
    () => new Set(allNodeIds),
  );

  const handleRetry = useCallback(() => {
    if (atom) {
      reset();
      mutate({ atom, world, worktreePath });
    }
  }, [atom, world, worktreePath, mutate, reset]);

  const handleToggle = useCallback((path: string) => {
    setExpandedNodes((prev) => {
      const next = new Set(prev);
      if (next.has(path)) {
        next.delete(path);
      } else {
        next.add(path);
      }
      return next;
    });
  }, []);

  // Show select atom state when no atom
  if (!atom) {
    return <SelectAtomState />;
  }

  // Show loading state
  if (isPending) {
    return <LoadingSkeleton />;
  }

  // Show error state
  if (isError) {
    return <ErrorState onRetry={handleRetry} />;
  }

  // Show no derivation state when tree is null
  if (!tree) {
    return <NoDerivationState holds={explainData?.holds ?? false} />;
  }

  const handleExpandAll = () => {
    setExpandedNodes(new Set(allNodeIds));
  };

  const handleCollapseAll = () => {
    setExpandedNodes(new Set(["0"])); // Keep root expanded
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center gap-4 p-3 border-b">
        <h2 className="font-semibold">Proof Explorer: {atom}</h2>
      </div>

      {/* Toolbar */}
      <div className="flex items-center gap-4 p-2 border-b bg-muted/30">
        <Button
          variant="outline"
          size="sm"
          onClick={handleExpandAll}
          aria-label="Expand all"
        >
          Expand All
        </Button>
        <Button
          variant="outline"
          size="sm"
          onClick={handleCollapseAll}
          aria-label="Collapse all"
        >
          Collapse All
        </Button>
        <div className="flex items-center gap-2 ml-4">
          <Checkbox
            id="show-sources"
            checked={showSources}
            onCheckedChange={(checked) => setShowSources(checked === true)}
          />
          <Label htmlFor="show-sources">Show Sources</Label>
        </div>
      </div>

      {/* Proof tree */}
      <ScrollArea className="flex-1">
        <div className="p-4">
          <TreeNode
            node={tree}
            path="0"
            depth={0}
            expandedNodes={expandedNodes}
            showSources={showSources}
            onToggle={handleToggle}
          />
        </div>
      </ScrollArea>

      {/* Legend footer */}
      <div className="flex items-center gap-6 p-2 border-t text-xs text-muted-foreground">
        <div className="flex items-center gap-1">
          {nodeIcons.goal}
          <span>Goal</span>
        </div>
        <div className="flex items-center gap-1">
          {nodeIcons.rule}
          <span>Rule</span>
        </div>
        <div className="flex items-center gap-1">
          {nodeIcons.fact}
          <span>Fact</span>
        </div>
        <div className="flex items-center gap-1">
          {nodeIcons.source}
          <span>Source</span>
        </div>
      </div>
    </div>
  );
}
