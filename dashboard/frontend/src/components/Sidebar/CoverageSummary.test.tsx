/**
 * Tests for CoverageSummary component.
 *
 * Verifies:
 * - Loading state renders skeleton
 * - Error state shows error message with retry button
 * - Successful data renders correct coverage metrics
 * - Handles both hooks loading simultaneously
 */

import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { CoverageSummary } from "./CoverageSummary";
import * as useEngineModule from "@/hooks/useEngine";
import type { QualityMetrics, OverallProgress } from "@/lib/api";

// Mock the hooks
vi.mock("@/hooks/useEngine", () => ({
  useQualityMetrics: vi.fn(),
  useCoverageProgress: vi.fn(),
}));

const mockQualityMetrics: QualityMetrics = {
  test_coverage_percent: 85,
  avg_tests_per_seif: 4.2,
  machloket_per_seif: 1.5,
  avg_review_time_min: 15,
  total_approved: 45,
  total_in_progress: 10,
  total_rejected: 5,
  avg_checklist_completion: 0.92,
};

const mockOverallProgress: OverallProgress = {
  simanim_encoded: 25,
  simanim_total: 50,
  seifim_encoded: 150,
  seifim_total: 300,
  percent_complete: 50,
  encoded_references: ["YD 87:1", "YD 87:2"],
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

describe("CoverageSummary", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("loading state", () => {
    it("renders loading skeletons when quality metrics is loading", () => {
      vi.mocked(useEngineModule.useQualityMetrics).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useQualityMetrics>);

      vi.mocked(useEngineModule.useCoverageProgress).mockReturnValue({
        data: mockOverallProgress,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useCoverageProgress>);

      render(<CoverageSummary />, { wrapper: createWrapper() });

      const skeletons = screen.getAllByTestId("coverage-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });

    it("renders loading skeletons when coverage progress is loading", () => {
      vi.mocked(useEngineModule.useQualityMetrics).mockReturnValue({
        data: mockQualityMetrics,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useQualityMetrics>);

      vi.mocked(useEngineModule.useCoverageProgress).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useCoverageProgress>);

      render(<CoverageSummary />, { wrapper: createWrapper() });

      const skeletons = screen.getAllByTestId("coverage-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });

    it("renders loading skeletons when both hooks are loading", () => {
      vi.mocked(useEngineModule.useQualityMetrics).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useQualityMetrics>);

      vi.mocked(useEngineModule.useCoverageProgress).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useCoverageProgress>);

      render(<CoverageSummary />, { wrapper: createWrapper() });

      const skeletons = screen.getAllByTestId("coverage-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });
  });

  describe("error state", () => {
    it("shows error message when quality metrics API fails", () => {
      vi.mocked(useEngineModule.useQualityMetrics).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useQualityMetrics>);

      vi.mocked(useEngineModule.useCoverageProgress).mockReturnValue({
        data: mockOverallProgress,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useCoverageProgress>);

      render(<CoverageSummary />, { wrapper: createWrapper() });

      expect(screen.getByText(/failed to load coverage/i)).toBeInTheDocument();
    });

    it("shows error message when coverage progress API fails", () => {
      vi.mocked(useEngineModule.useQualityMetrics).mockReturnValue({
        data: mockQualityMetrics,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useQualityMetrics>);

      vi.mocked(useEngineModule.useCoverageProgress).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useCoverageProgress>);

      render(<CoverageSummary />, { wrapper: createWrapper() });

      expect(screen.getByText(/failed to load coverage/i)).toBeInTheDocument();
    });

    it("shows retry button on error", () => {
      vi.mocked(useEngineModule.useQualityMetrics).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useQualityMetrics>);

      vi.mocked(useEngineModule.useCoverageProgress).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useCoverageProgress>);

      render(<CoverageSummary />, { wrapper: createWrapper() });

      expect(
        screen.getByRole("button", { name: /retry/i }),
      ).toBeInTheDocument();
    });

    it("calls both refetch functions when retry button is clicked", async () => {
      const mockMetricsRefetch = vi.fn();
      const mockProgressRefetch = vi.fn();

      vi.mocked(useEngineModule.useQualityMetrics).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: mockMetricsRefetch,
      } as unknown as ReturnType<typeof useEngineModule.useQualityMetrics>);

      vi.mocked(useEngineModule.useCoverageProgress).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: mockProgressRefetch,
      } as unknown as ReturnType<typeof useEngineModule.useCoverageProgress>);

      render(<CoverageSummary />, { wrapper: createWrapper() });

      const retryButton = screen.getByRole("button", { name: /retry/i });
      fireEvent.click(retryButton);

      await waitFor(() => {
        expect(mockMetricsRefetch).toHaveBeenCalledTimes(1);
        expect(mockProgressRefetch).toHaveBeenCalledTimes(1);
      });
    });
  });

  describe("success state", () => {
    beforeEach(() => {
      vi.mocked(useEngineModule.useQualityMetrics).mockReturnValue({
        data: mockQualityMetrics,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useQualityMetrics>);

      vi.mocked(useEngineModule.useCoverageProgress).mockReturnValue({
        data: mockOverallProgress,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useCoverageProgress>);
    });

    it("renders encoding metric from percent_complete", () => {
      render(<CoverageSummary />, { wrapper: createWrapper() });

      expect(screen.getByText("Encoding:")).toBeInTheDocument();
      expect(screen.getByText("50%")).toBeInTheDocument();
    });

    it("renders tests metric from test_coverage_percent", () => {
      render(<CoverageSummary />, { wrapper: createWrapper() });

      expect(screen.getByText("Tests:")).toBeInTheDocument();
      expect(screen.getByText("85%")).toBeInTheDocument();
    });

    it("renders approval metric calculated from totals", () => {
      // approval = (total_approved / (total_approved + total_in_progress + total_rejected)) * 100
      // approval = (45 / (45 + 10 + 5)) * 100 = 45/60 * 100 = 75%
      render(<CoverageSummary />, { wrapper: createWrapper() });

      expect(screen.getByText("Approval:")).toBeInTheDocument();
      expect(screen.getByText("75%")).toBeInTheDocument();
    });

    it("applies green color to high values (>= 90)", () => {
      vi.mocked(useEngineModule.useQualityMetrics).mockReturnValue({
        data: { ...mockQualityMetrics, test_coverage_percent: 95 },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useQualityMetrics>);

      vi.mocked(useEngineModule.useCoverageProgress).mockReturnValue({
        data: { ...mockOverallProgress, percent_complete: 92 },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useCoverageProgress>);

      render(<CoverageSummary />, { wrapper: createWrapper() });

      // Find the value spans that should have green color
      const encodingValue = screen.getByText("92%");
      const testsValue = screen.getByText("95%");

      expect(encodingValue).toHaveClass("text-green-600");
      expect(testsValue).toHaveClass("text-green-600");
    });

    it("applies yellow color to medium values (70-89)", () => {
      render(<CoverageSummary />, { wrapper: createWrapper() });

      // Tests is 85% and Approval is 75% - both should be yellow
      const testsValue = screen.getByText("85%");
      const approvalValue = screen.getByText("75%");

      expect(testsValue).toHaveClass("text-yellow-600");
      expect(approvalValue).toHaveClass("text-yellow-600");
    });

    it("applies red color to low values (< 70)", () => {
      vi.mocked(useEngineModule.useCoverageProgress).mockReturnValue({
        data: { ...mockOverallProgress, percent_complete: 50 },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useCoverageProgress>);

      render(<CoverageSummary />, { wrapper: createWrapper() });

      // Encoding is 50% - should be red
      const encodingValue = screen.getByText("50%");
      expect(encodingValue).toHaveClass("text-red-600");
    });

    it("handles zero totals for approval calculation gracefully", () => {
      vi.mocked(useEngineModule.useQualityMetrics).mockReturnValue({
        data: {
          ...mockQualityMetrics,
          total_approved: 0,
          total_in_progress: 0,
          total_rejected: 0,
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useQualityMetrics>);

      render(<CoverageSummary />, { wrapper: createWrapper() });

      // Should display 0% when there are no sessions
      expect(screen.getByText("Approval:")).toBeInTheDocument();
      expect(screen.getByText("0%")).toBeInTheDocument();
    });
  });

  describe("className prop", () => {
    it("applies custom className to container", () => {
      vi.mocked(useEngineModule.useQualityMetrics).mockReturnValue({
        data: mockQualityMetrics,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useQualityMetrics>);

      vi.mocked(useEngineModule.useCoverageProgress).mockReturnValue({
        data: mockOverallProgress,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useCoverageProgress>);

      const { container } = render(
        <CoverageSummary className="custom-class" />,
        {
          wrapper: createWrapper(),
        },
      );

      expect(container.firstChild).toHaveClass("custom-class");
    });
  });
});
