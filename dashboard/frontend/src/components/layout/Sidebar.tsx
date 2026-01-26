import { cn } from "@/lib/utils"
import { Button } from "@/components/ui/button"
import { ScrollArea } from "@/components/ui/scroll-area"
import { Separator } from "@/components/ui/separator"
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip"
import {
  BookOpen,
  Search,
  FlaskConical,
  Network,
  ClipboardCheck,
  BarChart3,
  FolderOpen,
  FileCheck,
  ChevronsLeft,
  ChevronsRight,
} from "lucide-react"
import type { LucideIcon } from "lucide-react"
import { useDashboardStore } from "@/stores/dashboardStore"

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

interface NavItem {
  id: View
  label: string
  icon: LucideIcon
  shortcut: string
}

const NAV_ITEMS: NavItem[] = [
  { id: "sources", label: "Sources", icon: BookOpen, shortcut: "Alt+1" },
  { id: "query", label: "Query", icon: Search, shortcut: "Alt+2" },
  { id: "tests", label: "Tests", icon: FlaskConical, shortcut: "Alt+3" },
  { id: "worlds", label: "Worlds", icon: Network, shortcut: "Alt+4" },
  { id: "checklist", label: "Checklist", icon: ClipboardCheck, shortcut: "Alt+5" },
  { id: "coverage", label: "Coverage", icon: BarChart3, shortcut: "Alt+6" },
]

const UTIL_ITEMS: NavItem[] = [
  { id: "files", label: "Files", icon: FolderOpen, shortcut: "Alt+7" },
  { id: "session", label: "Session", icon: FileCheck, shortcut: "Alt+8" },
]

function NavButton({
  item,
  isActive,
  collapsed,
  onClick,
}: {
  item: NavItem
  isActive: boolean
  collapsed: boolean
  onClick: () => void
}) {
  const Icon = item.icon

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <Button
          variant="ghost"
          className={cn(
            collapsed
              ? "size-9 flex items-center justify-center p-0"
              : "w-full justify-start gap-2 h-8 px-2.5 text-xs font-medium",
            isActive
              ? "bg-primary/10 text-primary hover:bg-primary/15"
              : "text-muted-foreground hover:text-foreground"
          )}
          onClick={onClick}
        >
          <Icon className="size-4 shrink-0" />
          {!collapsed && (
            <>
              {item.label}
              {isActive && (
                <span className="size-1.5 rounded-full bg-primary ml-auto" />
              )}
            </>
          )}
        </Button>
      </TooltipTrigger>
      <TooltipContent side="right">
        {item.label} ({item.shortcut})
      </TooltipContent>
    </Tooltip>
  )
}

export function Sidebar({ currentView, onViewChange }: SidebarProps) {
  const { sidebarCollapsed: collapsed, toggleSidebar } = useDashboardStore()

  return (
    <aside
      className={cn(
        "border-r flex flex-col h-full bg-muted/20 transition-all duration-200",
        collapsed ? "w-12" : "w-48"
      )}
    >
      <ScrollArea className="flex-1 py-2">
        <div className={cn("space-y-0.5", collapsed ? "px-1.5" : "px-2")}>
          {!collapsed && (
            <p className="text-[10px] font-medium uppercase tracking-widest text-muted-foreground/60 px-2.5 pb-1">
              Views
            </p>
          )}
          {NAV_ITEMS.map((item) => (
            <NavButton
              key={item.id}
              item={item}
              isActive={currentView === item.id}
              collapsed={collapsed}
              onClick={() => onViewChange(item.id)}
            />
          ))}
        </div>

        <Separator className="my-2" />

        <div className={cn("space-y-0.5", collapsed ? "px-1.5" : "px-2")}>
          {!collapsed && (
            <p className="text-[10px] font-medium uppercase tracking-widest text-muted-foreground/60 px-2.5 pb-1">
              Utilities
            </p>
          )}
          {UTIL_ITEMS.map((item) => (
            <NavButton
              key={item.id}
              item={item}
              isActive={currentView === item.id}
              collapsed={collapsed}
              onClick={() => onViewChange(item.id)}
            />
          ))}
        </div>
      </ScrollArea>

      <Separator />

      <div className="py-2 flex justify-center">
        <Tooltip>
          <TooltipTrigger asChild>
            <Button
              variant="ghost"
              size="icon-xs"
              onClick={toggleSidebar}
              className="mx-auto"
              aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            >
              {collapsed ? (
                <ChevronsRight className="size-3.5" />
              ) : (
                <ChevronsLeft className="size-3.5" />
              )}
            </Button>
          </TooltipTrigger>
          <TooltipContent side="right">
            {collapsed ? "Expand sidebar" : "Collapse sidebar"} (Ctrl+B)
          </TooltipContent>
        </Tooltip>
      </div>
    </aside>
  )
}
