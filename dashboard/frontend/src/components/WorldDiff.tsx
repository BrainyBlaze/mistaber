/**
 * World comparison diff view.
 *
 * Shows side-by-side comparison of atoms that hold in two worlds,
 * with highlighted differences, summary stats, and machloket markers.
 */

import { Badge } from "@/components/ui/badge"
import { Progress } from "@/components/ui/progress"
import { ScrollArea } from "@/components/ui/scroll-area"
import { cn } from "@/lib/utils"

interface WorldDiffData {
  world_a: string
  world_b: string
  only_in_a: string[]
  only_in_b: string[]
  shared: string[]
  total_a: number
  total_b: number
  shared_count: number
  similarity_pct: number
  machloket_related: string[]
}

interface WorldDiffProps {
  data: WorldDiffData
  worldNames?: Record<string, string>
}

export function WorldDiff({ data, worldNames = {} }: WorldDiffProps) {
  const nameA = worldNames[data.world_a] || data.world_a
  const nameB = worldNames[data.world_b] || data.world_b

  return (
    <div className="space-y-4">
      {/* Summary Stats */}
      <div className="grid grid-cols-3 gap-3">
        <div className="p-3 border rounded-lg text-center">
          <div className="text-2xl font-bold">{data.total_a}</div>
          <div className="text-xs text-muted-foreground">{nameA} atoms</div>
        </div>
        <div className="p-3 border rounded-lg text-center">
          <div className="text-2xl font-bold">{data.shared_count}</div>
          <div className="text-xs text-muted-foreground">Shared</div>
        </div>
        <div className="p-3 border rounded-lg text-center">
          <div className="text-2xl font-bold">{data.total_b}</div>
          <div className="text-xs text-muted-foreground">{nameB} atoms</div>
        </div>
      </div>

      {/* Similarity bar */}
      <div className="space-y-1">
        <div className="flex justify-between text-sm">
          <span>Similarity</span>
          <span className="font-medium">{data.similarity_pct}%</span>
        </div>
        <Progress value={data.similarity_pct} />
      </div>

      {/* Machloket markers */}
      {data.machloket_related.length > 0 && (
        <div className="p-3 border rounded-lg bg-status-warning-soft">
          <div className="text-sm font-medium mb-1 flex items-center gap-2">
            Machloket
            <Badge variant="outline" className="text-status-warning border-status-warning-muted">
              {data.machloket_related.length} disputes
            </Badge>
          </div>
          <div className="space-y-0.5">
            {data.machloket_related.map((m, i) => (
              <div key={i} className="text-xs font-mono text-status-warning">
                {m}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Side-by-side diff */}
      <div className="grid grid-cols-2 gap-2">
        {/* Only in A */}
        <div>
          <div className="text-sm font-medium mb-1 flex items-center gap-2">
            Only in {nameA}
            <Badge variant="outline" className="text-status-error border-status-error-muted">
              {data.only_in_a.length}
            </Badge>
          </div>
          <ScrollArea className="h-[200px] border rounded-lg">
            <div className="p-2 space-y-0.5">
              {data.only_in_a.map((atom, i) => (
                <div
                  key={i}
                  className={cn(
                    "text-xs font-mono px-2 py-0.5 rounded",
                    "bg-status-error-soft text-status-error",
                    data.machloket_related.some((m) =>
                      atom.includes(m),
                    ) && "ring-1 ring-status-warning-muted",
                  )}
                >
                  {atom}
                </div>
              ))}
              {data.only_in_a.length === 0 && (
                <div className="text-xs text-muted-foreground text-center py-4">
                  No unique atoms
                </div>
              )}
            </div>
          </ScrollArea>
        </div>

        {/* Only in B */}
        <div>
          <div className="text-sm font-medium mb-1 flex items-center gap-2">
            Only in {nameB}
            <Badge variant="outline" className="text-status-info border-status-info-muted">
              {data.only_in_b.length}
            </Badge>
          </div>
          <ScrollArea className="h-[200px] border rounded-lg">
            <div className="p-2 space-y-0.5">
              {data.only_in_b.map((atom, i) => (
                <div
                  key={i}
                  className={cn(
                    "text-xs font-mono px-2 py-0.5 rounded",
                    "bg-status-info-soft text-status-info",
                    data.machloket_related.some((m) =>
                      atom.includes(m),
                    ) && "ring-1 ring-status-warning-muted",
                  )}
                >
                  {atom}
                </div>
              ))}
              {data.only_in_b.length === 0 && (
                <div className="text-xs text-muted-foreground text-center py-4">
                  No unique atoms
                </div>
              )}
            </div>
          </ScrollArea>
        </div>
      </div>

      {/* Shared atoms (collapsible) */}
      <details className="border rounded-lg">
        <summary className="p-2 text-sm cursor-pointer hover:bg-muted transition-colors">
          Shared atoms ({data.shared_count})
        </summary>
        <ScrollArea className="h-[150px]">
          <div className="p-2 space-y-0.5">
            {data.shared.map((atom, i) => (
              <div
                key={i}
                className="text-xs font-mono px-2 py-0.5 text-muted-foreground"
              >
                {atom}
              </div>
            ))}
          </div>
        </ScrollArea>
      </details>
    </div>
  )
}
