import { useRef, useEffect, useState, useCallback } from 'react'
import { Terminal as XTerm } from '@xterm/xterm'
import { FitAddon } from '@xterm/addon-fit'
import { WebLinksAddon } from '@xterm/addon-web-links'
import '@xterm/xterm/css/xterm.css'
import { useAuthStore } from '@/stores/authStore'

interface TerminalProps {
  className?: string
  sessionId?: string  // Optional session ID for session-specific terminal
}

export function Terminal({ className, sessionId }: TerminalProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const terminalRef = useRef<XTerm | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const fitAddonRef = useRef<FitAddon | null>(null)
  const [_isConnected, setIsConnected] = useState(false)

  // Send resize command to backend PTY
  const sendResize = useCallback((rows: number, cols: number) => {
    const ws = wsRef.current
    if (ws?.readyState === WebSocket.OPEN) {
      ws.send(JSON.stringify({ type: 'resize', rows, cols }))
    }
  }, [])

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

    // Build WebSocket URL - session-specific or shared
    const wsPath = sessionId ? `/ws/terminal/${sessionId}` : '/ws/terminal'
    const wsUrl = token
      ? `ws://${apiUrl.hostname}:${apiUrl.port}${wsPath}?token=${token}`
      : `ws://${apiUrl.hostname}:${apiUrl.port}${wsPath}`
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      setIsConnected(true)
      term.write('Connected to terminal\r\n')
      // Send initial size
      sendResize(term.rows, term.cols)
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
      term.write('\r\nDisconnected\r\n')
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
      ws.close()
      term.dispose()
    }
  }, [sessionId])  // Re-run when sessionId changes

  // Fit terminal to container and handle window resize
  useEffect(() => {
    const container = containerRef.current
    const fitAddon = fitAddonRef.current
    const term = terminalRef.current
    if (!container || !fitAddon || !term) return

    const doFit = () => {
      fitAddon.fit()
      sendResize(term.rows, term.cols)
    }

    // Use ResizeObserver to detect container size changes
    const resizeObserver = new ResizeObserver(() => {
      doFit()
    })
    resizeObserver.observe(container)

    // Also handle window resize
    window.addEventListener('resize', doFit)

    return () => {
      resizeObserver.disconnect()
      window.removeEventListener('resize', doFit)
    }
  }, [sendResize])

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
