import { useRef, useEffect, useState, useCallback } from 'react'
import { Terminal as XTerm } from '@xterm/xterm'
import { FitAddon } from '@xterm/addon-fit'
import { WebLinksAddon } from '@xterm/addon-web-links'
import '@xterm/xterm/css/xterm.css'
import { useAuthStore } from '@/stores/authStore'

interface TerminalProps {
  className?: string
  sessionId?: string | null
  isMaximized?: boolean
}

export function Terminal({ className, sessionId, isMaximized }: TerminalProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const terminalRef = useRef<XTerm | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const fitAddonRef = useRef<FitAddon | null>(null)
  const [isConnected, setIsConnected] = useState(false)
  const reconnectAttempts = useRef(0)
  const maxReconnectAttempts = 5
  const reconnectTimeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null)

  useEffect(() => {
    if (!containerRef.current) return

    const term = new XTerm({
      cursorBlink: true,
      fontSize: 14,
      fontFamily: 'JetBrains Mono, Menlo, Monaco, monospace',
      theme: {
        background: '#1a1a1a',
        foreground: '#d4d4d4',
        cursor: '#da7756',        // Claude orange cursor
        cursorAccent: '#1a1a1a',
        selectionBackground: '#da775640',
        black: '#1a1a1a',
        red: '#e06c75',
        green: '#7dcc8a',
        yellow: '#d4a656',
        blue: '#6b9ded',
        magenta: '#c678dd',
        cyan: '#56b6c2',
        white: '#d4d4d4',
        brightBlack: '#5c6370',
        brightRed: '#e06c75',
        brightGreen: '#7dcc8a',
        brightYellow: '#d4a656',
        brightBlue: '#6b9ded',
        brightMagenta: '#c678dd',
        brightCyan: '#56b6c2',
        brightWhite: '#ffffff',
      },
    })

    const fitAddon = new FitAddon()
    term.loadAddon(fitAddon)
    term.loadAddon(new WebLinksAddon())

    term.open(containerRef.current)
    fitAddon.fit()

    terminalRef.current = term
    fitAddonRef.current = fitAddon

    // Connect WebSocket - use same port as API
    const apiBase = import.meta.env.VITE_API_BASE || 'http://localhost:8001/api'
    const apiUrl = new URL(apiBase)
    const token = useAuthStore.getState().token

    // Connect to session-specific terminal if sessionId provided, otherwise default
    const wsPath = sessionId ? `/ws/terminal/${sessionId}` : '/ws/terminal'
    const wsUrl = token
      ? `ws://${apiUrl.hostname}:${apiUrl.port}${wsPath}?token=${token}`
      : `ws://${apiUrl.hostname}:${apiUrl.port}${wsPath}`
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    // Use terminal.onResize to sync with backend - fires when fit() changes dimensions
    term.onResize(({ cols, rows }) => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.send(JSON.stringify({ type: 'resize', rows, cols }))
      }
    })

    ws.onopen = () => {
      setIsConnected(true)
      reconnectAttempts.current = 0
      term.write('Connected to terminal\r\n')
      // Send initial size
      ws.send(JSON.stringify({ type: 'resize', rows: term.rows, cols: term.cols }))
    }

    ws.onmessage = (event) => {
      if (event.data instanceof Blob) {
        event.data.arrayBuffer().then((buffer) => {
          term.write(new Uint8Array(buffer))
        })
      } else {
        term.write(event.data)
      }
    }

    ws.onclose = () => {
      setIsConnected(false)

      if (reconnectAttempts.current < maxReconnectAttempts) {
        const delay = Math.min(1000 * Math.pow(2, reconnectAttempts.current), 30000)
        term.write(`\r\nDisconnected. Reconnecting in ${delay / 1000}s...\r\n`)

        reconnectTimeoutRef.current = setTimeout(() => {
          reconnectAttempts.current++
          // Note: reconnection would need to recreate WS - simplified for now
        }, delay)
      } else {
        term.write('\r\nDisconnected. Max reconnection attempts reached.\r\n')
      }
    }

    ws.onerror = () => {
      term.write('\r\nConnection error\r\n')
    }

    term.onData((data) => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.send(data)
      }
    })

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current)
      }
      wsRef.current?.close()
      term.dispose()
    }
  }, [sessionId])

  // Simple fit function - onResize event handles backend sync
  const doFit = useCallback(() => {
    const fitAddon = fitAddonRef.current
    if (!fitAddon) return
    try {
      fitAddon.fit()
    } catch {
      // Ignore fit errors (can happen during unmount)
    }
  }, [])

  // Handle container resize from ResizeObserver
  useEffect(() => {
    const container = containerRef.current
    if (!container) return

    const resizeObserver = new ResizeObserver(() => {
      doFit()
    })
    resizeObserver.observe(container)

    window.addEventListener('resize', doFit)

    return () => {
      resizeObserver.disconnect()
      window.removeEventListener('resize', doFit)
    }
  }, [doFit])

  // Refit when maximized state changes (multiple attempts for CSS transitions)
  useEffect(() => {
    const timeouts = [0, 50, 100, 200, 300].map(delay =>
      setTimeout(() => requestAnimationFrame(doFit), delay)
    )
    return () => timeouts.forEach(clearTimeout)
  }, [isMaximized, doFit])

  return (
    <div
      data-testid="terminal-container"
      className={`terminal-wrapper h-full w-full ${className || ''}`}
      style={{ backgroundColor: '#1a1a1a' }}
    >
      <div ref={containerRef} className="h-full w-full" />
    </div>
  )
}
