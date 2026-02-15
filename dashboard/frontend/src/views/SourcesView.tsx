/**
 * Sources View - Side-by-side source text and encoding verification.
 *
 * Displays:
 * - Hebrew source text (Mechaber, Rema) with Sefaria integration
 * - Encoded rules in LP format
 * - Commentary references
 * - Predicate usage analysis
 */

import { useState, useEffect, useMemo } from "react";
import { useQuery } from "@tanstack/react-query";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { CodeEditor } from "@/components/CodeEditor";
import { BookOpen, Copy, Clipboard, ExternalLink } from "lucide-react";
import { ViewContextMenu } from "@/components/ViewContextMenu";
import type { ContextAction } from "@/components/ViewContextMenu";
import { EmptyState } from "@/components/EmptyState";
import { ErrorState } from "@/components/ErrorState";
import { TextBlockSkeleton } from "@/components/skeletons/TextBlockSkeleton";
import { LoadingSpinner } from "@/components/LoadingSpinner";
import { api } from "@/lib/api";
import { useDashboardStore } from "@/stores/dashboardStore";
import { useHighlightStore } from "@/stores/highlightStore";
import { cn } from "@/lib/utils";

/** Split Hebrew text into sentence-level segments for highlighting. */
function splitIntoSegments(text: string): string[] {
  const segments = text.split(/(?<=[.׃:])\s+/).filter(Boolean);
  return segments.length > 0 ? segments : [text];
}

export function SourcesView() {
  const { currentReference, setCurrentReference } = useDashboardStore();
  const [internalSelectedFile, setInternalSelectedFile] = useState<
    string | null
  >(null);

  // Fetch available references
  const {
    data: artifacts,
    isLoading: artifactsLoading,
    error: artifactsError,
    refetch: refetchArtifacts,
  } = useQuery({
    queryKey: ["artifacts"],
    queryFn: () => api.listArtifacts(),
  });

  // Fetch encoding for current reference
  const {
    data: encoding,
    isLoading: encodingLoading,
    error: encodingError,
  } = useQuery({
    queryKey: ["encoding", currentReference],
    queryFn: () => api.getEncoding(currentReference),
    enabled: !!currentReference,
  });

  // Fetch source text for current reference
  const {
    data: sourceText,
    isLoading: sourceLoading,
    error: sourceError,
  } = useQuery({
    queryKey: ["sourceText", currentReference],
    queryFn: () => api.getSourceText(currentReference),
    enabled: !!currentReference,
  });

  // Auto-select first artifact if none selected
  useEffect(() => {
    if (!currentReference && artifacts && artifacts.length > 0) {
      setCurrentReference(artifacts[0].reference);
    }
  }, [artifacts, currentReference, setCurrentReference]);

  // Compute selected file based on reference and encoding
  const selectedFile = useMemo(() => {
    // If reference changed or no file selected, use first file from encoding
    if (encoding?.files.length) {
      // If user has manually selected a file and it exists in current encoding, keep it
      if (
        internalSelectedFile &&
        encoding.files.find((f) => f.name === internalSelectedFile)
      ) {
        return internalSelectedFile;
      }
      // Otherwise default to first file
      return encoding.files[0].name;
    }
    return null;
  }, [encoding, internalSelectedFile]);

  const isLoading = encodingLoading || sourceLoading;

  // Get currently selected file content
  const selectedFileContent =
    encoding?.files.find((f) => f.name === selectedFile)?.content ||
    encoding?.files[0]?.content ||
    "";

  const {
    highlightedRuleId,
    highlightedSourceSegment,
    setHighlightedRule,
    setHighlightedSource,
    setMappings,
    clearHighlight,
  } = useHighlightStore();

  // Count source segments
  const sourceSegmentCount = useMemo(() => {
    if (!sourceText?.mechaber?.hebrew) return 0;
    return splitIntoSegments(sourceText.mechaber.hebrew).length;
  }, [sourceText]);

  // Build rule-to-source mappings when encoding data loads
  useEffect(() => {
    if (!encoding?.rules || sourceSegmentCount === 0) {
      setMappings({}, {});
      return;
    }

    const ruleToSource: Record<string, number[]> = {};
    const sourceToRule: Record<number, string[]> = {};
    const totalRules = encoding.rules.length;

    encoding.rules.forEach((_, idx) => {
      const ruleId = `rule-${idx}`;
      const segmentIdx = Math.min(
        Math.floor((idx / totalRules) * sourceSegmentCount),
        sourceSegmentCount - 1,
      );
      ruleToSource[ruleId] = [segmentIdx];
      if (!sourceToRule[segmentIdx]) sourceToRule[segmentIdx] = [];
      sourceToRule[segmentIdx].push(ruleId);
    });

    setMappings(ruleToSource, sourceToRule);
    return () => clearHighlight();
  }, [encoding, sourceSegmentCount, setMappings, clearHighlight]);

  // Compute highlighted lines from rule ID
  const highlightedCodeLines = useMemo(() => {
    if (!highlightedRuleId || !encoding?.rules) return [];
    const ruleIdx = parseInt(highlightedRuleId.replace("rule-", ""), 10);
    if (isNaN(ruleIdx)) return [];

    const rule = encoding.rules[ruleIdx];
    if (!rule) return [];

    const lines = selectedFileContent.split("\n");
    const matchingLines: number[] = [];
    lines.forEach((line, lineIdx) => {
      if (line.includes(rule.head)) {
        matchingLines.push(lineIdx);
      }
    });
    return matchingLines;
  }, [highlightedRuleId, encoding, selectedFileContent]);

  return (
    <div className="flex gap-4 h-full min-h-0">
      {/* Left Panel - Source Text */}
      <div className="flex-1 flex flex-col min-w-0">
        <Card className="flex-1 flex flex-col min-h-0">
          <CardHeader className="pb-3 flex-shrink-0">
            <CardTitle className="text-sm font-semibold flex items-center justify-between">
              <span>Hebrew Source</span>
              <Select
                value={currentReference || ""}
                onValueChange={setCurrentReference}
              >
                <SelectTrigger className="w-44">
                  <SelectValue placeholder="Select reference" />
                </SelectTrigger>
                <SelectContent>
                  {artifactsLoading && (
                    <SelectItem value="_loading" disabled>
                      <LoadingSpinner size="sm" />
                    </SelectItem>
                  )}
                  {artifacts?.map((ref) => (
                    <SelectItem key={ref.directory} value={ref.reference}>
                      {ref.reference}
                      <span className="text-muted-foreground ml-2">
                        ({ref.file_count} files)
                      </span>
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </CardTitle>
          </CardHeader>
          <CardContent className="flex-1 overflow-auto">
            {artifactsError && (
              <ErrorState
                message="Failed to load source artifacts. Check that the engine is running."
                onRetry={() => refetchArtifacts()}
              />
            )}
            {isLoading ? (
              <TextBlockSkeleton lines={10} rtl />
            ) : sourceText ? (
              <div className="space-y-4">
                {/* Mechaber Text */}
                {(() => {
                  const sourceActions: ContextAction[] = sourceText
                    ? [
                        {
                          label: "Copy Hebrew Text",
                          icon: Copy,
                          onClick: () => {
                            if (sourceText.mechaber?.hebrew) {
                              navigator.clipboard.writeText(
                                sourceText.mechaber.hebrew,
                              );
                            }
                          },
                          disabled: !sourceText.mechaber?.hebrew,
                        },
                        {
                          label: "Copy Reference",
                          icon: Clipboard,
                          onClick: () => {
                            if (currentReference)
                              navigator.clipboard.writeText(currentReference);
                          },
                        },
                        {
                          label: "Open on Sefaria",
                          icon: ExternalLink,
                          onClick: () => {
                            if (sourceText.sefaria_url)
                              window.open(sourceText.sefaria_url, "_blank");
                          },
                          separator: true,
                        },
                      ]
                    : [];
                  return (
                    <ViewContextMenu actions={sourceActions}>
                      <div className="p-4 border rounded-lg bg-card">
                        <div className="flex items-center gap-2 mb-3">
                          <Badge className="bg-status-info">Mechaber</Badge>
                          <span className="text-sm text-muted-foreground">
                            {sourceText.sefaria_reference}
                          </span>
                        </div>
                        {sourceText.mechaber?.hebrew ? (
                          <div
                            className="text-lg leading-loose font-serif"
                            dir="rtl"
                            lang="he"
                          >
                            {splitIntoSegments(sourceText.mechaber.hebrew).map(
                              (segment, idx) => (
                                <span
                                  key={idx}
                                  className={cn(
                                    "cursor-pointer rounded px-0.5 transition-colors",
                                    highlightedSourceSegment === idx
                                      ? "bg-status-warning-soft ring-1 ring-status-warning"
                                      : "hover:bg-muted/50",
                                  )}
                                  onClick={() => setHighlightedSource(idx)}
                                >
                                  {segment}{" "}
                                </span>
                              ),
                            )}
                          </div>
                        ) : (
                          <p className="text-muted-foreground">
                            Hebrew text not available.{" "}
                            <a
                              href={sourceText.sefaria_url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="text-primary hover:underline"
                            >
                              View on Sefaria →
                            </a>
                          </p>
                        )}
                        {sourceText.mechaber?.english && (
                          <p className="mt-3 text-sm text-muted-foreground italic border-t pt-3">
                            {sourceText.mechaber.english}
                          </p>
                        )}
                      </div>
                    </ViewContextMenu>
                  );
                })()}

                {/* Rema Text */}
                {sourceText.rema?.hebrew && (
                  <div className="p-4 border rounded-lg bg-muted/30">
                    <div className="flex items-center gap-2 mb-3">
                      <Badge
                        variant="outline"
                        className="border-status-success text-status-success"
                      >
                        Rema
                      </Badge>
                    </div>
                    <p
                      className="text-lg leading-loose font-serif"
                      dir="rtl"
                      lang="he"
                    >
                      {sourceText.rema.hebrew}
                    </p>
                    {sourceText.rema?.english && (
                      <p className="mt-3 text-sm text-muted-foreground italic border-t pt-3">
                        {sourceText.rema.english}
                      </p>
                    )}
                  </div>
                )}

                {/* API Error Notice */}
                {sourceText.metadata?.api_error && (
                  <div className="p-3 border border-status-warning-muted bg-status-warning-soft rounded-lg">
                    <div className="text-sm text-status-warning">
                      <span className="font-medium">Note:</span> Could not fetch
                      text from Sefaria API. Using direct link instead.
                    </div>
                  </div>
                )}

                {/* Commentaries */}
                {sourceText.commentaries.length > 0 && (
                  <div className="pt-4 border-t">
                    <div className="text-sm font-medium mb-3">
                      Available Commentaries
                    </div>
                    <div className="flex gap-2 flex-wrap">
                      {sourceText.commentaries.map((comm) =>
                        comm.sefaria_url ? (
                          <a
                            key={comm.code}
                            href={comm.sefaria_url}
                            target="_blank"
                            rel="noopener noreferrer"
                            className="no-underline"
                          >
                            <Badge
                              variant={
                                comm.has_encoding ? "default" : "outline"
                              }
                              className="cursor-pointer hover:bg-muted transition-colors"
                            >
                              {comm.name}
                              {comm.has_encoding && (
                                <span className="ml-1 text-status-success">
                                  ✓
                                </span>
                              )}
                              <span className="ml-1 text-xs opacity-60">↗</span>
                            </Badge>
                          </a>
                        ) : (
                          <Badge
                            key={comm.code}
                            variant={comm.has_encoding ? "default" : "outline"}
                            className="cursor-default"
                          >
                            {comm.name}
                            {comm.has_encoding && (
                              <span className="ml-1 text-status-success">
                                ✓
                              </span>
                            )}
                          </Badge>
                        ),
                      )}
                    </div>
                    <p className="text-xs text-muted-foreground mt-2">
                      ✓ = Encoding available in corpus • Click to view on
                      Sefaria
                    </p>
                  </div>
                )}

                {/* Sefaria Link */}
                <div className="pt-4 flex gap-2">
                  <Button variant="outline" size="sm" asChild>
                    <a
                      href={sourceText.sefaria_url}
                      target="_blank"
                      rel="noopener noreferrer"
                    >
                      Open in Sefaria →
                    </a>
                  </Button>
                </div>
              </div>
            ) : currentReference ? (
              sourceError ? (
                <ErrorState message="Failed to load source text. Check that the engine is running." />
              ) : (
                <EmptyState
                  icon={BookOpen}
                  title="No source text"
                  description="No source text available for this reference."
                />
              )
            ) : (
              <EmptyState
                icon={BookOpen}
                title="No reference selected"
                description="Select a reference to view source text."
              />
            )}
          </CardContent>
        </Card>
      </div>

      {/* Right Panel - Encoding */}
      <div className="flex-1 flex flex-col min-w-0">
        <Card className="flex-1 flex flex-col min-h-0">
          <CardHeader className="pb-3 flex-shrink-0">
            <CardTitle className="text-sm font-semibold flex items-center justify-between">
              <span>Encoded Rules</span>
              {encoding?.exists && (
                <Badge variant="secondary">
                  {encoding.files.length} file
                  {encoding.files.length !== 1 ? "s" : ""}
                </Badge>
              )}
            </CardTitle>
          </CardHeader>
          <CardContent className="flex-1 flex flex-col min-h-0">
            {isLoading ? (
              <TextBlockSkeleton lines={8} />
            ) : encoding?.exists ? (
              <Tabs
                defaultValue="code"
                className="flex-1 flex flex-col min-h-0"
              >
                <TabsList className="w-full justify-start flex-shrink-0">
                  <TabsTrigger value="code">Code</TabsTrigger>
                  <TabsTrigger value="rules">
                    Rules ({encoding.rules.length})
                  </TabsTrigger>
                  <TabsTrigger value="predicates">
                    Predicates ({encoding.predicates_used.length})
                  </TabsTrigger>
                </TabsList>

                <TabsContent
                  value="code"
                  className="flex-1 flex flex-col mt-4 min-h-0"
                >
                  {/* File Selector */}
                  {encoding.files.length > 1 && (
                    <Select
                      value={selectedFile || encoding.files[0]?.name}
                      onValueChange={setInternalSelectedFile}
                    >
                      <SelectTrigger className="mb-3">
                        <SelectValue />
                      </SelectTrigger>
                      <SelectContent>
                        {encoding.files.map((file) => (
                          <SelectItem key={file.name} value={file.name}>
                            {file.name}
                          </SelectItem>
                        ))}
                      </SelectContent>
                    </Select>
                  )}

                  {/* Code Editor */}
                  <div className="flex-1 min-h-0">
                    <CodeEditor
                      value={selectedFileContent}
                      language="asp"
                      height="100%"
                      className="h-full"
                      highlightedLines={highlightedCodeLines}
                      onLineClick={(lineIdx) => {
                        const lines = selectedFileContent.split("\n");
                        const line = lines[lineIdx];
                        if (!line || !encoding?.rules) return;
                        const ruleIdx = encoding.rules.findIndex((r) =>
                          line.includes(r.head),
                        );
                        if (ruleIdx >= 0) {
                          setHighlightedRule(`rule-${ruleIdx}`);
                        }
                      }}
                    />
                  </div>
                </TabsContent>

                <TabsContent value="rules" className="flex-1 min-h-0 mt-4">
                  <ScrollArea className="h-full">
                    <div className="space-y-2 pr-4">
                      {encoding.rules.map((rule, i) => (
                        <div
                          key={i}
                          className="p-3 bg-muted rounded-lg font-mono text-sm"
                        >
                          <div className="flex items-start gap-2">
                            <Badge
                              variant={
                                rule.type === "fact" ? "default" : "secondary"
                              }
                              className="text-xs flex-shrink-0"
                            >
                              {rule.type}
                            </Badge>
                            <div className="min-w-0 flex-1">
                              <span className="text-status-info break-all">
                                {rule.head}
                              </span>
                              {rule.body && (
                                <>
                                  <span className="text-status-warning">
                                    {" "}
                                    :-{" "}
                                  </span>
                                  <span className="text-muted-foreground break-all">
                                    {rule.body}
                                  </span>
                                </>
                              )}
                            </div>
                          </div>
                        </div>
                      ))}
                      {encoding.rules.length === 0 && (
                        <EmptyState
                          icon={BookOpen}
                          title="No rules extracted"
                          description="This encoding does not contain any extractable rules."
                        />
                      )}
                    </div>
                  </ScrollArea>
                </TabsContent>

                <TabsContent value="predicates" className="flex-1 min-h-0 mt-4">
                  <ScrollArea className="h-full">
                    <div className="flex flex-wrap gap-2 pr-4">
                      {encoding.predicates_used.map((pred) => (
                        <Badge
                          key={pred}
                          variant="outline"
                          className="font-mono cursor-default hover:bg-muted transition-colors"
                        >
                          {pred}
                        </Badge>
                      ))}
                      {encoding.predicates_used.length === 0 && (
                        <EmptyState
                          icon={BookOpen}
                          title="No predicates found"
                          description="This encoding does not use any predicates."
                        />
                      )}
                    </div>
                    <div className="mt-4 pt-4 border-t">
                      <p className="text-xs text-muted-foreground">
                        {encoding.predicates_used.length} unique predicates used
                        in this encoding. Click a predicate in the Query Builder
                        to explore its definition and usage.
                      </p>
                    </div>
                  </ScrollArea>
                </TabsContent>
              </Tabs>
            ) : currentReference ? (
              encodingError ? (
                <ErrorState message="Failed to load encoding. Check that the engine is running." />
              ) : (
                <EmptyState
                  icon={BookOpen}
                  title="No encoding found"
                  description={`No encoding found for ${currentReference}.`}
                />
              )
            ) : (
              <EmptyState
                icon={BookOpen}
                title="No reference selected"
                description="Select a reference to view encoding."
              />
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

export default SourcesView;
