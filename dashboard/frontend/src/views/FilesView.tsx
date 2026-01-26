/**
 * Files View - Artifact browser with code display.
 *
 * Per design doc:
 * - Artifact browser (.mistaber-artifacts/, ontology/)
 * - Quick actions: View, Run Tests
 * - Code editor with HLL/ASP syntax highlighting
 * - Read-only by default
 */

import { useState } from "react"
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { ScrollArea } from "@/components/ui/scroll-area"
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible"
import { CodeEditor } from "@/components/CodeEditor"
import { FolderOpen } from "lucide-react"
import { EmptyState } from "@/components/EmptyState"
import { ListSkeleton } from "@/components/skeletons/ListSkeleton"
import { TextBlockSkeleton } from "@/components/skeletons/TextBlockSkeleton"
import { useArtifacts, useEncoding } from "@/hooks/useEngine"
import { useDashboardStore } from "@/stores/dashboardStore"
import type { CorpusReference } from "@/lib/api"

export function FilesView() {
  const { setCurrentReference } = useDashboardStore()
  const { data: artifacts, isLoading: artifactsLoading } = useArtifacts()
  const [selectedRef, setSelectedRef] = useState<string | null>(null)
  const [selectedFile, setSelectedFile] = useState<string | null>(null)
  const { data: encoding, isLoading: encodingLoading } = useEncoding(selectedRef)

  // Group artifacts by siman
  const groupedArtifacts = (artifacts ?? []).reduce<
    Record<string, CorpusReference[]>
  >((groups, ref) => {
    // Extract siman number from reference like "YD 87"
    const match = ref.reference.match(/^(YD)\s+(\d+)/)
    const key = match ? `Siman ${match[2]}` : "Other"
    if (!groups[key]) groups[key] = []
    groups[key].push(ref)
    return groups
  }, {})

  const handleSelectRef = (ref: CorpusReference) => {
    setSelectedRef(ref.reference)
    setSelectedFile(null)
  }

  const handleNavigateToRef = (reference: string) => {
    setCurrentReference(reference)
  }

  // Find the currently selected file content
  const selectedFileContent =
    encoding?.files.find((f) => f.name === selectedFile)?.content ?? null

  return (
    <div className="flex gap-4 h-full">
      {/* Left: File Browser */}
      <Card className="w-72 flex-shrink-0 flex flex-col">
        <CardHeader className="pb-2">
          <CardTitle className="text-lg">Artifact Browser</CardTitle>
        </CardHeader>
        <CardContent className="flex-1 overflow-hidden p-0">
          <ScrollArea className="h-full px-4 pb-4">
            {artifactsLoading ? (
              <ListSkeleton rows={6} showIcon />
            ) : artifacts && artifacts.length > 0 ? (
              <div className="space-y-1">
                {Object.entries(groupedArtifacts)
                  .sort(([a], [b]) => {
                    const numA = parseInt(a.replace("Siman ", ""))
                    const numB = parseInt(b.replace("Siman ", ""))
                    return numA - numB
                  })
                  .map(([group, refs]) => (
                    <Collapsible key={group} defaultOpen={refs.length <= 5}>
                      <CollapsibleTrigger className="flex items-center gap-2 w-full py-1.5 px-2 rounded hover:bg-muted text-sm font-medium transition-colors">
                        <span className="text-xs text-muted-foreground">▶</span>
                        {group}
                        <Badge variant="secondary" className="ml-auto text-xs">
                          {refs.length}
                        </Badge>
                      </CollapsibleTrigger>
                      <CollapsibleContent>
                        <div className="ml-4 space-y-0.5">
                          {refs.map((ref) => (
                            <button
                              key={ref.reference}
                              className={`w-full text-left px-2 py-1 rounded text-sm transition-colors ${
                                selectedRef === ref.reference
                                  ? "bg-primary text-primary-foreground"
                                  : "hover:bg-muted"
                              }`}
                              onClick={() => handleSelectRef(ref)}
                            >
                              <div className="flex items-center justify-between">
                                <span className="font-mono text-xs">
                                  {ref.directory}
                                </span>
                                <span className="text-xs text-muted-foreground">
                                  {ref.file_count} files
                                </span>
                              </div>
                            </button>
                          ))}
                        </div>
                      </CollapsibleContent>
                    </Collapsible>
                  ))}
              </div>
            ) : (
              <EmptyState
                icon={FolderOpen}
                title="No artifacts"
                description="Run the encoder to generate LP files and other artifacts."
                hint="Run: mistaber load <reference> to load artifacts"
              />
            )}
          </ScrollArea>
        </CardContent>
      </Card>

      {/* Right: File Content */}
      <div className="flex-1 flex flex-col gap-4 min-w-0">
        {selectedRef ? (
          <>
            {/* File header with actions */}
            <Card>
              <CardContent className="py-3 flex items-center justify-between">
                <div>
                  <h3 className="font-semibold">{selectedRef}</h3>
                  <p className="text-xs text-muted-foreground">
                    {encoding?.files.length ?? 0} LP files
                    {encoding?.rules.length
                      ? ` · ${encoding.rules.length} rules`
                      : ""}
                    {encoding?.predicates_used.length
                      ? ` · ${encoding.predicates_used.length} predicates`
                      : ""}
                  </p>
                </div>
                <div className="flex gap-2">
                  <Button
                    variant="outline"
                    size="sm"
                    onClick={() => handleNavigateToRef(selectedRef)}
                  >
                    Open in Sources
                  </Button>
                </div>
              </CardContent>
            </Card>

            {/* File tabs */}
            {encodingLoading ? (
              <TextBlockSkeleton lines={8} />
            ) : encoding?.exists ? (
              <>
                <div className="flex gap-1 border-b pb-0">
                  {encoding.files.map((f) => (
                    <button
                      key={f.name}
                      className={`px-3 py-1.5 text-sm rounded-t border border-b-0 transition-colors ${
                        selectedFile === f.name
                          ? "bg-background font-medium"
                          : "bg-muted/50 text-muted-foreground hover:bg-muted"
                      }`}
                      onClick={() => setSelectedFile(f.name)}
                    >
                      {f.name}
                    </button>
                  ))}
                </div>

                {/* Code display */}
                {selectedFileContent !== null ? (
                  <div className="flex-1 min-h-0">
                    <CodeEditor
                      value={selectedFileContent}
                      language="asp"
                      readOnly
                      height="100%"
                      showLineNumbers
                    />
                  </div>
                ) : (
                  <EmptyState
                    icon={FolderOpen}
                    title="Select a file"
                    description="Click a file tab above to view its contents."
                  />
                )}

                {/* Extracted rules summary */}
                {encoding.rules.length > 0 && (
                  <Card>
                    <CardHeader className="pb-2">
                      <CardTitle className="text-sm font-semibold">
                        Extracted Rules ({encoding.rules.length})
                      </CardTitle>
                    </CardHeader>
                    <CardContent className="p-0">
                      <ScrollArea className="max-h-48">
                        <div className="px-4 pb-3 space-y-1">
                          {encoding.rules.map((rule, i) => (
                            <div
                              key={i}
                              className="flex items-start gap-2 text-xs font-mono py-1 border-b border-muted last:border-0"
                            >
                              <Badge
                                variant={
                                  rule.type === "fact"
                                    ? "default"
                                    : "secondary"
                                }
                                className="text-[10px] mt-0.5 flex-shrink-0"
                              >
                                {rule.type}
                              </Badge>
                              <span className="text-muted-foreground break-all">
                                {rule.head}
                                {rule.body ? ` :- ${rule.body}` : ""}
                              </span>
                            </div>
                          ))}
                        </div>
                      </ScrollArea>
                    </CardContent>
                  </Card>
                )}

                {/* Predicates used */}
                {encoding.predicates_used.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    <span className="text-xs text-muted-foreground mr-1 py-1">
                      Predicates:
                    </span>
                    {encoding.predicates_used.map((pred) => (
                      <Badge
                        key={pred}
                        variant="outline"
                        className="text-xs font-mono"
                      >
                        {pred}
                      </Badge>
                    ))}
                  </div>
                )}
              </>
            ) : (
              <EmptyState
                icon={FolderOpen}
                title="No encoding found"
                description={`No encoding found for ${selectedRef}.`}
              />
            )}
          </>
        ) : (
          <div className="flex-1 flex items-center justify-center">
            <EmptyState
              icon={FolderOpen}
              title="Select an artifact"
              description="Choose an artifact from the browser to view its contents."
            />
          </div>
        )}
      </div>
    </div>
  )
}

export default FilesView
