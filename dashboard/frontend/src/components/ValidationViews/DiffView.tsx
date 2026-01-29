/**
 * Diff-style validation view for comparing atoms across worlds.
 *
 * Displays a table comparing how predicates resolve in different worlds
 * (e.g., mechaber, rama, consensus), with color-coded cells showing
 * matches, conflicts, and undefined values.
 */

import { useState } from "react"
import { Badge } from "@/components/ui/badge"
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table"
import { cn } from "@/lib/utils"

export interface AtomComparison {
  predicate: string
  arguments: string[]
  worlds: Record<string, boolean | string> // world -> value or true/false
  hasConflict: boolean
}

interface DiffViewProps {
  seif: string
  comparisons?: AtomComparison[]
}

// Mock data for demonstration
const mockComparisons: AtomComparison[] = [
  {
    predicate: "waiting_hours",
    arguments: ["W", "H"],
    worlds: {
      w_mechaber: "H = 6",
      w_rama: "H = 6",
      w_consensus: "H = 6",
    },
    hasConflict: false,
  },
  {
    predicate: "dutch_custom_allowed",
    arguments: ["W"],
    worlds: {
      w_mechaber: false,
      w_rama: true,
      w_consensus: false,
    },
    hasConflict: true,
  },
  {
    predicate: "waiting_required",
    arguments: ["meat", "dairy", "W"],
    worlds: {
      w_mechaber: true,
      w_rama: true,
      w_consensus: true,
    },
    hasConflict: false,
  },
  {
    predicate: "bentching_suffices",
    arguments: ["W"],
    worlds: {
      w_mechaber: false,
      w_rama: true,
      w_consensus: false,
    },
    hasConflict: true,
  },
  {
    predicate: "meat_type_matters",
    arguments: ["W"],
    worlds: {
      w_mechaber: false,
      w_rama: false,
      w_consensus: false,
    },
    hasConflict: false,
  },
]

// Extract unique worlds from comparisons
function getWorlds(comparisons: AtomComparison[]): string[] {
  const worldSet = new Set<string>()
  for (const comp of comparisons) {
    for (const world of Object.keys(comp.worlds)) {
      worldSet.add(world)
    }
  }
  return Array.from(worldSet).sort()
}

// Format predicate with arguments for display
function formatPredicate(predicate: string, args: string[]): string {
  return `${predicate}(${args.join(", ")})`
}

// Format world name for display (e.g., w_mechaber -> mechaber)
function formatWorldName(world: string): string {
  return world.replace(/^w_/, "")
}

// Format seif for display (e.g., YD_89_1 -> YD 89:1)
function formatSeif(s: string): string {
  const parts = s.split("_")
  if (parts.length >= 3) {
    return `${parts[0]} ${parts[1]}:${parts[2]}`
  }
  return s
}

// Render a cell value with appropriate styling
function CellValue({
  value,
  hasConflict,
}: {
  value: boolean | string | undefined
  hasConflict: boolean
}) {
  if (value === undefined) {
    return (
      <span className="text-muted-foreground italic">not defined</span>
    )
  }

  if (typeof value === "boolean") {
    return (
      <span
        className={cn(
          "font-medium",
          hasConflict
            ? value
              ? "text-green-600 dark:text-green-400"
              : "text-red-600 dark:text-red-400"
            : "text-foreground"
        )}
      >
        {value ? "true" : "false"}
      </span>
    )
  }

  return <span className="font-mono text-sm">{value}</span>
}

export function DiffView({ seif, comparisons }: DiffViewProps) {
  const [filter, setFilter] = useState<"all" | "conflicts">("all")
  const data = comparisons ?? mockComparisons

  const worlds = getWorlds(data)

  const filteredData =
    filter === "conflicts" ? data.filter((c) => c.hasConflict) : data

  const conflictCount = data.filter((c) => c.hasConflict).length
  const matchCount = data.length - conflictCount

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between gap-4 p-3 border-b">
        <div className="flex items-center gap-3">
          <h2 className="font-semibold">
            Authority Differences: {formatSeif(seif)}
          </h2>
          <div className="flex items-center gap-2">
            <Badge
              variant="outline"
              className="text-green-600 dark:text-green-400 border-green-300 dark:border-green-700"
            >
              {matchCount} matches
            </Badge>
            <Badge
              variant="outline"
              className="text-red-600 dark:text-red-400 border-red-300 dark:border-red-700"
            >
              {conflictCount} conflicts
            </Badge>
          </div>
        </div>
        <Select
          value={filter}
          onValueChange={(value) => setFilter(value as "all" | "conflicts")}
        >
          <SelectTrigger className="w-[180px]">
            <SelectValue placeholder="Filter predicates" />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All predicates</SelectItem>
            <SelectItem value="conflicts">Conflicts only</SelectItem>
          </SelectContent>
        </Select>
      </div>

      {/* Main content area */}
      <div className="flex-1 overflow-auto p-4">
        <Table>
          <TableHeader>
            <TableRow>
              <TableHead className="min-w-[200px]">Predicate</TableHead>
              {worlds.map((world) => (
                <TableHead key={world} className="text-center min-w-[120px]">
                  {formatWorldName(world)}
                </TableHead>
              ))}
              <TableHead className="w-[60px] text-center">Status</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {filteredData.length === 0 ? (
              <TableRow>
                <TableCell
                  colSpan={worlds.length + 2}
                  className="text-center text-muted-foreground py-8"
                >
                  No{" "}
                  {filter === "conflicts"
                    ? "conflicts found"
                    : "predicates to display"}
                </TableCell>
              </TableRow>
            ) : (
              filteredData.map((comparison, index) => (
                <TableRow
                  key={index}
                  className={cn(
                    comparison.hasConflict &&
                      "bg-red-50 dark:bg-red-950/20 hover:bg-red-100 dark:hover:bg-red-950/30"
                  )}
                >
                  <TableCell className="font-mono text-sm">
                    {formatPredicate(comparison.predicate, comparison.arguments)}
                  </TableCell>
                  {worlds.map((world) => (
                    <TableCell
                      key={world}
                      className={cn(
                        "text-center",
                        comparison.worlds[world] === undefined &&
                          "bg-muted/50"
                      )}
                    >
                      <CellValue
                        value={comparison.worlds[world]}
                        hasConflict={comparison.hasConflict}
                      />
                    </TableCell>
                  ))}
                  <TableCell className="text-center">
                    {comparison.hasConflict ? (
                      <Badge
                        variant="destructive"
                        className="text-xs"
                        title="Values differ across worlds"
                      >
                        ≠
                      </Badge>
                    ) : (
                      <Badge
                        variant="outline"
                        className="text-xs text-green-600 dark:text-green-400 border-green-300 dark:border-green-700"
                        title="Values match across worlds"
                      >
                        ✓
                      </Badge>
                    )}
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </div>
    </div>
  )
}
