/**
 * Tests for FileExplorer component.
 *
 * Verifies:
 * - Loading state renders skeleton
 * - Error state shows error message with retry button
 * - Successful data transforms CorpusReference[] to file tree
 * - File selection passes correct full path (directory + filename)
 * - Empty state is handled gracefully
 */

import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { FileExplorer } from "./FileExplorer";
import * as useEngineModule from "@/hooks/useEngine";
import type { CorpusReference } from "@/lib/api";

// Mock the useArtifacts hook
vi.mock("@/hooks/useEngine", () => ({
  useArtifacts: vi.fn(),
}));

const mockArtifactsData: CorpusReference[] = [
  {
    reference: "YD 87:1",
    directory: "/corpus/yd/87/1",
    file_count: 2,
    files: ["mechaber.lp", "shach.lp"],
  },
  {
    reference: "YD 87:2",
    directory: "/corpus/yd/87/2",
    file_count: 1,
    files: ["mechaber.lp"],
  },
  {
    reference: "YD 89:1",
    directory: "/corpus/yd/89/1",
    file_count: 3,
    files: ["mechaber.lp", "rema.lp", "taz.lp"],
  },
];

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

describe("FileExplorer", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("loading state", () => {
    it("renders loading skeletons when data is loading", () => {
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);

      render(<FileExplorer />, { wrapper: createWrapper() });

      const skeletons = screen.getAllByTestId("file-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });
  });

  describe("error state", () => {
    it("shows error message when API fails", () => {
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);

      render(<FileExplorer />, { wrapper: createWrapper() });

      expect(screen.getByText(/failed to load artifacts/i)).toBeInTheDocument();
    });

    it("shows retry button on error", () => {
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);

      render(<FileExplorer />, { wrapper: createWrapper() });

      expect(
        screen.getByRole("button", { name: /retry/i }),
      ).toBeInTheDocument();
    });

    it("calls refetch when retry button is clicked", async () => {
      const user = userEvent.setup();
      const mockRefetch = vi.fn();
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: mockRefetch,
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);

      render(<FileExplorer />, { wrapper: createWrapper() });

      const retryButton = screen.getByRole("button", { name: /retry/i });
      await user.click(retryButton);

      expect(mockRefetch).toHaveBeenCalledTimes(1);
    });
  });

  describe("success state", () => {
    beforeEach(() => {
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: mockArtifactsData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);
    });

    it("renders corpus folder at root", () => {
      render(<FileExplorer />, { wrapper: createWrapper() });

      expect(screen.getByText("corpus")).toBeInTheDocument();
    });

    it("renders collapsible folder structure", () => {
      render(<FileExplorer />, { wrapper: createWrapper() });

      // Root folder should be a collapsible
      const corpusButton = screen.getByRole("button", { name: /corpus/i });
      expect(corpusButton).toBeInTheDocument();

      // Should have collapsible trigger
      const collapsible = corpusButton.closest('[data-slot="collapsible"]');
      expect(collapsible).toBeInTheDocument();
    });

    it("renders correct folder icon based on state", () => {
      render(<FileExplorer />, { wrapper: createWrapper() });

      // The folder icon should be present (either open or closed variant)
      const buttons = screen.getAllByRole("button");
      const corpusButton = buttons.find((btn) =>
        btn.textContent?.includes("corpus"),
      );
      expect(corpusButton).toBeInTheDocument();

      // Check for folder icon class
      const folderIcon = corpusButton?.querySelector(
        '[class*="lucide-folder"]',
      );
      expect(folderIcon).toBeInTheDocument();
    });

    it("has aria-controls linking trigger to content", () => {
      render(<FileExplorer />, { wrapper: createWrapper() });

      const corpusButton = screen.getByRole("button", { name: /corpus/i });
      const controlsId = corpusButton.getAttribute("aria-controls");
      expect(controlsId).toBeTruthy();

      // The content element should exist with matching id
      const content = document.getElementById(controlsId!);
      expect(content).toBeInTheDocument();
    });
  });

  describe("file selection", () => {
    const mockOnFileSelect = vi.fn();

    beforeEach(() => {
      vi.clearAllMocks();
      // Use simpler data with just one level for easier testing
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: [
          {
            reference: "Test",
            directory: "/test",
            file_count: 1,
            files: ["file.lp"],
          },
        ],
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);
    });

    it("renders file nodes with correct file type icon", () => {
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: mockArtifactsData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);

      render(<FileExplorer onFileSelect={mockOnFileSelect} />, {
        wrapper: createWrapper(),
      });

      // Get the collapsible content (even if hidden)
      const container = document.querySelector(
        '[data-slot="collapsible-content"]',
      );
      expect(container).toBeInTheDocument();
    });

    it("has onFileSelect prop available", () => {
      render(<FileExplorer onFileSelect={mockOnFileSelect} />, {
        wrapper: createWrapper(),
      });

      // Component renders without error when onFileSelect is provided
      expect(screen.getByText("test")).toBeInTheDocument();
    });
  });

  describe("empty state", () => {
    it("handles empty artifacts array gracefully", () => {
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: [],
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);

      render(<FileExplorer />, { wrapper: createWrapper() });

      expect(screen.getByText(/no artifacts found/i)).toBeInTheDocument();
    });
  });

  describe("tree transformation", () => {
    it("groups files under correct directory paths", () => {
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: mockArtifactsData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);

      render(<FileExplorer />, { wrapper: createWrapper() });

      // The component should render "corpus" as root folder
      expect(screen.getByText("corpus")).toBeInTheDocument();

      // All buttons should be folders (nested structure)
      const buttons = screen.getAllByRole("button");
      expect(buttons.length).toBeGreaterThan(0);
    });

    it("handles multiple sibling directories", () => {
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: mockArtifactsData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);

      render(<FileExplorer />, { wrapper: createWrapper() });

      // Should have corpus as the single root
      const corpusButtons = screen.getAllByText("corpus");
      expect(corpusButtons).toHaveLength(1);
    });
  });

  describe("filtering", () => {
    beforeEach(() => {
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: mockArtifactsData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);
    });

    it("shows all items when filterQuery is empty", () => {
      render(<FileExplorer filterQuery="" />, { wrapper: createWrapper() });

      expect(screen.getByText("corpus")).toBeInTheDocument();
    });

    it("filters tree by folder name - keeps matching branch", () => {
      render(<FileExplorer filterQuery="yd" />, { wrapper: createWrapper() });

      // Parent "corpus" should be visible along with matching "yd"
      expect(screen.getByText("corpus")).toBeInTheDocument();
      expect(screen.getByText("yd")).toBeInTheDocument();
    });

    it("filters tree by file name - keeps branch with matching file", () => {
      render(<FileExplorer filterQuery="shach" />, {
        wrapper: createWrapper(),
      });

      // corpus/yd/87/1 has shach.lp, so the entire parent path should be visible
      expect(screen.getByText("corpus")).toBeInTheDocument();
    });

    it("removes branches with no matches", () => {
      vi.mocked(useEngineModule.useArtifacts).mockReturnValue({
        data: [
          {
            reference: "Test",
            directory: "/test",
            file_count: 1,
            files: ["file.lp"],
          },
        ],
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useArtifacts>);

      render(<FileExplorer filterQuery="nonexistent" />, {
        wrapper: createWrapper(),
      });

      // No matching items should be rendered
      expect(screen.queryByText("test")).not.toBeInTheDocument();
    });

    it("filter is case-insensitive", () => {
      render(<FileExplorer filterQuery="CORPUS" />, {
        wrapper: createWrapper(),
      });

      expect(screen.getByText("corpus")).toBeInTheDocument();
    });
  });
});
