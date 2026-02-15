import { render, screen } from "@testing-library/react";
import { describe, it, expect, vi, beforeAll } from "vitest";
import { Terminal } from "./Terminal";

// Mock ResizeObserver for tests
beforeAll(() => {
  (
    globalThis as unknown as { ResizeObserver: typeof ResizeObserver }
  ).ResizeObserver = class MockResizeObserver {
    observe = vi.fn();
    unobserve = vi.fn();
    disconnect = vi.fn();
  };
});

// Mock xterm with proper class syntax
vi.mock("@xterm/xterm", () => {
  return {
    Terminal: class MockTerminal {
      open = vi.fn();
      write = vi.fn();
      onData = vi.fn();
      dispose = vi.fn();
      loadAddon = vi.fn();
    },
  };
});

vi.mock("@xterm/addon-fit", () => {
  return {
    FitAddon: class MockFitAddon {
      fit = vi.fn();
    },
  };
});

vi.mock("@xterm/addon-web-links", () => {
  return {
    WebLinksAddon: class MockWebLinksAddon {},
  };
});

describe("Terminal", () => {
  it("renders terminal container", () => {
    render(<Terminal />);
    expect(screen.getByTestId("terminal-container")).toBeInTheDocument();
  });
});
