import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Sidebar } from "./Sidebar";
import type {
  WorldsResponse,
  Session,
  QualityMetrics,
  OverallProgress,
  CorpusReference,
} from "@/lib/api";

// Mock the useWorlds, useSessions, useQualityMetrics, useCoverageProgress, and useArtifacts hooks
vi.mock("@/hooks/useEngine", () => ({
  useArtifacts: vi.fn(() => ({
    data: [
      {
        reference: "YD 87:1",
        directory: "/corpus/yd/87/1",
        file_count: 2,
        files: ["mechaber.lp", "shach.lp"],
      },
    ] as CorpusReference[],
    isLoading: false,
    isError: false,
    error: null,
    refetch: vi.fn(),
  })),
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
          {
            id: "item-1",
            category: "syntax",
            label: "Test",
            description: "",
            signed: true,
            signed_at: null,
            evidence: null,
          },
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
  useQualityMetrics: vi.fn(() => ({
    data: {
      test_coverage_percent: 85,
      avg_tests_per_seif: 4.2,
      machloket_per_seif: 1.5,
      avg_review_time_min: 15,
      total_approved: 45,
      total_in_progress: 10,
      total_rejected: 5,
      avg_checklist_completion: 0.92,
    } as QualityMetrics,
    isLoading: false,
    isError: false,
    error: null,
    refetch: vi.fn(),
  })),
  useCoverageProgress: vi.fn(() => ({
    data: {
      simanim_encoded: 25,
      simanim_total: 50,
      seifim_encoded: 150,
      seifim_total: 300,
      percent_complete: 50,
      encoded_references: ["YD 87:1", "YD 87:2"],
    } as OverallProgress,
    isLoading: false,
    isError: false,
    error: null,
    refetch: vi.fn(),
  })),
}));

// Mock the dashboard store
vi.mock("@/stores/dashboardStore", () => ({
  useDashboardStore: () => ({
    currentWorld: "mechaber",
    setCurrentWorld: vi.fn(),
  }),
}));

function createWrapper() {
  const queryClient = new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  });
  return ({ children }: { children: React.ReactNode }) => (
    <QueryClientProvider client={queryClient}>{children}</QueryClientProvider>
  );
}

describe("Sidebar", () => {
  it("renders all panels", () => {
    render(<Sidebar />, { wrapper: createWrapper() });
    expect(screen.getByText(/explorer/i)).toBeInTheDocument();
    expect(screen.getByText(/worlds/i)).toBeInTheDocument();
    expect(screen.getByText(/sessions/i)).toBeInTheDocument();
    expect(screen.getByText(/coverage/i)).toBeInTheDocument();
  });

  it("renders search input", () => {
    render(<Sidebar />, { wrapper: createWrapper() });
    expect(screen.getByPlaceholderText(/search/i)).toBeInTheDocument();
  });

  it("renders file explorer items", () => {
    render(<Sidebar />, { wrapper: createWrapper() });
    // FileExplorer now uses live API data, should render corpus folder from mock data
    expect(screen.getByText("corpus")).toBeInTheDocument();
  });

  it("renders world options", () => {
    render(<Sidebar />, { wrapper: createWrapper() });
    expect(screen.getByText("w_mechaber")).toBeInTheDocument();
    expect(screen.getByText("w_rama")).toBeInTheDocument();
  });

  it("renders sessions", () => {
    render(<Sidebar />, { wrapper: createWrapper() });
    expect(screen.getByText("YD 89:1")).toBeInTheDocument();
  });

  it("renders coverage metrics", () => {
    render(<Sidebar />, { wrapper: createWrapper() });
    expect(screen.getByText("Encoding:")).toBeInTheDocument();
    expect(screen.getByText("Tests:")).toBeInTheDocument();
    expect(screen.getByText("Approval:")).toBeInTheDocument();
  });
});
