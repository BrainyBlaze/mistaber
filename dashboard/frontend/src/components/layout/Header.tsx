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
import { Separator } from "@/components/ui/separator"
import { Globe, Keyboard } from "lucide-react"
import { ThemeToggle } from "@/components/ThemeToggle"

interface HeaderProps {
  currentReference: string
  currentWorld: string
  onWorldChange: (world: string) => void
  onShowShortcuts?: () => void
}

function ReferenceBreadcrumb({ reference }: { reference: string }) {
  const match = reference.match(/^(\w+)\s+(\d+):(\d+)$/)
  if (!match) {
    return (
      <span className="text-xs font-mono bg-muted px-2 py-0.5 rounded">
        {reference}
      </span>
    )
  }

  const [, tractate, siman, seif] = match
  return (
    <div className="flex items-center gap-0.5 text-xs font-mono">
      <span className="bg-muted px-1.5 py-0.5 rounded-l">{tractate}</span>
      <span className="text-muted-foreground">&rsaquo;</span>
      <span className="bg-muted px-1.5 py-0.5">Siman {siman}</span>
      <span className="text-muted-foreground">&rsaquo;</span>
      <span className="bg-muted px-1.5 py-0.5 rounded-r">Seif {seif}</span>
    </div>
  )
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
    <header className="h-12 border-b bg-background/80 backdrop-blur-sm px-4 flex items-center justify-between">
      {/* Left: Brand + Reference */}
      <div className="flex items-center gap-3">
        {/* Logo mark */}
        <div className="size-7 rounded-md bg-primary flex items-center justify-center">
          <span className="text-primary-foreground text-sm font-bold leading-none">
            מ
          </span>
        </div>

        {/* Brand name — two lines */}
        <div className="flex flex-col leading-none">
          <span className="text-sm font-semibold">Mistaber</span>
          <span className="text-[10px] text-muted-foreground">Validator</span>
        </div>

        {/* Vertical separator */}
        <Separator orientation="vertical" className="h-5" />

        {/* Reference breadcrumb */}
        <ReferenceBreadcrumb reference={currentReference} />
      </div>

      {/* Right: World selector + Help */}
      <div className="flex items-center gap-2">
        <Globe className="size-3.5 text-muted-foreground" />
        <Select value={currentWorld} onValueChange={onWorldChange}>
          <SelectTrigger className="w-36 h-7 text-xs">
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

        <ThemeToggle />

        {onShowShortcuts && (
          <Tooltip>
            <TooltipTrigger asChild>
              <Button
                variant="ghost"
                size="icon-xs"
                onClick={onShowShortcuts}
                aria-label="Keyboard shortcuts"
              >
                <Keyboard className="size-3.5" />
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
