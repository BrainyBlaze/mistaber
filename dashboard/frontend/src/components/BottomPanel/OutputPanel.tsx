// dashboard/frontend/src/components/BottomPanel/OutputPanel.tsx
import { useOutputStore, type OutputEntry } from '@/stores/outputStore'
import { ScrollArea } from '@/components/ui/scroll-area'
import { Button } from '@/components/ui/button'
import { Trash2, Search, FlaskConical, Zap, Info, AlertCircle } from 'lucide-react'

function EntryIcon({ type }: { type: OutputEntry['type'] }) {
  switch (type) {
    case 'query':
      return <Search className="size-3.5 text-blue-500" />
    case 'test':
      return <FlaskConical className="size-3.5 text-green-500" />
    case 'build':
      return <Zap className="size-3.5 text-yellow-500" />
    case 'error':
      return <AlertCircle className="size-3.5 text-red-500" />
    default:
      return <Info className="size-3.5 text-muted-foreground" />
  }
}

export function OutputPanel() {
  const { entries, clearEntries } = useOutputStore()

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center justify-between px-3 py-1 border-b">
        <span className="text-xs text-muted-foreground">
          {entries.length} entries
        </span>
        <Button
          variant="ghost"
          size="icon"
          className="size-6"
          onClick={clearEntries}
          title="Clear output"
        >
          <Trash2 className="size-3.5" />
        </Button>
      </div>
      <ScrollArea className="flex-1">
        <div className="p-2 space-y-2 font-mono text-xs">
          {entries.length === 0 ? (
            <p className="text-muted-foreground text-center py-4">
              No output yet. Run a query or test to see results.
            </p>
          ) : (
            entries.map((entry) => (
              <div key={entry.id} className="border rounded-md p-2 bg-muted/30">
                <div className="flex items-center gap-2 mb-1">
                  <EntryIcon type={entry.type} />
                  <span className="font-medium">{entry.title}</span>
                  {entry.duration && (
                    <span className="text-muted-foreground ml-auto">
                      {entry.duration}ms
                    </span>
                  )}
                </div>
                <pre className="whitespace-pre-wrap text-muted-foreground overflow-x-auto">
                  {entry.content}
                </pre>
              </div>
            ))
          )}
        </div>
      </ScrollArea>
    </div>
  )
}
