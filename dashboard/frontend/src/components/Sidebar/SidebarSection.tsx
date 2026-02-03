/**
 * SidebarSection - Consistent header with title and divider for all sidebar panels.
 *
 * Pattern:
 * ┌─────────────────────────┐
 * │ Title           [Action]│
 * ├─────────────────────────┤
 * │ Content                 │
 * └─────────────────────────┘
 */

import { cn } from "@/lib/utils"

interface SidebarSectionProps {
  title: string
  action?: React.ReactNode
  children: React.ReactNode
  className?: string
}

export function SidebarSection({ title, action, children, className }: SidebarSectionProps) {
  return (
    <div className={cn("flex flex-col h-full", className)}>
      {/* Header with title and optional action */}
      <div className="p-3 border-b flex items-center justify-between shrink-0">
        <h3 className="text-sm font-semibold">{title}</h3>
        {action}
      </div>
      {/* Content area */}
      <div className="flex-1 min-h-0 overflow-y-auto">
        {children}
      </div>
    </div>
  )
}
