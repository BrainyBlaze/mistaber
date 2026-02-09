import path from "path"
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    proxy: {
      '/graphql': 'http://localhost:8001',
      '/health': 'http://localhost:8001',
      '/ws': {
        target: 'http://localhost:8001',
        ws: true,
      },
      '/session': 'http://localhost:8001',
      '/ontology': 'http://localhost:8001',
      '/query': 'http://localhost:8001',
      '/ask': 'http://localhost:8001',
      '/compare': 'http://localhost:8001',
      '/analyze': 'http://localhost:8001',
      '/explain': 'http://localhost:8001',
      '/artifacts': 'http://localhost:8001',
      '/tests': 'http://localhost:8001',
      '/coverage': 'http://localhost:8001',
      '/regression': 'http://localhost:8001',
      '/diff': 'http://localhost:8001',
    },
  },
  build: {
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (!id.includes("node_modules")) return

          // React core — changes very rarely, caches well
          if (id.includes("/react-dom/") || id.includes("/react/")) {
            return "vendor-react"
          }

          // Radix UI primitives — shared across all views
          if (id.includes("@radix-ui")) {
            return "vendor-radix"
          }

          // React Query — data fetching layer
          if (id.includes("@tanstack/react-query")) {
            return "vendor-query"
          }

          // xyflow — graph rendering, only used by WorldsView
          if (id.includes("@xyflow")) {
            return "vendor-xyflow"
          }

          // Lucide icons — tree-shaken icon library
          if (id.includes("lucide-react")) {
            return "vendor-icons"
          }
        },
      },
    },
  },
})
