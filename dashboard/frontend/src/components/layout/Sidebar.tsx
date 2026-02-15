import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip";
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
} from "lucide-react";
import type { LucideIcon } from "lucide-react";
import { useDashboardStore } from "@/stores/dashboardStore";

type View =
  | "sources"
  | "query"
  | "tests"
  | "worlds"
  | "checklist"
  | "coverage"
  | "files"
  | "session";

export interface SidebarBadge {
  label: string;
  status?: "success" | "error" | "warning" | "neutral";
}

interface SidebarProps {
  currentView: View;
  onViewChange: (view: View) => void;
  badges?: Partial<Record<View, SidebarBadge>>;
}

interface NavItem {
  id: View;
  label: string;
  icon: LucideIcon;
  shortcut: string;
}

const NAV_ITEMS: NavItem[] = [
  { id: "sources", label: "Sources", icon: BookOpen, shortcut: "Alt+1" },
  { id: "query", label: "Query", icon: Search, shortcut: "Alt+2" },
  { id: "tests", label: "Tests", icon: FlaskConical, shortcut: "Alt+3" },
  { id: "worlds", label: "Worlds", icon: Network, shortcut: "Alt+4" },
  {
    id: "checklist",
    label: "Checklist",
    icon: ClipboardCheck,
    shortcut: "Alt+5",
  },
  { id: "coverage", label: "Coverage", icon: BarChart3, shortcut: "Alt+6" },
];

const UTIL_ITEMS: NavItem[] = [
  { id: "files", label: "Files", icon: FolderOpen, shortcut: "Alt+7" },
  { id: "session", label: "Session", icon: FileCheck, shortcut: "Alt+8" },
];

/**
 * Maps a badge status to the corresponding OKLCH-based Tailwind classes.
 * Returns [backgroundClass, textClass] for the pill, and dotColorClass for the collapsed indicator.
 */
function badgeStatusClasses(status: SidebarBadge["status"]): {
  pill: string;
  dot: string;
} {
  switch (status) {
    case "success":
      return {
        pill: "bg-status-success-soft text-status-success",
        dot: "bg-status-success",
      };
    case "error":
      return {
        pill: "bg-status-error-soft text-status-error",
        dot: "bg-status-error",
      };
    case "warning":
      return {
        pill: "bg-status-warning-soft text-status-warning",
        dot: "bg-status-warning",
      };
    case "neutral":
    default:
      return {
        pill: "bg-muted text-muted-foreground",
        dot: "bg-muted-foreground",
      };
  }
}

function NavButton({
  item,
  isActive,
  collapsed,
  badge,
  onClick,
}: {
  item: NavItem;
  isActive: boolean;
  collapsed: boolean;
  badge?: SidebarBadge;
  onClick: () => void;
}) {
  const Icon = item.icon;
  const statusClasses = badge ? badgeStatusClasses(badge.status) : null;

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
              : "text-muted-foreground hover:text-foreground",
          )}
          onClick={onClick}
        >
          {collapsed ? (
            <span className="relative inline-flex">
              <Icon className="size-4 shrink-0" />
              {badge && statusClasses && (
                <span
                  className={cn(
                    "absolute -top-1 -right-1 size-2 rounded-full ring-1 ring-background",
                    statusClasses.dot,
                  )}
                  aria-hidden="true"
                />
              )}
            </span>
          ) : (
            <>
              <Icon className="size-4 shrink-0" />
              {item.label}
              {badge && statusClasses ? (
                <span
                  className={cn(
                    "ml-auto inline-flex items-center rounded-full px-1.5 py-0.5 text-[10px] font-semibold leading-none",
                    statusClasses.pill,
                  )}
                >
                  {badge.label}
                </span>
              ) : (
                isActive && (
                  <span className="size-1.5 rounded-full bg-primary ml-auto" />
                )
              )}
            </>
          )}
        </Button>
      </TooltipTrigger>
      <TooltipContent side="right">
        {item.label} ({item.shortcut}){badge && ` \u2014 ${badge.label}`}
      </TooltipContent>
    </Tooltip>
  );
}

export function Sidebar({ currentView, onViewChange, badges }: SidebarProps) {
  const { sidebarCollapsed: collapsed, toggleSidebar } = useDashboardStore();

  return (
    <aside
      className={cn(
        "border-r flex flex-col h-full bg-muted/20 transition-all duration-200",
        collapsed ? "w-12" : "w-48",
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
              badge={badges?.[item.id]}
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
              badge={badges?.[item.id]}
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
  );
}
