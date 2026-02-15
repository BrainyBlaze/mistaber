// dashboard/frontend/src/stores/outputStore.ts
import { create } from "zustand";

export interface OutputEntry {
  id: string;
  timestamp: Date;
  type: "query" | "test" | "build" | "info" | "error";
  title: string;
  content: string;
  duration?: number;
}

export interface Problem {
  id: string;
  severity: "error" | "warning" | "info";
  message: string;
  file?: string;
  line?: number;
  column?: number;
}

interface OutputState {
  entries: OutputEntry[];
  problems: Problem[];
  addEntry: (entry: Omit<OutputEntry, "id" | "timestamp">) => void;
  addProblem: (problem: Omit<Problem, "id">) => void;
  clearEntries: () => void;
  clearProblems: () => void;
}

export const useOutputStore = create<OutputState>((set) => ({
  entries: [],
  problems: [],

  addEntry: (entry) =>
    set((state) => ({
      entries: [
        { ...entry, id: crypto.randomUUID(), timestamp: new Date() },
        ...state.entries,
      ].slice(0, 100), // Keep last 100 entries
    })),

  addProblem: (problem) =>
    set((state) => ({
      problems: [{ ...problem, id: crypto.randomUUID() }, ...state.problems],
    })),

  clearEntries: () => set({ entries: [] }),
  clearProblems: () => set({ problems: [] }),
}));
