// dashboard/frontend/src/components/Editor/EditorTabs.test.tsx
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { EditorTabs } from "./EditorTabs";

describe("EditorTabs", () => {
  const mockTabs = [
    { id: "1", title: "file1.lp", content: <div>Content 1</div> },
    { id: "2", title: "file2.lp", content: <div>Content 2</div> },
  ];

  it("renders tabs", () => {
    render(
      <EditorTabs
        tabs={mockTabs}
        activeTabId="1"
        onTabChange={() => {}}
        onTabClose={() => {}}
      />,
    );
    expect(screen.getByText("file1.lp")).toBeInTheDocument();
    expect(screen.getByText("file2.lp")).toBeInTheDocument();
  });

  it("shows active tab content", () => {
    render(
      <EditorTabs
        tabs={mockTabs}
        activeTabId="1"
        onTabChange={() => {}}
        onTabClose={() => {}}
      />,
    );
    expect(screen.getByText("Content 1")).toBeInTheDocument();
  });

  it("calls onTabChange when tab clicked", () => {
    const onChange = vi.fn();
    render(
      <EditorTabs
        tabs={mockTabs}
        activeTabId="1"
        onTabChange={onChange}
        onTabClose={() => {}}
      />,
    );
    fireEvent.click(screen.getByText("file2.lp"));
    expect(onChange).toHaveBeenCalledWith("2");
  });

  it("calls onTabClose when close button clicked", () => {
    const onClose = vi.fn();
    render(
      <EditorTabs
        tabs={mockTabs}
        activeTabId="1"
        onTabChange={() => {}}
        onTabClose={onClose}
      />,
    );
    const closeButtons = screen.getAllByRole("button", { name: /close/i });
    fireEvent.click(closeButtons[0]);
    expect(onClose).toHaveBeenCalledWith("1");
  });
});
