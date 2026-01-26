/**
 * Enhanced ontology browser for the Query View sidebar.
 *
 * Features:
 * - Searchable predicate list grouped by category
 * - Click [+] to populate query builder
 * - Predicate inspect panel with full definition, signature, makor chain
 * - Sort browser with valid values
 * - Category filter tabs
 */

import { useState, useMemo } from "react"
import { Input } from "@/components/ui/input"
import { Button } from "@/components/ui/button"
import { Badge } from "@/components/ui/badge"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible"
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from "@/components/ui/tooltip"
import { cn } from "@/lib/utils"
import type { Predicate, Sort } from "@/lib/api"

interface OntologyBrowserProps {
  predicates: Predicate[]
  sorts: Sort[]
  onSelectPredicate: (predicate: Predicate) => void
  selectedPredicate: Predicate | null
}

/** Category display config */
const CATEGORY_CONFIG: Record<
  string,
  { label: string; color: string; description: string }
> = {
  normative: {
    label: "Normative",
    color: "bg-blue-500/10 text-blue-400 border-blue-500/30",
    description: "Legal determinations (issur, heter, sakana)",
  },
  definitional: {
    label: "Definitional",
    color: "bg-green-500/10 text-green-400 border-green-500/30",
    description: "Ontological definitions (food, mixture, contains)",
  },
  world: {
    label: "World",
    color: "bg-purple-500/10 text-purple-400 border-purple-500/30",
    description: "Kripke semantics (holds, asserts, accessible)",
  },
  metadata: {
    label: "Metadata",
    color: "bg-amber-500/10 text-amber-400 border-amber-500/30",
    description: "Provenance (rule, makor, madrega, scope)",
  },
}

export function OntologyBrowser({
  predicates,
  sorts,
  onSelectPredicate,
  selectedPredicate,
}: OntologyBrowserProps) {
  const [search, setSearch] = useState("")
  const [activeTab, setActiveTab] = useState("predicates")
  const [inspectedPredicate, setInspectedPredicate] =
    useState<Predicate | null>(null)
  const [categoryFilter, setCategoryFilter] = useState<string | null>(null)

  // Filter predicates by search and category
  const filteredPredicates = useMemo(() => {
    let filtered = predicates
    if (categoryFilter) {
      filtered = filtered.filter((p) => p.category === categoryFilter)
    }
    if (search.trim()) {
      const q = search.toLowerCase()
      filtered = filtered.filter(
        (p) =>
          p.name.toLowerCase().includes(q) ||
          p.description.toLowerCase().includes(q) ||
          p.signature.some((s) => s.toLowerCase().includes(q)),
      )
    }
    return filtered
  }, [predicates, search, categoryFilter])

  // Group by category
  const grouped = useMemo(() => {
    const groups: Record<string, Predicate[]> = {}
    for (const p of filteredPredicates) {
      if (!groups[p.category]) groups[p.category] = []
      groups[p.category].push(p)
    }
    return groups
  }, [filteredPredicates])

  return (
    <div className="flex flex-col h-full">
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList className="w-full">
          <TabsTrigger value="predicates" className="flex-1">
            Predicates
          </TabsTrigger>
          <TabsTrigger value="sorts" className="flex-1">
            Sorts
          </TabsTrigger>
        </TabsList>

        <TabsContent value="predicates" className="mt-2 flex-1">
          {/* Search */}
          <Input
            placeholder="Search predicates..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="mb-2"
          />

          {/* Category filter chips */}
          <div className="flex flex-wrap gap-1 mb-2">
            <Badge
              variant={categoryFilter === null ? "default" : "outline"}
              className="cursor-pointer text-xs"
              onClick={() => setCategoryFilter(null)}
            >
              All ({predicates.length})
            </Badge>
            {Object.entries(CATEGORY_CONFIG).map(([key, cfg]) => {
              const count = predicates.filter(
                (p) => p.category === key,
              ).length
              if (count === 0) return null
              return (
                <Badge
                  key={key}
                  variant={categoryFilter === key ? "default" : "outline"}
                  className={cn("cursor-pointer text-xs", cfg.color)}
                  onClick={() =>
                    setCategoryFilter(categoryFilter === key ? null : key)
                  }
                >
                  {cfg.label} ({count})
                </Badge>
              )
            })}
          </div>

          {/* Predicate list */}
          <ScrollArea className="flex-1" style={{ maxHeight: "400px" }}>
            {Object.entries(grouped).map(([category, preds]) => (
              <Collapsible key={category} defaultOpen>
                <CollapsibleTrigger className="flex items-center gap-2 py-1 px-1 w-full text-left text-xs font-semibold text-muted-foreground uppercase tracking-wider hover:text-foreground transition-colors">
                  {CATEGORY_CONFIG[category]?.label || category}
                  <Badge variant="outline" className="text-xs">
                    {preds.length}
                  </Badge>
                </CollapsibleTrigger>
                <CollapsibleContent>
                  <div className="space-y-0.5 ml-1">
                    {preds.map((pred) => (
                      <div
                        key={pred.name}
                        className={cn(
                          "flex items-center gap-1 py-1 px-2 rounded text-sm cursor-pointer transition-colors group",
                          selectedPredicate?.name === pred.name
                            ? "bg-primary/10 text-primary"
                            : "hover:bg-muted",
                        )}
                      >
                        {/* Add to builder button */}
                        <Tooltip>
                          <TooltipTrigger asChild>
                            <Button
                              variant="ghost"
                              size="sm"
                              className="h-5 w-5 p-0 opacity-0 group-hover:opacity-100"
                              onClick={(e) => {
                                e.stopPropagation()
                                onSelectPredicate(pred)
                              }}
                            >
                              +
                            </Button>
                          </TooltipTrigger>
                          <TooltipContent>
                            Add to query builder
                          </TooltipContent>
                        </Tooltip>

                        {/* Predicate name + arity */}
                        <span
                          className="flex-1 font-mono"
                          onClick={() => setInspectedPredicate(pred)}
                        >
                          {pred.name}
                          <span className="text-muted-foreground">
                            /{pred.arity}
                          </span>
                        </span>

                        {/* CWA indicator */}
                        {pred.cwa && (
                          <Tooltip>
                            <TooltipTrigger>
                              <span className="text-xs text-amber-400">CWA</span>
                            </TooltipTrigger>
                            <TooltipContent>
                              Closed World Assumption
                            </TooltipContent>
                          </Tooltip>
                        )}

                        {/* Inspect button */}
                        <Button
                          variant="ghost"
                          size="sm"
                          className="h-5 px-1 text-xs opacity-0 group-hover:opacity-100"
                          onClick={() => setInspectedPredicate(pred)}
                        >
                          inspect
                        </Button>
                      </div>
                    ))}
                  </div>
                </CollapsibleContent>
              </Collapsible>
            ))}
          </ScrollArea>

          {/* Inspect panel */}
          {inspectedPredicate && (
            <div className="mt-3 p-3 border rounded-lg bg-muted/30 space-y-2">
              <div className="flex items-center justify-between">
                <span className="font-mono font-semibold">
                  {inspectedPredicate.name}/{inspectedPredicate.arity}
                </span>
                <Button
                  variant="ghost"
                  size="sm"
                  className="h-5 text-xs"
                  onClick={() => setInspectedPredicate(null)}
                >
                  Close
                </Button>
              </div>

              <p className="text-sm text-muted-foreground">
                {inspectedPredicate.description}
              </p>

              <div className="text-xs space-y-1">
                <div>
                  <span className="font-medium">Signature: </span>
                  <span className="font-mono">
                    {inspectedPredicate.name}(
                    {inspectedPredicate.signature.join(", ")})
                  </span>
                </div>
                <div>
                  <span className="font-medium">Category: </span>
                  <Badge
                    variant="outline"
                    className={cn(
                      "text-xs",
                      CATEGORY_CONFIG[inspectedPredicate.category]?.color,
                    )}
                  >
                    {inspectedPredicate.category}
                  </Badge>
                </div>
                <div>
                  <span className="font-medium">Assumption: </span>
                  {inspectedPredicate.cwa ? "Closed World (CWA)" : "Open World (OWA)"}
                </div>
                <div className="pt-1">
                  <span className="font-medium">Sort values:</span>
                  <div className="mt-1 flex flex-wrap gap-1">
                    {inspectedPredicate.signature.map((sig) => {
                      const sort = sorts.find((s) => s.name === sig)
                      if (!sort) return null
                      return (
                        <div key={sig} className="text-xs">
                          <span className="text-muted-foreground">
                            {sig}:
                          </span>{" "}
                          {sort.values.join(", ")}
                        </div>
                      )
                    })}
                  </div>
                </div>
              </div>

              <Button
                size="sm"
                className="w-full mt-2"
                onClick={() => onSelectPredicate(inspectedPredicate)}
              >
                Use in Query Builder
              </Button>
            </div>
          )}
        </TabsContent>

        <TabsContent value="sorts" className="mt-2">
          <ScrollArea style={{ maxHeight: "500px" }}>
            <div className="space-y-2">
              {sorts.map((sort) => (
                <div key={sort.name} className="p-2 border rounded">
                  <div className="font-mono font-semibold text-sm">
                    {sort.name}
                  </div>
                  <div className="flex flex-wrap gap-1 mt-1">
                    {sort.values.map((v) => (
                      <Badge key={v} variant="outline" className="text-xs">
                        {v}
                      </Badge>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          </ScrollArea>
        </TabsContent>
      </Tabs>
    </div>
  )
}
