import { render, screen, fireEvent } from "@testing-library/react";
import { describe, it, expect, vi } from "vitest";
import { ResizableFooter } from "./ResizableFooter";

describe("ResizableFooter", () => {
  it("renders children", () => {
    render(
      <ResizableFooter>
        <div data-testid="child">Content</div>
      </ResizableFooter>,
    );
    expect(screen.getByTestId("child")).toBeInTheDocument();
  });

  it("has resize handle", () => {
    render(
      <ResizableFooter>
        <div />
      </ResizableFooter>,
    );
    expect(screen.getByTestId("resize-handle")).toBeInTheDocument();
  });

  it("calls onHeightChange when resized", () => {
    const onHeightChange = vi.fn();
    render(
      <ResizableFooter onHeightChange={onHeightChange}>
        <div />
      </ResizableFooter>,
    );

    const handle = screen.getByTestId("resize-handle");
    fireEvent.mouseDown(handle, { clientY: 500 });
    fireEvent.mouseMove(document, { clientY: 400 });
    fireEvent.mouseUp(document);

    expect(onHeightChange).toHaveBeenCalled();
  });
});
