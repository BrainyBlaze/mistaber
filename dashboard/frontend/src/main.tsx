import React from "react"
import ReactDOM from "react-dom/client"
import { QueryClient, QueryClientProvider } from "@tanstack/react-query"
import { ErrorBoundary } from "./components/ErrorBoundary"
import { ThemeProvider } from "./components/ThemeProvider"
import { Toaster } from "./components/ui/sonner"
import App from "./App.tsx"
import "./index.css"

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60, // 1 minute
      retry: 1,
    },
    mutations: {
      retry: 0,
    },
  },
})

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <ErrorBoundary>
      <ThemeProvider>
        <QueryClientProvider client={queryClient}>
          <App />
        </QueryClientProvider>
        <Toaster
          position="bottom-right"
          toastOptions={{
            className: "font-sans text-sm",
          }}
          richColors
          closeButton
        />
      </ThemeProvider>
    </ErrorBoundary>
  </React.StrictMode>
)
