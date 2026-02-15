import * as React from "react";
import { useCallback, useRef, useMemo, useState } from "react";
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip";
import { cn } from "@/lib/utils";

// =============================================================================
// Types
// =============================================================================

export type SeifStatus =
  | "approved"
  | "in_review"
  | "in_progress"
  | "queued"
  | "not_started";

export interface Seif {
  siman: number;
  seif: number;
  status: SeifStatus;
  sessionId?: string;
}

export interface HeatmapRow {
  siman: number;
  seifim: Seif[];
}

export interface CoverageHeatmapProps {
  rows: HeatmapRow[];
  selectedSeif?: { siman: number; seif: number } | null;
  onSeifSelect?: (seif: Seif | null) => void;
  onSeifDoubleClick?: (seif: Seif) => void;
}

// =============================================================================
// Constants
// =============================================================================

/**
 * Cell dimensions as specified in design spec.
 */
const CELL_SIZE = 24;
const CELL_GAP = 2;

/**
 * Status colors as defined in the design spec.
 */
const STATUS_COLORS: Record<SeifStatus, string> = {
  approved: "#22c55e", // green-500
  in_review: "#a855f7", // purple-500
  in_progress: "#f59e0b", // amber-500
  queued: "#3b82f6", // blue-500 (outline)
  not_started: "#4b5563", // gray-600 - more visible on dark backgrounds
};

/**
 * Status display labels for tooltips.
 */
const STATUS_LABELS: Record<SeifStatus, string> = {
  approved: "Approved",
  in_review: "In Review",
  in_progress: "In Progress",
  queued: "Queued",
  not_started: "Not Started",
};

// =============================================================================
// Helpers
// =============================================================================

/**
 * Generate the tooltip text for a seif cell.
 */
function getTooltipText(seif: Seif): string {
  return `YD ${seif.siman}:${seif.seif} — ${STATUS_LABELS[seif.status]}`;
}

/**
 * Calculate the maximum number of seifim across all rows.
 */
function getMaxSeifCount(rows: HeatmapRow[]): number {
  return rows.reduce((max, row) => Math.max(max, row.seifim.length), 0);
}

/**
 * Build a flat list of all seifim with their row/column indices for navigation.
 */
function buildNavigationMap(
  rows: HeatmapRow[],
): Array<{ seif: Seif; rowIndex: number; colIndex: number }> {
  const map: Array<{ seif: Seif; rowIndex: number; colIndex: number }> = [];
  rows.forEach((row, rowIndex) => {
    row.seifim.forEach((seif, colIndex) => {
      map.push({ seif, rowIndex, colIndex });
    });
  });
  return map;
}

// =============================================================================
// Subcomponents
// =============================================================================

interface HeatmapCellProps {
  seif: Seif;
  isSelected: boolean;
  isFocused: boolean;
  tabIndex: number;
  onSelect: (seif: Seif) => void;
  onDoubleClick: (seif: Seif) => void;
  onKeyDown: (e: React.KeyboardEvent, seif: Seif) => void;
  cellRef?: React.RefObject<HTMLButtonElement | null>;
}

function HeatmapCell({
  seif,
  isSelected,
  isFocused,
  tabIndex,
  onSelect,
  onDoubleClick,
  onKeyDown,
  cellRef,
}: HeatmapCellProps) {
  const isOutlined = seif.status === "queued";
  const color = STATUS_COLORS[seif.status];

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <button
          ref={cellRef}
          type="button"
          tabIndex={tabIndex}
          onClick={() => onSelect(seif)}
          onDoubleClick={() => onDoubleClick(seif)}
          onKeyDown={(e) => onKeyDown(e, seif)}
          className={cn(
            "rounded transition-all duration-150",
            "focus:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-1",
            isSelected &&
              "ring-2 ring-white ring-offset-1 ring-offset-background",
          )}
          style={{
            width: CELL_SIZE,
            height: CELL_SIZE,
            backgroundColor: isOutlined ? "transparent" : color,
            border: isOutlined ? `2px solid ${color}` : "none",
            boxShadow: isFocused ? `0 0 0 2px ${color}40` : undefined,
          }}
          aria-label={getTooltipText(seif)}
          aria-pressed={isSelected}
          data-siman={seif.siman}
          data-seif={seif.seif}
        />
      </TooltipTrigger>
      <TooltipContent>{getTooltipText(seif)}</TooltipContent>
    </Tooltip>
  );
}

interface SimanLabelProps {
  siman: number;
}

function SimanLabel({ siman }: SimanLabelProps) {
  return (
    <div
      className="sticky left-0 z-10 flex items-center justify-end pr-2 bg-background font-mono text-sm text-muted-foreground"
      style={{
        width: 48,
        height: CELL_SIZE,
      }}
    >
      {siman}
    </div>
  );
}

interface SeifHeadersProps {
  maxSeifCount: number;
}

function SeifHeaders({ maxSeifCount }: SeifHeadersProps) {
  return (
    <div className="flex items-end" style={{ marginLeft: 48, gap: CELL_GAP }}>
      {Array.from({ length: maxSeifCount }, (_, i) => (
        <div
          key={i + 1}
          className="flex items-center justify-center text-xs text-muted-foreground font-mono"
          style={{
            width: CELL_SIZE,
            height: 20,
          }}
        >
          {i + 1}
        </div>
      ))}
    </div>
  );
}

interface LegendItemProps {
  status: SeifStatus;
  color: string;
  label: string;
}

function LegendItem({ status, color, label }: LegendItemProps) {
  const isOutlined = status === "queued";

  return (
    <div className="flex items-center gap-1.5">
      <div
        className="rounded"
        style={{
          width: 12,
          height: 12,
          backgroundColor: isOutlined ? "transparent" : color,
          border: isOutlined ? `2px solid ${color}` : "none",
        }}
      />
      <span className="text-xs text-muted-foreground">{label}</span>
    </div>
  );
}

function Legend() {
  return (
    <div className="flex items-center gap-4 flex-wrap">
      <LegendItem
        status="approved"
        color={STATUS_COLORS.approved}
        label="Approved"
      />
      <LegendItem
        status="in_review"
        color={STATUS_COLORS.in_review}
        label="In Review"
      />
      <LegendItem
        status="in_progress"
        color={STATUS_COLORS.in_progress}
        label="In Progress"
      />
      <LegendItem status="queued" color={STATUS_COLORS.queued} label="Queued" />
      <LegendItem
        status="not_started"
        color={STATUS_COLORS.not_started}
        label="Not Started"
      />
    </div>
  );
}

// =============================================================================
// CoverageHeatmap Component
// =============================================================================

export function CoverageHeatmap({
  rows,
  selectedSeif,
  onSeifSelect,
  onSeifDoubleClick,
}: CoverageHeatmapProps) {
  const [focusedCell, setFocusedCell] = useState<{
    siman: number;
    seif: number;
  } | null>(null);
  const cellRefs = useRef<
    Map<string, React.RefObject<HTMLButtonElement | null>>
  >(new Map());

  const maxSeifCount = useMemo(() => getMaxSeifCount(rows), [rows]);
  const navMap = useMemo(() => buildNavigationMap(rows), [rows]);

  /**
   * Get or create a ref for a cell.
   */
  const getCellRef = useCallback(
    (
      siman: number,
      seif: number,
    ): React.RefObject<HTMLButtonElement | null> => {
      const key = `${siman}:${seif}`;
      if (!cellRefs.current.has(key)) {
        cellRefs.current.set(key, React.createRef<HTMLButtonElement>());
      }
      return cellRefs.current.get(key)!;
    },
    [],
  );

  /**
   * Find the navigation index for a given cell.
   */
  const findNavIndex = useCallback(
    (siman: number, seif: number): number => {
      return navMap.findIndex(
        (item) => item.seif.siman === siman && item.seif.seif === seif,
      );
    },
    [navMap],
  );

  /**
   * Handle cell selection.
   */
  const handleSelect = useCallback(
    (seif: Seif) => {
      onSeifSelect?.(seif);
    },
    [onSeifSelect],
  );

  /**
   * Handle double-click on a cell.
   */
  const handleDoubleClick = useCallback(
    (seif: Seif) => {
      if (seif.sessionId) {
        onSeifDoubleClick?.(seif);
      }
    },
    [onSeifDoubleClick],
  );

  /**
   * Handle keyboard navigation.
   */
  const handleKeyDown = useCallback(
    (e: React.KeyboardEvent, currentSeif: Seif) => {
      const currentIndex = findNavIndex(currentSeif.siman, currentSeif.seif);
      if (currentIndex === -1) return;

      const currentNav = navMap[currentIndex];
      let nextNav: typeof currentNav | undefined;

      switch (e.key) {
        case "ArrowRight": {
          e.preventDefault();
          // Move to next cell in the same row or first cell of next row
          const nextInRow = navMap.find(
            (item) =>
              item.rowIndex === currentNav.rowIndex &&
              item.colIndex === currentNav.colIndex + 1,
          );
          if (nextInRow) {
            nextNav = nextInRow;
          } else {
            // Try first cell of next row
            const firstInNextRow = navMap.find(
              (item) =>
                item.rowIndex === currentNav.rowIndex + 1 &&
                item.colIndex === 0,
            );
            if (firstInNextRow) {
              nextNav = firstInNextRow;
            }
          }
          break;
        }
        case "ArrowLeft": {
          e.preventDefault();
          // Move to previous cell in the same row or last cell of previous row
          const prevInRow = navMap.find(
            (item) =>
              item.rowIndex === currentNav.rowIndex &&
              item.colIndex === currentNav.colIndex - 1,
          );
          if (prevInRow) {
            nextNav = prevInRow;
          } else if (currentNav.rowIndex > 0) {
            // Try last cell of previous row
            const prevRowCells = navMap.filter(
              (item) => item.rowIndex === currentNav.rowIndex - 1,
            );
            if (prevRowCells.length > 0) {
              nextNav = prevRowCells[prevRowCells.length - 1];
            }
          }
          break;
        }
        case "ArrowDown": {
          e.preventDefault();
          // Move to same column in next row (or closest column if not available)
          const nextRowCells = navMap.filter(
            (item) => item.rowIndex === currentNav.rowIndex + 1,
          );
          if (nextRowCells.length > 0) {
            const sameCol = nextRowCells.find(
              (item) => item.colIndex === currentNav.colIndex,
            );
            nextNav =
              sameCol ||
              nextRowCells[
                Math.min(currentNav.colIndex, nextRowCells.length - 1)
              ];
          }
          break;
        }
        case "ArrowUp": {
          e.preventDefault();
          // Move to same column in previous row (or closest column if not available)
          const prevRowCells = navMap.filter(
            (item) => item.rowIndex === currentNav.rowIndex - 1,
          );
          if (prevRowCells.length > 0) {
            const sameCol = prevRowCells.find(
              (item) => item.colIndex === currentNav.colIndex,
            );
            nextNav =
              sameCol ||
              prevRowCells[
                Math.min(currentNav.colIndex, prevRowCells.length - 1)
              ];
          }
          break;
        }
        case "Enter":
        case " ": {
          e.preventDefault();
          handleSelect(currentSeif);
          break;
        }
        case "Home": {
          e.preventDefault();
          // Move to first cell of current row
          const firstInRow = navMap.find(
            (item) =>
              item.rowIndex === currentNav.rowIndex && item.colIndex === 0,
          );
          if (firstInRow) {
            nextNav = firstInRow;
          }
          break;
        }
        case "End": {
          e.preventDefault();
          // Move to last cell of current row
          const rowCells = navMap.filter(
            (item) => item.rowIndex === currentNav.rowIndex,
          );
          if (rowCells.length > 0) {
            nextNav = rowCells[rowCells.length - 1];
          }
          break;
        }
      }

      if (nextNav) {
        const ref = getCellRef(nextNav.seif.siman, nextNav.seif.seif);
        setFocusedCell({ siman: nextNav.seif.siman, seif: nextNav.seif.seif });
        ref.current?.focus();
      }
    },
    [findNavIndex, navMap, getCellRef, handleSelect],
  );

  /**
   * Check if a cell is selected.
   */
  const isSelected = useCallback(
    (seif: Seif): boolean => {
      if (!selectedSeif) return false;
      return (
        selectedSeif.siman === seif.siman && selectedSeif.seif === seif.seif
      );
    },
    [selectedSeif],
  );

  /**
   * Check if a cell is focused.
   */
  const isFocused = useCallback(
    (seif: Seif): boolean => {
      if (!focusedCell) return false;
      return focusedCell.siman === seif.siman && focusedCell.seif === seif.seif;
    },
    [focusedCell],
  );

  /**
   * Calculate tabIndex for a cell (only first cell gets 0, others get -1).
   */
  const getTabIndex = useCallback(
    (rowIndex: number, colIndex: number): number => {
      // If there's a selected cell, it should be the tab target
      if (selectedSeif) {
        const row = rows[rowIndex];
        if (row && row.seifim[colIndex]) {
          const seif = row.seifim[colIndex];
          return seif.siman === selectedSeif.siman &&
            seif.seif === selectedSeif.seif
            ? 0
            : -1;
        }
      }
      // Otherwise, first cell is the tab target
      return rowIndex === 0 && colIndex === 0 ? 0 : -1;
    },
    [rows, selectedSeif],
  );

  if (rows.length === 0) {
    return (
      <div className="flex items-center justify-center h-48 text-muted-foreground">
        No coverage data available
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      {/* Seif headers */}
      <SeifHeaders maxSeifCount={maxSeifCount} />

      {/* Grid container with horizontal scroll */}
      <div
        className="overflow-x-auto"
        role="grid"
        aria-label="Coverage heatmap"
      >
        <div className="flex flex-col" style={{ gap: CELL_GAP }}>
          {/* eslint-disable-next-line react-hooks/refs -- getCellRef lazily creates refs for dynamic grid cells */}
          {rows.map((row, rowIndex) => (
            <div
              key={row.siman}
              className="flex items-center"
              role="row"
              aria-rowindex={rowIndex + 1}
            >
              {/* Sticky siman label */}
              <SimanLabel siman={row.siman} />

              {/* Seif cells */}
              <div className="flex" style={{ gap: CELL_GAP }} role="rowgroup">
                {row.seifim.map((seif, colIndex) => (
                  <HeatmapCell
                    key={`${seif.siman}:${seif.seif}`}
                    seif={seif}
                    isSelected={isSelected(seif)}
                    isFocused={isFocused(seif)}
                    tabIndex={getTabIndex(rowIndex, colIndex)}
                    onSelect={handleSelect}
                    onDoubleClick={handleDoubleClick}
                    onKeyDown={handleKeyDown}
                    cellRef={getCellRef(seif.siman, seif.seif)}
                  />
                ))}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Legend */}
      <div className="pt-2 border-t">
        <Legend />
      </div>
    </div>
  );
}
