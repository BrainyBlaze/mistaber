/**
 * WorldsPanel - World selection using radio group.
 *
 * Shows available Halakhic worlds with assertion counts.
 * Uses dashboardStore for current world state.
 * Fetches worlds from API via useWorlds hook.
 */

import { RadioGroup, RadioGroupItem } from "@/components/ui/radio-group";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Skeleton } from "@/components/ui/skeleton";
import { useDashboardStore } from "@/stores/dashboardStore";
import { useWorlds } from "@/hooks/useEngine";
import { cn } from "@/lib/utils";
import { AlertCircle, RefreshCw } from "lucide-react";

interface WorldsPanelProps {
  className?: string;
}

export function WorldsPanel({ className }: WorldsPanelProps) {
  const { currentWorld, setCurrentWorld } = useDashboardStore();
  const { data, isLoading, isError, refetch } = useWorlds();

  if (isLoading) {
    return (
      <div className={cn("py-1 px-2 space-y-1", className)}>
        {[1, 2, 3].map((i) => (
          <div
            key={i}
            data-testid="world-skeleton"
            className="flex items-center gap-2 px-2 py-1.5"
          >
            <Skeleton className="size-3.5 rounded-full" />
            <Skeleton className="h-4 flex-1" />
            <Skeleton className="h-3 w-8" />
          </div>
        ))}
      </div>
    );
  }

  if (isError) {
    return (
      <div className={cn("py-2 px-2", className)}>
        <div className="flex flex-col items-center gap-2 text-center py-2">
          <AlertCircle className="size-5 text-destructive" />
          <p className="text-xs text-muted-foreground">Failed to load worlds</p>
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
    );
  }

  const worlds = data?.worlds ?? [];

  if (worlds.length === 0) {
    return (
      <div className={cn("py-2 px-2", className)}>
        <p className="text-xs text-muted-foreground text-center py-2">
          No worlds available
        </p>
      </div>
    );
  }

  return (
    <div className={cn("py-1 px-2", className)}>
      <RadioGroup
        value={currentWorld}
        onValueChange={setCurrentWorld}
        className="gap-1"
      >
        {worlds.map((world) => (
          <div
            key={world.id}
            className={cn(
              "flex items-center gap-2 px-2 py-1.5 rounded-sm",
              "hover:bg-accent cursor-pointer",
              currentWorld === world.id && "bg-accent",
            )}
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
              ({world.assertion_count})
            </span>
          </div>
        ))}
      </RadioGroup>
    </div>
  );
}
