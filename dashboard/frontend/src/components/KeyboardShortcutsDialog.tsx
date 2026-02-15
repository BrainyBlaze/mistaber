/**
 * Dialog displaying all available keyboard shortcuts grouped by category.
 *
 * Each shortcut's key combo is rendered as individual Badge elements for
 * each token (modifiers + key), providing a clear visual representation.
 */

import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
} from "@/components/ui/dialog";
import { Badge } from "@/components/ui/badge";
import { SHORTCUT_DEFINITIONS } from "@/hooks/useKeyboardShortcuts";
import type { ShortcutDefinition } from "@/hooks/useKeyboardShortcuts";

interface KeyboardShortcutsDialogProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

/** Human-readable category labels in display order. */
const CATEGORY_ORDER: { id: ShortcutDefinition["category"]; label: string }[] =
  [
    { id: "navigation", label: "Navigation" },
    { id: "query", label: "Query" },
    { id: "session", label: "Session" },
    { id: "global", label: "Global" },
  ];

/**
 * Maps a key token to a human-friendly display label.
 * E.g., "ctrl" -> "Ctrl", "enter" -> "Enter", "?" -> "?"
 */
function formatKeyToken(token: string): string {
  const labels: Record<string, string> = {
    ctrl: "Ctrl",
    alt: "Alt",
    shift: "Shift",
    meta: "Cmd",
    enter: "Enter",
    escape: "Esc",
    space: "Space",
    arrowup: "Up",
    arrowdown: "Down",
    arrowleft: "Left",
    arrowright: "Right",
    backspace: "Backspace",
    delete: "Delete",
    tab: "Tab",
  };
  const lower = token.toLowerCase();
  if (labels[lower]) return labels[lower];
  // Single character keys: display uppercase for letters
  if (token.length === 1 && /[a-z]/i.test(token)) return token.toUpperCase();
  // Numbers and symbols stay as-is
  return token;
}

/**
 * Splits a key combo string into its individual tokens and formats them.
 * E.g., "ctrl+enter" -> ["Ctrl", "Enter"], "alt+1" -> ["Alt", "1"]
 */
function parseKeyTokens(combo: string): string[] {
  return combo.split("+").map(formatKeyToken);
}

export function KeyboardShortcutsDialog({
  open,
  onOpenChange,
}: KeyboardShortcutsDialogProps) {
  // Group definitions by category
  const grouped = new Map<
    ShortcutDefinition["category"],
    ShortcutDefinition[]
  >();
  for (const def of SHORTCUT_DEFINITIONS) {
    const existing = grouped.get(def.category);
    if (existing) {
      existing.push(def);
    } else {
      grouped.set(def.category, [def]);
    }
  }

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-md">
        <DialogHeader>
          <DialogTitle>Keyboard Shortcuts</DialogTitle>
          <DialogDescription>
            Available keyboard shortcuts for quick navigation and actions.
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6 mt-2">
          {CATEGORY_ORDER.map(({ id, label }) => {
            const shortcuts = grouped.get(id);
            if (!shortcuts || shortcuts.length === 0) return null;

            return (
              <div key={id}>
                <h3 className="text-sm font-semibold text-muted-foreground uppercase tracking-wider mb-3">
                  {label}
                </h3>
                <div className="space-y-2">
                  {shortcuts.map((shortcut) => {
                    const tokens = parseKeyTokens(shortcut.key);
                    return (
                      <div
                        key={shortcut.key}
                        className="flex items-center justify-between py-1"
                      >
                        <span className="text-sm">{shortcut.label}</span>
                        <div className="flex items-center gap-1">
                          {tokens.map((token, i) => (
                            <Badge
                              key={i}
                              variant="outline"
                              className="font-mono text-xs px-1.5 py-0.5"
                            >
                              {token}
                            </Badge>
                          ))}
                        </div>
                      </div>
                    );
                  })}
                </div>
              </div>
            );
          })}
        </div>
      </DialogContent>
    </Dialog>
  );
}
