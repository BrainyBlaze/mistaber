/**
 * Tests for SessionsPanel component.
 *
 * Verifies:
 * - Loading state renders skeleton
 * - Error state shows error message with retry button
 * - Successful data renders session list with correct phase mapping
 * - Session selection callback works correctly
 */

import { render, screen, fireEvent, waitFor } from "@testing-library/react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { SessionsPanel } from "./SessionsPanel";
import * as useEngineModule from "@/hooks/useEngine";
import type { Session, ChecklistItem } from "@/lib/api";

// Mock the useSessions hook
vi.mock("@/hooks/useEngine", () => ({
  useSessions: vi.fn(),
}));

function createChecklistItem(
  overrides: Partial<ChecklistItem> = {},
): ChecklistItem {
  return {
    id: "item-1",
    category: "syntax",
    label: "Test Item",
    description: "Test description",
    signed: false,
    signed_at: null,
    evidence: null,
    ...overrides,
  };
}

function createMockSession(overrides: Partial<Session> = {}): Session {
  return {
    id: "session-1",
    reference: "YD 89:1",
    created_at: "2024-01-15T10:00:00Z",
    updated_at: "2024-01-15T12:00:00Z",
    status: "in_progress",
    checklist: [
      createChecklistItem({ id: "item-1", signed: false }),
      createChecklistItem({ id: "item-2", signed: false }),
    ],
    notes: null,
    ...overrides,
  };
}

const mockSessionsData: Session[] = [
  createMockSession({
    id: "1",
    reference: "YD 89:1",
    status: "in_progress",
    checklist: [
      createChecklistItem({ id: "item-1", signed: true }),
      createChecklistItem({ id: "item-2", signed: true }),
      createChecklistItem({ id: "item-3", signed: true }),
    ],
  }),
  createMockSession({
    id: "2",
    reference: "YD 87:3",
    status: "in_progress",
    checklist: [
      createChecklistItem({ id: "item-1", signed: true }),
      createChecklistItem({ id: "item-2", signed: false }),
    ],
  }),
  createMockSession({
    id: "3",
    reference: "YD 91:2",
    status: "approved",
  }),
  createMockSession({
    id: "4",
    reference: "YD 92:1",
    status: "rejected",
  }),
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

describe("SessionsPanel", () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  describe("loading state", () => {
    it("renders loading skeletons when data is loading", () => {
      vi.mocked(useEngineModule.useSessions).mockReturnValue({
        data: undefined,
        isLoading: true,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSessions>);

      render(<SessionsPanel />, { wrapper: createWrapper() });

      const skeletons = screen.getAllByTestId("session-skeleton");
      expect(skeletons.length).toBeGreaterThan(0);
    });
  });

  describe("error state", () => {
    it("shows error message when API fails", () => {
      vi.mocked(useEngineModule.useSessions).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSessions>);

      render(<SessionsPanel />, { wrapper: createWrapper() });

      expect(screen.getByText(/failed to load sessions/i)).toBeInTheDocument();
    });

    it("shows retry button on error", () => {
      vi.mocked(useEngineModule.useSessions).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSessions>);

      render(<SessionsPanel />, { wrapper: createWrapper() });

      expect(
        screen.getByRole("button", { name: /retry/i }),
      ).toBeInTheDocument();
    });

    it("calls refetch when retry button is clicked", async () => {
      const mockRefetch = vi.fn();
      vi.mocked(useEngineModule.useSessions).mockReturnValue({
        data: undefined,
        isLoading: false,
        isError: true,
        error: new Error("Network error"),
        refetch: mockRefetch,
      } as unknown as ReturnType<typeof useEngineModule.useSessions>);

      render(<SessionsPanel />, { wrapper: createWrapper() });

      const retryButton = screen.getByRole("button", { name: /retry/i });
      fireEvent.click(retryButton);

      expect(mockRefetch).toHaveBeenCalledTimes(1);
    });
  });

  describe("success state", () => {
    beforeEach(() => {
      vi.mocked(useEngineModule.useSessions).mockReturnValue({
        data: mockSessionsData,
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSessions>);
    });

    it("renders all sessions from API response", () => {
      render(<SessionsPanel />, { wrapper: createWrapper() });

      expect(screen.getByText("YD 89:1")).toBeInTheDocument();
      expect(screen.getByText("YD 87:3")).toBeInTheDocument();
      expect(screen.getByText("YD 91:2")).toBeInTheDocument();
      expect(screen.getByText("YD 92:1")).toBeInTheDocument();
    });

    it("maps 'in_progress' with all checklist items signed to 'review' phase", () => {
      render(<SessionsPanel />, { wrapper: createWrapper() });

      // Session 1 has status=in_progress with all checklist items signed -> should show 'review'
      const reviewBadges = screen.getAllByText("review");
      expect(reviewBadges.length).toBeGreaterThanOrEqual(1);
    });

    it("maps 'in_progress' with incomplete checklist to 'encoding' phase", () => {
      render(<SessionsPanel />, { wrapper: createWrapper() });

      // Session 2 has status=in_progress with not all checklist items signed -> should show 'encoding'
      const encodingBadges = screen.getAllByText("encoding");
      expect(encodingBadges.length).toBeGreaterThanOrEqual(1);
    });

    it("maps 'approved' status to 'complete' phase", () => {
      render(<SessionsPanel />, { wrapper: createWrapper() });

      // Session 3 has status=approved -> should show 'complete'
      expect(screen.getByText("complete")).toBeInTheDocument();
    });

    it("maps 'rejected' status to 'rejected' phase", () => {
      render(<SessionsPanel />, { wrapper: createWrapper() });

      // Session 4 has status=rejected -> should show 'rejected'
      expect(screen.getByText("rejected")).toBeInTheDocument();
    });

    it("calls onSessionSelect when a session is clicked", async () => {
      const mockOnSessionSelect = vi.fn();
      render(<SessionsPanel onSessionSelect={mockOnSessionSelect} />, {
        wrapper: createWrapper(),
      });

      const sessionButton = screen.getByText("YD 89:1").closest("button");
      expect(sessionButton).toBeInTheDocument();
      fireEvent.click(sessionButton!);

      await waitFor(() => {
        expect(mockOnSessionSelect).toHaveBeenCalledWith("1");
        expect(mockOnSessionSelect).toHaveBeenCalledTimes(1);
      });
    });

    it("applies active styling to session matching activeSessionId", () => {
      render(<SessionsPanel activeSessionId="2" />, {
        wrapper: createWrapper(),
      });

      const activeButton = screen.getByText("YD 87:3").closest("button");
      const inactiveButton = screen.getByText("YD 89:1").closest("button");

      expect(activeButton).toHaveClass("bg-accent");
      expect(inactiveButton).not.toHaveClass("bg-accent");
    });

    it("does not apply active styling when activeSessionId is null", () => {
      render(<SessionsPanel activeSessionId={null} />, {
        wrapper: createWrapper(),
      });

      const allButtons = screen.getAllByRole("button");
      allButtons.forEach((button) => {
        expect(button).not.toHaveClass("bg-accent");
      });
    });
  });

  describe("empty state", () => {
    it("handles empty sessions array gracefully", () => {
      vi.mocked(useEngineModule.useSessions).mockReturnValue({
        data: [],
        isLoading: false,
        isError: false,
        error: null,
        refetch: vi.fn(),
      } as unknown as ReturnType<typeof useEngineModule.useSessions>);

      render(<SessionsPanel />, { wrapper: createWrapper() });

      expect(screen.getByText(/no sessions available/i)).toBeInTheDocument();
    });
  });
});
