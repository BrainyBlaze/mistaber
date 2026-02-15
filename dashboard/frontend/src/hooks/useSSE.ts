/**
 * SSE (Server-Sent Events) hook for live streaming from the backend.
 *
 * Creates an EventSource connection and dispatches typed events
 * to callback handlers. Automatically handles reconnection and cleanup.
 */

import { useCallback, useEffect, useRef, useState } from "react";

interface SSEOptions<TEvents extends Record<string, unknown>> {
  /** URL to connect to */
  url: string;
  /** Event handlers keyed by event name */
  handlers: {
    [K in keyof TEvents]?: (data: TEvents[K]) => void;
  };
  /** Called when connection opens */
  onOpen?: () => void;
  /** Called on error */
  onError?: (error: Event) => void;
}

interface SSEState {
  isConnected: boolean;
  isStreaming: boolean;
  error: string | null;
}

/**
 * Hook for consuming Server-Sent Events.
 *
 * Returns a `start()` function to begin streaming and a `stop()` to abort.
 */
export function useSSE<TEvents extends Record<string, unknown>>(
  options: SSEOptions<TEvents>,
) {
  const [state, setState] = useState<SSEState>({
    isConnected: false,
    isStreaming: false,
    error: null,
  });
  const sourceRef = useRef<EventSource | null>(null);
  const optionsRef = useRef(options);

  // Update ref in effect to avoid updates during render
  useEffect(() => {
    optionsRef.current = options;
  }, [options]);

  const stop = useCallback(() => {
    if (sourceRef.current) {
      sourceRef.current.close();
      sourceRef.current = null;
    }
    setState({ isConnected: false, isStreaming: false, error: null });
  }, []);

  const start = useCallback(() => {
    // Close any existing connection
    if (sourceRef.current) {
      sourceRef.current.close();
    }

    setState({ isConnected: false, isStreaming: true, error: null });

    const currentOptions = optionsRef.current;
    const source = new EventSource(currentOptions.url);
    sourceRef.current = source;

    source.onopen = () => {
      setState((s) => ({ ...s, isConnected: true }));
      currentOptions.onOpen?.();
    };

    source.onerror = (event) => {
      // EventSource automatically reconnects on errors, but if
      // readyState is CLOSED, the stream has ended
      if (source.readyState === EventSource.CLOSED) {
        setState({
          isConnected: false,
          isStreaming: false,
          error: "Connection closed",
        });
      }
      currentOptions.onError?.(event);
    };

    // Register typed event handlers
    for (const [eventName, handler] of Object.entries(
      currentOptions.handlers,
    )) {
      if (handler) {
        source.addEventListener(eventName, (event: MessageEvent) => {
          try {
            const data = JSON.parse(event.data);
            (handler as (data: unknown) => void)(data);
          } catch (e) {
            console.error(`Failed to parse SSE event ${eventName}:`, e);
          }
        });
      }
    }

    return source;
  }, []);

  return { ...state, start, stop };
}
