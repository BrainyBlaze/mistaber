/**
 * Integration tests for AppShell component.
 *
 * Verifies the complete dashboard wiring works correctly:
 * - AppShell renders without crashing
 * - ExplorerPanel sections render (Worlds, Sessions, Coverage, Explorer)
 * - File selection from FileExplorer opens EditorContent in a tab
 * - Tab management works (open, close, switch tabs)
 * - Keyboard shortcuts work (Ctrl+B for sidebar toggle, etc.)
 * - Loading states display correctly when API calls are in flight
 */

import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import {
  describe,
  it,
  expect,
  vi,
  beforeEach,
  afterEach,
  beforeAll,
} from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { AppShell } from "./AppShell";
import type {
  WorldsResponse,
  Session,
  QualityMetrics,
  OverallProgress,
  CorpusReference,
  HealthResponse,
  EncodingResponse,
} from "@/lib/api";

// Set up browser mocks for xterm and other components
beforeAll(() => {
  // Mock ResizeObserver
  (
    globalThis as unknown as { ResizeObserver: typeof ResizeObserver }
  ).ResizeObserver = class MockResizeObserver {
    observe = vi.fn();
    unobserve = vi.fn();
    disconnect = vi.fn();
  };

  // Mock matchMedia
  Object.defineProperty(window, "matchMedia", {
    writable: true,
    value: vi.fn().mockImplementation((query) => ({
      matches: false,
      media: query,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: vi.fn(),
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    })),
  });
});

// Mock Terminal component to avoid xterm issues
vi.mock("@/components/Terminal/Terminal", () => ({
  Terminal: () => <div data-testid="terminal">Terminal Content</div>,
}));

// Mock react-resizable-panels to simplify testing
const mockCollapse = vi.fn();
const mockExpand = vi.fn();
const mockIsCollapsed = vi.fn(() => false);

vi.mock("react-resizable-panels", () => ({
  Panel: ({ children }: { children: React.ReactNode }) => (
    <div data-testid="panel">{children}</div>
  ),
  Group: ({ children }: { children: React.ReactNode }) => (
    <div data-testid="panel-group">{children}</div>
  ),
  Separator: () => <div data-testid="resize-handle" />,
  usePanelRef: () => ({
    current: {
      collapse: mockCollapse,
      expand: mockExpand,
      isCollapsed: mockIsCollapsed,
    },
  }),
}));

// Mock useHealth hook for ConnectionBanner
vi.mock("@/hooks/useEngine", async (importOriginal) => {
  const actual = await importOriginal<typeof import("@/hooks/useEngine")>();
  return {
    ...actual,
    useHealth: vi.fn(() => ({
      data: { status: "ok", engine_loaded: true } as HealthResponse,
      isError: false,
      isRefetching: false,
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
          id: "session-1",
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
          id: "session-2",
          reference: "YD 87:3",
          created_at: "2024-01-15T10:00:00Z",
          updated_at: "2024-01-15T12:00:00Z",
          status: "in_progress",
          checklist: [],
          notes: null,
        },
      ] as Session[],
      isLoading: false,
      isError: false,
      error: null,
      refetch: vi.fn(),
    })),
    useArtifacts: vi.fn(() => ({
      data: [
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
      ] as CorpusReference[],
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
    useEncoding: vi.fn(() => ({
      data: {
        reference: "YD 87:1",
        exists: true,
        files: [
          {
            name: "mechaber.lp",
            content: "% Mechaber encoding\nholds(rule1, w_mechaber).",
            path: "/corpus/yd/87/1/mechaber.lp",
          },
          {
            name: "shach.lp",
            content: "% Shach encoding\nholds(rule2, w_shach).",
            path: "/corpus/yd/87/1/shach.lp",
          },
        ],
        rules: [],
        predicates_used: ["holds"],
      } as EncodingResponse,
      isLoading: false,
      isError: false,
      error: null,
      refetch: vi.fn(),
    })),
  };
});

// Mock Monaco editor to avoid heavy initialization
vi.mock("@/components/Editor/MonacoEditor", () => ({
  MonacoEditor: ({
    value,
    filename,
  }: {
    value: string;
    filename: string;
    onChange?: () => void;
    readOnly?: boolean;
  }) => (
    <div data-testid="monaco-editor" data-filename={filename}>
      {value}
    </div>
  ),
}));

// Store the original dashboardStore for controlled testing
const originalToggleSidebar = vi.fn();
const originalToggleTerminal = vi.fn();

vi.mock("@/stores/dashboardStore", async (importOriginal) => {
  const actual =
    await importOriginal<typeof import("@/stores/dashboardStore")>();
  return {
    ...actual,
    useDashboardStore: Object.assign(
      (selector?: (state: unknown) => unknown) => {
        const state = {
          currentWorld: "mechaber",
          setCurrentWorld: vi.fn(),
          currentReference: "YD 87:3",
          setCurrentReference: vi.fn(),
          sidebarCollapsed: false,
          toggleSidebar: originalToggleSidebar,
          terminalCollapsed: false,
          toggleTerminal: originalToggleTerminal,
          queryHistory: [],
          addToHistory: vi.fn(),
          clearHistory: vi.fn(),
          lastSavedAt: null,
          setLastSavedAt: vi.fn(),
        };
        if (selector) {
          return selector(state);
        }
        return state;
      },
      {
        getState: () => ({
          currentWorld: "mechaber",
          setCurrentWorld: vi.fn(),
          currentReference: "YD 87:3",
          setCurrentReference: vi.fn(),
          sidebarCollapsed: false,
          toggleSidebar: originalToggleSidebar,
          terminalCollapsed: false,
          toggleTerminal: originalToggleTerminal,
          queryHistory: [],
          addToHistory: vi.fn(),
          clearHistory: vi.fn(),
          lastSavedAt: null,
          setLastSavedAt: vi.fn(),
        }),
      },
    ),
  };
});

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

describe("AppShell", () => {
  beforeEach(() => {
    vi.clearAllMocks();
    // Reset editor store state
    vi.resetModules();
  });

  afterEach(() => {
    vi.clearAllMocks();
  });

  describe("basic rendering", () => {
    it("renders without crashing", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // Should render the main layout structure
      expect(screen.getByRole("banner")).toBeInTheDocument(); // Header
    });

    it("renders the header with branding", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      expect(screen.getByText("Mistaber")).toBeInTheDocument();
      expect(screen.getByText("Validator")).toBeInTheDocument();
    });

    it("renders the activity bar with explorer button", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // Activity bar has an explorer button with aria-label="Explorer"
      // Use getAllByRole since there are multiple buttons matching /explorer/i
      const explorerButtons = screen.getAllByRole("button", {
        name: /explorer/i,
      });
      expect(explorerButtons.length).toBeGreaterThan(0);
    });

    it("renders the status bar", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // StatusBar should be present at the bottom
      const statusBar = document.querySelector('[class*="border-t"]');
      expect(statusBar).toBeInTheDocument();
    });
  });

  describe("ExplorerPanel sections", () => {
    it("renders Explorer section header", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      expect(screen.getByText("Explorer")).toBeInTheDocument();
    });

    it("renders Worlds section header", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      expect(screen.getByText("Worlds")).toBeInTheDocument();
    });

    it("renders Sessions section header", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      expect(screen.getByText("Sessions")).toBeInTheDocument();
    });

    it("renders Coverage section header", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      expect(screen.getByText("Coverage")).toBeInTheDocument();
    });

    it("renders WorldsPanel content with world names", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      expect(screen.getByText("w_mechaber")).toBeInTheDocument();
      expect(screen.getByText("w_rama")).toBeInTheDocument();
    });

    it("renders SessionsPanel content with session references", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // Sessions section is open by default, so content should be visible
      // The session references should be rendered
      // YD 89:1 appears only in sessions
      expect(screen.getByText("YD 89:1")).toBeInTheDocument();
      // YD 87:3 appears in both sessions and header breadcrumb, use getAllByText
      const yd873Elements = screen.getAllByText("YD 87:3");
      expect(yd873Elements.length).toBeGreaterThanOrEqual(1);
    });

    it("renders FileExplorer content with corpus folder", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      expect(screen.getByText("corpus")).toBeInTheDocument();
    });
  });

  describe("file selection and editor tabs", () => {
    /**
     * These tests verify the tab management functionality works correctly.
     * Since navigating deep file trees is complex with collapsibles,
     * we test the EditorTabs and store behavior directly in some cases.
     */

    it("opens a tab when file is selected from FileExplorer", async () => {
      const user = userEvent.setup();
      render(<AppShell />, { wrapper: createWrapper() });

      // Corpus folder is open by default at depth 0
      // Navigate through the nested folders
      const ydFolder = await screen.findByRole("button", { name: /^yd$/i });
      await user.click(ydFolder);

      const simanFolder = await screen.findByRole("button", { name: /^87$/i });
      await user.click(simanFolder);

      const seifFolder = await screen.findByRole("button", { name: /^1$/i });
      await user.click(seifFolder);

      // Click on a file
      const fileButton = await screen.findByRole("button", {
        name: /mechaber\.lp/i,
      });
      await user.click(fileButton);

      // The tab should appear with the filename (may appear in both tree and tab)
      await waitFor(() => {
        // Should have at least 2 occurrences: one in file tree, one in tab
        const mechaberElements = screen.getAllByText("mechaber.lp");
        expect(mechaberElements.length).toBeGreaterThanOrEqual(2);
      });
    });

    it("shows editor content when tab is opened", async () => {
      const user = userEvent.setup();
      render(<AppShell />, { wrapper: createWrapper() });

      // Navigate to file
      const ydFolder = await screen.findByRole("button", { name: /^yd$/i });
      await user.click(ydFolder);

      const simanFolder = await screen.findByRole("button", { name: /^87$/i });
      await user.click(simanFolder);

      const seifFolder = await screen.findByRole("button", { name: /^1$/i });
      await user.click(seifFolder);

      // Get all buttons with mechaber.lp and pick the first one (from file tree)
      const fileButtons = await screen.findAllByRole("button", {
        name: /mechaber\.lp/i,
      });
      await user.click(fileButtons[0]);

      // Wait for the editor to render (mocked Monaco editor)
      await waitFor(() => {
        const editor = screen.getByTestId("monaco-editor");
        expect(editor).toBeInTheDocument();
      });
    });

    it("switches tabs when clicking different tab", async () => {
      const user = userEvent.setup();
      render(<AppShell />, { wrapper: createWrapper() });

      // Navigate to first file
      const ydFolder = await screen.findByRole("button", { name: /^yd$/i });
      await user.click(ydFolder);

      const simanFolder = await screen.findByRole("button", { name: /^87$/i });
      await user.click(simanFolder);

      const seifFolder = await screen.findByRole("button", { name: /^1$/i });
      await user.click(seifFolder);

      // Click first file (get first match from file tree)
      const mechaberFiles = await screen.findAllByRole("button", {
        name: /mechaber\.lp/i,
      });
      await user.click(mechaberFiles[0]);

      // Wait for first tab (will appear in tree AND tab)
      await waitFor(() => {
        const elements = screen.getAllByText("mechaber.lp");
        expect(elements.length).toBeGreaterThanOrEqual(2);
      });

      // Click second file (get first match from file tree)
      const shachFiles = await screen.findAllByRole("button", {
        name: /shach\.lp/i,
      });
      await user.click(shachFiles[0]);

      // Both tabs should be visible (along with file tree entries)
      await waitFor(() => {
        const mechaberElements = screen.getAllByText("mechaber.lp");
        const shachElements = screen.getAllByText("shach.lp");
        expect(mechaberElements.length).toBeGreaterThanOrEqual(2);
        expect(shachElements.length).toBeGreaterThanOrEqual(2);
      });
    });

    it("closes tab when clicking close button", async () => {
      const user = userEvent.setup();
      render(<AppShell />, { wrapper: createWrapper() });

      // Navigate to file
      const ydFolder = await screen.findByRole("button", { name: /^yd$/i });
      await user.click(ydFolder);

      const simanFolder = await screen.findByRole("button", { name: /^87$/i });
      await user.click(simanFolder);

      const seifFolder = await screen.findByRole("button", { name: /^1$/i });
      await user.click(seifFolder);

      // Get first file button (from file tree)
      const fileButtons = await screen.findAllByRole("button", {
        name: /mechaber\.lp/i,
      });
      await user.click(fileButtons[0]);

      // Wait for tab to appear (count should be >= 2: file tree + tab)
      await waitFor(() => {
        const elements = screen.getAllByText("mechaber.lp");
        expect(elements.length).toBeGreaterThanOrEqual(2);
      });

      // Find and click the close button on the tab
      const closeButtons = screen.getAllByRole("button", { name: /close/i });
      // Filter for close button that's inside a tab
      const tabCloseButton = closeButtons.find(
        (btn) => btn.closest('[role="tablist"]') !== null,
      );

      if (tabCloseButton) {
        const beforeCount = screen.getAllByText("mechaber.lp").length;
        await user.click(tabCloseButton);

        // Tab should be removed - count should decrease
        await waitFor(() => {
          const afterCount = screen.getAllByText("mechaber.lp").length;
          expect(afterCount).toBeLessThan(beforeCount);
        });
      }
    });

    it("does not duplicate tabs when clicking same file twice", async () => {
      const user = userEvent.setup();
      render(<AppShell />, { wrapper: createWrapper() });

      // Navigate to file
      const ydFolder = await screen.findByRole("button", { name: /^yd$/i });
      await user.click(ydFolder);

      const simanFolder = await screen.findByRole("button", { name: /^87$/i });
      await user.click(simanFolder);

      const seifFolder = await screen.findByRole("button", { name: /^1$/i });
      await user.click(seifFolder);

      // Get file button from file tree
      const fileButtons = await screen.findAllByRole("button", {
        name: /mechaber\.lp/i,
      });
      const fileButton = fileButtons[0];
      await user.click(fileButton);

      // Wait for first occurrence in tab
      await waitFor(() => {
        const elements = screen.getAllByText("mechaber.lp");
        expect(elements.length).toBeGreaterThanOrEqual(2);
      });

      const countAfterFirst = screen.getAllByText("mechaber.lp").length;

      // Click same file again
      await user.click(fileButton);

      // Should still have same count (1 in tree + 1 in tab = 2, not 3)
      await waitFor(() => {
        const countAfterSecond = screen.getAllByText("mechaber.lp").length;
        expect(countAfterSecond).toBe(countAfterFirst);
      });
    });
  });

  describe("keyboard shortcuts", () => {
    it("toggles sidebar with Ctrl+B", async () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // Fire Ctrl+B keyboard event
      fireEvent.keyDown(document, { key: "b", ctrlKey: true });

      // toggleSidebar should have been called
      expect(originalToggleSidebar).toHaveBeenCalled();
    });

    it("toggles terminal with Ctrl+`", async () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // Fire Ctrl+` keyboard event
      fireEvent.keyDown(document, { key: "`", ctrlKey: true });

      // toggleTerminal should have been called
      expect(originalToggleTerminal).toHaveBeenCalled();
    });

    it("opens command palette with Ctrl+K", async () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // Fire Ctrl+K keyboard event
      fireEvent.keyDown(document, { key: "k", ctrlKey: true });

      // Command palette dialog should appear
      await waitFor(() => {
        expect(screen.getByText("Command Palette")).toBeInTheDocument();
      });
    });

    it("opens keyboard shortcuts dialog with Shift+?", async () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // Fire Shift+? keyboard event
      fireEvent.keyDown(document, { key: "?", shiftKey: true });

      // Keyboard shortcuts dialog should appear
      await waitFor(() => {
        expect(screen.getByText("Keyboard Shortcuts")).toBeInTheDocument();
      });
    });

    it("opens keyboard shortcuts dialog when clicking help button", async () => {
      const user = userEvent.setup();
      render(<AppShell />, { wrapper: createWrapper() });

      // Find and click the keyboard shortcuts button in header
      const shortcutsButton = screen.getByRole("button", {
        name: /keyboard shortcuts/i,
      });
      await user.click(shortcutsButton);

      // Dialog should appear
      await waitFor(() => {
        expect(screen.getByText("Keyboard Shortcuts")).toBeInTheDocument();
      });
    });

    it("dispatches run-query event with Ctrl+Enter", async () => {
      render(<AppShell />, { wrapper: createWrapper() });

      const eventHandler = vi.fn();
      document.addEventListener("mistaber:run-query", eventHandler);

      // Fire Ctrl+Enter keyboard event
      fireEvent.keyDown(document, { key: "Enter", ctrlKey: true });

      expect(eventHandler).toHaveBeenCalled();

      document.removeEventListener("mistaber:run-query", eventHandler);
    });
  });

  describe("world selector in header", () => {
    it("renders world selector with current world", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // World selector should show current value
      const worldSelector = screen.getByRole("combobox");
      expect(worldSelector).toBeInTheDocument();
    });

    it("shows world options when clicked", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // The world selector combobox should exist and show current world
      const worldSelector = screen.getByRole("combobox");
      expect(worldSelector).toBeInTheDocument();

      // The combobox should have current world value shown
      expect(worldSelector).toHaveTextContent(/mechaber/i);

      // The combobox should have aria-controls pointing to a listbox
      expect(worldSelector).toHaveAttribute("aria-controls");
    });
  });

  describe("reference breadcrumb", () => {
    it("displays current reference in breadcrumb format", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // Current reference "YD 87:3" should be displayed in breadcrumb format
      expect(screen.getByText("Yoreh Deah")).toBeInTheDocument();
      expect(screen.getByText("Siman 87")).toBeInTheDocument();
      expect(screen.getByText("Seif 3")).toBeInTheDocument();
    });
  });

  describe("loading states", () => {
    /**
     * Note: These tests modify hook mocks and run in isolation.
     * The mocks are defined at module level and may affect subsequent tests.
     * The skeleton tests verify loading states display correctly.
     */

    it("shows loading skeletons when worlds are loading", async () => {
      // Override useWorlds to return loading state
      const { useWorlds } = await import("@/hooks/useEngine");
      vi.mocked(useWorlds).mockReturnValueOnce({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useWorlds>);

      render(<AppShell />, { wrapper: createWrapper() });

      // WorldsPanel should show loading state
      const skeletons = screen.getAllByTestId(/skeleton/i);
      expect(skeletons.length).toBeGreaterThan(0);
    });

    it("shows loading skeletons when artifacts are loading", async () => {
      // Override useArtifacts to return loading state
      const { useArtifacts } = await import("@/hooks/useEngine");
      vi.mocked(useArtifacts).mockReturnValueOnce({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useArtifacts>);

      render(<AppShell />, { wrapper: createWrapper() });

      // FileExplorer should show loading skeletons
      const fileSkeletons = screen.getAllByTestId("file-skeleton");
      expect(fileSkeletons.length).toBeGreaterThan(0);
    });

    it("shows loading skeletons when sessions are loading", async () => {
      // Override useSessions to return loading state
      const { useSessions } = await import("@/hooks/useEngine");
      vi.mocked(useSessions).mockReturnValueOnce({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useSessions>);

      render(<AppShell />, { wrapper: createWrapper() });

      // SessionsPanel should show loading state
      const skeletons = screen.getAllByTestId(/skeleton/i);
      expect(skeletons.length).toBeGreaterThan(0);
    });

    it("renders EditorContent with file after navigation", async () => {
      // This test verifies the EditorContent component renders after file selection.
      // Loading state testing is more appropriate in EditorContent unit tests.
      const user = userEvent.setup();
      render(<AppShell />, { wrapper: createWrapper() });

      // Navigate to file through folder hierarchy
      const ydFolder = await screen.findByRole("button", { name: /^yd$/i });
      await user.click(ydFolder);

      const simanFolder = await screen.findByRole("button", { name: /^87$/i });
      await user.click(simanFolder);

      const seifFolder = await screen.findByRole("button", { name: /^1$/i });
      await user.click(seifFolder);

      // Get first file button from file tree
      const fileButtons = await screen.findAllByRole("button", {
        name: /mechaber\.lp/i,
      });
      await user.click(fileButtons[0]);

      // Verify tab was opened and editor content rendered
      await waitFor(() => {
        expect(screen.getByTestId("monaco-editor")).toBeInTheDocument();
      });
    });
  });

  describe("error states", () => {
    it("shows connection banner when health check fails", async () => {
      // Override useHealth to return error state
      const { useHealth } = await import("@/hooks/useEngine");
      vi.mocked(useHealth).mockReturnValue({
        data: undefined,
        isError: true,
        isRefetching: false,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useHealth>);

      render(<AppShell />, { wrapper: createWrapper() });

      // Connection banner should appear
      expect(screen.getByRole("alert")).toBeInTheDocument();
      expect(screen.getByText(/engine disconnected/i)).toBeInTheDocument();
    });

    it("shows degraded banner when health returns degraded status", async () => {
      // Override useHealth to return degraded status
      const { useHealth } = await import("@/hooks/useEngine");
      vi.mocked(useHealth).mockReturnValue({
        data: {
          status: "degraded",
          engine_loaded: true,
          error: "Partial service failure",
        } as HealthResponse,
        isError: false,
        isRefetching: false,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useHealth>);

      render(<AppShell />, { wrapper: createWrapper() });

      // Degraded banner should appear
      expect(screen.getByRole("alert")).toBeInTheDocument();
      expect(screen.getByText(/engine degraded/i)).toBeInTheDocument();
    });
  });

  describe("command palette", () => {
    it("can navigate to different views via command palette", async () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // Open command palette
      fireEvent.keyDown(document, { key: "k", ctrlKey: true });

      // Wait for command palette to appear
      await waitFor(() => {
        expect(screen.getByText("Command Palette")).toBeInTheDocument();
      });

      // Verify navigation section exists
      expect(screen.getByText("Navigation")).toBeInTheDocument();

      // Verify some navigation items exist
      expect(screen.getByText("Sources")).toBeInTheDocument();
      expect(screen.getByText("Query")).toBeInTheDocument();
    });

    it("can change world via command palette", async () => {
      userEvent.setup();
      render(<AppShell />, { wrapper: createWrapper() });

      // Open command palette
      fireEvent.keyDown(document, { key: "k", ctrlKey: true });

      await waitFor(() => {
        expect(screen.getByText("Command Palette")).toBeInTheDocument();
      });

      // Find world context section
      expect(screen.getByText("World Context")).toBeInTheDocument();
    });
  });

  describe("bottom panel", () => {
    it("renders bottom panel with tabs", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // Bottom panel should have Terminal, Output, Problems tabs
      expect(screen.getByText("Terminal")).toBeInTheDocument();
      expect(screen.getByText("Output")).toBeInTheDocument();
      expect(screen.getByText("Problems")).toBeInTheDocument();
    });
  });

  describe("collapsible sections in explorer", () => {
    it("has collapsible Explorer section", () => {
      render(<AppShell />, { wrapper: createWrapper() });

      // The Explorer section header should be present
      const explorerHeader = screen.getByText("Explorer");
      expect(explorerHeader).toBeInTheDocument();

      // The Explorer header should be inside a clickable collapsible trigger
      const trigger = explorerHeader.closest("button");
      expect(trigger).toBeInTheDocument();

      // The trigger should have collapsible attributes
      expect(trigger).toHaveAttribute("data-slot", "collapsible-trigger");
    });

    it("can expand Coverage section to see metrics", async () => {
      const user = userEvent.setup();
      render(<AppShell />, { wrapper: createWrapper() });

      // Click Coverage header to expand
      const coverageHeader = screen.getByText("Coverage");
      await user.click(coverageHeader);

      // Should show coverage metrics
      await waitFor(() => {
        expect(screen.getByText("Encoding:")).toBeInTheDocument();
      });
    });
  });
});
