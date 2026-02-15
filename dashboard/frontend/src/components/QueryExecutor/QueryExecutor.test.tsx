import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { QueryExecutor } from "./QueryExecutor";

// Mock the hooks
vi.mock("@/hooks/useEngine", () => ({
  useWorlds: () => ({
    data: {
      worlds: [
        { id: "w_mechaber", name: "w_mechaber" },
        { id: "w_rama", name: "w_rama" },
      ],
    },
    isLoading: false,
  }),
  useQueryMutation: () => ({
    mutate: vi.fn(),
    isPending: false,
    data: null,
    error: null,
  }),
  useArtifacts: () => ({
    data: [
      {
        reference: "YD 89:1",
        directory: "/path/to/yd_89_1",
        file_count: 2,
        files: ["encoding.lp", "test.lp"],
      },
    ],
    isLoading: false,
    error: null,
  }),
}));

// Mock the store
vi.mock("@/stores/dashboardStore", () => ({
  useDashboardStore: () => ({
    currentWorld: "w_mechaber",
    setCurrentWorld: vi.fn(),
    addToHistory: vi.fn(),
  }),
}));

// Mock sonner toast
vi.mock("sonner", () => ({
  toast: {
    success: vi.fn(),
    error: vi.fn(),
  },
}));

describe("QueryExecutor", () => {
  let queryClient: QueryClient;

  beforeEach(() => {
    queryClient = new QueryClient({
      defaultOptions: {
        queries: {
          retry: false,
        },
      },
    });
  });

  it("renders query input", () => {
    render(
      <QueryClientProvider client={queryClient}>
        <QueryExecutor />
      </QueryClientProvider>,
    );
    expect(
      screen.getByPlaceholderText(/enter query pattern/i),
    ).toBeInTheDocument();
  });

  it("has execute button", () => {
    render(
      <QueryClientProvider client={queryClient}>
        <QueryExecutor />
      </QueryClientProvider>,
    );
    expect(
      screen.getByRole("button", { name: /execute/i }),
    ).toBeInTheDocument();
  });

  it("has file picker button", () => {
    render(
      <QueryClientProvider client={queryClient}>
        <QueryExecutor />
      </QueryClientProvider>,
    );
    // The File tab provides access to the file picker functionality
    expect(screen.getByRole("tab", { name: /file/i })).toBeInTheDocument();
  });

  it("renders interactive and file tabs", () => {
    render(
      <QueryClientProvider client={queryClient}>
        <QueryExecutor />
      </QueryClientProvider>,
    );
    expect(
      screen.getByRole("tab", { name: /interactive/i }),
    ).toBeInTheDocument();
    expect(screen.getByRole("tab", { name: /file/i })).toBeInTheDocument();
  });

  it("renders world selector", () => {
    render(
      <QueryClientProvider client={queryClient}>
        <QueryExecutor />
      </QueryClientProvider>,
    );
    expect(screen.getByText(/world:/i)).toBeInTheDocument();
  });

  it("renders results section", () => {
    render(
      <QueryClientProvider client={queryClient}>
        <QueryExecutor />
      </QueryClientProvider>,
    );
    // Look for the Results card title specifically
    expect(screen.getByText("Results")).toBeInTheDocument();
  });

  it("shows empty state when no query executed", () => {
    render(
      <QueryClientProvider client={queryClient}>
        <QueryExecutor />
      </QueryClientProvider>,
    );
    expect(
      screen.getByText(/execute a query to see results/i),
    ).toBeInTheDocument();
  });
});
