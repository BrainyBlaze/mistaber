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
import { FileExplorer } from './FileExplorer'
import { WorldsPanel } from './WorldsPanel'
import { SessionsPanel } from './SessionsPanel'
import { CoverageSummary } from './CoverageSummary'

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

export function ExplorerPanel({ onFileSelect, onSessionSelect }: ExplorerPanelProps) {
  const [searchQuery, setSearchQuery] = useState('')

  return (
    <div className="h-full flex flex-col">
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

      <ScrollArea className="flex-1">
        <Section title="Explorer" icon={<FolderOpen className="size-3.5" />}>
          <FileExplorer onFileSelect={onFileSelect} filterQuery={searchQuery} />
        </Section>

        <Section title="Worlds" icon={<Globe className="size-3.5" />}>
          <WorldsPanel />
        </Section>

        <Section title="Sessions" icon={<FileText className="size-3.5" />}>
          <SessionsPanel onSessionSelect={onSessionSelect} />
        </Section>

        <Section title="Coverage" icon={<BarChart3 className="size-3.5" />} defaultOpen={false}>
          <CoverageSummary />
        </Section>
      </ScrollArea>
    </div>
  )
}
