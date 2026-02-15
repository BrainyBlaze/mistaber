// dashboard/frontend/src/components/Editor/EditorTabs.tsx
import { type ReactNode } from "react";
import { cn } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import { ScrollArea, ScrollBar } from "@/components/ui/scroll-area";
import { X, FileCode } from "lucide-react";

export interface EditorTab {
  id: string;
  title: string;
  content: ReactNode;
  isDirty?: boolean;
}

interface EditorTabsProps {
  tabs: EditorTab[];
  activeTabId: string | null;
  onTabChange: (tabId: string) => void;
  onTabClose: (tabId: string) => void;
}

export function EditorTabs({
  tabs,
  activeTabId,
  onTabChange,
  onTabClose,
}: EditorTabsProps) {
  const activeTab = tabs.find((t) => t.id === activeTabId);

  if (tabs.length === 0) {
    return (
      <div className="h-full flex items-center justify-center text-muted-foreground">
        <div className="text-center">
          <FileCode className="size-12 mx-auto mb-2 opacity-50" />
          <p>No files open</p>
          <p className="text-sm">Select a file from the explorer</p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-full flex flex-col">
      {/* Tab Bar */}
      <div className="border-b bg-muted/30">
        <ScrollArea className="w-full">
          <div className="flex">
            {tabs.map((tab) => (
              <div
                key={tab.id}
                className={cn(
                  "group flex items-center gap-1 px-3 py-1.5 border-r cursor-pointer",
                  "text-sm select-none",
                  activeTabId === tab.id
                    ? "bg-background text-foreground"
                    : "text-muted-foreground hover:text-foreground hover:bg-muted/50",
                )}
                onClick={() => onTabChange(tab.id)}
              >
                <FileCode className="size-3.5 shrink-0" />
                <span className="truncate max-w-32">{tab.title}</span>
                {tab.isDirty && (
                  <span className="size-2 rounded-full bg-primary" />
                )}
                <Button
                  variant="ghost"
                  size="icon"
                  className="size-4 ml-1 opacity-0 group-hover:opacity-100"
                  onClick={(e) => {
                    e.stopPropagation();
                    onTabClose(tab.id);
                  }}
                  aria-label={`Close ${tab.title}`}
                >
                  <X className="size-3" />
                </Button>
              </div>
            ))}
          </div>
          <ScrollBar orientation="horizontal" />
        </ScrollArea>
      </div>

      {/* Content Area */}
      <div className="flex-1 overflow-hidden min-h-0">{activeTab?.content}</div>
    </div>
  );
}
