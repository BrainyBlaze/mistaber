/**
 * Tests for NarrativeView component.
 *
 * Verifies:
 * - Loading state renders skeleton
 * - Error state shows error message with retry button
 * - Successful data renders narrative steps from encoding rules
 * - Navigation and collapsible functionality works correctly
 */

import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { NarrativeView } from "./NarrativeView";
import * as useEngineModule from "@/hooks/useEngine";
import type { EncodingResponse } from "@/lib/api";

// Mock the hooks
vi.mock("@/hooks/useEngine", () => ({
  useEncoding: vi.fn(),
}));

const mockEncodingData: EncodingResponse = {
  reference: "YD 89:1",
  exists: true,
  files: [
    {
      name: "yd_89_1.lp",
      content: `% YD 89:1 - Waiting Period
waiting_required(meat, dairy, W) :- ate(meat, W).
waiting_hours(W, 6) :- world(W, mechaber).
waiting_until_bentching(W) :- world(W, rama), follows_lenient_opinion(W).`,
      path: "/corpus/yd/89/yd_89_1.lp",
    },
  ],
  rules: [
    {
      text: "waiting_required(meat, dairy, W) :- ate(meat, W).",
      head: "waiting_required(meat, dairy, W)",
      body: "ate(meat, W)",
      type: "rule",
    },
    {
      text: "waiting_hours(W, 6) :- world(W, mechaber).",
      head: "waiting_hours(W, 6)",
      body: "world(W, mechaber)",
      type: "rule",
    },
    {
      text: "waiting_until_bentching(W) :- world(W, rama), follows_lenient_opinion(W).",
      head: "waiting_until_bentching(W)",
      body: "world(W, rama), follows_lenient_opinion(W)",
      type: "rule",
    },
  ],
  predicates_used: [
    "waiting_required",
    "waiting_hours",
    "waiting_until_bentching",
    "ate",
    "world",
    "follows_lenient_opinion",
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

describe("NarrativeView", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("loading state", () => {
    it("renders loading skeletons when encoding is loading", () => {
      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      const skeletons = screen.getAllByTestId("narrative-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });
  });

  describe("error state", () => {
    it("shows error message when encoding API fails", () => {
      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/failed to load/i)).toBeInTheDocument();
    });

    it("shows retry button on error", () => {
      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByRole("button", { name: /retry/i }),
      ).toBeInTheDocument();
    });

    it("calls refetch when retry button is clicked", async () => {
      const mockRefetch = vi.fn();

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: mockRefetch,
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      const retryButton = screen.getByRole("button", { name: /retry/i });
      fireEvent.click(retryButton);

      await waitFor(() => {
        expect(mockRefetch).toHaveBeenCalledTimes(1);
      });
    });
  });

  describe("success state", () => {
    beforeEach(() => {
      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: mockEncodingData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);
    });

    it("renders narrative steps from encoding rules", () => {
      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      // Should show steps derived from rules (multiple matches expected for "Step 1")
      expect(screen.getAllByText(/Step 1/).length).toBeGreaterThan(0);
    });

    it("displays reference in header", () => {
      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByText(/Encoding Narrative: YD 89:1/i),
      ).toBeInTheDocument();
    });

    it("shows progress indicator", () => {
      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      // Should show step count
      expect(screen.getByText(/of \d+/i)).toBeInTheDocument();
    });

    it("shows ASP rule code from API", () => {
      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      // Multiple matches expected since rule text appears in explanation too
      expect(screen.getAllByText(/waiting_required/).length).toBeGreaterThan(0);
    });

    it("has Previous and Next navigation buttons", () => {
      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByRole("button", { name: /previous/i }),
      ).toBeInTheDocument();
      expect(screen.getByRole("button", { name: /next/i })).toBeInTheDocument();
    });

    it("disables Previous button on first step", () => {
      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      const prevButton = screen.getByRole("button", { name: /previous/i });
      expect(prevButton).toBeDisabled();
    });

    it("navigates to next step when Next button is clicked", () => {
      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      // Click Next
      const nextButton = screen.getByRole("button", { name: /next/i });
      fireEvent.click(nextButton);

      // Should show step 2
      expect(screen.getByText(/Step 2 of/)).toBeInTheDocument();
    });

    it("shows step dots for navigation", () => {
      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      const dots = screen.getAllByRole("button", { name: /go to step/i });
      expect(dots.length).toBeGreaterThan(0);
    });
  });

  describe("empty data handling", () => {
    it("handles empty rules array gracefully", () => {
      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: {
          ...mockEncodingData,
          rules: [],
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/no rules/i)).toBeInTheDocument();
    });
  });

  describe("null reference", () => {
    it("shows select reference message when reference is null", () => {
      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<NarrativeView reference={null} />, { wrapper: createWrapper() });

      expect(screen.getByText(/select a reference/i)).toBeInTheDocument();
    });
  });

  describe("step expansion", () => {
    beforeEach(() => {
      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: mockEncodingData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);
    });

    it("expands step when clicked", () => {
      render(<NarrativeView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      // Click on second step header to expand it (use getAllByText since multiple matches)
      const secondStepHeaders = screen.getAllByText(/Step 2/);
      fireEvent.click(secondStepHeaders[0]);

      // Should now show content from step 2 (waiting_hours rule)
      expect(screen.getAllByText(/waiting_hours/).length).toBeGreaterThan(0);
    });
  });
});
