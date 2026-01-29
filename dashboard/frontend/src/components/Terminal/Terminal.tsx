import { useRef, useEffect, useState } from 'react'
import { Terminal as XTerm } from '@xterm/xterm'
import { FitAddon } from '@xterm/addon-fit'
import { WebLinksAddon } from '@xterm/addon-web-links'
import '@xterm/xterm/css/xterm.css'

interface TerminalProps {
  height?: number
  onResize?: (height: number) => void
}

export function Terminal({ height = 200 }: TerminalProps) {
  const containerRef = useRef<HTMLDivElement>(null)
  const terminalRef = useRef<XTerm | null>(null)
  const wsRef = useRef<WebSocket | null>(null)
  const fitAddonRef = useRef<FitAddon | null>(null)
  const [_isConnected, setIsConnected] = useState(false)

  useEffect(() => {
    if (!containerRef.current) return

    const term = new XTerm({
      cursorBlink: true,
      fontSize: 14,
      fontFamily: 'JetBrains Mono, Menlo, Monaco, monospace',
      theme: {
        background: '#1a1a1a',
        foreground: '#d4d4d4',
        cursor: '#d4d4d4',
      },
    })

    const fitAddon = new FitAddon()
    term.loadAddon(fitAddon)
    term.loadAddon(new WebLinksAddon())

    term.open(containerRef.current)
    fitAddon.fit()

    terminalRef.current = term
    fitAddonRef.current = fitAddon

    // Connect WebSocket
    const wsUrl = `ws://${window.location.hostname}:8000/ws/terminal`
    const ws = new WebSocket(wsUrl)
    wsRef.current = ws

    ws.onopen = () => {
      setIsConnected(true)
      term.write('Connected to terminal\r\n')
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
  }, [])

  useEffect(() => {
    fitAddonRef.current?.fit()
  }, [height])

  return (
    <div
      data-testid="terminal-container"
      className="terminal-wrapper"
      style={{ height, backgroundColor: '#1a1a1a' }}
    >
      <div ref={containerRef} className="h-full w-full" />
    </div>
  )
}
