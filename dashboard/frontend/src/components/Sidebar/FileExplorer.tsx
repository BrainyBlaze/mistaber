/**
 * FileExplorer - Shows file tree with expandable folders.
 *
 * Currently uses mock data; will be wired to API later.
 */

import { useState } from "react"
import { cn } from "@/lib/utils"
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible"
import {
  ChevronRight,
  ChevronDown,
  Folder,
  FolderOpen,
  FileText,
  FileCode,
} from "lucide-react"

interface FileNode {
  name: string
  type: "file" | "folder"
  children?: FileNode[]
}

// Mock file tree data
const MOCK_FILE_TREE: FileNode[] = [
  {
    name: ".mistaber-artifacts",
    type: "folder",
    children: [
      { name: "corpus", type: "folder", children: [] },
      { name: "queries", type: "folder", children: [] },
      { name: "session.yaml", type: "file" },
    ],
  },
  {
    name: "mistaber/ontology",
    type: "folder",
    children: [
      { name: "predicates.yaml", type: "file" },
      { name: "sources.yaml", type: "file" },
    ],
  },
]

interface FileNodeProps {
  node: FileNode
  depth: number
  onSelect?: (path: string) => void
}

function FileNodeItem({ node, depth, onSelect }: FileNodeProps) {
  const [isOpen, setIsOpen] = useState(depth === 0)

  const handleClick = () => {
    if (node.type === "file") {
      onSelect?.(node.name)
    }
  }

  if (node.type === "file") {
    const isYaml = node.name.endsWith(".yaml") || node.name.endsWith(".yml")
    const Icon = isYaml ? FileCode : FileText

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
        {node.children?.map((child, index) => (
          <FileNodeItem
            key={`${child.name}-${index}`}
            node={child}
            depth={depth + 1}
            onSelect={onSelect}
          />
        ))}
      </CollapsibleContent>
    </Collapsible>
  )
}

interface FileExplorerProps {
  onFileSelect?: (path: string) => void
}

export function FileExplorer({ onFileSelect }: FileExplorerProps) {
  return (
    <div className="py-1">
      {MOCK_FILE_TREE.map((node, index) => (
        <FileNodeItem
          key={`${node.name}-${index}`}
          node={node}
          depth={0}
          onSelect={onFileSelect}
        />
      ))}
    </div>
  )
}
