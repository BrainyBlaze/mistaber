/**
 * Diff-style validation view for comparing atoms across worlds.
 *
 * Displays a table comparing how predicates resolve in different worlds
 * (e.g., mechaber, rama, consensus), with color-coded cells showing
 * matches, conflicts, and undefined values.
 */

import { useState, useEffect, useCallback } from "react";
import { AlertCircle, RefreshCw } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { cn } from "@/lib/utils";
import { useCompareMutation } from "@/hooks/useEngine";
import type { CompareResponse } from "@/lib/api";

export interface AtomComparison {
  predicate: string;
  arguments: string[];
  worlds: Record<string, boolean | string>;
  hasConflict: boolean;
}

interface DiffViewProps {
  seif: string;
  pattern: string | null;
}

function LoadingSkeleton() {
  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between gap-4 p-3 border-b">
        <div className="flex items-center gap-3">
          <Skeleton className="h-6 w-48" data-testid="diff-skeleton" />
          <Skeleton className="h-5 w-20" data-testid="diff-skeleton" />
          <Skeleton className="h-5 w-20" data-testid="diff-skeleton" />
        </div>
        <Skeleton className="h-9 w-[180px]" data-testid="diff-skeleton" />
      </div>
      <div className="flex-1 overflow-auto p-4">
        <div className="space-y-2">
          <Skeleton className="h-10 w-full" data-testid="diff-skeleton" />
          <Skeleton className="h-12 w-full" data-testid="diff-skeleton" />
          <Skeleton className="h-12 w-full" data-testid="diff-skeleton" />
          <Skeleton className="h-12 w-full" data-testid="diff-skeleton" />
        </div>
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
        <h3 className="font-semibold text-lg">Failed to load comparison</h3>
        <p className="text-sm text-muted-foreground">
          Unable to compare worlds. Please try again.
        </p>
      </div>
      <Button variant="outline" onClick={onRetry}>
        <RefreshCw className="size-4 mr-2" />
        Retry
      </Button>
    </div>
  );
}

function SelectPatternState() {
  return (
    <div className="flex flex-col items-center justify-center h-full gap-4 p-8 text-center">
      <div className="text-muted-foreground">
        <h3 className="font-semibold text-lg">Enter a Pattern</h3>
        <p className="text-sm">
          Enter a query pattern to compare results across different halakhic
          authorities.
        </p>
      </div>
    </div>
  );
}

/**
 * Transform CompareResponse into AtomComparison[] format.
 * Groups atoms by predicate and determines conflicts.
 */
function transformCompareResponse(response: CompareResponse): AtomComparison[] {
  const { results } = response;
  const worlds = Object.keys(results);

  if (worlds.length === 0) {
    return [];
  }

  // Collect all unique atoms across all worlds
  const atomsMap = new Map<
    string,
    { worlds: Record<string, boolean | string>; hasConflict: boolean }
  >();

  for (const world of worlds) {
    const worldResults = results[world] || [];
    const atomSet = new Set<string>();

    for (const binding of worldResults) {
      // Extract the atom value (typically in X variable)
      const atomValue = binding.X as string | undefined;
      if (atomValue) {
        atomSet.add(atomValue);
      }
    }

    // Mark atoms present in this world
    for (const atom of atomSet) {
      if (!atomsMap.has(atom)) {
        atomsMap.set(atom, { worlds: {}, hasConflict: false });
      }
      const entry = atomsMap.get(atom)!;
      entry.worlds[world] = true;
    }
  }

  // Mark atoms not present in each world as false
  for (const entry of atomsMap.values()) {
    for (const world of worlds) {
      if (!(world in entry.worlds)) {
        entry.worlds[world] = false;
      }
    }

    // Determine if there's a conflict (different values across worlds)
    const values = Object.values(entry.worlds);
    const firstValue = values[0];
    entry.hasConflict = values.some((v) => v !== firstValue);
  }

  // Convert to AtomComparison array
  const comparisons: AtomComparison[] = [];
  for (const [atom, entry] of atomsMap) {
    // Parse predicate and arguments from atom
    const match = atom.match(/^(\w+)\((.+)\)$/);
    if (match) {
      comparisons.push({
        predicate: match[1],
        arguments: match[2].split(",").map((a) => a.trim()),
        worlds: entry.worlds,
        hasConflict: entry.hasConflict,
      });
    } else {
      // Simple atom without arguments
      comparisons.push({
        predicate: atom,
        arguments: [],
        worlds: entry.worlds,
        hasConflict: entry.hasConflict,
      });
    }
  }

  return comparisons.sort((a, b) => a.predicate.localeCompare(b.predicate));
}

// Extract unique worlds from comparisons
function getWorlds(comparisons: AtomComparison[]): string[] {
  const worldSet = new Set<string>();
  for (const comp of comparisons) {
    for (const world of Object.keys(comp.worlds)) {
      worldSet.add(world);
    }
  }
  return Array.from(worldSet).sort();
}

// Format predicate with arguments for display
function formatPredicate(predicate: string, args: string[]): string {
  if (args.length === 0) return predicate;
  return `${predicate}(${args.join(", ")})`;
}

// Format world name for display (e.g., w_mechaber -> mechaber)
function formatWorldName(world: string): string {
  return world.replace(/^w_/, "");
}

// Render a cell value with appropriate styling
function CellValue({
  value,
  hasConflict,
}: {
  value: boolean | string | undefined;
  hasConflict: boolean;
}) {
  if (value === undefined) {
    return <span className="text-muted-foreground italic">not defined</span>;
  }

  if (typeof value === "boolean") {
    return (
      <span
        className={cn(
          "font-medium",
          hasConflict
            ? value
              ? "text-green-600 dark:text-green-400"
              : "text-red-600 dark:text-red-400"
            : "text-foreground",
        )}
      >
        {value ? "true" : "false"}
      </span>
    );
  }

  return <span className="font-mono text-sm">{value}</span>;
}

export function DiffView({ seif, pattern }: DiffViewProps) {
  const [filter, setFilter] = useState<"all" | "conflicts">("all");

  const { mutate, isPending, isError, data, reset } = useCompareMutation();

  // Fetch data on mount and when pattern changes
  useEffect(() => {
    if (pattern) {
      mutate({ pattern });
    }
  }, [pattern, mutate]);

  const handleRetry = useCallback(() => {
    if (pattern) {
      reset();
      mutate({ pattern });
    }
  }, [pattern, mutate, reset]);

  // Show select pattern state when no pattern
  if (!pattern) {
    return <SelectPatternState />;
  }

  // Show loading state
  if (isPending) {
    return <LoadingSkeleton />;
  }

  // Show error state
  if (isError) {
    return <ErrorState onRetry={handleRetry} />;
  }

  // Transform API response to display format
  const comparisons = data ? transformCompareResponse(data) : [];
  const worlds = getWorlds(comparisons);

  const filteredData =
    filter === "conflicts"
      ? comparisons.filter((c) => c.hasConflict)
      : comparisons;

  const conflictCount = comparisons.filter((c) => c.hasConflict).length;
  const matchCount = comparisons.length - conflictCount;

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between gap-4 p-3 border-b">
        <div className="flex items-center gap-3">
          <h2 className="font-semibold">Authority Differences: {seif}</h2>
          <div className="flex items-center gap-2">
            <Badge
              variant="outline"
              className="text-green-600 dark:text-green-400 border-green-300 dark:border-green-700"
            >
              {matchCount} matches
            </Badge>
            <Badge
              variant="outline"
              className="text-red-600 dark:text-red-400 border-red-300 dark:border-red-700"
            >
              {conflictCount} conflicts
            </Badge>
          </div>
        </div>
        <Select
          value={filter}
          onValueChange={(value) => setFilter(value as "all" | "conflicts")}
        >
          <SelectTrigger className="w-[180px]">
            <SelectValue placeholder="Filter predicates" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All predicates</SelectItem>
            <SelectItem value="conflicts">Conflicts only</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Main content area */}
      <div className="flex-1 overflow-auto p-4">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead className="min-w-[200px]">Predicate</TableHead>
              {worlds.map((world) => (
                <TableHead key={world} className="text-center min-w-[120px]">
                  {formatWorldName(world)}
                </TableHead>
              ))}
              <TableHead className="w-[60px] text-center">Status</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {filteredData.length === 0 ? (
              <TableRow>
                <TableCell
                  colSpan={worlds.length + 2}
                  className="text-center text-muted-foreground py-8"
                >
                  No{" "}
                  {filter === "conflicts"
                    ? "conflicts found"
                    : "predicates to display"}
                </TableCell>
              </TableRow>
            ) : (
              filteredData.map((comparison, index) => (
                <TableRow
                  key={index}
                  className={cn(
                    comparison.hasConflict &&
                      "bg-red-50 dark:bg-red-950/20 hover:bg-red-100 dark:hover:bg-red-950/30",
                  )}
                >
                  <TableCell className="font-mono text-sm">
                    {formatPredicate(
                      comparison.predicate,
                      comparison.arguments,
                    )}
                  </TableCell>
                  {worlds.map((world) => (
                    <TableCell
                      key={world}
                      className={cn(
                        "text-center",
                        comparison.worlds[world] === undefined && "bg-muted/50",
                      )}
                    >
                      <CellValue
                        value={comparison.worlds[world]}
                        hasConflict={comparison.hasConflict}
                      />
                    </TableCell>
                  ))}
                  <TableCell className="text-center">
                    {comparison.hasConflict ? (
                      <Badge
                        variant="destructive"
                        className="text-xs"
                        title="Values differ across worlds"
                      >
                        ≠
                      </Badge>
                    ) : (
                      <Badge
                        variant="outline"
                        className="text-xs text-green-600 dark:text-green-400 border-green-300 dark:border-green-700"
                        title="Values match across worlds"
                      >
                        ✓
                      </Badge>
                    )}
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </div>
    </div>
  );
}
