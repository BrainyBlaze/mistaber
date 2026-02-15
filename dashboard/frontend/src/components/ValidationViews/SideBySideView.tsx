/**
 * Side-by-side validation view for encoding workflow.
 *
 * Displays source text (Hebrew + English) alongside encoded ASP rules,
 * with synchronized scrolling to help validators compare original
 * halakhic texts with their logical encodings.
 */

import { useEffect, useRef, useState, useCallback } from "react";
import { AlertCircle, RefreshCw } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Label } from "@/components/ui/label";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Skeleton } from "@/components/ui/skeleton";
import { useSourceText, useEncoding } from "@/hooks/useEngine";

interface SideBySideViewProps {
  reference: string | null;
}

function LoadingSkeleton() {
  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center gap-4 p-2 border-b">
        <Skeleton className="h-6 w-48" data-testid="sidebyside-skeleton" />
        <Skeleton className="h-5 w-24" data-testid="sidebyside-skeleton" />
      </div>
      <div className="flex-1 flex min-h-0">
        <div className="flex-1 border-r flex flex-col min-w-0">
          <div className="p-2 bg-muted">
            <Skeleton className="h-5 w-24" data-testid="sidebyside-skeleton" />
          </div>
          <div className="p-4 space-y-4">
            <Skeleton
              className="h-6 w-full"
              data-testid="sidebyside-skeleton"
            />
            <Skeleton
              className="h-24 w-full"
              data-testid="sidebyside-skeleton"
            />
            <Skeleton
              className="h-16 w-full"
              data-testid="sidebyside-skeleton"
            />
          </div>
        </div>
        <div className="flex-1 flex flex-col min-w-0">
          <div className="p-2 bg-muted">
            <Skeleton className="h-5 w-28" data-testid="sidebyside-skeleton" />
          </div>
          <div className="p-4 space-y-2">
            <Skeleton
              className="h-4 w-full"
              data-testid="sidebyside-skeleton"
            />
            <Skeleton className="h-4 w-3/4" data-testid="sidebyside-skeleton" />
            <Skeleton className="h-4 w-5/6" data-testid="sidebyside-skeleton" />
            <Skeleton
              className="h-4 w-full"
              data-testid="sidebyside-skeleton"
            />
          </div>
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
        <h3 className="font-semibold text-lg">Failed to load data</h3>
        <p className="text-sm text-muted-foreground">
          Unable to fetch source text or encoding. Please try again.
        </p>
      </div>
      <Button variant="outline" onClick={onRetry}>
        <RefreshCw className="size-4 mr-2" />
        Retry
      </Button>
    </div>
  );
}

function SelectReferenceState() {
  return (
    <div className="flex flex-col items-center justify-center h-full gap-4 p-8 text-center">
      <div className="text-muted-foreground">
        <h3 className="font-semibold text-lg">Select a Reference</h3>
        <p className="text-sm">
          Choose a reference from the file explorer to view the source text and
          encoded rules side by side.
        </p>
      </div>
    </div>
  );
}

export function SideBySideView({ reference }: SideBySideViewProps) {
  const [syncScroll, setSyncScroll] = useState(true);
  const sourceRef = useRef<HTMLDivElement>(null);
  const rulesRef = useRef<HTMLDivElement>(null);
  const isScrollingRef = useRef(false);

  const {
    data: sourceData,
    isLoading: sourceLoading,
    isError: sourceError,
    refetch: refetchSource,
  } = useSourceText(reference);

  const {
    data: encodingData,
    isLoading: encodingLoading,
    isError: encodingError,
    refetch: refetchEncoding,
  } = useEncoding(reference);

  const isLoading = sourceLoading || encodingLoading;
  const isError = sourceError || encodingError;

  const handleRetry = useCallback(() => {
    refetchSource();
    refetchEncoding();
  }, [refetchSource, refetchEncoding]);

  // Handle synchronized scrolling
  const handleScroll = useCallback(
    (source: "left" | "right") => {
      if (!syncScroll || isScrollingRef.current) return;

      const sourcePanel =
        source === "left" ? sourceRef.current : rulesRef.current;
      const targetPanel =
        source === "left" ? rulesRef.current : sourceRef.current;

      if (!sourcePanel || !targetPanel) return;

      isScrollingRef.current = true;

      // Calculate scroll percentage
      const scrollPercentage =
        sourcePanel.scrollTop /
        (sourcePanel.scrollHeight - sourcePanel.clientHeight);

      // Apply to target panel
      targetPanel.scrollTop =
        scrollPercentage *
        (targetPanel.scrollHeight - targetPanel.clientHeight);

      // Reset the flag after a short delay
      requestAnimationFrame(() => {
        isScrollingRef.current = false;
      });
    },
    [syncScroll],
  );

  // Set up scroll listeners
  useEffect(() => {
    const sourcePanel = sourceRef.current;
    const rulesPanel = rulesRef.current;

    if (!sourcePanel || !rulesPanel) return;

    const handleSourceScroll = () => handleScroll("left");
    const handleRulesScroll = () => handleScroll("right");

    sourcePanel.addEventListener("scroll", handleSourceScroll);
    rulesPanel.addEventListener("scroll", handleRulesScroll);

    return () => {
      sourcePanel.removeEventListener("scroll", handleSourceScroll);
      rulesPanel.removeEventListener("scroll", handleRulesScroll);
    };
  }, [handleScroll]);

  // Show select reference state when no reference
  if (!reference) {
    return <SelectReferenceState />;
  }

  // Show loading state
  if (isLoading) {
    return <LoadingSkeleton />;
  }

  // Show error state
  if (isError) {
    return <ErrorState onRetry={handleRetry} />;
  }

  // Get combined encoding content from all files
  const encodingContent =
    encodingData?.files && encodingData.files.length > 0
      ? encodingData.files.map((f) => f.content).join("\n\n")
      : null;

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center gap-4 p-2 border-b">
        <h2 className="font-semibold">Side-by-Side View: {reference}</h2>
        <div className="flex items-center gap-2">
          <Checkbox
            id="sync-scroll"
            checked={syncScroll}
            onCheckedChange={(checked) => setSyncScroll(checked === true)}
          />
          <Label htmlFor="sync-scroll">Sync scroll</Label>
        </div>
      </div>

      {/* Main content area */}
      <div className="flex-1 flex min-h-0">
        {/* Source panel */}
        <div className="flex-1 border-r flex flex-col min-w-0">
          <div className="p-2 bg-muted text-sm font-medium border-b">
            Source Text
          </div>
          <ScrollArea className="flex-1">
            <div ref={sourceRef} className="p-4 overflow-auto h-full">
              {sourceData ? (
                <>
                  {/* Hebrew reference */}
                  <div
                    className="mb-4 text-lg font-semibold text-right"
                    dir="rtl"
                  >
                    {sourceData.metadata?.he_title ||
                      sourceData.sefaria_reference}
                  </div>

                  {/* Mechaber text */}
                  {sourceData.mechaber?.hebrew && (
                    <div
                      className="mb-6 text-lg leading-relaxed text-right"
                      dir="rtl"
                      style={{ fontFamily: "serif" }}
                    >
                      {sourceData.mechaber.hebrew}
                    </div>
                  )}

                  {/* Rema (Hagah) text */}
                  {sourceData.rema?.hebrew && (
                    <div className="mb-6">
                      <div className="text-xs text-muted-foreground mb-1">
                        Hagah (Rema):
                      </div>
                      <div
                        className="text-lg leading-relaxed text-right"
                        dir="rtl"
                        style={{ fontFamily: "serif" }}
                      >
                        {sourceData.rema.hebrew}
                      </div>
                    </div>
                  )}

                  {/* English translation */}
                  <div className="pt-4 border-t">
                    <div className="text-xs text-muted-foreground mb-2">
                      English Translation
                    </div>
                    {sourceData.mechaber?.english && (
                      <div className="text-sm leading-relaxed text-muted-foreground mb-4">
                        {sourceData.mechaber.english}
                      </div>
                    )}
                    {sourceData.rema?.english && (
                      <div className="text-sm leading-relaxed text-muted-foreground italic">
                        REMA: {sourceData.rema.english}
                      </div>
                    )}
                  </div>
                </>
              ) : (
                <div className="text-muted-foreground text-sm">
                  No source text available
                </div>
              )}
            </div>
          </ScrollArea>
        </div>

        {/* Rules panel */}
        <div className="flex-1 flex flex-col min-w-0">
          <div className="p-2 bg-muted text-sm font-medium border-b">
            Encoded Rules
          </div>
          <ScrollArea className="flex-1">
            <div ref={rulesRef} className="p-4 overflow-auto h-full">
              {encodingContent ? (
                <pre className="font-mono text-sm whitespace-pre-wrap break-words">
                  {encodingContent}
                </pre>
              ) : (
                <div className="text-muted-foreground text-sm">
                  No encoding available for this reference
                </div>
              )}
            </div>
          </ScrollArea>
        </div>
      </div>
    </div>
  );
}
