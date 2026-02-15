/**
 * Settings store — persisted user preferences for editor, terminal, and test runner.
 *
 * Components read from this store instead of using hardcoded values.
 * All settings are persisted to localStorage via zustand/persist.
 */

import { create } from "zustand";
import { persist } from "zustand/middleware";

// ---------------------------------------------------------------------------
// Types
// ---------------------------------------------------------------------------

export interface EditorSettings {
  fontSize: number;
  tabSize: number;
  wordWrap: boolean;
  minimap: boolean;
  lineNumbers: boolean;
}

export interface TerminalSettings {
  fontSize: number;
}

export interface TestRunnerSettings {
  /** Timeout for .lp file execution (seconds) */
  lpTimeout: number;
  /** Timeout for .py pytest execution (seconds) */
  pyTimeout: number;
}

export interface SettingsState {
  editor: EditorSettings;
  terminal: TerminalSettings;
  testRunner: TestRunnerSettings;

  // Actions
  updateEditor: (patch: Partial<EditorSettings>) => void;
  updateTerminal: (patch: Partial<TerminalSettings>) => void;
  updateTestRunner: (patch: Partial<TestRunnerSettings>) => void;
  resetAll: () => void;
}

// ---------------------------------------------------------------------------
// Defaults
// ---------------------------------------------------------------------------

const DEFAULT_EDITOR: EditorSettings = {
  fontSize: 14,
  tabSize: 2,
  wordWrap: false,
  minimap: false,
  lineNumbers: true,
};

const DEFAULT_TERMINAL: TerminalSettings = {
  fontSize: 14,
};

const DEFAULT_TEST_RUNNER: TestRunnerSettings = {
  lpTimeout: 30,
  pyTimeout: 60,
};

// ---------------------------------------------------------------------------
// Store
// ---------------------------------------------------------------------------

export const useSettingsStore = create<SettingsState>()(
  persist(
    (set) => ({
      editor: { ...DEFAULT_EDITOR },
      terminal: { ...DEFAULT_TERMINAL },
      testRunner: { ...DEFAULT_TEST_RUNNER },

      updateEditor: (patch) =>
        set((s) => ({ editor: { ...s.editor, ...patch } })),

      updateTerminal: (patch) =>
        set((s) => ({ terminal: { ...s.terminal, ...patch } })),

      updateTestRunner: (patch) =>
        set((s) => ({ testRunner: { ...s.testRunner, ...patch } })),

      resetAll: () =>
        set({
          editor: { ...DEFAULT_EDITOR },
          terminal: { ...DEFAULT_TERMINAL },
          testRunner: { ...DEFAULT_TEST_RUNNER },
        }),
    }),
    {
      name: "mistaber-settings",
    },
  ),
);

// Re-export defaults for reset/comparison
export { DEFAULT_EDITOR, DEFAULT_TERMINAL, DEFAULT_TEST_RUNNER };
