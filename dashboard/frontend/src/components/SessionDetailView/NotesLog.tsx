/**
 * NotesLog - Timestamped notes from agent with phase badges.
 *
 * Displays:
 * - Timestamped entries from agent
 * - Phase badge on each note
 * - Scrollable with newest at top
 * - Optional filter by phase
 */

import { useMemo, useState } from "react";
import { MessageSquare, Filter } from "lucide-react";
import { cn } from "@/lib/utils";
import { Badge } from "@/components/ui/badge";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";

// =============================================================================
// Types
// =============================================================================

export interface Note {
  id: string;
  timestamp: string;
  text: string;
  phase: string;
}

export interface NotesLogProps {
  notes?: Note[];
  phases?: string[]; // for filter dropdown
  selectedPhase?: string;
  onPhaseFilterChange?: (phase: string | null) => void;
  className?: string;
}

// =============================================================================
// Constants
// =============================================================================

const PHASE_COLORS: Record<string, string> = {
  CORPUS_PREP: "#6b7280", // gray-500
  HLL_ENCODE: "#f59e0b", // amber-500
  VALIDATE: "#a855f7", // purple-500
  REVIEW: "#22c55e", // green-500
  COMMIT: "#3b82f6", // blue-500
} as const;

const ALL_PHASES_VALUE = "__all__";

// =============================================================================
// Helpers
// =============================================================================

/**
 * Format timestamp for display.
 */
function formatTimestamp(timestamp: string): string {
  try {
    const date = new Date(timestamp);
    return date.toLocaleString("en-US", {
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
      hour12: false,
    });
  } catch {
    return timestamp;
  }
}

/**
 * Get color for a phase.
 */
function getPhaseColor(phase: string): string {
  return PHASE_COLORS[phase] ?? "#6b7280"; // Default to gray
}

// =============================================================================
// Subcomponents
// =============================================================================

interface SectionHeaderProps {
  children: React.ReactNode;
  action?: React.ReactNode;
  className?: string;
}

function SectionHeader({ children, action, className }: SectionHeaderProps) {
  return (
    <div className={cn("flex items-center justify-between", className)}>
      <h3 className="text-[11px] uppercase tracking-wide text-muted-foreground font-medium">
        {children}
      </h3>
      {action}
    </div>
  );
}

interface NoteEntryProps {
  note: Note;
}

function NoteEntry({ note }: NoteEntryProps) {
  const { timestamp, text, phase } = note;
  const phaseColor = getPhaseColor(phase);

  return (
    <div className="py-2 border-b border-border/50 last:border-b-0">
      {/* Header: timestamp and phase badge */}
      <div className="flex items-center gap-2 mb-1">
        <span className="text-[11px] font-mono text-muted-foreground">
          {formatTimestamp(timestamp)}
        </span>
        <Badge
          variant="outline"
          className="text-[10px] py-0 px-1.5"
          style={{ borderColor: phaseColor, color: phaseColor }}
        >
          {phase}
        </Badge>
      </div>

      {/* Note text */}
      <p className="text-[13px] leading-relaxed">{text}</p>
    </div>
  );
}

interface PhaseFilterProps {
  phases: string[];
  value?: string;
  onChange?: (phase: string | null) => void;
}

function PhaseFilter({ phases, value, onChange }: PhaseFilterProps) {
  const handleValueChange = (newValue: string) => {
    if (onChange) {
      onChange(newValue === ALL_PHASES_VALUE ? null : newValue);
    }
  };

  return (
    <Select value={value ?? ALL_PHASES_VALUE} onValueChange={handleValueChange}>
      <SelectTrigger
        size="sm"
        className="h-6 text-[11px] gap-1 px-2 w-auto min-w-[80px]"
        aria-label="Filter notes by phase"
      >
        <Filter className="size-3 text-muted-foreground" />
        <SelectValue placeholder="All phases" />
      </SelectTrigger>
      <SelectContent>
        <SelectItem value={ALL_PHASES_VALUE}>All phases</SelectItem>
        {phases.map((phase) => (
          <SelectItem key={phase} value={phase}>
            <span style={{ color: getPhaseColor(phase) }}>{phase}</span>
          </SelectItem>
        ))}
      </SelectContent>
    </Select>
  );
}

// =============================================================================
// NotesLog Component
// =============================================================================

export function NotesLog({
  notes = [],
  phases,
  selectedPhase,
  onPhaseFilterChange,
  className,
}: NotesLogProps) {
  // Internal state for uncontrolled mode
  const [internalPhase, setInternalPhase] = useState<string | undefined>(
    undefined,
  );

  // Determine controlled vs uncontrolled
  const isControlled = onPhaseFilterChange !== undefined;
  const currentPhase = isControlled ? selectedPhase : internalPhase;

  const handlePhaseChange = (phase: string | null) => {
    if (isControlled) {
      onPhaseFilterChange(phase);
    } else {
      setInternalPhase(phase ?? undefined);
    }
  };

  // Derive available phases from notes if not provided
  const availablePhases = useMemo(() => {
    if (phases && phases.length > 0) {
      return phases;
    }
    // Extract unique phases from notes
    const uniquePhases = [...new Set(notes.map((n) => n.phase))];
    return uniquePhases.sort();
  }, [phases, notes]);

  // Filter notes by selected phase
  const filteredNotes = useMemo(() => {
    if (!currentPhase) {
      return notes;
    }
    return notes.filter((n) => n.phase === currentPhase);
  }, [notes, currentPhase]);

  // Sort notes by timestamp (newest first)
  const sortedNotes = useMemo(() => {
    return [...filteredNotes].sort((a, b) => {
      try {
        return (
          new Date(b.timestamp).getTime() - new Date(a.timestamp).getTime()
        );
      } catch {
        return 0;
      }
    });
  }, [filteredNotes]);

  const hasNotes = notes.length > 0;
  const showFilter = availablePhases.length > 1;

  return (
    <article className={cn("rounded-lg border bg-card p-3", className)}>
      <SectionHeader
        action={
          showFilter && (
            <PhaseFilter
              phases={availablePhases}
              value={currentPhase}
              onChange={handlePhaseChange}
            />
          )
        }
      >
        <span className="flex items-center gap-1.5">
          <MessageSquare className="size-3.5" />
          Notes
        </span>
      </SectionHeader>

      {!hasNotes ? (
        <p className="mt-2 text-[13px] text-muted-foreground">No notes yet</p>
      ) : sortedNotes.length === 0 ? (
        <p className="mt-2 text-[13px] text-muted-foreground">
          No notes for selected phase
        </p>
      ) : (
        <ScrollArea className="mt-2 h-[200px]">
          <div className="pr-2">
            {sortedNotes.map((note) => (
              <NoteEntry key={note.id} note={note} />
            ))}
          </div>
        </ScrollArea>
      )}
    </article>
  );
}
