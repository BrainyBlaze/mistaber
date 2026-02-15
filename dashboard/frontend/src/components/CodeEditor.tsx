/**
 * Code editor component with ASP/HLL syntax highlighting.
 *
 * Provides line numbers, read-only or editable modes, and regex-based
 * syntax coloring for ASP logic programs (predicates, operators, comments,
 * directives, strings, negation-as-failure).
 */

import type { ReactElement } from "react";
import { cn } from "@/lib/utils";

interface CodeEditorProps {
  value: string;
  language?: "asp" | "hll" | "yaml" | "text";
  readOnly?: boolean;
  onChange?: (value: string) => void;
  height?: string;
  className?: string;
  showLineNumbers?: boolean;
  highlightedLines?: number[];
  onLineClick?: (lineIndex: number) => void;
}

export function CodeEditor({
  value,
  language = "asp",
  readOnly = true,
  onChange,
  height = "300px",
  className,
  showLineNumbers = true,
  highlightedLines,
  onLineClick,
}: CodeEditorProps) {
  const lines = value.split("\n");

  // Language-specific styling hints
  const languageLabel = {
    asp: "ASP/Logic Program",
    hll: "HLL Encoding",
    yaml: "YAML",
    text: "Text",
  }[language];

  return (
    <div
      className={cn(
        "border rounded-lg overflow-hidden bg-slate-950",
        className,
      )}
      style={{ height }}
    >
      {/* Header bar */}
      <div className="flex items-center justify-between bg-slate-900 px-3 py-1.5 border-b border-slate-800">
        <span className="text-xs text-slate-400 font-medium">
          {languageLabel}
        </span>
        <span className="text-xs text-slate-500">
          {lines.length} line{lines.length !== 1 ? "s" : ""}
        </span>
      </div>

      {/* Editor area */}
      <div
        className="flex overflow-auto"
        style={{ height: `calc(${height} - 32px)` }}
      >
        {/* Line numbers */}
        {showLineNumbers && (
          <div className="flex-shrink-0 bg-slate-900/50 text-slate-500 text-right pr-3 pl-2 py-3 font-mono text-sm select-none border-r border-slate-800">
            {lines.map((_, i) => (
              <div
                key={i}
                className={cn(
                  "leading-5",
                  onLineClick && "cursor-pointer hover:text-slate-300",
                  highlightedLines?.includes(i) &&
                    "bg-yellow-400/20 text-yellow-300",
                )}
                onClick={() => onLineClick?.(i)}
              >
                {i + 1}
              </div>
            ))}
          </div>
        )}

        {/* Code content */}
        {readOnly ? (
          <pre className="flex-1 p-3 font-mono text-sm text-slate-200 overflow-x-auto whitespace-pre leading-5">
            {lines.map((line, i) => (
              <div
                key={i}
                className={cn(
                  "hover:bg-slate-800/30 transition-colors",
                  highlightedLines?.includes(i) &&
                    "bg-yellow-400/10 border-l-2 border-yellow-400",
                )}
                onClick={() => onLineClick?.(i)}
                style={onLineClick ? { cursor: "pointer" } : undefined}
              >
                <CodeLine line={line} language={language} />
              </div>
            ))}
          </pre>
        ) : (
          <textarea
            className="flex-1 p-3 font-mono text-sm bg-transparent text-slate-200 resize-none focus:outline-none focus:ring-1 focus:ring-blue-500/50 leading-5"
            value={value}
            onChange={(e) => onChange?.(e.target.value)}
            spellCheck={false}
            style={{ minHeight: "100%" }}
          />
        )}
      </div>
    </div>
  );
}

/**
 * Renders a single line with basic syntax coloring for ASP.
 */
function CodeLine({ line, language }: { line: string; language: string }) {
  if (language !== "asp" && language !== "hll") {
    return <span>{line || "\u00A0"}</span>;
  }

  // Empty line
  if (!line.trim()) {
    return <span>{"\u00A0"}</span>;
  }

  // Comment line
  if (line.trim().startsWith("%")) {
    return <span className="text-slate-500 italic">{line}</span>;
  }

  // Directive line
  if (line.trim().startsWith("#")) {
    return <span className="text-purple-400">{line}</span>;
  }

  // Basic ASP syntax coloring
  const tokens: ReactElement[] = [];
  const remaining = line;
  let key = 0;

  // Highlight predicates (word followed by parenthesis)
  // Highlight :- and .
  // Highlight strings in quotes

  const regex =
    /([a-z_][a-z0-9_]*)\s*\(|:-|\.(?:\s*$)|"[^"]*"|'[^']*'|\bnot\b/gi;

  let lastIndex = 0;
  let match;

  const tempRegex = new RegExp(regex);
  while ((match = tempRegex.exec(remaining)) !== null) {
    // Text before match
    if (match.index > lastIndex) {
      tokens.push(
        <span key={key++}>{remaining.substring(lastIndex, match.index)}</span>,
      );
    }

    const matched = match[0];

    if (matched === ":-") {
      tokens.push(
        <span key={key++} className="text-yellow-400 font-bold">
          {matched}
        </span>,
      );
    } else if (matched === "." || matched.match(/^\.\s*$/)) {
      tokens.push(
        <span key={key++} className="text-yellow-400">
          {matched}
        </span>,
      );
    } else if (matched.toLowerCase() === "not") {
      tokens.push(
        <span key={key++} className="text-red-400 font-bold">
          {matched}
        </span>,
      );
    } else if (matched.startsWith('"') || matched.startsWith("'")) {
      tokens.push(
        <span key={key++} className="text-green-400">
          {matched}
        </span>,
      );
    } else if (match[1]) {
      // Predicate name
      tokens.push(
        <span key={key++} className="text-blue-400">
          {match[1]}
        </span>,
      );
      tokens.push(<span key={key++}>(</span>);
    }

    lastIndex = match.index + matched.length;
  }

  // Remaining text
  if (lastIndex < remaining.length) {
    tokens.push(<span key={key++}>{remaining.substring(lastIndex)}</span>);
  }

  return <>{tokens.length > 0 ? tokens : line}</>;
}

export default CodeEditor;
