import Editor, { type OnMount } from "@monaco-editor/react";
import { useCallback, useRef } from "react";
import type { editor } from "monaco-editor";
import { useSettingsStore } from "@/stores/settingsStore";

interface MonacoEditorProps {
  value: string;
  onChange: (value: string) => void;
  filename?: string;
  readOnly?: boolean;
}

// Detect language from filename
function getLanguage(filename?: string): string {
  if (!filename) return "plaintext";
  if (filename.endsWith(".hll")) return "hll";
  if (filename.endsWith(".lp") || filename.endsWith(".asp")) return "clingo";
  if (filename.endsWith(".yaml") || filename.endsWith(".yml")) return "yaml";
  if (filename.endsWith(".json")) return "json";
  if (filename.endsWith(".md")) return "markdown";
  if (filename.endsWith(".py")) return "python";
  return "plaintext";
}

export function MonacoEditor({
  value,
  onChange,
  filename,
  readOnly = false,
}: MonacoEditorProps) {
  const editorRef = useRef<editor.IStandaloneCodeEditor | null>(null);
  const settings = useSettingsStore((s) => s.editor);

  const handleMount: OnMount = useCallback((editor, monaco) => {
    editorRef.current = editor;

    // Register Clingo/ASP language if not exists
    if (
      !monaco.languages
        .getLanguages()
        .some((l: { id: string }) => l.id === "clingo")
    ) {
      monaco.languages.register({ id: "clingo" });
      monaco.languages.setMonarchTokensProvider("clingo", {
        tokenizer: {
          root: [
            [/%.*$/, "comment"],
            [/#[a-z]+/, "keyword"],
            [/:-|:~|\.|,|;|\|/, "delimiter"],
            [/not\b/, "keyword"],
            [/[A-Z][a-zA-Z0-9_]*/, "variable"],
            [/[a-z][a-zA-Z0-9_]*/, "identifier"],
            [/\d+/, "number"],
            [/"[^"]*"/, "string"],
          ],
        },
      });
    }

    // Register HLL (Halachic Logic Language) — superset of Clingo with @directives
    if (
      !monaco.languages
        .getLanguages()
        .some((l: { id: string }) => l.id === "hll")
    ) {
      monaco.languages.register({
        id: "hll",
        extensions: [".hll"],
        aliases: ["HLL", "hll"],
      });
      monaco.languages.setMonarchTokensProvider("hll", {
        directives: [
          "@sort",
          "@subsort",
          "@declare",
          "@enum",
          "@world_def",
          "@endorses",
          "@interprets",
          "@interpretation",
          "@show",
          "@encoding_note",
          "@constraint",
          "@world",
          "@rule",
          "@makor",
          "@madrega",
        ],
        tokenizer: {
          root: [
            [/%.*$/, "comment"],
            // @directive keywords — matched before general identifiers
            [
              /@[a-z_]+/,
              {
                cases: {
                  "@directives": "annotation",
                  "@default": "tag",
                },
              },
            ],
            [/#[a-z]+/, "keyword"],
            [/:-|:~|\.|,|;|\|/, "delimiter"],
            [/not\b/, "keyword"],
            [/\[/, "delimiter.square"],
            [/\]/, "delimiter.square"],
            [/[A-Z][a-zA-Z0-9_]*/, "variable"],
            [/[a-z][a-zA-Z0-9_]*/, "identifier"],
            [/\d+/, "number"],
            [/"[^"]*"/, "string"],
          ],
        },
      });

      // Custom theme rules so @directives stand out (purple/magenta, like Python decorators)
      monaco.editor.defineTheme("vs-dark-hll", {
        base: "vs-dark",
        inherit: true,
        rules: [
          { token: "annotation", foreground: "C586C0", fontStyle: "bold" },
          { token: "tag", foreground: "C586C0" },
          { token: "variable", foreground: "9CDCFE" },
          { token: "identifier", foreground: "DCDCAA" },
          { token: "keyword", foreground: "569CD6", fontStyle: "bold" },
          { token: "delimiter", foreground: "D4D4D4" },
          { token: "delimiter.square", foreground: "FFD700" },
          { token: "comment", foreground: "6A9955", fontStyle: "italic" },
          { token: "string", foreground: "CE9178" },
          { token: "number", foreground: "B5CEA8" },
        ],
        colors: {},
      });
    }
  }, []);

  const language = getLanguage(filename);
  const theme = language === "hll" ? "vs-dark-hll" : "vs-dark";

  return (
    <Editor
      height="100%"
      language={language}
      value={value}
      onChange={(val) => onChange(val ?? "")}
      onMount={handleMount}
      theme={theme}
      options={{
        readOnly,
        minimap: { enabled: settings.minimap },
        fontSize: settings.fontSize,
        fontFamily: "JetBrains Mono, Menlo, Monaco, monospace",
        lineNumbers: settings.lineNumbers ? "on" : "off",
        scrollBeyondLastLine: false,
        automaticLayout: true,
        tabSize: settings.tabSize,
        wordWrap: settings.wordWrap ? "on" : "off",
      }}
    />
  );
}
