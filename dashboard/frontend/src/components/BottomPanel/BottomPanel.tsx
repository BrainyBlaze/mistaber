// dashboard/frontend/src/components/BottomPanel/BottomPanel.tsx
import { Terminal } from "@/components/Terminal/Terminal";
import { OutputPanel } from "./OutputPanel";
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
import {
  TerminalSquare,
  ScrollText,
  ChevronDown,
  ChevronUp,
} from "lucide-react";
import { useDashboardStore, type BottomTab } from "@/stores/dashboardStore";

interface BottomPanelProps {
  onMaximize?: () => void;
  isMaximized?: boolean;
  sessionId?: string | null; // Session ID for terminal - only connects when explicitly provided
  sessionName?: string | null;
}

export function BottomPanel({
  onMaximize,
  isMaximized,
  sessionId,
  sessionName,
}: BottomPanelProps) {
  const activeTab = useDashboardStore((s) => s.activeBottomTab);
  const setActiveTab = useDashboardStore((s) => s.setActiveBottomTab);

  const terminalLabel = sessionName ? `Terminal: ${sessionName}` : "Terminal";

  const tabs: { id: BottomTab; label: string; icon: typeof TerminalSquare }[] =
    [
      { id: "terminal", label: terminalLabel, icon: TerminalSquare },
      { id: "output", label: "Output", icon: ScrollText },
    ];

  return (
    <div className="h-full flex flex-col bg-background">
      {/* Tab Bar */}
      <div className="flex items-center border-b bg-muted/30">
        <div className="flex-1 flex">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            return (
              <button
                key={tab.id}
                className={cn(
                  "flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border-b-2 -mb-px",
                  activeTab === tab.id
                    ? "border-primary text-foreground"
                    : "border-transparent text-muted-foreground hover:text-foreground",
                )}
                onClick={() => setActiveTab(tab.id)}
              >
                <Icon className="size-3.5" />
                {tab.label}
              </button>
            );
          })}
        </div>

        {/* Panel controls */}
        <div className="flex items-center gap-1 px-2">
          <Button
            variant="ghost"
            size="icon"
            className="size-6"
            onClick={onMaximize}
            title={isMaximized ? "Restore" : "Maximize"}
          >
            {isMaximized ? (
              <ChevronDown className="size-3.5" />
            ) : (
              <ChevronUp className="size-3.5" />
            )}
          </Button>
        </div>
      </div>

      {/* Content - all panels stay mounted to preserve state */}
      <div className="flex-1 overflow-hidden relative">
        <div
          className={cn(
            "absolute inset-0",
            activeTab !== "terminal" && "invisible",
          )}
        >
          <Terminal sessionId={sessionId} isMaximized={isMaximized} />
        </div>
        <div
          className={cn("absolute inset-0", activeTab !== "output" && "hidden")}
        >
          <OutputPanel />
        </div>
      </div>
    </div>
  );
}
