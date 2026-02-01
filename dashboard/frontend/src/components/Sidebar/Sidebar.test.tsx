import { render, screen } from "@testing-library/react"
import { describe, it, expect, vi } from "vitest"
import { QueryClient, QueryClientProvider } from "@tanstack/react-query"
import { Sidebar } from "./Sidebar"
import type { WorldsResponse, Session } from "@/lib/api"

// Mock the useWorlds and useSessions hooks
vi.mock("@/hooks/useEngine", () => ({
  useWorlds: vi.fn(() => ({
    data: {
      worlds: [
        {
          id: "mechaber",
          name: "w_mechaber",
          parent: null,
          children: ["rama"],
          assertion_count: 47,
          override_count: 0,
        },
        {
          id: "rama",
          name: "w_rama",
          parent: "mechaber",
          children: [],
          assertion_count: 52,
          override_count: 12,
        },
      ],
    } as WorldsResponse,
    isLoading: false,
    isError: false,
    error: null,
    refetch: vi.fn(),
  })),
  useSessions: vi.fn(() => ({
    data: [
      {
        id: "1",
        reference: "YD 89:1",
        created_at: "2024-01-15T10:00:00Z",
        updated_at: "2024-01-15T12:00:00Z",
        status: "in_progress",
        checklist: [
          { id: "item-1", category: "syntax", label: "Test", description: "", signed: true, signed_at: null, evidence: null },
        ],
        notes: null,
      },
      {
        id: "2",
        reference: "YD 87:3",
        created_at: "2024-01-15T10:00:00Z",
        updated_at: "2024-01-15T12:00:00Z",
        status: "in_progress",
        checklist: [],
        notes: null,
      },
      {
        id: "3",
        reference: "YD 91:2",
        created_at: "2024-01-15T10:00:00Z",
        updated_at: "2024-01-15T12:00:00Z",
        status: "approved",
        checklist: [],
        notes: null,
      },
    ] as Session[],
    isLoading: false,
    isError: false,
    error: null,
    refetch: vi.fn(),
  })),
}))

// Mock the dashboard store
vi.mock("@/stores/dashboardStore", () => ({
  useDashboardStore: () => ({
    currentWorld: "mechaber",
    setCurrentWorld: vi.fn(),
  }),
}))

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  })
  return ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  )
}

describe("Sidebar", () => {
  it("renders all panels", () => {
    render(<Sidebar />, { wrapper: createWrapper() })
    expect(screen.getByText(/explorer/i)).toBeInTheDocument()
    expect(screen.getByText(/worlds/i)).toBeInTheDocument()
    expect(screen.getByText(/sessions/i)).toBeInTheDocument()
    expect(screen.getByText(/coverage/i)).toBeInTheDocument()
  })

  it("renders search input", () => {
    render(<Sidebar />, { wrapper: createWrapper() })
    expect(screen.getByPlaceholderText(/search/i)).toBeInTheDocument()
  })

  it("renders file explorer items", () => {
    render(<Sidebar />, { wrapper: createWrapper() })
    expect(screen.getByText(".mistaber-artifacts")).toBeInTheDocument()
    expect(screen.getByText("mistaber/ontology")).toBeInTheDocument()
  })

  it("renders world options", () => {
    render(<Sidebar />, { wrapper: createWrapper() })
    expect(screen.getByText("w_mechaber")).toBeInTheDocument()
    expect(screen.getByText("w_rama")).toBeInTheDocument()
  })

  it("renders sessions", () => {
    render(<Sidebar />, { wrapper: createWrapper() })
    expect(screen.getByText("YD 89:1")).toBeInTheDocument()
  })

  it("renders coverage metrics", () => {
    render(<Sidebar />, { wrapper: createWrapper() })
    expect(screen.getByText("Code:")).toBeInTheDocument()
    expect(screen.getByText("Feature:")).toBeInTheDocument()
    expect(screen.getByText("API:")).toBeInTheDocument()
  })
})
