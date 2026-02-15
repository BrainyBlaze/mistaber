import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { ActivityBar } from "./ActivityBar";

describe("ActivityBar", () => {
  it("renders activity icons", () => {
    render(<ActivityBar activePanel="explorer" onPanelChange={() => {}} />);
    expect(
      screen.getByRole("button", { name: /explorer/i }),
    ).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /search/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /worlds/i })).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /tests/i })).toBeInTheDocument();
    expect(
      screen.getByRole("button", { name: /coverage/i }),
    ).toBeInTheDocument();
  });

  it("renders settings button", () => {
    render(<ActivityBar activePanel="explorer" onPanelChange={() => {}} />);
    expect(
      screen.getByRole("button", { name: /settings/i }),
    ).toBeInTheDocument();
  });

  it("calls onPanelChange when icon clicked", () => {
    const onChange = vi.fn();
    render(<ActivityBar activePanel="explorer" onPanelChange={onChange} />);
    fireEvent.click(screen.getByRole("button", { name: /search/i }));
    expect(onChange).toHaveBeenCalledWith("search");
  });

  it("highlights active panel", () => {
    render(<ActivityBar activePanel="explorer" onPanelChange={() => {}} />);
    const explorerBtn = screen.getByRole("button", { name: /explorer/i });
    expect(explorerBtn).toHaveClass("bg-primary/10");
  });
});
