/**
 * Tests for DiffView component.
 *
 * Verifies:
 * - Loading state renders skeleton
 * - Error state shows error message with retry button
 * - Successful data renders world comparison table
 * - Filter functionality works correctly
 */

import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { DiffView } from "./DiffView";
import * as useEngineModule from "@/hooks/useEngine";
import type { CompareResponse } from "@/lib/api";

// Mock the hooks
vi.mock("@/hooks/useEngine", () => ({
  useCompareMutation: vi.fn(),
}));

const mockCompareResponse: CompareResponse = {
  pattern: "holds(X, W)",
  results: {
    w_mechaber: [
      { X: "waiting_hours(6)" },
      { X: "waiting_required(meat, dairy)" },
    ],
    w_rama: [
      { X: "waiting_hours(6)" },
      { X: "waiting_required(meat, dairy)" },
      { X: "bentching_suffices" },
    ],
    w_consensus: [
      { X: "waiting_hours(6)" },
      { X: "waiting_required(meat, dairy)" },
    ],
  },
};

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

describe("DiffView", () => {
  const mockMutate = vi.fn();
  const mockReset = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("loading state", () => {
    it("renders loading skeletons when mutation is pending", () => {
      vi.mocked(useEngineModule.useCompareMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: true,
        isError: false,
        error: null,
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useCompareMutation>);

      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      const skeletons = screen.getAllByTestId("diff-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });
  });

  describe("error state", () => {
    it("shows error message when compare API fails", () => {
      vi.mocked(useEngineModule.useCompareMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: true,
        error: new Error("Network error"),
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useCompareMutation>);

      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/failed to load/i)).toBeInTheDocument();
    });

    it("shows retry button on error", () => {
      vi.mocked(useEngineModule.useCompareMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: true,
        error: new Error("Network error"),
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useCompareMutation>);

      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByRole("button", { name: /retry/i }),
      ).toBeInTheDocument();
    });

    it("calls mutate again when retry button is clicked", async () => {
      vi.mocked(useEngineModule.useCompareMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: true,
        error: new Error("Network error"),
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useCompareMutation>);

      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      const retryButton = screen.getByRole("button", { name: /retry/i });
      fireEvent.click(retryButton);

      await waitFor(() => {
        expect(mockMutate).toHaveBeenCalled();
      });
    });
  });

  describe("success state", () => {
    beforeEach(() => {
      vi.mocked(useEngineModule.useCompareMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: mockCompareResponse,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useCompareMutation>);
    });

    it("renders world comparison table", () => {
      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByRole("table")).toBeInTheDocument();
    });

    it("shows world headers", () => {
      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/mechaber/i)).toBeInTheDocument();
      expect(screen.getByText(/rama/i)).toBeInTheDocument();
      expect(screen.getByText(/consensus/i)).toBeInTheDocument();
    });

    it("displays formatted seif in header", () => {
      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByText(/Authority Differences: YD 89:1/i),
      ).toBeInTheDocument();
    });

    it("shows predicate column header", () => {
      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText("Predicate")).toBeInTheDocument();
    });

    it("shows status column header", () => {
      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText("Status")).toBeInTheDocument();
    });

    it("shows match and conflict badges in status column", () => {
      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      // At least one match indicator should be present
      expect(screen.getAllByTitle(/values match/i).length).toBeGreaterThan(0);
    });

    it("shows summary badges with counts", () => {
      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/matches/i)).toBeInTheDocument();
      expect(screen.getByText(/conflicts/i)).toBeInTheDocument();
    });

    it("has filter dropdown", () => {
      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByRole("combobox")).toBeInTheDocument();
    });
  });

  describe("initial fetch", () => {
    it("calls mutate on mount with pattern", () => {
      vi.mocked(useEngineModule.useCompareMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useCompareMutation>);

      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      expect(mockMutate).toHaveBeenCalledWith({ pattern: "holds(X, W)" });
    });
  });

  describe("null pattern", () => {
    it("shows select pattern message when pattern is null", () => {
      vi.mocked(useEngineModule.useCompareMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useCompareMutation>);

      render(<DiffView seif="YD 89:1" pattern={null} />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/enter a pattern/i)).toBeInTheDocument();
    });

    it("does not call mutate when pattern is null", () => {
      vi.mocked(useEngineModule.useCompareMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useCompareMutation>);

      render(<DiffView seif="YD 89:1" pattern={null} />, {
        wrapper: createWrapper(),
      });

      expect(mockMutate).not.toHaveBeenCalled();
    });
  });

  describe("filter functionality", () => {
    beforeEach(() => {
      vi.mocked(useEngineModule.useCompareMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: mockCompareResponse,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useCompareMutation>);
    });

    it("filters to show only conflicts when selected", async () => {
      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      // Click the filter dropdown
      const trigger = screen.getByRole("combobox");
      fireEvent.click(trigger);

      // Select "Conflicts only"
      const conflictsOption = screen.getByRole("option", {
        name: /conflicts only/i,
      });
      fireEvent.click(conflictsOption);

      // Verify filter is applied (component should re-render with filtered data)
      await waitFor(() => {
        // The filter state should have changed
        expect(screen.getByRole("combobox")).toHaveTextContent(/conflicts/i);
      });
    });
  });

  describe("empty data handling", () => {
    it("shows empty state when no results returned", () => {
      vi.mocked(useEngineModule.useCompareMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: {
          pattern: "holds(X, W)",
          results: {},
        },
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useCompareMutation>);

      render(<DiffView seif="YD 89:1" pattern="holds(X, W)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/no predicates/i)).toBeInTheDocument();
    });
  });
});
