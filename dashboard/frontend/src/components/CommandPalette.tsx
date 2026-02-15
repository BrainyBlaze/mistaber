/**
 * Command Palette component (Ctrl+K).
 *
 * Provides fast keyboard-driven access to:
 * - View navigation (same 8 views as the sidebar)
 * - World context switching (7 halachic worlds)
 * - Global actions (run tests, new session)
 *
 * Built on top of the cmdk-based CommandDialog from shadcn/ui.
 */

import { useCallback } from "react";
import {
  CommandDialog,
  CommandInput,
  CommandList,
  CommandEmpty,
  CommandGroup,
  CommandItem,
  CommandSeparator,
} from "@/components/ui/command";
import {
  BookOpen,
  Search,
  FlaskConical,
  Network,
  ClipboardCheck,
  BarChart3,
  FolderOpen,
  FileCheck,
  Globe,
  Play,
  Plus,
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

interface CommandPaletteProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  currentView: View;
  onViewChange: (view: View) => void;
}

interface ViewItem {
  id: View;
  label: string;
  icon: LucideIcon;
  shortcut: string;
}

const VIEW_ITEMS: ViewItem[] = [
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
  { id: "files", label: "Files", icon: FolderOpen, shortcut: "Alt+7" },
  { id: "session", label: "Session", icon: FileCheck, shortcut: "Alt+8" },
];

interface WorldItem {
  id: string;
  label: string;
}

const WORLDS: WorldItem[] = [
  { id: "base", label: "Base (SA)" },
  { id: "mechaber", label: "Mechaber" },
  { id: "rema", label: "Rema" },
  { id: "gra", label: "GRA" },
  { id: "sefardi_yo", label: "Sefardi (YO)" },
  { id: "ashk_mb", label: "Ashk (MB)" },
  { id: "ashk_ah", label: "Ashk (AH)" },
];

export function CommandPalette({
  open,
  onOpenChange,
  currentView,
  onViewChange,
}: CommandPaletteProps) {
  const { setCurrentWorld } = useDashboardStore();

  const runCommand = useCallback(
    (callback: () => void) => {
      onOpenChange(false);
      callback();
    },
    [onOpenChange],
  );

  return (
    <CommandDialog
      open={open}
      onOpenChange={onOpenChange}
      title="Command Palette"
      description="Search for views, worlds, or actions..."
    >
      <CommandInput placeholder="Type a command or search..." />
      <CommandList>
        <CommandEmpty>No results found.</CommandEmpty>

        <CommandGroup heading="Navigation">
          {VIEW_ITEMS.map((item) => {
            const Icon = item.icon;
            return (
              <CommandItem
                key={item.id}
                className={currentView === item.id ? "bg-accent" : undefined}
                onSelect={() => runCommand(() => onViewChange(item.id))}
              >
                <Icon className="size-4" />
                {item.label}
                <span className="ml-auto text-xs text-muted-foreground font-mono">
                  {item.shortcut}
                </span>
              </CommandItem>
            );
          })}
        </CommandGroup>

        <CommandSeparator />

        <CommandGroup heading="World Context">
          {WORLDS.map((world) => (
            <CommandItem
              key={world.id}
              onSelect={() => runCommand(() => setCurrentWorld(world.id))}
            >
              <Globe className="size-4" />
              {world.label}
            </CommandItem>
          ))}
        </CommandGroup>

        <CommandSeparator />

        <CommandGroup heading="Actions">
          <CommandItem
            onSelect={() =>
              runCommand(() => {
                onViewChange("tests");
                document.dispatchEvent(new CustomEvent("mistaber:run-tests"));
              })
            }
          >
            <Play className="size-4" />
            Run All Tests
            <span className="ml-auto text-xs text-muted-foreground font-mono">
              Ctrl+Enter
            </span>
          </CommandItem>
          <CommandItem
            onSelect={() =>
              runCommand(() => {
                onViewChange("session");
                document.dispatchEvent(new CustomEvent("mistaber:new-session"));
              })
            }
          >
            <Plus className="size-4" />
            New Validation Session
          </CommandItem>
        </CommandGroup>
      </CommandList>
    </CommandDialog>
  );
}
