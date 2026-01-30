import { cn } from '@/lib/utils'
import { Button } from '@/components/ui/button'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import {
  Files,
  Search,
  Globe,
  FlaskConical,
  BarChart3,
  Settings,
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'

export type PanelId = 'explorer' | 'search' | 'worlds' | 'tests' | 'coverage'

interface ActivityItem {
  id: PanelId
  label: string
  icon: LucideIcon
}

const ACTIVITY_ITEMS: ActivityItem[] = [
  { id: 'explorer', label: 'Explorer', icon: Files },
  { id: 'search', label: 'Search', icon: Search },
  { id: 'worlds', label: 'Worlds', icon: Globe },
  { id: 'tests', label: 'Tests', icon: FlaskConical },
  { id: 'coverage', label: 'Coverage', icon: BarChart3 },
]

interface ActivityBarProps {
  activePanel: PanelId | null
  onPanelChange: (panel: PanelId) => void
}

export function ActivityBar({ activePanel, onPanelChange }: ActivityBarProps) {
  return (
    <div className="flex flex-col items-center w-12 bg-muted/30 border-r py-2 gap-1">
      {ACTIVITY_ITEMS.map((item) => {
        const Icon = item.icon
        const isActive = activePanel === item.id
        return (
          <Tooltip key={item.id}>
            <TooltipTrigger asChild>
              <Button
                variant="ghost"
                size="icon"
                aria-label={item.label}
                className={cn(
                  'size-10 rounded-md',
                  isActive
                    ? 'bg-primary/10 text-primary border-l-2 border-primary'
                    : 'text-muted-foreground hover:text-foreground'
                )}
                onClick={() => onPanelChange(item.id)}
              >
                <Icon className="size-5" />
              </Button>
            </TooltipTrigger>
            <TooltipContent side="right">{item.label}</TooltipContent>
          </Tooltip>
        )
      })}

      <div className="flex-1" />

      <Tooltip>
        <TooltipTrigger asChild>
          <Button
            variant="ghost"
            size="icon"
            aria-label="Settings"
            className="size-10 text-muted-foreground hover:text-foreground"
          >
            <Settings className="size-5" />
          </Button>
        </TooltipTrigger>
        <TooltipContent side="right">Settings</TooltipContent>
      </Tooltip>
    </div>
  )
}
