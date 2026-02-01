// dashboard/frontend/src/components/Sidebar/ExplorerPanel.tsx
// Note: onFileSelect and onSessionSelect are passed through to child components
// in Task 8 (Wire Up New IDE Layout) when real components are integrated.
import { ScrollArea } from '@/components/ui/scroll-area'
import { Input } from '@/components/ui/input'
import { Search, ChevronDown, FolderOpen, Globe, FileText, BarChart3 } from 'lucide-react'
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from '@/components/ui/collapsible'
import { useState } from 'react'
import { cn } from '@/lib/utils'

interface SectionProps {
  title: string
  icon: React.ReactNode
  children: React.ReactNode
  defaultOpen?: boolean
}

function Section({ title, icon, children, defaultOpen = true }: SectionProps) {
  const [isOpen, setIsOpen] = useState(defaultOpen)

  return (
    <Collapsible open={isOpen} onOpenChange={setIsOpen}>
      <CollapsibleTrigger className="flex items-center gap-2 w-full px-3 py-2 text-xs font-semibold uppercase tracking-wider text-muted-foreground hover:text-foreground">
        <ChevronDown className={cn('size-3 transition-transform', !isOpen && '-rotate-90')} />
        {icon}
        <span>{title}</span>
      </CollapsibleTrigger>
      <CollapsibleContent>{children}</CollapsibleContent>
    </Collapsible>
  )
}

interface ExplorerPanelProps {
  onFileSelect?: (path: string) => void
  onSessionSelect?: (sessionId: string) => void
}

export function ExplorerPanel(_props: ExplorerPanelProps) {
  const [searchQuery, setSearchQuery] = useState('')

  return (
    <div className="h-full flex flex-col">
      {/* Search */}
      <div className="p-2 border-b">
        <div className="relative">
          <Search className="absolute left-2 top-1/2 -translate-y-1/2 size-3.5 text-muted-foreground" />
          <Input
            type="search"
            placeholder="Search files..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="h-7 pl-7 text-xs"
          />
        </div>
      </div>

      {/* Scrollable sections */}
      <ScrollArea className="flex-1">
        <Section title="Explorer" icon={<FolderOpen className="size-3.5" />}>
          <div className="px-3 py-2 text-xs text-muted-foreground">
            {/* Placeholder - will integrate FileExplorer component */}
            <p>File tree will be shown here</p>
            <p className="mt-1">Filter: {searchQuery || '(none)'}</p>
          </div>
        </Section>

        <Section title="Worlds" icon={<Globe className="size-3.5" />}>
          <div className="px-3 py-2 text-xs text-muted-foreground">
            {/* Placeholder - will integrate WorldsPanel component */}
            <p>World selector will be shown here</p>
          </div>
        </Section>

        <Section title="Sessions" icon={<FileText className="size-3.5" />}>
          <div className="px-3 py-2 text-xs text-muted-foreground">
            {/* Placeholder - will integrate SessionsPanel component */}
            <p>Encoding sessions will be shown here</p>
          </div>
        </Section>

        <Section title="Coverage" icon={<BarChart3 className="size-3.5" />} defaultOpen={false}>
          <div className="px-3 py-2 text-xs text-muted-foreground">
            {/* Placeholder - will integrate CoverageSummary component */}
            <p>Coverage summary will be shown here</p>
          </div>
        </Section>
      </ScrollArea>
    </div>
  )
}
