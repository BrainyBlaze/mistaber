import { useMemo, useCallback, useRef, useState } from "react";
import { useOntologyGraph, useSessions } from "@/hooks/useGraphQL";
import {
  ForceGraph,
  OntologyToolbar,
  OntologyLegend,
  transformGraphData,
} from "@/components/ontology-visualizer";
import type { SelectedElement } from "@/components/ontology-visualizer";
import { useDashboardStore } from "@/stores/dashboardStore";
import { Skeleton } from "@/components/ui/skeleton";
import { Button } from "@/components/ui/button";
import { RefreshCw, Network } from "lucide-react";
import { useResizeObserver } from "@/hooks/useResizeObserver";

export function OntologyView() {
  const activeSessionId = useDashboardStore((s) => s.activeSessionId);
  const { data: sessions } = useSessions();
  const worktreePath =
    sessions?.find((s) => s.id === activeSessionId)?.worktreePath ?? null;
  const {
    data: graph,
    isLoading,
    isError,
    refetch,
  } = useOntologyGraph(worktreePath);
  const containerRef = useRef<HTMLDivElement>(null);
  const { width, height } = useResizeObserver(containerRef);
  const [forceKey, setForceKey] = useState(0);

  const ontologySelection = useDashboardStore((s) => s.ontologySelection);
  const setOntologySelection = useDashboardStore((s) => s.setOntologySelection);
  const ontologyDomainFilter = useDashboardStore((s) => s.ontologyDomainFilter);
  const ontologySearchQuery = useDashboardStore((s) => s.ontologySearchQuery);

  const graphData = useMemo(() => {
    if (!graph) return null;
    return transformGraphData(graph);
  }, [graph]);

  const handleSelect = useCallback(
    (element: SelectedElement) => {
      setOntologySelection(element);
    },
    [setOntologySelection],
  );

  const handleFitView = useCallback(() => {
    setForceKey((k) => k + 1);
  }, []);

  const handleResetLayout = useCallback(() => {
    setForceKey((k) => k + 1);
  }, []);

  const handleZoomIn = useCallback(() => {
    // TODO: expose zoom API from ForceGraph
  }, []);

  const handleZoomOut = useCallback(() => {
    // TODO: expose zoom API from ForceGraph
  }, []);

  const handleExportSvg = useCallback(() => {
    if (!containerRef.current) return;
    const svg = containerRef.current.querySelector("svg");
    if (!svg) return;
    const serializer = new XMLSerializer();
    const source = serializer.serializeToString(svg);
    const blob = new Blob([source], { type: "image/svg+xml" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "ontology-graph.svg";
    a.click();
    URL.revokeObjectURL(url);
  }, []);

  const ready =
    !isLoading && !isError && graphData && graphData.nodes.length > 0;

  return (
    <div className="h-full flex flex-col">
      {/* Toolbar — only when data is ready */}
      {ready && (
        <div className="p-2 border-b flex items-center justify-between">
          <div className="flex items-center gap-2">
            <Network className="size-4 text-muted-foreground" />
            <span className="text-sm font-medium">Ontology Graph</span>
            <span className="text-xs text-muted-foreground">
              {graphData.nodes.length} nodes · {graphData.links.length} edges
            </span>
          </div>
          <OntologyToolbar
            onFitView={handleFitView}
            onResetLayout={handleResetLayout}
            onZoomIn={handleZoomIn}
            onZoomOut={handleZoomOut}
            onExportSvg={handleExportSvg}
          />
        </div>
      )}

      {/* Container always renders so ResizeObserver attaches on mount */}
      <div ref={containerRef} className="flex-1 min-h-0 relative">
        {isLoading ? (
          <div className="h-full flex items-center justify-center">
            <div className="space-y-4 text-center">
              <Skeleton className="h-64 w-96 mx-auto" />
              <p className="text-sm text-muted-foreground">
                Loading ontology graph...
              </p>
            </div>
          </div>
        ) : isError ? (
          <div className="h-full flex items-center justify-center">
            <div className="text-center space-y-4">
              <Network className="size-12 mx-auto text-muted-foreground/50" />
              <p className="text-destructive">Failed to load ontology graph</p>
              <Button variant="outline" onClick={() => refetch()}>
                <RefreshCw className="size-4 mr-2" /> Retry
              </Button>
            </div>
          </div>
        ) : !graphData || graphData.nodes.length === 0 ? (
          <div className="h-full flex items-center justify-center">
            <div className="text-center">
              <Network className="size-12 mx-auto text-muted-foreground/50 mb-2" />
              <p className="text-muted-foreground">
                No ontology data available
              </p>
            </div>
          </div>
        ) : (
          <>
            <ForceGraph
              key={forceKey}
              data={graphData}
              width={width}
              height={height}
              selectedId={
                ontologySelection?.data
                  ? "id" in ontologySelection.data
                    ? ontologySelection.data.id
                    : null
                  : null
              }
              onSelect={handleSelect}
              domainFilter={ontologyDomainFilter}
              searchQuery={ontologySearchQuery}
            />
            <div className="absolute top-2 right-2">
              <OntologyLegend />
            </div>
          </>
        )}
      </div>
    </div>
  );
}
