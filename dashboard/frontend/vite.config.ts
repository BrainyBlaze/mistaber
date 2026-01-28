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
