// dashboard/frontend/src/stores/editorStore.ts
import { create } from "zustand";
import type { ReactNode } from "react";

interface EditorTab {
  id: string;
  title: string;
  content: ReactNode;
  isDirty?: boolean;
}

interface EditorState {
  tabs: EditorTab[];
  activeTabId: string | null;
  openFile: (id: string, title: string, content: ReactNode) => void;
  closeTab: (id: string) => void;
  setActiveTab: (id: string) => void;
}

export const useEditorStore = create<EditorState>((set, get) => ({
  tabs: [],
  activeTabId: null,

  openFile: (id, title, content) => {
    const { tabs } = get();
    const existing = tabs.find((t) => t.id === id);
    if (existing) {
      set({ activeTabId: id });
    } else {
      set({
        tabs: [...tabs, { id, title, content }],
        activeTabId: id,
      });
    }
  },

  closeTab: (id) => {
    const { tabs, activeTabId } = get();
    const newTabs = tabs.filter((t) => t.id !== id);
    let newActiveId = activeTabId;
    if (activeTabId === id) {
      const idx = tabs.findIndex((t) => t.id === id);
      newActiveId = newTabs[idx - 1]?.id ?? newTabs[0]?.id ?? null;
    }
    set({ tabs: newTabs, activeTabId: newActiveId });
  },

  setActiveTab: (id) => set({ activeTabId: id }),
}));
