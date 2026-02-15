import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import { MonacoEditor } from "./MonacoEditor";

interface MockEditorProps {
  value: string;
  onChange?: (value: string) => void;
  language?: string;
}

// Mock Monaco Editor
vi.mock("@monaco-editor/react", () => ({
  default: ({ value, onChange, language }: MockEditorProps) => (
    <div data-testid="monaco-editor" data-language={language}>
      <textarea
        value={value}
        onChange={(e) => onChange?.(e.target.value)}
        data-testid="monaco-textarea"
      />
    </div>
  ),
}));

describe("MonacoEditor", () => {
  it("renders monaco editor", () => {
    render(<MonacoEditor value="test" onChange={() => {}} />);
    expect(screen.getByTestId("monaco-editor")).toBeInTheDocument();
  });

  it("displays the value", () => {
    render(<MonacoEditor value="% ASP code" onChange={() => {}} />);
    expect(screen.getByTestId("monaco-textarea")).toHaveValue("% ASP code");
  });

  it("uses clingo language for .lp files", () => {
    render(<MonacoEditor value="" onChange={() => {}} filename="test.lp" />);
    expect(screen.getByTestId("monaco-editor")).toHaveAttribute(
      "data-language",
      "clingo",
    );
  });
});
