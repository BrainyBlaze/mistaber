/**
 * WorldsPanel - World selection using radio group.
 *
 * Shows available Halakhic worlds with fact counts.
 * Uses dashboardStore for current world state.
 */

import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group"
import { Label } from "@/components/ui/label"
import { useDashboardStore } from "@/stores/dashboardStore"
import { cn } from "@/lib/utils"

// Mock worlds data - will be replaced with API call
const MOCK_WORLDS = [
  { id: "mechaber", name: "w_mechaber", factCount: 47 },
  { id: "rama", name: "w_rama", factCount: 52 },
  { id: "shach", name: "w_shach", factCount: 38 },
]

interface WorldsPanelProps {
  className?: string
}

export function WorldsPanel({ className }: WorldsPanelProps) {
  const { currentWorld, setCurrentWorld } = useDashboardStore()

  return (
    <div className={cn("py-1 px-2", className)}>
      <RadioGroup
        value={currentWorld}
        onValueChange={setCurrentWorld}
        className="gap-1"
      >
        {MOCK_WORLDS.map((world) => (
          <div
            key={world.id}
            className={cn(
              "flex items-center gap-2 px-2 py-1.5 rounded-sm",
              "hover:bg-accent cursor-pointer",
              currentWorld === world.id && "bg-accent"
            )}
            onClick={() => setCurrentWorld(world.id)}
          >
            <RadioGroupItem
              value={world.id}
              id={`world-${world.id}`}
              className="size-3.5"
            />
            <Label
              htmlFor={`world-${world.id}`}
              className="flex-1 text-xs cursor-pointer"
            >
              {world.name}
            </Label>
            <span className="text-[10px] text-muted-foreground tabular-nums">
              ({world.factCount})
            </span>
          </div>
        ))}
      </RadioGroup>
    </div>
  )
}
