// dashboard/frontend/src/components/BottomPanel/BottomPanel.tsx
import { useState } from 'react'
import { Terminal } from '@/components/Terminal/Terminal'
import { OutputPanel } from './OutputPanel'
import { ProblemsPanel } from './ProblemsPanel'
import { Button } from '@/components/ui/button'
import { cn } from '@/lib/utils'
import {
  TerminalSquare,
  ScrollText,
  AlertCircle,
  X,
  ChevronDown,
  ChevronUp,
} from 'lucide-react'
import { useOutputStore } from '@/stores/outputStore'
import { useActiveSession } from '@/hooks/useGraphQL'

type BottomTab = 'terminal' | 'output' | 'problems'

interface BottomPanelProps {
  onClose?: () => void
  onMaximize?: () => void
  isMaximized?: boolean
  sessionId?: string | null  // Session ID for terminal auto-connect
}

export function BottomPanel({ onClose, onMaximize, isMaximized, sessionId }: BottomPanelProps) {
  const [activeTab, setActiveTab] = useState<BottomTab>('terminal')
  const { problems } = useOutputStore()
  const { data: activeSession } = useActiveSession()

  const errorCount = problems.filter((p) => p.severity === 'error').length
  const warningCount = problems.filter((p) => p.severity === 'warning').length
  const hasProblems = errorCount > 0 || warningCount > 0

  const tabs: { id: BottomTab; label: string; icon: typeof TerminalSquare; badge?: number }[] = [
    { id: 'terminal', label: 'Terminal', icon: TerminalSquare },
    { id: 'output', label: 'Output', icon: ScrollText },
    { id: 'problems', label: 'Problems', icon: AlertCircle, badge: errorCount + warningCount || undefined },
  ]

  return (
    <div className="h-full flex flex-col bg-background">
      {/* Tab Bar */}
      <div className="flex items-center border-b bg-muted/30">
        <div className="flex-1 flex">
          {tabs.map((tab) => {
            const Icon = tab.icon
            return (
              <button
                key={tab.id}
                className={cn(
                  'flex items-center gap-1.5 px-3 py-1.5 text-xs font-medium border-b-2 -mb-px',
                  activeTab === tab.id
                    ? 'border-primary text-foreground'
                    : 'border-transparent text-muted-foreground hover:text-foreground'
                )}
                onClick={() => setActiveTab(tab.id)}
              >
                <Icon className="size-3.5" />
                {tab.label}
                {tab.badge && (
                  <span className={cn(
                    'px-1.5 py-0.5 rounded-full text-[10px] font-semibold',
                    tab.id === 'problems' && hasProblems
                      ? 'bg-red-500/20 text-red-500'
                      : 'bg-muted text-muted-foreground'
                  )}>
                    {tab.badge}
                  </span>
                )}
              </button>
            )
          })}
        </div>

        {/* Panel controls */}
        <div className="flex items-center gap-1 px-2">
          <Button
            variant="ghost"
            size="icon"
            className="size-6"
            onClick={onMaximize}
            title={isMaximized ? 'Restore' : 'Maximize'}
          >
            {isMaximized ? (
              <ChevronDown className="size-3.5" />
            ) : (
              <ChevronUp className="size-3.5" />
            )}
          </Button>
          <Button
            variant="ghost"
            size="icon"
            className="size-6"
            onClick={onClose}
            title="Close panel"
          >
            <X className="size-3.5" />
          </Button>
        </div>
      </div>

      {/* Content - all panels stay mounted to preserve state */}
      <div className="flex-1 overflow-hidden relative">
        <div className={cn('absolute inset-0', activeTab !== 'terminal' && 'invisible')}>
          <Terminal sessionId={sessionId ?? activeSession?.id} isMaximized={isMaximized} />
        </div>
        <div className={cn('absolute inset-0', activeTab !== 'output' && 'hidden')}>
          <OutputPanel />
        </div>
        <div className={cn('absolute inset-0', activeTab !== 'problems' && 'hidden')}>
          <ProblemsPanel />
        </div>
      </div>
    </div>
  )
}
