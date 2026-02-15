/**
 * EditorContent component for dynamic file loading.
 *
 * Fetches file content from GraphQL backend and displays in MonacoEditor.
 */

import { useMemo } from "react";
import { useFileContent } from "@/hooks/useGraphQL";
import { MonacoEditor } from "./MonacoEditor";
import { MarkdownPreview } from "./MarkdownPreview";
import { ErrorState } from "@/components/ErrorState";
import { Skeleton } from "@/components/ui/skeleton";
import { FileQuestion } from "lucide-react";

interface EditorContentProps {
  filePath: string;
}

/**
 * Extract filename from path.
 */
function getFilenameFromPath(filePath: string): string {
  const parts = filePath.split("/");
  return parts[parts.length - 1] || filePath;
}

export function EditorContent({ filePath }: EditorContentProps) {
  const filename = useMemo(() => getFilenameFromPath(filePath), [filePath]);

  const {
    data: content,
    isLoading,
    isError,
    error,
    refetch,
  } = useFileContent(filePath);

  // Loading state
  if (isLoading) {
    return (
      <div
        data-testid="editor-loading-skeleton"
        className="h-full flex flex-col gap-2 p-4"
      >
        <Skeleton className="h-4 w-48" />
        <Skeleton className="h-4 w-full" />
        <Skeleton className="h-4 w-full" />
        <Skeleton className="h-4 w-3/4" />
        <Skeleton className="h-4 w-full" />
        <Skeleton className="h-4 w-2/3" />
        <Skeleton className="flex-1" />
      </div>
    );
  }

  // Error state
  if (isError) {
    return (
      <ErrorState
        title="Failed to load file"
        message={
          error?.message ||
          "An unexpected error occurred while loading the file."
        }
        onRetry={() => refetch()}
      />
    );
  }

  // File not found
  if (content === null || content === undefined) {
    return (
      <div className="h-full flex flex-col items-center justify-center text-muted-foreground">
        <FileQuestion className="size-12 mb-4 opacity-50" />
        <p className="text-sm font-medium">File not found</p>
        <p className="text-xs mt-1">
          Could not load:{" "}
          <code className="bg-muted px-1 rounded">{filePath}</code>
        </p>
      </div>
    );
  }

  // Render markdown files as preview, everything else in code editor
  const isMarkdown = filename.endsWith(".md");

  if (isMarkdown) {
    return (
      <div className="h-full">
        <MarkdownPreview content={content} />
      </div>
    );
  }

  return (
    <div className="h-full">
      <MonacoEditor
        value={content}
        onChange={() => {}}
        filename={filename}
        readOnly
      />
    </div>
  );
}
