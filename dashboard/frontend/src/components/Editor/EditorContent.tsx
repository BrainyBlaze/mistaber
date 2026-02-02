/**
 * EditorContent component for dynamic file loading.
 *
 * Parses reference from file path, fetches encoding data from API,
 * and displays the file content in MonacoEditor.
 */

import { useMemo } from 'react'
import { useEncoding } from '@/hooks/useEngine'
import { MonacoEditor } from './MonacoEditor'
import { ErrorState } from '@/components/ErrorState'
import { Skeleton } from '@/components/ui/skeleton'
import { FileQuestion } from 'lucide-react'

interface EditorContentProps {
  filePath: string
}

/**
 * Parse reference from file path.
 *
 * Handles multiple path formats:
 * - /corpus/yd/87/3/mechaber.lp -> YD 87:3
 * - /yd_87/base.lp -> YD 87
 * - /yd_89/seif_1.lp -> YD 89
 *
 * Returns null if path doesn't match expected format.
 */
function parseReferenceFromPath(filePath: string): string | null {
  // Try full corpus path: /corpus/{chelek}/{siman}/{seif}/filename
  const corpusMatch = filePath.match(/\/corpus\/([a-z]+)\/(\d+)\/(\d+)\//)
  if (corpusMatch) {
    const [, chelek, siman, seif] = corpusMatch
    return `${chelek.toUpperCase()} ${siman}:${seif}`
  }

  // Try simplified directory format: /yd_87/filename or yd_87/filename
  const simpleMatch = filePath.match(/\/?([a-z]+)_(\d+)\//)
  if (simpleMatch) {
    const [, chelek, siman] = simpleMatch
    return `${chelek.toUpperCase()} ${siman}`
  }

  return null
}

/**
 * Extract filename from path.
 */
function getFilenameFromPath(filePath: string): string {
  const parts = filePath.split('/')
  return parts[parts.length - 1] || ''
}

export function EditorContent({ filePath }: EditorContentProps) {
  const reference = useMemo(() => parseReferenceFromPath(filePath), [filePath])
  const filename = useMemo(() => getFilenameFromPath(filePath), [filePath])

  const { data, isLoading, isError, error, refetch } = useEncoding(reference)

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
    )
  }

  // Error state
  if (isError) {
    return (
      <ErrorState
        title="Failed to load file"
        message={error?.message || 'An unexpected error occurred while loading the file.'}
        onRetry={() => refetch()}
      />
    )
  }

  // Encoding not found
  if (data && !data.exists) {
    return (
      <div className="h-full flex flex-col items-center justify-center text-muted-foreground">
        <FileQuestion className="size-12 mb-4 opacity-50" />
        <p className="text-sm font-medium">Encoding not found</p>
        <p className="text-xs mt-1">
          No encoding exists for reference: {reference || filePath}
        </p>
      </div>
    )
  }

  // Find specific file in response
  const file = data?.files.find((f) => {
    // Match by exact path or by filename suffix
    return f.path === filePath || f.path.endsWith(`/${filename}`)
  })

  // File not found in encoding response
  if (data && !file) {
    return (
      <div className="h-full flex flex-col items-center justify-center text-muted-foreground">
        <FileQuestion className="size-12 mb-4 opacity-50" />
        <p className="text-sm font-medium">File not found</p>
        <p className="text-xs mt-1">
          The file <code className="bg-muted px-1 rounded">{filename}</code> was
          not found in encoding for {reference}
        </p>
      </div>
    )
  }

  // No data yet (shouldn't happen if not loading/error, but handle gracefully)
  if (!file) {
    return null
  }

  // Render editor with file content
  return (
    <div className="h-full">
      <MonacoEditor
        value={file.content}
        onChange={() => {}}
        filename={filename}
        readOnly
      />
    </div>
  )
}
