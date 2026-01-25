import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Separator } from "@/components/ui/separator"

type View =
  | "sources"
  | "query"
  | "tests"
  | "worlds"
  | "checklist"
  | "coverage"
  | "files"
  | "session"

interface SidebarProps {
  currentView: View
  onViewChange: (view: View) => void
}

const NAV_ITEMS: { id: View; label: string; icon: string }[] = [
  { id: "sources", label: "Sources", icon: "S" },
  { id: "query", label: "Query", icon: "Q" },
  { id: "tests", label: "Tests", icon: "T" },
  { id: "worlds", label: "Worlds", icon: "W" },
  { id: "checklist", label: "Checklist", icon: "C" },
  { id: "coverage", label: "Coverage", icon: "%" },
]

const UTIL_ITEMS: { id: View; label: string; icon: string }[] = [
  { id: "files", label: "Files", icon: "F" },
  { id: "session", label: "Session", icon: "L" },
]

export function Sidebar({ currentView, onViewChange }: SidebarProps) {
  return (
    <aside className="w-48 border-r bg-muted/30">
      <ScrollArea className="h-full py-2">
        <div className="px-2 space-y-1">
          {NAV_ITEMS.map((item) => (
            <Button
              key={item.id}
              variant={currentView === item.id ? "secondary" : "ghost"}
              className={cn(
                "w-full justify-start gap-2",
                currentView === item.id && "bg-secondary"
              )}
              onClick={() => onViewChange(item.id)}
            >
              <span className="w-5 h-5 rounded bg-muted-foreground/20 flex items-center justify-center text-xs font-medium">
                {item.icon}
              </span>
              {item.label}
            </Button>
          ))}
        </div>

        <Separator className="my-2" />

        <div className="px-2 space-y-1">
          {UTIL_ITEMS.map((item) => (
            <Button
              key={item.id}
              variant={currentView === item.id ? "secondary" : "ghost"}
              className={cn(
                "w-full justify-start gap-2 text-muted-foreground",
                currentView === item.id && "bg-secondary text-foreground"
              )}
              onClick={() => onViewChange(item.id)}
            >
              <span className="w-5 h-5 rounded bg-muted-foreground/20 flex items-center justify-center text-xs font-medium">
                {item.icon}
              </span>
              {item.label}
            </Button>
          ))}
        </div>
      </ScrollArea>
    </aside>
  )
}
