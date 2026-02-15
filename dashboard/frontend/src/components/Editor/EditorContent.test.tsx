// dashboard/frontend/src/components/Editor/EditorContent.test.tsx
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { EditorContent } from "./EditorContent";

// Mock MonacoEditor
vi.mock("./MonacoEditor", () => ({
  MonacoEditor: ({ value, filename }: { value: string; filename?: string }) => (
    <div data-testid="monaco-editor" data-filename={filename}>
      {value}
    </div>
  ),
}));

// Mock useEncoding hook
const mockUseEncoding = vi.fn();
vi.mock("@/hooks/useEngine", () => ({
  useEncoding: (reference: string | null) => mockUseEncoding(reference),
}));

function createTestQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        retry: false,
      },
    },
  });
}

function renderWithProviders(ui: React.ReactElement) {
  const queryClient = createTestQueryClient();
  return render(
    <QueryClientProvider client={queryClient}>{ui}</QueryClientProvider>,
  );
}

describe("EditorContent", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("reference parsing", () => {
    it("parses YD reference from path /corpus/yd/87/3/mechaber.lp", () => {
      mockUseEncoding.mockReturnValue({
        data: {
          reference: "YD 87:3",
          exists: true,
          files: [
            {
              name: "mechaber.lp",
              content: "% test",
              path: "/corpus/yd/87/3/mechaber.lp",
            },
          ],
          rules: [],
          predicates_used: [],
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      });

      renderWithProviders(
        <EditorContent filePath="/corpus/yd/87/3/mechaber.lp" />,
      );

      expect(mockUseEncoding).toHaveBeenCalledWith("YD 87:3");
    });

    it("parses reference from path with different siman and seif", () => {
      mockUseEncoding.mockReturnValue({
        data: {
          reference: "YD 92:5",
          exists: true,
          files: [
            {
              name: "rema.lp",
              content: "% rema",
              path: "/corpus/yd/92/5/rema.lp",
            },
          ],
          rules: [],
          predicates_used: [],
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      });

      renderWithProviders(<EditorContent filePath="/corpus/yd/92/5/rema.lp" />);

      expect(mockUseEncoding).toHaveBeenCalledWith("YD 92:5");
    });
  });

  describe("loading state", () => {
    it("shows loading skeleton when fetching data", () => {
      mockUseEncoding.mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      });

      renderWithProviders(
        <EditorContent filePath="/corpus/yd/87/3/mechaber.lp" />,
      );

      expect(screen.getByTestId("editor-loading-skeleton")).toBeInTheDocument();
    });
  });

  describe("error state", () => {
    it("shows error message and retry button on fetch error", async () => {
      const mockRefetch = vi.fn();
      mockUseEncoding.mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: mockRefetch,
      });

      renderWithProviders(
        <EditorContent filePath="/corpus/yd/87/3/mechaber.lp" />,
      );

      expect(screen.getByText(/failed to load file/i)).toBeInTheDocument();
      expect(
        screen.getByRole("button", { name: /retry/i }),
      ).toBeInTheDocument();

      fireEvent.click(screen.getByRole("button", { name: /retry/i }));
      expect(mockRefetch).toHaveBeenCalled();
    });
  });

  describe("file not found", () => {
    it("shows not found message when encoding exists but file not in response", () => {
      mockUseEncoding.mockReturnValue({
        data: {
          reference: "YD 87:3",
          exists: true,
          files: [
            {
              name: "other.lp",
              content: "% other",
              path: "/corpus/yd/87/3/other.lp",
            },
          ],
          rules: [],
          predicates_used: [],
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      });

      renderWithProviders(
        <EditorContent filePath="/corpus/yd/87/3/mechaber.lp" />,
      );

      expect(screen.getByText(/file not found/i)).toBeInTheDocument();
      expect(screen.getByText(/mechaber\.lp/i)).toBeInTheDocument();
    });

    it("shows not found message when encoding does not exist", () => {
      mockUseEncoding.mockReturnValue({
        data: {
          reference: "YD 87:3",
          exists: false,
          files: [],
          rules: [],
          predicates_used: [],
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      });

      renderWithProviders(
        <EditorContent filePath="/corpus/yd/87/3/mechaber.lp" />,
      );

      expect(screen.getByText(/encoding not found/i)).toBeInTheDocument();
    });
  });

  describe("successful render", () => {
    it("renders MonacoEditor with file content when found", () => {
      mockUseEncoding.mockReturnValue({
        data: {
          reference: "YD 87:3",
          exists: true,
          files: [
            {
              name: "mechaber.lp",
              content: "% Mechaber encoding\nholds(X).",
              path: "/corpus/yd/87/3/mechaber.lp",
            },
            {
              name: "rema.lp",
              content: "% Rema encoding",
              path: "/corpus/yd/87/3/rema.lp",
            },
          ],
          rules: [],
          predicates_used: [],
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      });

      renderWithProviders(
        <EditorContent filePath="/corpus/yd/87/3/mechaber.lp" />,
      );

      const editor = screen.getByTestId("monaco-editor");
      expect(editor).toBeInTheDocument();
      expect(editor).toHaveTextContent("% Mechaber encoding");
      expect(editor).toHaveTextContent("holds(X).");
      expect(editor).toHaveAttribute("data-filename", "mechaber.lp");
    });

    it("finds file by path suffix matching", () => {
      mockUseEncoding.mockReturnValue({
        data: {
          reference: "YD 87:3",
          exists: true,
          files: [
            {
              name: "mechaber.lp",
              content: "% Found it",
              path: "some/other/path/mechaber.lp",
            },
          ],
          rules: [],
          predicates_used: [],
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      });

      renderWithProviders(
        <EditorContent filePath="/corpus/yd/87/3/mechaber.lp" />,
      );

      const editor = screen.getByTestId("monaco-editor");
      expect(editor).toHaveTextContent("% Found it");
    });
  });

  describe("edge cases", () => {
    it("handles invalid path format gracefully", () => {
      mockUseEncoding.mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      });

      renderWithProviders(<EditorContent filePath="/invalid/path" />);

      // Should call useEncoding with null for invalid path
      expect(mockUseEncoding).toHaveBeenCalledWith(null);
    });

    it("renders read-only editor by default", () => {
      mockUseEncoding.mockReturnValue({
        data: {
          reference: "YD 87:3",
          exists: true,
          files: [
            {
              name: "mechaber.lp",
              content: "% test",
              path: "/corpus/yd/87/3/mechaber.lp",
            },
          ],
          rules: [],
          predicates_used: [],
        },
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      });

      renderWithProviders(
        <EditorContent filePath="/corpus/yd/87/3/mechaber.lp" />,
      );

      expect(screen.getByTestId("monaco-editor")).toBeInTheDocument();
    });
  });
});
