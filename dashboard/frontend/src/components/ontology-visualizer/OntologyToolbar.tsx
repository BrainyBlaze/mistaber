import { Button } from "@/components/ui/button";
import {
  Tooltip,
  TooltipTrigger,
  TooltipContent,
} from "@/components/ui/tooltip";
import { Maximize2, RotateCcw, Download } from "lucide-react";

interface OntologyToolbarProps {
  onFitView: () => void;
  onResetLayout: () => void;
  onExportSvg: () => void;
}

export function OntologyToolbar({
  onFitView,
  onResetLayout,
  onExportSvg,
}: OntologyToolbarProps) {
  const buttons = [
    { icon: Maximize2, label: "Fit to view", onClick: onFitView },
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
