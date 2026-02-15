import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip";
import { cn } from "@/lib/utils";

// =============================================================================
// Types
// =============================================================================

export interface Section {
  id: string;
  name: string;
  hebrewName: string;
  simanRange: [number, number];
}

export interface SectionChipsProps {
  sections: Section[];
  selectedSection: string | null; // null = "All"
  onSectionChange: (sectionId: string | null) => void;
}

// =============================================================================
// Helpers
// =============================================================================

/**
 * Format siman range as "start-end" string.
 */
function formatSimanRange(range: [number, number]): string {
  return `${range[0]}-${range[1]}`;
}

// =============================================================================
// Subcomponents
// =============================================================================

interface ChipProps {
  label: string;
  tooltip?: string;
  isSelected: boolean;
  onClick: () => void;
}

function Chip({ label, tooltip, isSelected, onClick }: ChipProps) {
  const chipButton = (
    <button
      type="button"
      onClick={onClick}
      className={cn(
        "rounded-full px-3 py-1 text-sm font-medium transition-colors",
        "focus:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2",
        isSelected
          ? "bg-primary text-primary-foreground"
          : "bg-transparent border border-input text-muted-foreground hover:bg-accent",
      )}
      aria-pressed={isSelected}
    >
      {label}
    </button>
  );

  if (tooltip) {
    return (
      <Tooltip>
        <TooltipTrigger asChild>{chipButton}</TooltipTrigger>
        <TooltipContent>{tooltip}</TooltipContent>
      </Tooltip>
    );
  }

  return chipButton;
}

// =============================================================================
// SectionChips Component
// =============================================================================

export function SectionChips({
  sections,
  selectedSection,
  onSectionChange,
}: SectionChipsProps) {
  return (
    <div
      className="flex items-center gap-2 flex-wrap"
      role="radiogroup"
      aria-label="Section filter"
    >
      {/* "All" chip */}
      <Chip
        label="All"
        isSelected={selectedSection === null}
        onClick={() => onSectionChange(null)}
      />

      {/* Section chips */}
      {sections.map((section) => (
        <Chip
          key={section.id}
          label={`${section.name} ${formatSimanRange(section.simanRange)}`}
          tooltip={section.hebrewName}
          isSelected={selectedSection === section.id}
          onClick={() => onSectionChange(section.id)}
        />
      ))}
    </div>
  );
}
