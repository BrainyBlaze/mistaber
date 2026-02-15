/**
 * Sidebar - Main sidebar component with collapsible panels.
 *
 * Contains:
 * - Global search input (Cmd+K)
 * - File Explorer
 * - Sessions list
 * - Coverage summary
 */

import { useState } from "react";
import { cn } from "@/lib/utils";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Separator } from "@/components/ui/separator";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";
import {
  Search,
  FolderOpen,
  FileText,
  BarChart3,
  ChevronDown,
  RefreshCw,
  ChevronsUpDown,
  ChevronsDownUp,
} from "lucide-react";
import { useQueryClient } from "@tanstack/react-query";
import { FileExplorer, useExpandCollapse } from "./FileExplorer";
import { SessionsPanel } from "./SessionsPanel";
import { CoverageSummary } from "./CoverageSummary";

interface SectionHeaderProps {
  icon: React.ReactNode;
  title: string;
  isOpen: boolean;
  actions?: React.ReactNode;
}

function SectionHeader({ icon, title, isOpen, actions }: SectionHeaderProps) {
  return (
    <div
      className={cn(
        "flex items-center gap-2 px-3 py-2 text-xs font-medium uppercase tracking-wider",
        "text-muted-foreground hover:text-foreground cursor-pointer",
        "select-none",
      )}
    >
      {icon}
      <span className="flex-1">{title}</span>
      {actions}
      <ChevronDown
        className={cn("size-3.5 transition-transform", !isOpen && "-rotate-90")}
      />
    </div>
  );
}

interface SidebarProps {
  className?: string;
  onSearch?: (query: string) => void;
  onFileSelect?: (path: string) => void;
  onSessionSelect?: (sessionId: string) => void;
}

export function Sidebar({
  className,
  onSearch,
  onFileSelect,
  onSessionSelect,
}: SidebarProps) {
  const [searchQuery, setSearchQuery] = useState("");
  const [explorerOpen, setExplorerOpen] = useState(true);
  const [sessionsOpen, setSessionsOpen] = useState(true);
  const [coverageOpen, setCoverageOpen] = useState(true);

  const queryClient = useQueryClient();
  const { signal: expandSignal, expandAll, collapseAll } = useExpandCollapse();

  const handleRefreshAll = () => {
    queryClient.invalidateQueries({ queryKey: ["ontologyFiles"] });
  };

  const handleSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSearchQuery(e.target.value);
    onSearch?.(e.target.value);
  };

  const handleSearchKeyDown = (e: React.KeyboardEvent<HTMLInputElement>) => {
    if (e.key === "Enter" && searchQuery) {
      onSearch?.(searchQuery);
    }
  };

  return (
    <aside
      className={cn(
        "flex flex-col h-full w-64 border-r bg-muted/20",
        className,
      )}
    >
      {/* Search bar */}
      <div className="p-2">
        <div className="relative">
          <Search className="absolute left-2.5 top-1/2 -translate-y-1/2 size-3.5 text-muted-foreground" />
          <Input
            type="search"
            placeholder="Search... (Cmd+K)"
            value={searchQuery}
            onChange={handleSearchChange}
            onKeyDown={handleSearchKeyDown}
            className="h-8 pl-8 text-xs"
          />
        </div>
      </div>

      <Separator />

      {/* Scrollable content */}
      <ScrollArea className="flex-1">
        {/* Explorer section */}
        <Collapsible open={explorerOpen} onOpenChange={setExplorerOpen}>
          <CollapsibleTrigger asChild>
            <div>
              <SectionHeader
                icon={<FolderOpen className="size-3.5" />}
                title="Explorer"
                isOpen={explorerOpen}
                actions={
                  <div
                    className="flex items-center gap-0.5"
                    onClick={(e) => e.stopPropagation()}
                  >
                    <Button
                      variant="ghost"
                      size="icon-xs"
                      onClick={handleRefreshAll}
                      title="Refresh all file trees"
                    >
                      <RefreshCw className="size-3.5" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon-xs"
                      onClick={expandAll}
                      title="Expand all"
                    >
                      <ChevronsUpDown className="size-3.5" />
                    </Button>
                    <Button
                      variant="ghost"
                      size="icon-xs"
                      onClick={collapseAll}
                      title="Collapse all"
                    >
                      <ChevronsDownUp className="size-3.5" />
                    </Button>
                  </div>
                }
              />
            </div>
          </CollapsibleTrigger>
          <CollapsibleContent>
            <FileExplorer
              onFileSelect={onFileSelect}
              expandSignal={expandSignal}
            />
          </CollapsibleContent>
        </Collapsible>

        <Separator />

        {/* Sessions section */}
        <Collapsible open={sessionsOpen} onOpenChange={setSessionsOpen}>
          <CollapsibleTrigger asChild>
            <div>
              <SectionHeader
                icon={<FileText className="size-3.5" />}
                title="Sessions"
                isOpen={sessionsOpen}
              />
            </div>
          </CollapsibleTrigger>
          <CollapsibleContent>
            <SessionsPanel onSessionSelect={onSessionSelect} />
          </CollapsibleContent>
        </Collapsible>

        <Separator />

        {/* Coverage section */}
        <Collapsible open={coverageOpen} onOpenChange={setCoverageOpen}>
          <CollapsibleTrigger asChild>
            <div>
              <SectionHeader
                icon={<BarChart3 className="size-3.5" />}
                title="Coverage"
                isOpen={coverageOpen}
              />
            </div>
          </CollapsibleTrigger>
          <CollapsibleContent>
            <CoverageSummary />
          </CollapsibleContent>
        </Collapsible>
      </ScrollArea>
    </aside>
  );
}
