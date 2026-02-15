/**
 * DependenciesCard - Shows required and optional dependencies for a session.
 *
 * Displays:
 * - Required dependencies with status (✓ completed / ✗ missing)
 * - Optional dependencies in muted list
 * - Each dependency links to its session if exists
 */

import { Check, X, ExternalLink } from "lucide-react";
import { cn } from "@/lib/utils";

// =============================================================================
// Types
// =============================================================================

export interface Dependency {
  reference: string; // e.g., "YD:86:2"
  status: "completed" | "missing";
  required: boolean;
  sessionId?: string; // link to session if exists
}

export interface DependenciesCardProps {
  dependencies?: Dependency[];
  onDependencyClick?: (dep: Dependency) => void;
  className?: string;
}

// =============================================================================
// Constants
// =============================================================================

const STATUS_COLORS = {
  completed: "#22c55e", // green-500
  missing: "#ef4444", // red-500
} as const;

// =============================================================================
// Subcomponents
// =============================================================================

interface SectionHeaderProps {
  children: React.ReactNode;
  className?: string;
}

function SectionHeader({ children, className }: SectionHeaderProps) {
  return (
    <h3
      className={cn(
        "text-[11px] uppercase tracking-wide text-muted-foreground font-medium",
        className,
      )}
    >
      {children}
    </h3>
  );
}

interface DependencyRowProps {
  dependency: Dependency;
  onClick?: (dep: Dependency) => void;
}

function DependencyRow({ dependency, onClick }: DependencyRowProps) {
  const { reference, status, sessionId } = dependency;
  const isClickable = Boolean(sessionId && onClick);
  const StatusIcon = status === "completed" ? Check : X;
  const statusColor = STATUS_COLORS[status];

  const handleClick = () => {
    if (isClickable) {
      onClick(dependency);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (isClickable && (e.key === "Enter" || e.key === " ")) {
      e.preventDefault();
      onClick(dependency);
    }
  };

  return (
    <div
      role={isClickable ? "button" : undefined}
      tabIndex={isClickable ? 0 : undefined}
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      className={cn(
        "flex items-center gap-2 py-1.5 px-2 rounded-md transition-colors group",
        isClickable && "cursor-pointer hover:bg-accent/50",
      )}
    >
      {/* Status icon */}
      <StatusIcon
        className="size-3.5 shrink-0"
        style={{ color: statusColor }}
      />

      {/* Reference */}
      <span
        className={cn(
          "text-[13px] flex-1 truncate",
          isClickable && "group-hover:text-primary",
        )}
      >
        {reference}
      </span>

      {/* Link indicator */}
      {isClickable && (
        <ExternalLink className="size-3 shrink-0 text-muted-foreground opacity-0 group-hover:opacity-100 transition-opacity" />
      )}
    </div>
  );
}

// =============================================================================
// DependenciesCard Component
// =============================================================================

export function DependenciesCard({
  dependencies = [],
  onDependencyClick,
  className,
}: DependenciesCardProps) {
  const requiredDeps = dependencies.filter((d) => d.required);
  const optionalDeps = dependencies.filter((d) => !d.required);

  const hasRequired = requiredDeps.length > 0;
  const hasOptional = optionalDeps.length > 0;
  const hasDependencies = hasRequired || hasOptional;

  return (
    <article className={cn("rounded-lg border bg-card p-3", className)}>
      <SectionHeader>Dependencies</SectionHeader>

      {!hasDependencies ? (
        <p className="mt-2 text-[13px] text-muted-foreground">
          No dependencies
        </p>
      ) : (
        <div className="mt-2 space-y-3">
          {/* Required dependencies */}
          {hasRequired && (
            <div className="space-y-1">
              <div className="text-[11px] font-medium text-muted-foreground">
                Required
              </div>
              <div className="space-y-0.5">
                {requiredDeps.map((dep) => (
                  <DependencyRow
                    key={`required-${dep.reference}`}
                    dependency={dep}
                    onClick={onDependencyClick}
                  />
                ))}
              </div>
            </div>
          )}

          {/* Optional dependencies */}
          {hasOptional && (
            <div className="space-y-1">
              <div className="text-[11px] font-medium text-muted-foreground">
                Optional
              </div>
              <div className="space-y-0.5 opacity-60">
                {optionalDeps.map((dep) => (
                  <DependencyRow
                    key={`optional-${dep.reference}`}
                    dependency={dep}
                    onClick={onDependencyClick}
                  />
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </article>
  );
}
