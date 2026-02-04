/**
 * Dashboard global state store using Zustand.
 *
 * Manages:
 * - Current world context for all queries
 * - Current encoding reference being validated
 * - Query history for quick access
 * - UI preferences
 */

import { create } from "zustand"
import { persist } from "zustand/middleware"

export type BottomTab = 'terminal' | 'output' | 'problems'

export interface QueryHistoryItem {
  id: string
  pattern: string
  world: string | null
  timestamp: number
  resultCount: number
}

interface DashboardState {
  // World context
  currentWorld: string
  setCurrentWorld: (world: string) => void

  // Encoding reference
  currentReference: string
  setCurrentReference: (reference: string) => void

  // Active session for terminal connection
  activeSessionId: string | null
  setActiveSessionId: (sessionId: string | null) => void

  // Query history (persisted)
  queryHistory: QueryHistoryItem[]
  addToHistory: (item: Omit<QueryHistoryItem, "id" | "timestamp">) => void
  clearHistory: () => void

  // UI state
  sidebarCollapsed: boolean
  toggleSidebar: () => void
  terminalCollapsed: boolean
  toggleTerminal: () => void
  terminalMaximized: boolean
  toggleTerminalMaximize: () => void
  activeBottomTab: BottomTab
  setActiveBottomTab: (tab: BottomTab) => void

  // Save tracking
  lastSavedAt: number | null
  setLastSavedAt: (ts: number) => void

  // Coverage navigation
  selectedCoverageSection: string | null
  setSelectedCoverageSection: (sectionId: string | null) => void
}

export const useDashboardStore = create<DashboardState>()(
  persist(
    (set) => ({
      // World context - default to mechaber (commonly used world)
      currentWorld: "mechaber",
      setCurrentWorld: (world) => set({ currentWorld: world }),

      // Encoding reference
      currentReference: "YD 87:3",
      setCurrentReference: (reference) => set({ currentReference: reference }),

      // Active session for terminal connection
      activeSessionId: null,
      setActiveSessionId: (sessionId) => set({ activeSessionId: sessionId }),

      // Query history
      queryHistory: [],
      addToHistory: (item) => {
        const newItem: QueryHistoryItem = {
          ...item,
          id: crypto.randomUUID(),
          timestamp: Date.now(),
        }
        set((state) => ({
          queryHistory: [newItem, ...state.queryHistory.slice(0, 19)], // Keep last 20
        }))
      },
      clearHistory: () => set({ queryHistory: [] }),

      // UI state
      sidebarCollapsed: false,
      toggleSidebar: () =>
        set((state) => ({ sidebarCollapsed: !state.sidebarCollapsed })),
      terminalCollapsed: false,
      toggleTerminal: () =>
        set((state) => ({ terminalCollapsed: !state.terminalCollapsed })),
      terminalMaximized: false,
      toggleTerminalMaximize: () =>
        set((state) => ({ terminalMaximized: !state.terminalMaximized })),
      activeBottomTab: 'terminal' as BottomTab,
      setActiveBottomTab: (tab) => set({ activeBottomTab: tab }),

      // Save tracking
      lastSavedAt: null,
      setLastSavedAt: (ts) => set({ lastSavedAt: ts }),

      // Coverage navigation
      selectedCoverageSection: null,
      setSelectedCoverageSection: (sectionId) => set({ selectedCoverageSection: sectionId }),
    }),
    {
      name: "mistaber-dashboard",
      partialize: (state) => ({
        currentWorld: state.currentWorld,
        queryHistory: state.queryHistory,
        sidebarCollapsed: state.sidebarCollapsed,
        terminalCollapsed: state.terminalCollapsed,
        lastSavedAt: state.lastSavedAt,
        activeSessionId: state.activeSessionId,
        selectedCoverageSection: state.selectedCoverageSection,
      }),
    }
  )
)
