/**
 * Tests for SideBySideView component.
 *
 * Verifies:
 * - Loading state renders skeleton
 * - Error state shows error message with retry button
 * - Successful data renders source text and encoded rules
 * - Synchronized scroll toggle functionality
 */

import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { SideBySideView } from "./SideBySideView";
import * as useEngineModule from "@/hooks/useEngine";
import type { SourceTextResponse, EncodingResponse } from "@/lib/api";

// Mock the hooks
vi.mock("@/hooks/useEngine", () => ({
  useSourceText: vi.fn(),
  useEncoding: vi.fn(),
}));

const mockSourceTextData: SourceTextResponse = {
  reference: "YD 89:1",
  sefaria_reference: "Shulchan Arukh, Yoreh De'ah 89:1",
  sefaria_url: "https://www.sefaria.org/Shulchan_Arukh%2C_Yoreh_De%27ah.89.1",
  mechaber: {
    hebrew:
      "מי שאכל בשר אפילו של חיה ועוף לא יאכל גבינה אחריו עד שישהה שש שעות.",
    english:
      "One who ate meat, even of a wild animal or bird, may not eat cheese afterward until waiting six hours.",
  },
  rema: {
    hebrew:
      "ויש אומרים דאין צריך להמתין שש שעות רק מיד אחר ברכת המזון מותר לאכול גבינה.",
    english:
      "Some say one need not wait six hours, but immediately after the blessing after meals, one may eat cheese.",
  },
  commentaries: [],
};

const mockEncodingData: EncodingResponse = {
  reference: "YD 89:1",
  exists: true,
  files: [
    {
      name: "yd_89_1.lp",
      content: `% YD 89:1 - Waiting Period
waiting_required(meat, dairy, W) :- ate(meat, W).
waiting_hours(W, 6) :- world(W, mechaber).`,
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
  ],
  predicates_used: ["waiting_required", "waiting_hours", "ate", "world"],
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

describe("SideBySideView", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("loading state", () => {
    it("renders loading skeletons when source text is loading", () => {
      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: mockEncodingData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      const skeletons = screen.getAllByTestId("sidebyside-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });

    it("renders loading skeletons when encoding is loading", () => {
      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: mockSourceTextData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      const skeletons = screen.getAllByTestId("sidebyside-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });

    it("renders loading skeletons when both hooks are loading", () => {
      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      const skeletons = screen.getAllByTestId("sidebyside-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });
  });

  describe("error state", () => {
    it("shows error message when source text API fails", () => {
      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: mockEncodingData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/failed to load/i)).toBeInTheDocument();
    });

    it("shows error message when encoding API fails", () => {
      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: mockSourceTextData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/failed to load/i)).toBeInTheDocument();
    });

    it("shows retry button on error", () => {
      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByRole("button", { name: /retry/i }),
      ).toBeInTheDocument();
    });

    it("calls both refetch functions when retry button is clicked", async () => {
      const mockSourceRefetch = vi.fn();
      const mockEncodingRefetch = vi.fn();

      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: mockSourceRefetch,
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: mockEncodingRefetch,
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      const retryButton = screen.getByRole("button", { name: /retry/i });
      fireEvent.click(retryButton);

      await waitFor(() => {
        expect(mockSourceRefetch).toHaveBeenCalledTimes(1);
        expect(mockEncodingRefetch).toHaveBeenCalledTimes(1);
      });
    });
  });

  describe("success state", () => {
    beforeEach(() => {
      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: mockSourceTextData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: mockEncodingData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);
    });

    it("renders source and rules panels", () => {
      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/source text/i)).toBeInTheDocument();
      expect(screen.getByText(/encoded rules/i)).toBeInTheDocument();
    });

    it("displays reference in header", () => {
      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByText(/side-by-side view: yd 89:1/i),
      ).toBeInTheDocument();
    });

    it("shows Hebrew mechaber text from API", () => {
      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/מי שאכל בשר/)).toBeInTheDocument();
    });

    it("shows Hebrew rema text as Hagah from API", () => {
      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/ויש אומרים/)).toBeInTheDocument();
    });

    it("shows English translation from API", () => {
      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/one who ate meat/i)).toBeInTheDocument();
    });

    it("shows encoded ASP rules from API", () => {
      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/waiting_required/)).toBeInTheDocument();
    });

    it("has synchronized scroll toggle", () => {
      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(
        screen.getByRole("checkbox", { name: /sync scroll/i }),
      ).toBeInTheDocument();
    });

    it("sync scroll checkbox is checked by default", () => {
      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      const checkbox = screen.getByRole("checkbox", { name: /sync scroll/i });
      expect(checkbox).toHaveAttribute("data-state", "checked");
    });
  });

  describe("empty data handling", () => {
    it("handles missing mechaber text gracefully", () => {
      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: {
          ...mockSourceTextData,
          mechaber: null,
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: mockEncodingData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/source text/i)).toBeInTheDocument();
    });

    it("handles missing rema text gracefully", () => {
      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: {
          ...mockSourceTextData,
          rema: null,
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: mockEncodingData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.queryByText(/hagah/i)).not.toBeInTheDocument();
    });

    it("handles empty encoding files gracefully", () => {
      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: mockSourceTextData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: {
          ...mockEncodingData,
          files: [],
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<SideBySideView reference="YD 89:1" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText(/no encoding/i)).toBeInTheDocument();
    });
  });

  describe("null reference", () => {
    it("shows select reference message when reference is null", () => {
      vi.mocked(useEngineModule.useSourceText).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSourceText>);

      vi.mocked(useEngineModule.useEncoding).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useEncoding>);

      render(<SideBySideView reference={null} />, { wrapper: createWrapper() });

      expect(screen.getByText(/select a reference/i)).toBeInTheDocument();
    });
  });
});
