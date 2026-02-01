/**
 * FileExplorer - Shows file tree from live artifacts API.
 *
 * Transforms CorpusReference[] from useArtifacts() into a hierarchical
 * file tree structure. Each reference's directory path creates nested
 * folders, with files inside the leaf folders.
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
import { useArtifacts } from "@/hooks/useEngine"
import type { CorpusReference } from "@/lib/api"

interface FileNode {
  name: string
  type: "file" | "folder"
  path: string
  children?: FileNode[]
}

/**
 * Transform CorpusReference[] into a hierarchical FileNode tree.
 *
 * Creates nested folder structure from directory paths and places
 * files inside their corresponding leaf folders.
 */
function transformArtifactsToTree(artifacts: CorpusReference[]): FileNode[] {
  // Use a nested structure to build the tree
  interface TreeBuilder {
    [key: string]: {
      node: FileNode
      children: TreeBuilder
    }
  }

  const root: TreeBuilder = {}

  for (const artifact of artifacts) {
    // Parse directory path, removing leading slash
    // e.g., "/corpus/yd/87/1" -> ["corpus", "yd", "87", "1"]
    const pathParts = artifact.directory.replace(/^\//, "").split("/")

    let current = root
    let currentPath = ""

    // Create or traverse folder hierarchy
    for (let i = 0; i < pathParts.length; i++) {
      const part = pathParts[i]
      currentPath = currentPath ? `${currentPath}/${part}` : `/${part}`

      if (!current[part]) {
        current[part] = {
          node: {
            name: part,
            type: "folder",
            path: currentPath,
            children: [],
          },
          children: {},
        }
      }

      // If at leaf folder, add files
      if (i === pathParts.length - 1) {
        const existingFileNames = new Set(
          current[part].node.children
            ?.filter((c) => c.type === "file")
            .map((c) => c.name) ?? []
        )

        for (const fileName of artifact.files) {
          if (!existingFileNames.has(fileName)) {
            current[part].node.children!.push({
              name: fileName,
              type: "file",
              path: `${currentPath}/${fileName}`,
            })
          }
        }
      }

      current = current[part].children
    }
  }

  // Convert TreeBuilder to FileNode[] recursively
  function buildNodeArray(builder: TreeBuilder): FileNode[] {
    return Object.values(builder)
      .map(({ node, children }) => {
        const childNodes = buildNodeArray(children)
        // Merge folder children from nested structure with any file children already added
        const folderChildren = node.children?.filter((c) => c.type === "file") ?? []
        return {
          ...node,
          children: [...childNodes, ...folderChildren],
        }
      })
      .sort((a, b) => a.name.localeCompare(b.name))
  }

  return buildNodeArray(root)
}

interface FileNodeProps {
  node: FileNode
  depth: number
  onSelect?: (path: string) => void
}

function FileNodeItem({ node, depth, onSelect }: FileNodeProps) {
  // Default to open for root level (depth 0), closed for others
  const initialOpen = depth === 0
  const [isOpen, setIsOpen] = useState(initialOpen)

  const handleClick = () => {
    if (node.type === "file") {
      onSelect?.(node.path)
    }
  }

  if (node.type === "file") {
    const isLp = node.name.endsWith(".lp")
    const isYaml = node.name.endsWith(".yaml") || node.name.endsWith(".yml")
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
    if (a.type !== b.type) {
      return a.type === "folder" ? -1 : 1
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
function filterTree(nodes: FileNode[], query: string): FileNode[] {
  if (!query.trim()) return nodes

  const lowerQuery = query.toLowerCase()

  function nodeMatches(node: FileNode): boolean {
    if (node.name.toLowerCase().includes(lowerQuery)) return true
    if (node.children) {
      return node.children.some(nodeMatches)
    }
    return false
  }

  function filterNode(node: FileNode): FileNode | null {
    if (node.type === "file") {
      return node.name.toLowerCase().includes(lowerQuery) ? node : null
    }

    const filteredChildren = node.children
      ?.map(filterNode)
      .filter((n): n is FileNode => n !== null)

    if (node.name.toLowerCase().includes(lowerQuery) || (filteredChildren && filteredChildren.length > 0)) {
      return { ...node, children: filteredChildren }
    }

    return null
  }

  return nodes.map(filterNode).filter((n): n is FileNode => n !== null)
}

interface FileExplorerProps {
  onFileSelect?: (path: string) => void
  filterQuery?: string
}

export function FileExplorer({ onFileSelect, filterQuery = "" }: FileExplorerProps) {
  const { data, isLoading, isError, refetch } = useArtifacts()

  const fileTree = useMemo(() => {
    if (!data || data.length === 0) return []
    const tree = transformArtifactsToTree(data)
    return filterQuery ? filterTree(tree, filterQuery) : tree
  }, [data, filterQuery])

  if (isLoading) {
    return <LoadingSkeleton />
  }

  if (isError) {
    return (
      <div className="py-2 px-2">
        <div className="flex flex-col items-center gap-2 text-center py-2">
          <AlertCircle className="size-5 text-destructive" />
          <p className="text-xs text-muted-foreground">Failed to load artifacts</p>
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
          No artifacts found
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
