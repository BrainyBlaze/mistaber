/**
 * Tests for ProofView component.
 *
 * Verifies:
 * - Loading state renders skeleton
 * - Error state shows error message with retry button
 * - Successful data renders proof tree from explain API
 * - Expand/collapse and Show Sources functionality works correctly
 */

import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { ProofView } from "./ProofView";
import * as useEngineModule from "@/hooks/useEngine";
import type { ExplainResponse } from "@/lib/api";

// Mock the hooks
vi.mock("@/hooks/useEngine", () => ({
  useExplainMutation: vi.fn(),
}));

const mockExplainResponse: ExplainResponse = {
  atom: "waiting_hours(w_mechaber, 6)",
  holds: true,
  world: "w_mechaber",
  method: "tree",
  tree: {
    type: "goal",
    atom: "waiting_hours(w_mechaber, 6)",
    proved: true,
    children: [
      {
        type: "rule",
        atom: "waiting_hours(W, 6) :- world(W, mechaber).",
        children: [
          {
            type: "goal",
            atom: "world(w_mechaber, mechaber)",
            proved: true,
            children: [
              {
                type: "fact",
                atom: "world(w_mechaber, mechaber).",
                proved: true,
                children: [],
              },
            ],
          },
        ],
      },
      {
        type: "source",
        atom: "Shulchan Arukh YD 89:1",
        source: '"שש שעות" (six hours)',
        children: [],
      },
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

describe("ProofView", () => {
  const mockMutate = vi.fn();
  const mockReset = vi.fn();

  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("loading state", () => {
    it("renders loading skeletons when mutation is pending", () => {
      vi.mocked(useEngineModule.useExplainMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: true,
        isError: false,
        error: null,
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useExplainMutation>);

      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      const skeletons = screen.getAllByTestId("proof-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });
  });

  describe("error state", () => {
    it("shows error message when explain API fails", () => {
      vi.mocked(useEngineModule.useExplainMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: true,
        error: new Error("Network error"),
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useExplainMutation>);

      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/failed to load/i)).toBeInTheDocument();
    });

    it("shows retry button on error", () => {
      vi.mocked(useEngineModule.useExplainMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: true,
        error: new Error("Network error"),
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useExplainMutation>);

      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByRole("button", { name: /retry/i }),
      ).toBeInTheDocument();
    });

    it("calls mutate again when retry button is clicked", async () => {
      vi.mocked(useEngineModule.useExplainMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: true,
        error: new Error("Network error"),
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useExplainMutation>);

      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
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
      vi.mocked(useEngineModule.useExplainMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: mockExplainResponse,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useExplainMutation>);
    });

    it("renders proof tree", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getAllByText(/waiting_hours/).length).toBeGreaterThan(0);
    });

    it("displays atom in header", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByText(/Proof Explorer: waiting_hours\(w_mechaber, 6\)/),
      ).toBeInTheDocument();
    });

    it("has expand/collapse buttons", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByRole("button", { name: /expand/i }),
      ).toBeInTheDocument();
      expect(
        screen.getByRole("button", { name: /collapse/i }),
      ).toBeInTheDocument();
    });

    it("has Show Sources checkbox", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByRole("checkbox", { name: /show sources/i }),
      ).toBeInTheDocument();
    });

    it("Show Sources checkbox is checked by default", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      const checkbox = screen.getByRole("checkbox", { name: /show sources/i });
      expect(checkbox).toHaveAttribute("data-state", "checked");
    });

    it("shows legend with node type labels", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText("Goal")).toBeInTheDocument();
      expect(screen.getByText("Rule")).toBeInTheDocument();
      expect(screen.getByText("Fact")).toBeInTheDocument();
      expect(screen.getByText("Source")).toBeInTheDocument();
    });

    it("shows source nodes when Show Sources is enabled", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/Shulchan Arukh YD 89:1/)).toBeInTheDocument();
    });

    it("hides source nodes when Show Sources is unchecked", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      // Source should be visible initially
      expect(screen.getByText(/Shulchan Arukh YD 89:1/)).toBeInTheDocument();

      // Uncheck Show Sources
      const checkbox = screen.getByRole("checkbox", { name: /show sources/i });
      fireEvent.click(checkbox);

      // Source should now be hidden
      expect(
        screen.queryByText(/Shulchan Arukh YD 89:1/),
      ).not.toBeInTheDocument();
    });

    it("shows rule nodes", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByText(/waiting_hours\(W, 6\) :- world\(W, mechaber\)\./),
      ).toBeInTheDocument();
    });

    it("shows fact nodes", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByText(/world\(w_mechaber, mechaber\)\./),
      ).toBeInTheDocument();
    });
  });

  describe("initial fetch", () => {
    it("calls mutate on mount with atom", () => {
      vi.mocked(useEngineModule.useExplainMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useExplainMutation>);

      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      expect(mockMutate).toHaveBeenCalledWith({
        atom: "waiting_hours(w_mechaber, 6)",
      });
    });
  });

  describe("null atom", () => {
    it("shows enter atom message when atom is null", () => {
      vi.mocked(useEngineModule.useExplainMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useExplainMutation>);

      render(<ProofView atom={null} />, {
        wrapper: createWrapper(),
      });

      // Multiple matches expected (title + description)
      expect(screen.getAllByText(/enter an atom/i).length).toBeGreaterThan(0);
    });

    it("does not call mutate when atom is null", () => {
      vi.mocked(useEngineModule.useExplainMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: undefined,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useExplainMutation>);

      render(<ProofView atom={null} />, {
        wrapper: createWrapper(),
      });

      expect(mockMutate).not.toHaveBeenCalled();
    });
  });

  describe("expand/collapse functionality", () => {
    beforeEach(() => {
      vi.mocked(useEngineModule.useExplainMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: mockExplainResponse,
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useExplainMutation>);
    });

    it("collapses all nodes when Collapse All is clicked", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      // Initially the tree is expanded, so we should see the fact node
      expect(
        screen.getByText(/world\(w_mechaber, mechaber\)\./),
      ).toBeInTheDocument();

      // Click Collapse All
      const collapseButton = screen.getByRole("button", { name: /collapse/i });
      fireEvent.click(collapseButton);

      // The nested fact node should no longer be visible
      expect(
        screen.queryByText(/world\(w_mechaber, mechaber\)\./),
      ).not.toBeInTheDocument();
    });

    it("expands all nodes when Expand All is clicked", () => {
      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      // First collapse all
      const collapseButton = screen.getByRole("button", { name: /collapse/i });
      fireEvent.click(collapseButton);

      // Verify collapsed
      expect(
        screen.queryByText(/world\(w_mechaber, mechaber\)\./),
      ).not.toBeInTheDocument();

      // Now expand all
      const expandButton = screen.getByRole("button", { name: /expand/i });
      fireEvent.click(expandButton);

      // Should be visible again
      expect(
        screen.getByText(/world\(w_mechaber, mechaber\)\./),
      ).toBeInTheDocument();
    });
  });

  describe("empty tree handling", () => {
    it("handles response without tree gracefully", () => {
      vi.mocked(useEngineModule.useExplainMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: {
          ...mockExplainResponse,
          tree: null,
        },
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useExplainMutation>);

      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      // Multiple matches expected (title + description)
      expect(screen.getAllByText(/no derivation/i).length).toBeGreaterThan(0);
    });

    it("shows holds status when atom does not hold", () => {
      vi.mocked(useEngineModule.useExplainMutation).mockReturnValue({
        mutate: mockMutate,
        isPending: false,
        isError: false,
        error: null,
        data: {
          ...mockExplainResponse,
          holds: false,
          tree: null,
        },
        reset: mockReset,
      } as unknown as ReturnType<typeof useEngineModule.useExplainMutation>);

      render(<ProofView atom="waiting_hours(w_mechaber, 6)" />, {
        wrapper: createWrapper(),
      });

      // Multiple matches expected (title + description)
      expect(screen.getAllByText(/does not hold/i).length).toBeGreaterThan(0);
    });
  });
});
