import type { LucideIcon } from "lucide-react";
import { Button } from "@/components/ui/button";

interface EmptyStateProps {
  icon: LucideIcon;
  title: string;
  description: string;
  action?: {
    label: string;
    onClick: () => void;
  };
  /** Contextual hint shown as a monospace code block (e.g. CLI command) */
  hint?: string;
}

export function EmptyState({
  icon: Icon,
  title,
  description,
  action,
  hint,
}: EmptyStateProps) {
  return (
    <div className="flex flex-col items-center justify-center py-12 px-4">
      <div className="size-12 rounded-xl bg-muted flex items-center justify-center mb-4">
        <Icon className="size-6 text-muted-foreground" />
      </div>
      <h3 className="text-sm font-medium mb-1">{title}</h3>
      <p className="text-xs text-muted-foreground text-center max-w-[240px]">
        {description}
      </p>
      {hint && (
        <code className="mt-3 block text-xs font-mono bg-muted px-3 py-1.5 rounded text-muted-foreground">
          {hint}
        </code>
      )}
      {action && (
        <Button
          size="sm"
          variant="outline"
          className="mt-4"
          onClick={action.onClick}
        >
          {action.label}
        </Button>
      )}
    </div>
  );
}
