import { useState, useCallback, useEffect } from "react";
import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

interface ResizableFooterProps {
  children: ReactNode;
  defaultHeight?: number;
  minHeight?: number;
  maxHeight?: number;
  onHeightChange?: (height: number) => void;
  className?: string;
}

export function ResizableFooter({
  children,
  defaultHeight = 300,
  minHeight = 150,
  maxHeight = 600,
  onHeightChange,
  className,
}: ResizableFooterProps) {
  const [height, setHeight] = useState(defaultHeight);
  const [isDragging, setIsDragging] = useState(false);
  const [startY, setStartY] = useState(0);
  const [startHeight, setStartHeight] = useState(0);

  const handleMouseDown = useCallback(
    (e: React.MouseEvent) => {
      setIsDragging(true);
      setStartY(e.clientY);
      setStartHeight(height);
      e.preventDefault();
    },
    [height],
  );

  useEffect(() => {
    if (!isDragging) return;

    const handleMouseMove = (e: MouseEvent) => {
      const delta = startY - e.clientY;
      const newHeight = Math.min(
        maxHeight,
        Math.max(minHeight, startHeight + delta),
      );
      setHeight(newHeight);
      onHeightChange?.(newHeight);
    };

    const handleMouseUp = () => {
      setIsDragging(false);
    };

    document.addEventListener("mousemove", handleMouseMove);
    document.addEventListener("mouseup", handleMouseUp);

    return () => {
      document.removeEventListener("mousemove", handleMouseMove);
      document.removeEventListener("mouseup", handleMouseUp);
    };
  }, [isDragging, startY, startHeight, minHeight, maxHeight, onHeightChange]);

  return (
    <div
      className={cn("relative border-t border-border", className)}
      style={{ height }}
    >
      <div
        data-testid="resize-handle"
        className={cn(
          "absolute top-0 left-0 right-0 h-1 cursor-ns-resize",
          "hover:bg-primary/20 transition-colors",
          isDragging && "bg-primary/30",
        )}
        onMouseDown={handleMouseDown}
      />
      <div className="h-full overflow-hidden pt-1">{children}</div>
    </div>
  );
}
