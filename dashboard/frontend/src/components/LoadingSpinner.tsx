import { Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";

interface LoadingSpinnerProps {
  /** Text shown next to the spinner */
  label?: string;
  /** Spinner size variant */
  size?: "sm" | "md" | "lg";
  /** Additional className */
  className?: string;
}

const sizeClasses = {
  sm: "size-3.5",
  md: "size-5",
  lg: "size-8",
} as const;

export function LoadingSpinner({
  label,
  size = "md",
  className,
}: LoadingSpinnerProps) {
  return (
    <div
      className={cn(
        "flex items-center justify-center gap-2 text-muted-foreground",
        className,
      )}
    >
      <Loader2 className={cn("animate-spin", sizeClasses[size])} />
      {label && <span className="text-sm">{label}</span>}
    </div>
  );
}
