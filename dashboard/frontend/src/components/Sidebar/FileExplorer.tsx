/**
 * FileExplorer - Multi-root project file browser.
 *
 * Shows 5 collapsible root sections:
 * - Ontology, Corpus, DSL, Engine (static, always visible)
 * - Session Artifacts (dynamic, visible when a session is selected)
 *
 * Data comes from the ontologyFiles GraphQL query with root parameter.
 */

import { useState, useMemo, useEffect } from "react"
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
  Package,
  Brain,
  BookOpen,
  Code2,
  Cog,
} from "lucide-react"
import { useOntologyFiles } from "@/hooks/useGraphQL"
import { useDashboardStore } from "@/stores/dashboardStore"
import { useSessions } from "@/hooks/useGraphQL"
import type { OntologyFile } from "@/lib/graphql-operations"

// =============================================================================
// Expand/collapse signal: gen increments on each button click
// =============================================================================

export interface ExpandSignal {
  expanded: boolean
  gen: number
}

export function useExpandCollapse() {
  const [signal, setSignal] = useState<ExpandSignal>({ expanded: true, gen: 0 })
  const expandAll = () => setSignal(s => ({ expanded: true, gen: s.gen + 1 }))
  const collapseAll = () => setSignal(s => ({ expanded: false, gen: s.gen + 1 }))
  return { signal, expandAll, collapseAll }
}

// =============================================================================
// File Node Component (recursive tree item)
// =============================================================================

interface FileNodeProps {
  node: OntologyFile
  depth: number
  rootPrefix?: string
  onSelect?: (path: string) => void
  expandSignal?: ExpandSignal
}

function FileNodeItem({ node, depth, rootPrefix, onSelect, expandSignal }: FileNodeProps) {
  const [isOpen, setIsOpen] = useState(depth === 0)

  useEffect(() => {
    if (expandSignal && expandSignal.gen > 0) {
      setIsOpen(expandSignal.expanded)
    }
  }, [expandSignal?.gen])

  const handleClick = () => {
    if (node.fileType === "FILE") {
      // Prepend root prefix so backend can resolve the full path
      const fullPath = rootPrefix ? `${rootPrefix}/${node.path}` : node.path
      onSelect?.(fullPath)
    }
  }

  if (node.fileType === "FILE") {
    const ext = node.extension?.toLowerCase()
    const isCode = ext === "lp" || ext === "py" || ext === "lark"
    const Icon = isCode ? FileCode : FileText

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

  const sortedChildren = [...(node.children ?? [])].sort((a, b) => {
    if (a.fileType !== b.fileType) return a.fileType === "DIRECTORY" ? -1 : 1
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
            rootPrefix={rootPrefix}
            onSelect={onSelect}
            expandSignal={expandSignal}
          />
        ))}
      </CollapsibleContent>
    </Collapsible>
  )
}

// =============================================================================
// Root Section (collapsible section for one root)
// =============================================================================

interface RootSectionProps {
  id: string
  label: string
  icon?: React.ReactNode
  onFileSelect?: (path: string) => void
  filterQuery?: string
  subpath: string
  expandSignal?: ExpandSignal
  rootPrefix?: string
}

function RootSection({ id, label, icon, onFileSelect, filterQuery, subpath, expandSignal, rootPrefix: explicitRootPrefix }: RootSectionProps) {
  const [isOpen, setIsOpen] = useState(false)

  useEffect(() => {
    if (expandSignal && expandSignal.gen > 0) {
      setIsOpen(expandSignal.expanded)
    }
  }, [expandSignal?.gen])
  const { data, isLoading, isError, refetch } = useOntologyFiles(subpath)

  const fileTree = useMemo(() => {
    if (!data || data.length === 0) return []
    if (!filterQuery?.trim()) return data
    return filterTree(data, filterQuery)
  }, [data, filterQuery])

  return (
    <Collapsible open={isOpen} onOpenChange={setIsOpen}>
      <CollapsibleTrigger asChild>
        <button
          className={cn(
            "flex items-center gap-1.5 w-full px-2 py-1.5 text-xs rounded-sm",
            "hover:bg-accent hover:text-accent-foreground",
            "text-left font-semibold uppercase tracking-wider text-muted-foreground"
          )}
        >
          {isOpen ? <ChevronDown className="size-3 shrink-0" /> : <ChevronRight className="size-3 shrink-0" />}
          {icon}
          <span>{label}</span>
        </button>
      </CollapsibleTrigger>
      <CollapsibleContent>
        {isLoading && (
          <div className="py-1 px-2 space-y-1">
            {[1, 2, 3].map((i) => (
              <div key={i} className="flex items-center gap-1.5 px-2 py-1">
                <Skeleton className="size-3.5 shrink-0" />
                <Skeleton className="h-4 flex-1" />
              </div>
            ))}
          </div>
        )}
        {isError && (
          <div className="py-1 px-4">
            <div className="flex items-center gap-2 text-xs text-destructive">
              <AlertCircle className="size-3" />
              <span>Failed to load</span>
              <Button variant="ghost" size="sm" onClick={() => refetch()} className="h-5 text-xs px-1">
                <RefreshCw className="size-3" />
              </Button>
            </div>
          </div>
        )}
        {!isLoading && !isError && fileTree.length === 0 && (
          <p className="text-xs text-muted-foreground px-4 py-1">No files</p>
        )}
        {!isLoading && !isError && fileTree.map((node) => (
          <FileNodeItem
            key={node.path}
            node={node}
            depth={1}
            rootPrefix={explicitRootPrefix ?? STATIC_ROOT_PATHS[id]}
            onSelect={onFileSelect}
            expandSignal={expandSignal}
          />
        ))}
      </CollapsibleContent>
    </Collapsible>
  )
}

// Path prefixes for each static root (prepended to file paths for content loading)
const STATIC_ROOT_PATHS: Record<string, string> = {
  ontology: "mistaber/ontology",
  corpus: "mistaber/corpus",
  dsl: "mistaber/dsl",
  engine: "mistaber/engine",
}

// =============================================================================
// Filter helper
// =============================================================================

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

// =============================================================================
// Main FileExplorer Component
// =============================================================================

interface FileExplorerProps {
  onFileSelect?: (path: string) => void
  filterQuery?: string
  expandSignal?: ExpandSignal
}

export function FileExplorer({ onFileSelect, filterQuery = "", expandSignal }: FileExplorerProps) {
  const { activeSessionId } = useDashboardStore()
  const { data: sessions } = useSessions()

  // Find the active session's worktree path for artifacts root
  const activeSession = useMemo(() => {
    if (!activeSessionId || !sessions) return null
    return sessions.find(s => s.id === activeSessionId) ?? null
  }, [activeSessionId, sessions])

  const artifactsSubpath = useMemo(() => {
    if (!activeSession?.worktreePath) return null
    return `artifacts:${activeSession.worktreePath}`
  }, [activeSession?.worktreePath])

  // When a session is active, read ALL sections from the worktree instead of main repo.
  // The agent modifies files in the worktree; reading from main repo shows stale data.
  const wt = activeSession?.worktreePath
  const mkSubpath = (section: string) => wt ? `worktree:${wt}/${section}` : section
  const mkPrefix = (section: string) => wt ? `${wt}/mistaber/${section}` : undefined

  return (
    <div className="py-1 space-y-0.5">
      <RootSection
        id="ontology"
        label="Ontology"
        icon={<Brain className="size-3.5 shrink-0 text-purple-500" />}
        subpath={mkSubpath("ontology")}
        rootPrefix={mkPrefix("ontology")}
        onFileSelect={onFileSelect}
        filterQuery={filterQuery}
        expandSignal={expandSignal}
      />
      <RootSection
        id="corpus"
        label="Corpus"
        icon={<BookOpen className="size-3.5 shrink-0 text-amber-500" />}
        subpath={mkSubpath("corpus")}
        rootPrefix={mkPrefix("corpus")}
        onFileSelect={onFileSelect}
        filterQuery={filterQuery}
        expandSignal={expandSignal}
      />
      <RootSection
        id="dsl"
        label="DSL"
        icon={<Code2 className="size-3.5 shrink-0 text-cyan-500" />}
        subpath={mkSubpath("dsl")}
        rootPrefix={mkPrefix("dsl")}
        onFileSelect={onFileSelect}
        filterQuery={filterQuery}
        expandSignal={expandSignal}
      />
      <RootSection
        id="engine"
        label="Engine"
        icon={<Cog className="size-3.5 shrink-0 text-emerald-500" />}
        subpath={mkSubpath("engine")}
        rootPrefix={mkPrefix("engine")}
        onFileSelect={onFileSelect}
        filterQuery={filterQuery}
        expandSignal={expandSignal}
      />
      {artifactsSubpath && activeSession?.worktreePath && (
        <RootSection
          id="artifacts"
          label={`Artifacts: ${activeSession?.name ?? 'Session'}`}
          icon={<Package className="size-3.5 shrink-0 text-blue-500" />}
          subpath={artifactsSubpath}
          rootPrefix={`${activeSession.worktreePath}/.mistaber-artifacts`}
          onFileSelect={onFileSelect}
          filterQuery={filterQuery}
          expandSignal={expandSignal}
        />
      )}
    </div>
  )
}
