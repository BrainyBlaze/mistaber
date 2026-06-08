// dashboard/frontend/src/components/BottomPanel/OutputPanel.tsx
/**
 * OutputPanel — xterm.js-based read-only output display.
 *
 * Each output entry (test result, query result, error) is written
 * to an xterm terminal instance with ANSI color formatting.
 * Scroll and selection come free from xterm.
 */

import { useRef, useEffect, useCallback } from "react";
import { Terminal as XTerm } from "@xterm/xterm";
import { ClipboardAddon } from "@xterm/addon-clipboard";
import { FitAddon } from "@xterm/addon-fit";
import { WebLinksAddon } from "@xterm/addon-web-links";
import "@xterm/xterm/css/xterm.css";
import { useOutputStore, type OutputEntry } from "@/stores/outputStore";
import { useSettingsStore } from "@/stores/settingsStore";
import { Button } from "@/components/ui/button";
import { Trash2 } from "lucide-react";

// ANSI color codes
const RESET = "\x1b[0m";
const BOLD = "\x1b[1m";
const DIM = "\x1b[2m";
const GREEN = "\x1b[32m";
const RED = "\x1b[31m";
const BLUE = "\x1b[34m";
const YELLOW = "\x1b[33m";
const GRAY = "\x1b[90m";

function typeColor(type: OutputEntry["type"]): string {
  switch (type) {
    case "query":
      return BLUE;
    case "test":
      return GREEN;
    case "build":
      return YELLOW;
    case "error":
      return RED;
    default:
      return GRAY;
  }
}

function typeLabel(type: OutputEntry["type"]): string {
  switch (type) {
    case "query":
      return "QUERY";
    case "test":
      return "TEST";
    case "build":
      return "BUILD";
    case "error":
      return "ERROR";
    default:
      return "INFO";
  }
}

function formatEntry(entry: OutputEntry): string {
  const color = typeColor(entry.type);
  const label = typeLabel(entry.type);
  const ts = entry.timestamp.toLocaleTimeString();
  const dur = entry.duration
    ? ` ${GRAY}(${(entry.duration / 1000).toFixed(1)}s)${RESET}`
    : "";

  let out = `${GRAY}${ts}${RESET} ${color}${BOLD}[${label}]${RESET} ${BOLD}${entry.title}${RESET}${dur}\r\n`;

  // Write content lines — replace \n with \r\n for xterm
  if (entry.content) {
    const lines = entry.content.replace(/\r\n/g, "\n").split("\n");
    for (const line of lines) {
      out += `  ${DIM}${line}${RESET}\r\n`;
    }
  }

  out += `${GRAY}${"─".repeat(60)}${RESET}\r\n`;
  return out;
}

export function OutputPanel() {
  const { entries, clearEntries } = useOutputStore();
  const terminalFontSize = useSettingsStore((s) => s.terminal.fontSize);
  const termRef = useRef<XTerm | null>(null);
  const fitAddonRef = useRef<FitAddon | null>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const wrapperRef = useRef<HTMLDivElement>(null);
  // Create terminal once (recreates when font size changes)
  useEffect(() => {
    if (!containerRef.current) return;

    const term = new XTerm({
      cursorBlink: false,
      disableStdin: true,
      fontSize: terminalFontSize,
      fontFamily: "JetBrains Mono, Menlo, Monaco, monospace",
      scrollback: 10000,
      theme: {
        background: "#1a1a1a",
        foreground: "#d4d4d4",
        cursor: "#1a1a1a", // Hidden cursor
        cursorAccent: "#1a1a1a",
        selectionBackground: "#da775640",
        black: "#1a1a1a",
        red: "#e06c75",
        green: "#7dcc8a",
        yellow: "#d4a656",
        blue: "#6b9ded",
        magenta: "#c678dd",
        cyan: "#56b6c2",
        white: "#d4d4d4",
        brightBlack: "#5c6370",
        brightRed: "#e06c75",
        brightGreen: "#7dcc8a",
        brightYellow: "#d4a656",
        brightBlue: "#6b9ded",
        brightMagenta: "#c678dd",
        brightCyan: "#56b6c2",
        brightWhite: "#ffffff",
      },
    });

    const fitAddon = new FitAddon();
    term.loadAddon(fitAddon);
    term.loadAddon(new ClipboardAddon());
    term.loadAddon(new WebLinksAddon());
    term.open(containerRef.current);

    termRef.current = term;
    fitAddonRef.current = fitAddon;

    // Initial fit with staggered attempts
    const fitAttempts = [0, 50, 100, 200].map((delay) =>
      setTimeout(() => {
        try {
          fitAddon.fit();
        } catch {
          /* ignore */
        }
      }, delay),
    );

    return () => {
      fitAttempts.forEach(clearTimeout);
      term.dispose();
      termRef.current = null;
      fitAddonRef.current = null;
    };
  }, [terminalFontSize]);

  // Rewrite terminal from scratch whenever entries change.
  // This correctly handles clear-then-add (each test run clears first).
  useEffect(() => {
    const term = termRef.current;
    if (!term) return;

    term.reset();

    if (entries.length === 0) return;

    // entries are newest-first — write oldest to newest (chronological)
    for (let i = entries.length - 1; i >= 0; i--) {
      term.write(formatEntry(entries[i]));
    }
  }, [entries]);

  const doFit = useCallback(() => {
    try {
      fitAddonRef.current?.fit();
    } catch {
      /* ignore */
    }
  }, []);

  // Resize observer
  useEffect(() => {
    const wrapper = wrapperRef.current;
    if (!wrapper) return;

    const resizeObserver = new ResizeObserver(() => {
      requestAnimationFrame(doFit);
    });
    resizeObserver.observe(wrapper);
    window.addEventListener("resize", doFit);

    return () => {
      resizeObserver.disconnect();
      window.removeEventListener("resize", doFit);
    };
  }, [doFit]);

  const handleClear = () => {
    clearEntries();
  };

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center justify-between px-3 py-1 border-b">
        <span className="text-xs text-muted-foreground">
          {entries.length} entries
        </span>
        <Button
          variant="ghost"
          size="icon"
          className="size-6"
          onClick={handleClear}
          title="Clear output"
        >
          <Trash2 className="size-3.5" />
        </Button>
      </div>
      <div ref={wrapperRef} className="flex-1 relative">
        <div
          ref={containerRef}
          className="absolute inset-0"
          style={{ backgroundColor: "#1a1a1a" }}
        />
      </div>
    </div>
  );
}
