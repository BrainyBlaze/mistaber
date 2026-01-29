/**
 * Interactive proof tree view for visualizing logical derivations.
 *
 * Displays a hierarchical tree structure showing how a goal is proved
 * through rules, subgoals, facts, and source attributions. Supports
 * expand/collapse functionality and source text tooltips.
 */

import { useState, useCallback } from "react"
import { ChevronDown, ChevronRight, Target, ScrollText, Check, BookOpen } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Tooltip, TooltipTrigger, TooltipContent } from "@/components/ui/tooltip"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Checkbox } from "@/components/ui/checkbox"
import { Label } from "@/components/ui/label"
import { cn } from "@/lib/utils"

export interface ProofNode {
  type: "goal" | "rule" | "fact" | "source"
  text: string
  children?: ProofNode[]
  source?: string // Hebrew text reference
  proved?: boolean
}

interface ProofViewProps {
  goal: string // The query to prove
  proofTree?: ProofNode // Optional custom proof tree
}

// Mock proof tree for demonstration
const createMockProofTree = (goal: string): ProofNode => ({
  type: "goal",
  text: goal,
  proved: true,
  children: [
    {
      type: "rule",
      text: "waiting_hours(W, 6) :- world(W, mechaber).",
      children: [
        {
          type: "goal",
          text: "world(w_mechaber, mechaber)",
          proved: true,
          children: [
            {
              type: "fact",
              text: "world(w_mechaber, mechaber).",
              proved: true,
            },
          ],
        },
      ],
    },
    {
      type: "source",
      text: "Shulchan Arukh YD 89:1",
      source: '"שש שעות" (six hours)',
    },
  ],
})

// Icons for each node type
const nodeIcons: Record<ProofNode["type"], React.ReactNode> = {
  goal: <Target className="h-4 w-4 text-blue-500" />,
  rule: <ScrollText className="h-4 w-4 text-amber-500" />,
  fact: <Check className="h-4 w-4 text-green-500" />,
  source: <BookOpen className="h-4 w-4 text-purple-500" />,
}

// Collect all node IDs recursively for expand/collapse all
function collectNodeIds(node: ProofNode, path: string = "0"): string[] {
  const ids = [path]
  if (node.children) {
    node.children.forEach((child, index) => {
      ids.push(...collectNodeIds(child, `${path}-${index}`))
    })
  }
  return ids
}

// Recursive tree node component
interface TreeNodeProps {
  node: ProofNode
  path: string
  depth: number
  expandedNodes: Set<string>
  showSources: boolean
  onToggle: (path: string) => void
}

function TreeNode({
  node,
  path,
  depth,
  expandedNodes,
  showSources,
  onToggle,
}: TreeNodeProps) {
  const isExpanded = expandedNodes.has(path)
  const hasChildren = node.children && node.children.length > 0

  // Filter out source nodes if showSources is false
  const visibleChildren = showSources
    ? node.children
    : node.children?.filter((child) => child.type !== "source")

  // Don't render source nodes when showSources is false
  if (node.type === "source" && !showSources) {
    return null
  }

  const handleToggle = () => {
    if (hasChildren) {
      onToggle(path)
    }
  }

  const renderNodeContent = () => {
    const content = (
      <div
        className={cn(
          "flex items-center gap-2 py-1.5 px-2 rounded-md transition-colors",
          hasChildren && "cursor-pointer hover:bg-muted/50",
          node.proved === true && node.type === "fact" && "bg-green-50 dark:bg-green-950/30"
        )}
        onClick={handleToggle}
        role={hasChildren ? "button" : undefined}
        aria-expanded={hasChildren ? isExpanded : undefined}
      >
        {/* Expand/collapse indicator */}
        <span className="w-4 flex-shrink-0">
          {hasChildren ? (
            isExpanded ? (
              <ChevronDown className="h-4 w-4 text-muted-foreground" />
            ) : (
              <ChevronRight className="h-4 w-4 text-muted-foreground" />
            )
          ) : null}
        </span>

        {/* Node type icon */}
        <span className="flex-shrink-0">{nodeIcons[node.type]}</span>

        {/* Node text */}
        <span
          className={cn(
            "font-mono text-sm",
            node.type === "source" && "font-sans italic text-purple-700 dark:text-purple-300",
            node.type === "fact" && node.proved && "text-green-700 dark:text-green-300"
          )}
        >
          {node.text}
        </span>

        {/* Proved checkmark for facts */}
        {node.type === "fact" && node.proved && (
          <Check className="h-4 w-4 text-green-500 ml-1" />
        )}
      </div>
    )

    // Wrap source nodes with tooltip showing Hebrew text
    if (node.type === "source" && node.source) {
      return (
        <Tooltip>
          <TooltipTrigger asChild>{content}</TooltipTrigger>
          <TooltipContent side="right" className="max-w-xs">
            <div className="text-right" dir="rtl">
              {node.source}
            </div>
          </TooltipContent>
        </Tooltip>
      )
    }

    return content
  }

  return (
    <div className="select-none">
      {/* Tree connector lines */}
      <div
        className="flex items-start"
        style={{ paddingLeft: `${depth * 24}px` }}
      >
        {depth > 0 && (
          <div className="flex items-center mr-1">
            <span className="text-muted-foreground/50 mr-1">|</span>
            <span className="text-muted-foreground/50">--</span>
          </div>
        )}
        {renderNodeContent()}
      </div>

      {/* Children */}
      {isExpanded && visibleChildren && visibleChildren.length > 0 && (
        <div>
          {visibleChildren.map((child, index) => (
            <TreeNode
              key={`${path}-${index}`}
              node={child}
              path={`${path}-${index}`}
              depth={depth + 1}
              expandedNodes={expandedNodes}
              showSources={showSources}
              onToggle={onToggle}
            />
          ))}
        </div>
      )}
    </div>
  )
}

export function ProofView({ goal, proofTree }: ProofViewProps) {
  const tree = proofTree ?? createMockProofTree(goal)
  const allNodeIds = collectNodeIds(tree)

  const [expandedNodes, setExpandedNodes] = useState<Set<string>>(
    () => new Set(allNodeIds) // Start fully expanded
  )
  const [showSources, setShowSources] = useState(true)

  const handleToggle = useCallback((path: string) => {
    setExpandedNodes((prev) => {
      const next = new Set(prev)
      if (next.has(path)) {
        next.delete(path)
      } else {
        next.add(path)
      }
      return next
    })
  }, [])

  const handleExpandAll = useCallback(() => {
    setExpandedNodes(new Set(allNodeIds))
  }, [allNodeIds])

  const handleCollapseAll = useCallback(() => {
    setExpandedNodes(new Set(["0"])) // Keep root expanded
  }, [])

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center gap-4 p-3 border-b">
        <h2 className="font-semibold">Proof Explorer: {goal}</h2>
      </div>

      {/* Toolbar */}
      <div className="flex items-center gap-4 p-2 border-b bg-muted/30">
        <Button
          variant="outline"
          size="sm"
          onClick={handleExpandAll}
          aria-label="Expand all"
        >
          Expand All
        </Button>
        <Button
          variant="outline"
          size="sm"
          onClick={handleCollapseAll}
          aria-label="Collapse all"
        >
          Collapse All
        </Button>
        <div className="flex items-center gap-2 ml-4">
          <Checkbox
            id="show-sources"
            checked={showSources}
            onCheckedChange={(checked) => setShowSources(checked === true)}
          />
          <Label htmlFor="show-sources">Show Sources</Label>
        </div>
      </div>

      {/* Proof tree */}
      <ScrollArea className="flex-1">
        <div className="p-4">
          <TreeNode
            node={tree}
            path="0"
            depth={0}
            expandedNodes={expandedNodes}
            showSources={showSources}
            onToggle={handleToggle}
          />
        </div>
      </ScrollArea>

      {/* Legend footer */}
      <div className="flex items-center gap-6 p-2 border-t text-xs text-muted-foreground">
        <div className="flex items-center gap-1">
          {nodeIcons.goal}
          <span>Goal</span>
        </div>
        <div className="flex items-center gap-1">
          {nodeIcons.rule}
          <span>Rule</span>
        </div>
        <div className="flex items-center gap-1">
          {nodeIcons.fact}
          <span>Fact</span>
        </div>
        <div className="flex items-center gap-1">
          {nodeIcons.source}
          <span>Source</span>
        </div>
      </div>
    </div>
  )
}
