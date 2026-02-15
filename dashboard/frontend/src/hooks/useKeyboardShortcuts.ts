/**
 * Global keyboard shortcuts hook.
 *
 * Registers document-level key listeners, parses key combos,
 * and suppresses shortcuts when focus is inside interactive text elements
 * (except for Ctrl+Enter which always fires).
 */

import { useEffect } from "react";

/**
 * A single shortcut action with its key combo, display metadata, and handler.
 */
export interface ShortcutAction {
  /** Key combo string, e.g. "ctrl+enter", "alt+1", "shift+?" */
  key: string;
  /** Human-readable label describing what this shortcut does */
  label: string;
  /** Category for grouping in the help dialog */
  category: "navigation" | "query" | "session" | "global";
  /** Callback invoked when the shortcut is triggered */
  handler: () => void;
}

/**
 * A shortcut definition without a handler, used for the help dialog.
 */
export interface ShortcutDefinition {
  key: string;
  label: string;
  category: "navigation" | "query" | "session" | "global";
}

/**
 * Static shortcut definitions (without handlers) for display in the help dialog.
 * Handlers are wired up by the consumer in AppShell via ShortcutAction[].
 */
export const SHORTCUT_DEFINITIONS: ShortcutDefinition[] = [
  { key: "alt+1", label: "Go to Sources", category: "navigation" },
  { key: "alt+2", label: "Go to Query", category: "navigation" },
  { key: "alt+3", label: "Go to Tests", category: "navigation" },
  { key: "alt+4", label: "Go to Worlds", category: "navigation" },
  { key: "alt+5", label: "Go to Checklist", category: "navigation" },
  { key: "alt+6", label: "Go to Coverage", category: "navigation" },
  { key: "alt+7", label: "Go to Files", category: "navigation" },
  { key: "alt+8", label: "Go to Session", category: "navigation" },
  { key: "ctrl+enter", label: "Run query", category: "query" },
  { key: "ctrl+k", label: "Open command palette", category: "global" },
  { key: "ctrl+b", label: "Toggle sidebar", category: "global" },
  { key: "ctrl+`", label: "Toggle terminal", category: "global" },
  { key: "shift+?", label: "Show keyboard shortcuts", category: "global" },
];

/**
 * Parsed representation of a key combo for matching against keyboard events.
 */
interface ParsedCombo {
  ctrl: boolean;
  alt: boolean;
  shift: boolean;
  meta: boolean;
  key: string;
}

/**
 * Parses a key combo string like "ctrl+enter" or "shift+?" into its parts.
 * Modifier tokens: ctrl, alt, shift, meta. The final token is the key.
 */
function parseCombo(combo: string): ParsedCombo {
  const parts = combo.toLowerCase().split("+");
  const modifiers = new Set(parts.slice(0, -1));
  const key = parts[parts.length - 1];

  return {
    ctrl: modifiers.has("ctrl"),
    alt: modifiers.has("alt"),
    shift: modifiers.has("shift"),
    meta: modifiers.has("meta"),
    key,
  };
}

/**
 * Returns true if the given keyboard event matches the parsed key combo.
 *
 * Handles the special case of "shift+?" where pressing Shift produces
 * event.key === "?" (already shifted), so we do NOT require shiftKey
 * to be false when the combo has no shift modifier -- instead we compare
 * the event key directly.
 */
function matchesShortcut(event: KeyboardEvent, combo: ParsedCombo): boolean {
  // Check modifier keys
  if (combo.ctrl !== (event.ctrlKey || event.metaKey)) return false;
  if (combo.alt !== event.altKey) return false;
  if (combo.meta !== event.metaKey) return false;

  // For shift: when the combo explicitly requires shift, check it.
  // When the combo does NOT require shift but the key itself is produced by shift
  // (like "?"), we still need shiftKey to be false for non-shift combos.
  if (combo.shift !== event.shiftKey) return false;

  // Compare the key (case-insensitive)
  const eventKey = event.key.toLowerCase();

  // "enter" matches both "Enter" and "enter"
  if (combo.key === "enter") return eventKey === "enter";

  return eventKey === combo.key;
}

/**
 * Returns true if the event target is a text input element where
 * keyboard shortcuts should be suppressed.
 */
function isTextInput(target: EventTarget | null): boolean {
  if (!target || !(target instanceof HTMLElement)) return false;

  const tagName = target.tagName.toLowerCase();
  if (tagName === "input") {
    const inputType = (target as HTMLInputElement).type.toLowerCase();
    // Only suppress for text-like input types
    const textTypes = new Set([
      "text",
      "password",
      "email",
      "number",
      "search",
      "tel",
      "url",
      "date",
      "datetime-local",
      "month",
      "time",
      "week",
    ]);
    return textTypes.has(inputType);
  }

  if (tagName === "textarea") return true;
  if (target.isContentEditable) return true;

  return false;
}

/**
 * Hook that registers global keyboard shortcuts on the document.
 *
 * Shortcuts are suppressed when focus is inside a text input, textarea,
 * or contentEditable element -- except for Ctrl+Enter which always fires.
 *
 * Cleans up all listeners on unmount.
 *
 * @param shortcuts - Array of ShortcutAction objects to register.
 */
export function useKeyboardShortcuts(shortcuts: ShortcutAction[]): void {
  useEffect(() => {
    // Pre-parse all combos once
    const parsed = shortcuts.map((shortcut) => ({
      combo: parseCombo(shortcut.key),
      action: shortcut,
    }));

    function handleKeyDown(event: KeyboardEvent) {
      const inTextInput = isTextInput(event.target);

      for (const { combo, action } of parsed) {
        if (matchesShortcut(event, combo)) {
          // Suppress shortcuts in text inputs, except Ctrl+Enter
          if (inTextInput && action.key.toLowerCase() !== "ctrl+enter") {
            return;
          }

          event.preventDefault();
          event.stopPropagation();
          action.handler();
          return;
        }
      }
    }

    document.addEventListener("keydown", handleKeyDown, { capture: true });

    return () => {
      document.removeEventListener("keydown", handleKeyDown, { capture: true });
    };
  }, [shortcuts]);
}
