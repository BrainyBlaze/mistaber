/**
 * File Picker Component
 *
 * Dialog for selecting .lp files from corpus artifacts.
 * Shows available files organized by reference.
 */

import { useState } from "react";
import { Button } from "@/components/ui/button";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Badge } from "@/components/ui/badge";
import { useArtifacts } from "@/hooks/useEngine";
import { FileCode, FolderOpen, Loader2 } from "lucide-react";

export interface FilePickerProps {
  /** Callback when a file is selected */
  onSelect: (filePath: string, reference: string) => void;
  /** Optional trigger button - defaults to "Select File" */
  trigger?: React.ReactNode;
}

export function FilePicker({ onSelect, trigger }: FilePickerProps) {
  const [open, setOpen] = useState(false);
  const { data: artifacts, isLoading, error } = useArtifacts();

  // Filter to only show .lp files
  const lpArtifacts = artifacts?.filter((artifact) =>
    artifact.files.some((f) => f.endsWith(".lp")),
  );

  const handleSelect = (reference: string, file: string) => {
    // Construct full path from artifact directory and file
    const artifact = artifacts?.find((a) => a.reference === reference);
    if (artifact) {
      const filePath = `${artifact.directory}/${file}`;
      onSelect(filePath, reference);
      setOpen(false);
    }
  };

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        {trigger ?? (
          <Button variant="outline" aria-label="Select file">
            <FolderOpen className="size-4 mr-2" />
            Select File
          </Button>
        )}
      </DialogTrigger>
      <DialogContent className="sm:max-w-lg">
        <DialogHeader>
          <DialogTitle>Select Query File</DialogTitle>
          <DialogDescription>
            Choose a .lp file from the corpus artifacts to execute
          </DialogDescription>
        </DialogHeader>

        {isLoading && (
          <div className="flex items-center justify-center py-8">
            <Loader2 className="size-6 animate-spin text-muted-foreground" />
          </div>
        )}

        {error && (
          <div className="py-4 text-center text-destructive">
            Failed to load artifacts: {error.message}
          </div>
        )}

        {lpArtifacts && lpArtifacts.length === 0 && (
          <div className="py-8 text-center text-muted-foreground">
            No .lp files found in artifacts
          </div>
        )}

        {lpArtifacts && lpArtifacts.length > 0 && (
          <ScrollArea className="h-[400px] pr-4">
            <div className="space-y-4">
              {lpArtifacts.map((artifact) => {
                const lpFiles = artifact.files.filter((f) => f.endsWith(".lp"));
                return (
                  <div key={artifact.reference} className="space-y-2">
                    <div className="flex items-center gap-2">
                      <FolderOpen className="size-4 text-muted-foreground" />
                      <span className="font-medium">{artifact.reference}</span>
                      <Badge variant="secondary" className="text-xs">
                        {lpFiles.length} file{lpFiles.length !== 1 ? "s" : ""}
                      </Badge>
                    </div>
                    <div className="ml-6 space-y-1">
                      {lpFiles.map((file) => (
                        <button
                          key={file}
                          className="flex w-full items-center gap-2 rounded-md px-2 py-1.5 text-sm hover:bg-muted transition-colors text-left"
                          onClick={() => handleSelect(artifact.reference, file)}
                        >
                          <FileCode className="size-4 text-primary" />
                          <span className="font-mono text-sm">{file}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          </ScrollArea>
        )}
      </DialogContent>
    </Dialog>
  );
}

export default FilePicker;
