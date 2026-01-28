import { AlertTriangle } from "lucide-react"
import { Button } from "@/components/ui/button"

interface ErrorStateProps {
  title?: string
  message: string
  onRetry?: () => void
  /** Contextual hint shown as a monospace code block (e.g. CLI command) */
  hint?: string
}

export function ErrorState({
  title = "Something went wrong",
  message,
  onRetry,
  hint,
}: ErrorStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-12 px-4">
      <div className="size-12 rounded-xl bg-status-error-soft flex items-center justify-center mb-4">
        <AlertTriangle className="size-6 text-status-error" />
      </div>
      <h3 className="text-sm font-medium mb-1">{title}</h3>
      <p className="text-xs text-muted-foreground text-center max-w-[280px]">
        {message}
      </p>
      {hint && (
        <code className="mt-3 block text-xs font-mono bg-muted px-3 py-1.5 rounded text-muted-foreground">
          {hint}
        </code>
      )}
      {onRetry && (
        <Button
          size="sm"
          variant="outline"
          className="mt-4"
          onClick={onRetry}
        >
          Retry
        </Button>
      )}
    </div>
  )
}
