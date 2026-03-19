import { useRef, useEffect, useCallback } from "react";
import { Terminal as XTerm } from "@xterm/xterm";
import { FitAddon } from "@xterm/addon-fit";
import { WebLinksAddon } from "@xterm/addon-web-links";
import "@xterm/xterm/css/xterm.css";
import { useAuthStore } from "@/stores/authStore";
import { useSettingsStore } from "@/stores/settingsStore";
import { TerminalSquare } from "lucide-react";

interface TerminalProps {
  className?: string;
  sessionId?: string | null;
  isMaximized?: boolean;
}

/**
 * Placeholder component shown when no session is selected.
 * Uses absolute positioning to properly fill the parent container.
 */
function TerminalPlaceholder({ className }: { className?: string }) {
  return (
    <div
      data-testid="terminal-placeholder"
      className={`terminal-wrapper absolute inset-0 flex items-center justify-center ${className || ""}`}
      style={{ backgroundColor: "#1a1a1a" }}
    >
      <div className="text-center text-muted-foreground">
        <TerminalSquare className="w-12 h-12 mx-auto mb-3 opacity-40" />
        <p className="text-sm">Select a session to connect to terminal</p>
        <p className="text-xs mt-1 opacity-60">
          Create or select a session from the sidebar
        </p>
      </div>
    </div>
  );
}

/**
 * Active terminal component that connects to session's WebSocket.
 */
function ActiveTerminal({
  className,
  sessionId,
  isMaximized,
}: {
  className?: string;
  sessionId: string;
  isMaximized?: boolean;
}) {
  const wrapperRef = useRef<HTMLDivElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);
  const wsRef = useRef<WebSocket | null>(null);
  const fitAddonRef = useRef<FitAddon | null>(null);
  const termRef = useRef<XTerm | null>(null);
  const reconnectAttempts = useRef(0);
  const maxReconnectAttempts = 5;
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(
    null,
  );
  const terminalFontSize = useSettingsStore((s) => s.terminal.fontSize);

  useEffect(() => {
    if (!containerRef.current) return;

    const term = new XTerm({
      cursorBlink: true,
      scrollback: 5000,
      scrollOnUserInput: true,
      scrollSensitivity: 1,
      fastScrollSensitivity: 5,
      fontSize: terminalFontSize,
      fontFamily: "JetBrains Mono, Menlo, Monaco, monospace",
      theme: {
        background: "#1a1a1a",
        foreground: "#d4d4d4",
        cursor: "#da7756", // Claude orange cursor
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
    term.loadAddon(new WebLinksAddon());

    term.open(containerRef.current);
    termRef.current = term;
    fitAddonRef.current = fitAddon;

    // Prevent wheel events from escaping to parent/page scroll
    const viewport = containerRef.current.querySelector(".xterm-viewport");
    if (viewport) {
      (viewport as HTMLElement).style.overscrollBehavior = "contain";
    }

    // No custom mouse handling - let xterm.js handle everything natively.
    // With tmux mouse mode ON: wheel → tmux scroll, click/drag → tmux selection
    // Text selection in browser: hold Shift while dragging (standard terminal behavior)

    // Initial fit - use multiple attempts to handle CSS layout timing
    const fitAttempts = [0, 50, 100, 200].map((delay) =>
      setTimeout(() => {
        try {
          fitAddon.fit();
        } catch {
          // Ignore fit errors during initial layout
        }
      }, delay),
    );

    // Connect WebSocket - derive from current page origin
    const wsProtocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    const wsHost = window.location.host;
    const token = useAuthStore.getState().token;

    // Connect to session-specific terminal
    const wsPath = `/ws/terminal/${sessionId}`;
    const wsUrl = token
      ? `${wsProtocol}//${wsHost}${wsPath}?token=${token}`
      : `${wsProtocol}//${wsHost}${wsPath}`;
    const ws = new WebSocket(wsUrl);
    wsRef.current = ws;

    // Use terminal.onResize to sync with backend — always use wsRef.current
    // so resize events go to the active WS even after reconnects.
    term.onResize(({ cols, rows }) => {
      const active = wsRef.current;
      if (active && active.readyState === WebSocket.OPEN) {
        active.send(JSON.stringify({ type: "resize", rows, cols }));
      }
    });

    // Shared handlers defined as named functions so reconnection
    // can reuse them without closure bugs.
    function handleOpen() {
      reconnectAttempts.current = 0;
      const active = wsRef.current;
      if (active) {
        term.write("Connected to session terminal\r\n");
        active.send(
          JSON.stringify({ type: "resize", rows: term.rows, cols: term.cols }),
        );
      }
    }

    function handleMessage(event: MessageEvent) {
      if (event.data instanceof Blob) {
        event.data.arrayBuffer().then((buffer) => {
          term.write(new Uint8Array(buffer));
        });
      } else {
        term.write(event.data);
      }
    }

    function handleClose(event: CloseEvent) {
      // Backend sends specific close codes for non-recoverable errors — don't reconnect
      if (event.code === 4001) {
        term.write("\r\nAuthentication failed. Please log in again.\r\n");
        return;
      }
      if (event.code === 4004) {
        term.write("\r\nSession not found.\r\n");
        return;
      }
      if (event.code === 4009) {
        term.write("\r\nSession opened in another tab.\r\n");
        return;
      }
      if (event.code === 4010) {
        term.write(
          `\r\nTerminal failed to start: ${event.reason || "unknown error"}\r\n` +
            "Try syncing the session or creating a new one.\r\n",
        );
        return;
      }

      if (reconnectAttempts.current < maxReconnectAttempts) {
        const delay = Math.min(
          1000 * Math.pow(2, reconnectAttempts.current),
          30000,
        );
        term.write(
          `\r\nDisconnected. Reconnecting in ${delay / 1000}s...\r\n`,
        );

        reconnectTimeoutRef.current = setTimeout(() => {
          reconnectAttempts.current++;
          const freshToken = useAuthStore.getState().token;
          const reconnUrl = freshToken
            ? `${wsProtocol}//${wsHost}${wsPath}?token=${freshToken}`
            : `${wsProtocol}//${wsHost}${wsPath}`;
          const newWs = new WebSocket(reconnUrl);
          wsRef.current = newWs;
          newWs.onopen = handleOpen;
          newWs.onmessage = handleMessage;
          newWs.onclose = handleClose;
          newWs.onerror = handleError;
        }, delay);
      } else {
        term.write(
          "\r\nDisconnected. Max reconnection attempts reached. Refresh the page.\r\n",
        );
      }
    }

    function handleError() {
      term.write("\r\nConnection error\r\n");
    }

    ws.onopen = handleOpen;
    ws.onmessage = handleMessage;
    ws.onclose = handleClose;
    ws.onerror = handleError;

    term.onData((data) => {
      const active = wsRef.current;
      if (active && active.readyState === WebSocket.OPEN) {
        active.send(data);
      }
    });

    return () => {
      fitAttempts.forEach(clearTimeout);
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      wsRef.current?.close();
      term.dispose();
      termRef.current = null;
    };
  }, [sessionId, terminalFontSize]);

  // Simple fit function - onResize event handles backend sync
  const doFit = useCallback(() => {
    const fitAddon = fitAddonRef.current;
    if (!fitAddon) return;
    try {
      fitAddon.fit();
    } catch {
      // Ignore fit errors (can happen during unmount)
    }
  }, []);

  // Handle container resize from ResizeObserver
  // Observe the wrapper element which has position:relative and will resize with the panel
  useEffect(() => {
    const wrapper = wrapperRef.current;
    if (!wrapper) return;

    const resizeObserver = new ResizeObserver(() => {
      // Use requestAnimationFrame to ensure DOM has updated
      requestAnimationFrame(() => {
        doFit();
      });
    });
    resizeObserver.observe(wrapper);

    window.addEventListener("resize", doFit);

    return () => {
      resizeObserver.disconnect();
      window.removeEventListener("resize", doFit);
    };
  }, [doFit]);

  // Refit when maximized state changes (multiple attempts for CSS transitions)
  useEffect(() => {
    const timeouts = [0, 50, 100, 200, 300].map((delay) =>
      setTimeout(() => requestAnimationFrame(doFit), delay),
    );
    return () => timeouts.forEach(clearTimeout);
  }, [isMaximized, doFit]);

  return (
    <div
      ref={wrapperRef}
      data-testid="terminal-container"
      className={`terminal-wrapper absolute inset-0 ${className || ""}`}
      style={{ backgroundColor: "#1a1a1a", padding: "4px 0" }}
    >
      <div
        ref={containerRef}
        className="absolute inset-0"
        style={{ top: "4px", bottom: "4px" }}
      />
    </div>
  );
}

/**
 * Terminal component - shows placeholder when no session, active terminal otherwise.
 */
export function Terminal({ className, sessionId, isMaximized }: TerminalProps) {
  // Render placeholder when no session is selected
  if (!sessionId) {
    return <TerminalPlaceholder className={className} />;
  }

  // Render active terminal for selected session
  return (
    <ActiveTerminal
      className={className}
      sessionId={sessionId}
      isMaximized={isMaximized}
    />
  );
}
