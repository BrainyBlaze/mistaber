// dashboard/frontend/src/components/layout/IDELayout.test.tsx
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { IDELayout } from "./IDELayout";

// Mock functions to track panel state
const mockCollapse = vi.fn();
const mockExpand = vi.fn();

// Mock the panel components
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
      isCollapsed: vi.fn(() => false),
    },
  }),
}));

describe("IDELayout", () => {
  it("renders activity bar", () => {
    render(
      <IDELayout
        sidebar={<div>Sidebar</div>}
        editor={<div>Editor</div>}
        terminal={<div>Terminal</div>}
      />,
    );
    expect(
      screen.getByRole("button", { name: /explorer/i }),
    ).toBeInTheDocument();
  });

  it("renders all panels", () => {
    render(
      <IDELayout
        sidebar={<div>Sidebar Content</div>}
        editor={<div>Editor Content</div>}
        terminal={<div>Terminal Content</div>}
      />,
    );
    expect(screen.getByText("Sidebar Content")).toBeInTheDocument();
    expect(screen.getByText("Editor Content")).toBeInTheDocument();
    expect(screen.getByText("Terminal Content")).toBeInTheDocument();
  });

  it("renders resize handles", () => {
    render(
      <IDELayout
        sidebar={<div>Sidebar</div>}
        editor={<div>Editor</div>}
        terminal={<div>Terminal</div>}
      />,
    );
    const handles = screen.getAllByTestId("resize-handle");
    expect(handles.length).toBeGreaterThanOrEqual(2); // sidebar and terminal handles
  });

  it("toggles sidebar visibility when clicking same panel twice", () => {
    mockCollapse.mockClear();
    mockExpand.mockClear();

    render(
      <IDELayout
        sidebar={<div>Sidebar Content</div>}
        editor={<div>Editor</div>}
        terminal={<div>Terminal</div>}
      />,
    );
    // Sidebar content should always be in DOM (panels use collapse, not removal)
    expect(screen.getByText("Sidebar Content")).toBeInTheDocument();

    // Click explorer (same as active) to collapse sidebar
    const explorerBtn = screen.getByRole("button", { name: /explorer/i });
    fireEvent.click(explorerBtn);

    // Sidebar should be collapsed (collapse() called)
    expect(mockCollapse).toHaveBeenCalled();

    // Click again to expand sidebar
    fireEvent.click(explorerBtn);
    expect(mockExpand).toHaveBeenCalled();
  });

  it("shows sidebar when clicking different panel", () => {
    mockCollapse.mockClear();
    mockExpand.mockClear();

    render(
      <IDELayout
        sidebar={<div>Sidebar Content</div>}
        editor={<div>Editor</div>}
        terminal={<div>Terminal</div>}
      />,
    );
    // Sidebar content always in DOM
    expect(screen.getByText("Sidebar Content")).toBeInTheDocument();

    // Collapse sidebar first
    const explorerBtn = screen.getByRole("button", { name: /explorer/i });
    fireEvent.click(explorerBtn);
    expect(mockCollapse).toHaveBeenCalled();

    // Click different panel to expand sidebar
    const searchBtn = screen.getByRole("button", { name: /search/i });
    fireEvent.click(searchBtn);
    expect(mockExpand).toHaveBeenCalled();
  });
});
