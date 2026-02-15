/**
 * Tests for WorldsPanel component.
 *
 * Verifies:
 * - Loading state renders skeleton
 * - Error state shows error message with retry button
 * - Successful data renders world list with correct structure
 * - World selection updates store state
 */

import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { WorldsPanel } from "./WorldsPanel";
import * as useEngineModule from "@/hooks/useEngine";
import type { WorldsResponse } from "@/lib/api";

// Mock the useWorlds hook
vi.mock("@/hooks/useEngine", () => ({
  useWorlds: vi.fn(),
}));

// Mock the dashboard store
const mockSetCurrentWorld = vi.fn();
vi.mock("@/stores/dashboardStore", () => ({
  useDashboardStore: () => ({
    currentWorld: "mechaber",
    setCurrentWorld: mockSetCurrentWorld,
  }),
}));

const mockWorldsData: WorldsResponse = {
  worlds: [
    {
      id: "mechaber",
      name: "w_mechaber",
      parent: null,
      children: ["rama", "shach"],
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
    {
      id: "shach",
      name: "w_shach",
      parent: "mechaber",
      children: [],
      assertion_count: 38,
      override_count: 8,
    },
  ],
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

describe("WorldsPanel", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("loading state", () => {
    it("renders loading skeletons when data is loading", () => {
      vi.mocked(useEngineModule.useWorlds).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useWorlds>);

      render(<WorldsPanel />, { wrapper: createWrapper() });

      const skeletons = screen.getAllByTestId("world-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });
  });

  describe("error state", () => {
    it("shows error message when API fails", () => {
      vi.mocked(useEngineModule.useWorlds).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useWorlds>);

      render(<WorldsPanel />, { wrapper: createWrapper() });

      expect(screen.getByText(/failed to load worlds/i)).toBeInTheDocument();
    });

    it("shows retry button on error", () => {
      vi.mocked(useEngineModule.useWorlds).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useWorlds>);

      render(<WorldsPanel />, { wrapper: createWrapper() });

      expect(
        screen.getByRole("button", { name: /retry/i }),
      ).toBeInTheDocument();
    });

    it("calls refetch when retry button is clicked", async () => {
      const mockRefetch = vi.fn();
      vi.mocked(useEngineModule.useWorlds).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: mockRefetch,
      } as unknown as ReturnType<typeof useEngineModule.useWorlds>);

      render(<WorldsPanel />, { wrapper: createWrapper() });

      const retryButton = screen.getByRole("button", { name: /retry/i });
      fireEvent.click(retryButton);

      expect(mockRefetch).toHaveBeenCalledTimes(1);
    });
  });

  describe("success state", () => {
    beforeEach(() => {
      vi.mocked(useEngineModule.useWorlds).mockReturnValue({
        data: mockWorldsData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useWorlds>);
    });

    it("renders all worlds from API response", () => {
      render(<WorldsPanel />, { wrapper: createWrapper() });

      expect(screen.getByText("w_mechaber")).toBeInTheDocument();
      expect(screen.getByText("w_rama")).toBeInTheDocument();
      expect(screen.getByText("w_shach")).toBeInTheDocument();
    });

    it("displays assertion counts for each world", () => {
      render(<WorldsPanel />, { wrapper: createWrapper() });

      expect(screen.getByText("(47)")).toBeInTheDocument();
      expect(screen.getByText("(52)")).toBeInTheDocument();
      expect(screen.getByText("(38)")).toBeInTheDocument();
    });

    it("renders radio buttons for world selection", () => {
      render(<WorldsPanel />, { wrapper: createWrapper() });

      const radioButtons = screen.getAllByRole("radio");
      expect(radioButtons).toHaveLength(3);
    });

    it("calls setCurrentWorld when a world is selected", async () => {
      render(<WorldsPanel />, { wrapper: createWrapper() });

      const ramaOption = screen.getByText("w_rama");
      fireEvent.click(ramaOption);

      await waitFor(() => {
        expect(mockSetCurrentWorld).toHaveBeenCalledWith("rama");
        expect(mockSetCurrentWorld).toHaveBeenCalledTimes(1);
      });
    });
  });

  describe("empty state", () => {
    it("handles empty worlds array gracefully", () => {
      vi.mocked(useEngineModule.useWorlds).mockReturnValue({
        data: { worlds: [] },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useWorlds>);

      render(<WorldsPanel />, { wrapper: createWrapper() });

      expect(screen.getByText(/no worlds available/i)).toBeInTheDocument();
    });
  });
});
