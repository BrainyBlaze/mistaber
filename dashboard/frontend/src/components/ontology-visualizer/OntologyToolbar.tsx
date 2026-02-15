import { Button } from "@/components/ui/button";
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip";
import { Maximize2, ZoomIn, ZoomOut, RotateCcw, Download } from "lucide-react";

interface OntologyToolbarProps {
  onFitView: () => void;
  onResetLayout: () => void;
  onZoomIn: () => void;
  onZoomOut: () => void;
  onExportSvg: () => void;
}

export function OntologyToolbar({
  onFitView,
  onResetLayout,
  onZoomIn,
  onZoomOut,
  onExportSvg,
}: OntologyToolbarProps) {
  const buttons = [
    { icon: Maximize2, label: "Fit to view", onClick: onFitView },
    { icon: ZoomIn, label: "Zoom in", onClick: onZoomIn },
    { icon: ZoomOut, label: "Zoom out", onClick: onZoomOut },
    { icon: RotateCcw, label: "Reset layout", onClick: onResetLayout },
    { icon: Download, label: "Export SVG", onClick: onExportSvg },
  ];

  return (
    <div className="flex items-center gap-1 p-1 bg-muted/50 rounded-md border">
      {buttons.map(({ icon: Icon, label, onClick }) => (
        <Tooltip key={label}>
          <TooltipTrigger asChild>
            <Button
              variant="ghost"
              size="icon-xs"
              onClick={onClick}
              aria-label={label}
            >
              <Icon className="size-3.5" />
            </Button>
          </TooltipTrigger>
          <TooltipContent side="bottom">{label}</TooltipContent>
        </Tooltip>
      ))}
    </div>
  );
}
