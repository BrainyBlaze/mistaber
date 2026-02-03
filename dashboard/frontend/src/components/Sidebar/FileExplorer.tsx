/**
 * FileExplorer - Shows ontology file tree from GraphQL backend.
 *
 * Displays .lp and .yaml files from the ontology directory structure.
 * Data comes from the ontologyFiles GraphQL query.
 */

import { useState, useMemo } from "react"
import { cn } from "@/lib/utils"
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible"
import { Button } from "@/components/ui/button"
import { Skeleton } from "@/components/ui/skeleton"
import {
  ChevronRight,
  ChevronDown,
  Folder,
  FolderOpen,
  FileText,
  FileCode,
  AlertCircle,
  RefreshCw,
} from "lucide-react"
import { useOntologyFiles } from "@/hooks/useGraphQL"
import type { OntologyFile } from "@/lib/graphql-operations"

interface FileNodeProps {
  node: OntologyFile
  depth: number
  onSelect?: (path: string) => void
}

function FileNodeItem({ node, depth, onSelect }: FileNodeProps) {
  // Default to open for root level (depth 0), closed for others
  const [isOpen, setIsOpen] = useState(depth === 0)

  const handleClick = () => {
    if (node.fileType === "FILE") {
      onSelect?.(node.path)
    }
  }

  if (node.fileType === "FILE") {
    const isLp = node.extension === "lp"
    const isYaml = node.extension === "yaml" || node.extension === "yml"
    const Icon = isLp || isYaml ? FileCode : FileText

    return (
      <button
        onClick={handleClick}
        className={cn(
          "flex items-center gap-1.5 w-full px-2 py-1 text-xs rounded-sm",
          "hover:bg-accent hover:text-accent-foreground",
          "text-left text-muted-foreground"
        )}
        style={{ paddingLeft: `${depth * 12 + 8}px` }}
      >
        <Icon className="size-3.5 shrink-0" />
        <span className="truncate">{node.name}</span>
      </button>
    )
  }

  // Sort children: folders first, then files, alphabetically within each group
  const sortedChildren = [...(node.children ?? [])].sort((a, b) => {
    if (a.fileType !== b.fileType) {
      return a.fileType === "DIRECTORY" ? -1 : 1
    }
    return a.name.localeCompare(b.name)
  })

  return (
    <Collapsible open={isOpen} onOpenChange={setIsOpen}>
      <CollapsibleTrigger asChild>
        <button
          className={cn(
            "flex items-center gap-1.5 w-full px-2 py-1 text-xs rounded-sm",
            "hover:bg-accent hover:text-accent-foreground",
            "text-left font-medium"
          )}
          style={{ paddingLeft: `${depth * 12 + 8}px` }}
        >
          {isOpen ? (
            <>
              <ChevronDown className="size-3 shrink-0" />
              <FolderOpen className="size-3.5 shrink-0 text-amber-500" />
            </>
          ) : (
            <>
              <ChevronRight className="size-3 shrink-0" />
              <Folder className="size-3.5 shrink-0 text-amber-500" />
            </>
          )}
          <span className="truncate">{node.name}</span>
        </button>
      </CollapsibleTrigger>
      <CollapsibleContent>
        {sortedChildren.map((child) => (
          <FileNodeItem
            key={child.path}
            node={child}
            depth={depth + 1}
            onSelect={onSelect}
          />
        ))}
      </CollapsibleContent>
    </Collapsible>
  )
}

function LoadingSkeleton() {
  return (
    <div className="py-1 px-2 space-y-1">
      {[1, 2, 3, 4].map((i) => (
        <div
          key={i}
          data-testid="file-skeleton"
          className="flex items-center gap-1.5 px-2 py-1"
        >
          <Skeleton className="size-3 shrink-0" />
          <Skeleton className="size-3.5 shrink-0" />
          <Skeleton className="h-4 flex-1" />
        </div>
      ))}
    </div>
  )
}

/**
 * Filter the file tree by a search query.
 * Includes a node if its name matches or any descendant matches.
 */
function filterTree(nodes: OntologyFile[], query: string): OntologyFile[] {
  if (!query.trim()) return nodes

  const lowerQuery = query.toLowerCase()

  function filterNode(node: OntologyFile): OntologyFile | null {
    if (node.fileType === "FILE") {
      return node.name.toLowerCase().includes(lowerQuery) ? node : null
    }

    const filteredChildren = node.children
      ?.map(filterNode)
      .filter((n): n is OntologyFile => n !== null)

    if (node.name.toLowerCase().includes(lowerQuery) || (filteredChildren && filteredChildren.length > 0)) {
      return { ...node, children: filteredChildren }
    }

    return null
  }

  return nodes.map(filterNode).filter((n): n is OntologyFile => n !== null)
}

interface FileExplorerProps {
  onFileSelect?: (path: string) => void
  filterQuery?: string
}

export function FileExplorer({ onFileSelect, filterQuery = "" }: FileExplorerProps) {
  const { data, isLoading, isError, refetch } = useOntologyFiles()

  const fileTree = useMemo(() => {
    if (!data || data.length === 0) return []
    return filterQuery ? filterTree(data, filterQuery) : data
  }, [data, filterQuery])

  if (isLoading) {
    return <LoadingSkeleton />
  }

  if (isError) {
    return (
      <div className="py-2 px-2">
        <div className="flex flex-col items-center gap-2 text-center py-2">
          <AlertCircle className="size-5 text-destructive" />
          <p className="text-xs text-muted-foreground">Failed to load files</p>
          <Button
            variant="outline"
            size="sm"
            onClick={() => refetch()}
            className="h-7 text-xs gap-1"
          >
            <RefreshCw className="size-3" />
            Retry
          </Button>
        </div>
      </div>
    )
  }

  if (!data || data.length === 0) {
    return (
      <div className="py-2 px-2">
        <p className="text-xs text-muted-foreground text-center py-2">
          No files found
        </p>
      </div>
    )
  }

  return (
    <div className="py-1">
      {fileTree.map((node) => (
        <FileNodeItem
          key={node.path}
          node={node}
          depth={0}
          onSelect={onFileSelect}
        />
      ))}
    </div>
  )
}
