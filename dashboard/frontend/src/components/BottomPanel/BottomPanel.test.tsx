// dashboard/frontend/src/components/BottomPanel/BottomPanel.test.tsx
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { BottomPanel } from "./BottomPanel";

// Mock Terminal component
vi.mock("@/components/Terminal/Terminal", () => ({
  Terminal: () => <div data-testid="terminal">Terminal Content</div>,
}));

describe("BottomPanel", () => {
  it("renders tab buttons", () => {
    render(<BottomPanel />);
    // Use getAllByText since Terminal appears in both tab and content
    expect(screen.getAllByText("Terminal").length).toBeGreaterThanOrEqual(1);
    expect(screen.getByText("Output")).toBeInTheDocument();
    expect(screen.getByText("Problems")).toBeInTheDocument();
  });

  it("shows terminal by default", () => {
    render(<BottomPanel />);
    expect(screen.getByTestId("terminal")).toBeInTheDocument();
  });

  it("switches to output tab", () => {
    render(<BottomPanel />);
    fireEvent.click(screen.getByText("Output"));
    expect(screen.getByText(/no output yet/i)).toBeInTheDocument();
  });

  it("switches to problems tab", () => {
    render(<BottomPanel />);
    fireEvent.click(screen.getByText("Problems"));
    expect(screen.getByText(/no problems detected/i)).toBeInTheDocument();
  });

  it("calls onClose when close button clicked", () => {
    const onClose = vi.fn();
    render(<BottomPanel onClose={onClose} />);
    fireEvent.click(screen.getByTitle("Close panel"));
    expect(onClose).toHaveBeenCalled();
  });
});
