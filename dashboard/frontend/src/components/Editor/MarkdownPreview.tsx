/**
 * Rendered markdown preview for .md files.
 *
 * Supports GFM (tables, checkboxes, strikethrough), syntax highlighting,
 * and Mermaid diagram rendering.
 */

import { useEffect, useRef, useCallback } from "react";
import Markdown from "react-markdown";
import remarkGfm from "remark-gfm";
import rehypeHighlight from "rehype-highlight";
import DOMPurify from "dompurify";

interface MarkdownPreviewProps {
  content: string;
}

/**
 * Renders mermaid code blocks as SVG diagrams.
 * Uses a ref callback to run mermaid.render after mount.
 */
function MermaidBlock({ code }: { code: string }) {
  const containerRef = useRef<HTMLDivElement>(null);

  const render = useCallback(async () => {
    if (!containerRef.current) return;
    try {
      const mermaid = (await import("mermaid")).default;
      mermaid.initialize({ startOnLoad: false, theme: "dark" });
      const id = `mermaid-${Math.random().toString(36).slice(2, 9)}`;
      const { svg } = await mermaid.render(id, code);
      if (containerRef.current) {
        const cleanSvg = DOMPurify.sanitize(svg, {
          USE_PROFILES: { svg: true, svgFilters: true },
          ADD_TAGS: ["foreignObject"],
        });
        containerRef.current.innerHTML = cleanSvg;
      }
    } catch {
      if (containerRef.current) {
        containerRef.current.textContent = code;
      }
    }
  }, [code]);

  useEffect(() => {
    render();
  }, [render]);

  return <div ref={containerRef} className="mermaid-diagram" />;
}

export function MarkdownPreview({ content }: MarkdownPreviewProps) {
  return (
    <div className="h-full overflow-auto p-6 markdown-preview">
      <Markdown
        remarkPlugins={[remarkGfm]}
        rehypePlugins={[rehypeHighlight]}
        components={{
          code({ className, children, ...props }) {
            const match = /language-mermaid/.exec(className || "");
            if (match) {
              return <MermaidBlock code={String(children).trim()} />;
            }
            // Inline code vs block code
            const isBlock = className?.startsWith("language-");
            if (isBlock) {
              return (
                <code className={className} {...props}>
                  {children}
                </code>
              );
            }
            return <code {...props}>{children}</code>;
          },
          input({ type, checked, ...props }) {
            if (type === "checkbox") {
              return (
                <input type="checkbox" checked={checked} readOnly {...props} />
              );
            }
            return <input type={type} {...props} />;
          },
        }}
      >
        {content}
      </Markdown>
    </div>
  );
}
