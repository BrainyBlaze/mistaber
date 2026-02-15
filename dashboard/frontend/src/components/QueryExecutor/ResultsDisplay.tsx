/**
 * Results Display Component
 *
 * Tabular view for query results with export functionality.
 * Shows predicate, arguments, and world columns with timing stats.
 */

import { useMemo } from "react";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import { downloadJson } from "@/lib/download";
import { Download } from "lucide-react";
import type { QueryResponse } from "@/lib/api";

export interface ResultsDisplayProps {
  /** Query results from the API */
  results: QueryResponse | null;
  /** The pattern that was executed */
  pattern: string;
  /** Execution time in milliseconds */
  executionTime?: number;
  /** Whether results are currently loading */
  isLoading?: boolean;
}

/**
 * Extract column headers from results.
 * Uses the keys from the first result, or common defaults.
 */
function extractColumns(results: Record<string, unknown>[]): string[] {
  if (results.length === 0) return [];
  const firstResult = results[0];
  return Object.keys(firstResult);
}

export function ResultsDisplay({
  results,
  pattern,
  executionTime,
  isLoading,
}: ResultsDisplayProps) {
  // Extract column headers from first result
  const columns = useMemo(() => {
    if (!results?.results) return [];
    return extractColumns(results.results);
  }, [results]);

  // Handle JSON export
  const handleExport = () => {
    if (!results) return;

    const exportData = {
      export_type: "query_results",
      export_version: "1.0",
      exported_at: new Date().toISOString(),
      query: {
        pattern,
        world: results.world ?? null,
      },
      results: results.results,
      count: results.count,
      execution_time_ms: executionTime ?? null,
    };

    const timestamp = new Date().toISOString().slice(0, 19).replace(/:/g, "-");
    downloadJson(exportData, `query_results_${timestamp}.json`);
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-8 text-muted-foreground">
        Executing query...
      </div>
    );
  }

  if (!results) {
    return (
      <div className="flex items-center justify-center py-8 text-muted-foreground">
        Execute a query to see results
      </div>
    );
  }

  if (results.count === 0) {
    return (
      <div className="space-y-3">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Badge variant="secondary">0 results</Badge>
            {executionTime !== undefined && (
              <span className="text-xs text-muted-foreground">
                {executionTime.toFixed(0)}ms
              </span>
            )}
          </div>
        </div>
        <div className="flex items-center justify-center py-8 text-muted-foreground">
          No matching atoms found
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      {/* Header with stats and export */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <Badge variant="secondary">{results.count} results</Badge>
          {results.world && <Badge variant="outline">@ {results.world}</Badge>}
          {executionTime !== undefined && (
            <span className="text-xs text-muted-foreground">
              {executionTime.toFixed(0)}ms
            </span>
          )}
        </div>
        <Button variant="outline" size="sm" onClick={handleExport}>
          <Download className="size-3.5 mr-1" />
          Export JSON
        </Button>
      </div>

      {/* Results table */}
      <ScrollArea className="h-[300px] rounded-md border">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead className="w-12">#</TableHead>
              {columns.map((col) => (
                <TableHead key={col} className="font-mono">
                  {col}
                </TableHead>
              ))}
            </TableRow>
          </TableHeader>
          <TableBody>
            {results.results.map((row, index) => (
              <TableRow key={index}>
                <TableCell className="text-muted-foreground">
                  {index + 1}
                </TableCell>
                {columns.map((col) => (
                  <TableCell key={col} className="font-mono">
                    {String(row[col] ?? "")}
                  </TableCell>
                ))}
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </ScrollArea>
    </div>
  );
}

export default ResultsDisplay;
