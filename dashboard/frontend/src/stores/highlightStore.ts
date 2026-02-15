/**
 * Shared highlighting state for synchronized source↔encoding highlighting.
 *
 * When a user clicks on a Hebrew text segment or an encoding rule,
 * the corresponding element in the other panel highlights.
 */

import { create } from "zustand";

interface HighlightState {
  /** Currently highlighted rule ID (e.g., "rule-0", "rule-5") */
  highlightedRuleId: string | null;
  /** Currently highlighted source segment index */
  highlightedSourceSegment: number | null;
  /** Map from rule IDs to source segment indices */
  ruleToSourceMap: Record<string, number[]>;
  /** Map from source segment indices to rule IDs */
  sourceToRuleMap: Record<number, string[]>;

  setHighlightedRule: (ruleId: string | null) => void;
  setHighlightedSource: (segmentIndex: number | null) => void;
  setMappings: (
    ruleToSource: Record<string, number[]>,
    sourceToRule: Record<number, string[]>,
  ) => void;
  clearHighlight: () => void;
}

export const useHighlightStore = create<HighlightState>()((set) => ({
  highlightedRuleId: null,
  highlightedSourceSegment: null,
  ruleToSourceMap: {},
  sourceToRuleMap: {},

  setHighlightedRule: (ruleId) =>
    set((state) => ({
      highlightedRuleId: ruleId,
      highlightedSourceSegment: ruleId
        ? (state.ruleToSourceMap[ruleId]?.[0] ?? null)
        : null,
    })),

  setHighlightedSource: (segmentIndex) =>
    set((state) => ({
      highlightedSourceSegment: segmentIndex,
      highlightedRuleId:
        segmentIndex !== null
          ? (state.sourceToRuleMap[segmentIndex]?.[0] ?? null)
          : null,
    })),

  setMappings: (ruleToSource, sourceToRule) =>
    set({ ruleToSourceMap: ruleToSource, sourceToRuleMap: sourceToRule }),

  clearHighlight: () =>
    set({ highlightedRuleId: null, highlightedSourceSegment: null }),
}));
