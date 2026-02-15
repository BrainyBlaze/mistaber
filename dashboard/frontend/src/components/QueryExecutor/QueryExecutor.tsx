/**
 * Query Executor Component
 *
 * Central component for running Clingo queries in the Mistaber IDE.
 * Supports two modes:
 * - Interactive: Type query pattern directly
 * - File: Select .lp file from artifacts
 */

import { useState, useCallback } from "react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useWorlds, useQueryMutation } from "@/hooks/useEngine";
import { useDashboardStore } from "@/stores/dashboardStore";
import { toast } from "sonner";
import { Play, FileCode } from "lucide-react";
import { ResultsDisplay } from "./ResultsDisplay";
import { FilePicker } from "./FilePicker";
import type { QueryResponse } from "@/lib/api";

export interface QueryExecutorProps {
  /** Optional initial query pattern */
  initialPattern?: string;
  /** Optional callback when query completes */
  onQueryComplete?: (results: QueryResponse) => void;
}

export function QueryExecutor({
  initialPattern = "",
  onQueryComplete,
}: QueryExecutorProps) {
  // State
  const [pattern, setPattern] = useState(initialPattern);
  const [selectedFile, setSelectedFile] = useState<{
    path: string;
    reference: string;
  } | null>(null);
  const [activeTab, setActiveTab] = useState<"interactive" | "file">(
    "interactive",
  );
  const [executionTime, setExecutionTime] = useState<number | undefined>();

  // Global state
  const { currentWorld, setCurrentWorld } = useDashboardStore();

  // API hooks
  const { data: worldsData, isLoading: worldsLoading } = useWorlds();
  const queryMutation = useQueryMutation();

  // Handle query execution
  const handleExecute = useCallback(() => {
    const queryPattern =
      activeTab === "interactive" ? pattern : selectedFile?.path;

    if (!queryPattern) {
      toast.error("Please enter a query pattern or select a file");
      return;
    }

    const startTime = performance.now();

    queryMutation.mutate(
      {
        pattern: queryPattern,
        world: currentWorld,
      },
      {
        onSuccess: (data) => {
          const endTime = performance.now();
          setExecutionTime(endTime - startTime);
          toast.success(
            `Query returned ${data.count} result${data.count !== 1 ? "s" : ""}`,
          );
          onQueryComplete?.(data);
        },
        onError: (error) => {
          setExecutionTime(undefined);
          toast.error("Query failed", { description: error.message });
        },
      },
    );
  }, [
    activeTab,
    pattern,
    selectedFile,
    currentWorld,
    queryMutation,
    onQueryComplete,
  ]);

  // Handle file selection
  const handleFileSelect = (path: string, reference: string) => {
    setSelectedFile({ path, reference });
    setActiveTab("file");
  };

  // Handle Enter key in input
  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleExecute();
    }
  };

  return (
    <div className="space-y-4">
      {/* Query Input Card */}
      <Card>
        <CardHeader className="pb-3">
          <div className="flex items-center justify-between">
            <CardTitle className="text-sm font-semibold">
              Query Executor
            </CardTitle>
            {/* World Selector */}
            <div className="flex items-center gap-2">
              <Label className="text-xs text-muted-foreground">World:</Label>
              <Select
                value={currentWorld}
                onValueChange={setCurrentWorld}
                disabled={worldsLoading}
              >
                <SelectTrigger className="h-8 w-32">
                  <SelectValue placeholder="Select world" />
                </SelectTrigger>
                <SelectContent>
                  {worldsData?.worlds.map((world) => (
                    <SelectItem key={world.id} value={world.id}>
                      {world.name}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>
          </div>
        </CardHeader>
        <CardContent className="space-y-4">
          <Tabs
            value={activeTab}
            onValueChange={(v) => setActiveTab(v as "interactive" | "file")}
          >
            <TabsList>
              <TabsTrigger value="interactive">Interactive</TabsTrigger>
              <TabsTrigger value="file">File</TabsTrigger>
            </TabsList>

            {/* Interactive Mode */}
            <TabsContent value="interactive" className="space-y-3">
              <div className="flex gap-2">
                <Input
                  className="font-mono flex-1"
                  value={pattern}
                  onChange={(e) => setPattern(e.target.value)}
                  onKeyDown={handleKeyDown}
                  placeholder="Enter query pattern (e.g., world(X), holds(sakana(M), W))"
                  aria-label="Query pattern"
                />
                <Button
                  onClick={handleExecute}
                  disabled={queryMutation.isPending || !pattern}
                  aria-label="Execute query"
                >
                  {queryMutation.isPending ? (
                    "Executing..."
                  ) : (
                    <>
                      <Play className="size-4 mr-1" />
                      Execute
                    </>
                  )}
                </Button>
              </div>
              <div className="text-xs text-muted-foreground">
                Press Enter to execute. Use variables like X, Y, Z for
                unification.
              </div>
            </TabsContent>

            {/* File Mode */}
            <TabsContent value="file" className="space-y-3">
              <div className="flex gap-2">
                <div className="flex-1 flex items-center gap-2 px-3 py-2 rounded-md border bg-muted/30">
                  {selectedFile ? (
                    <>
                      <FileCode className="size-4 text-primary" />
                      <span className="font-mono text-sm truncate">
                        {selectedFile.path}
                      </span>
                    </>
                  ) : (
                    <span className="text-muted-foreground text-sm">
                      No file selected
                    </span>
                  )}
                </div>
                <FilePicker onSelect={handleFileSelect} />
                <Button
                  onClick={handleExecute}
                  disabled={queryMutation.isPending || !selectedFile}
                  aria-label="Execute query"
                >
                  {queryMutation.isPending ? (
                    "Executing..."
                  ) : (
                    <>
                      <Play className="size-4 mr-1" />
                      Execute
                    </>
                  )}
                </Button>
              </div>
              {selectedFile && (
                <div className="text-xs text-muted-foreground">
                  Reference: {selectedFile.reference}
                </div>
              )}
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>

      {/* Results Display Card */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-sm font-semibold">Results</CardTitle>
        </CardHeader>
        <CardContent>
          <ResultsDisplay
            results={queryMutation.data ?? null}
            pattern={
              activeTab === "interactive" ? pattern : (selectedFile?.path ?? "")
            }
            executionTime={executionTime}
            isLoading={queryMutation.isPending}
          />
        </CardContent>
      </Card>

      {/* Error Display */}
      {queryMutation.error && (
        <Card className="border-destructive">
          <CardContent className="pt-4">
            <p className="text-destructive text-sm">
              Error: {queryMutation.error.message}
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  );
}

export default QueryExecutor;
