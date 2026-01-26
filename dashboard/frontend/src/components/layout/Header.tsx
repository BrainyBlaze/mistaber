import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { Button } from "@/components/ui/button"
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip"

interface HeaderProps {
  currentReference: string
  currentWorld: string
  onWorldChange: (world: string) => void
  onShowShortcuts?: () => void
}

const WORLDS = [
  { id: "base", label: "Base (SA)" },
  { id: "mechaber", label: "Mechaber" },
  { id: "rema", label: "Rema" },
  { id: "gra", label: "GRA" },
  { id: "sefardi_yo", label: "Sefardi (YO)" },
  { id: "ashk_mb", label: "Ashk (MB)" },
  { id: "ashk_ah", label: "Ashk (AH)" },
]

export function Header({
  currentReference,
  currentWorld,
  onWorldChange,
  onShowShortcuts,
}: HeaderProps) {
  return (
    <header className="h-14 border-b bg-background px-4 flex items-center justify-between">
      <div className="flex items-center gap-4">
        <h1 className="text-lg font-semibold">Mistaber Validator</h1>
        <span className="text-muted-foreground">{currentReference}</span>
      </div>

      <div className="flex items-center gap-2">
        <span className="text-sm text-muted-foreground">World:</span>
        <Select value={currentWorld} onValueChange={onWorldChange}>
          <SelectTrigger className="w-40">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            {WORLDS.map((w) => (
              <SelectItem key={w.id} value={w.id}>
                {w.label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>

        {onShowShortcuts && (
          <Tooltip>
            <TooltipTrigger asChild>
              <Button
                variant="ghost"
                size="icon-sm"
                onClick={onShowShortcuts}
                aria-label="Keyboard shortcuts"
              >
                <span className="text-sm font-medium">?</span>
              </Button>
            </TooltipTrigger>
            <TooltipContent>
              <p>Keyboard shortcuts (Shift+?)</p>
            </TooltipContent>
          </Tooltip>
        )}
      </div>
    </header>
  )
}
