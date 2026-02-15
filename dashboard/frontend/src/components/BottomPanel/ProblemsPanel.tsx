// dashboard/frontend/src/components/BottomPanel/ProblemsPanel.tsx
import { useOutputStore, type Problem } from "@/stores/outputStore";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Button } from "@/components/ui/button";
import {
  Trash2,
  AlertCircle,
  AlertTriangle,
  Info,
  FileCode,
} from "lucide-react";

function SeverityIcon({ severity }: { severity: Problem["severity"] }) {
  switch (severity) {
    case "error":
      return <AlertCircle className="size-4 text-red-500" />;
    case "warning":
      return <AlertTriangle className="size-4 text-yellow-500" />;
    default:
      return <Info className="size-4 text-blue-500" />;
  }
}

export function ProblemsPanel() {
  const { problems, clearProblems } = useOutputStore();

  const errorCount = problems.filter((p) => p.severity === "error").length;
  const warningCount = problems.filter((p) => p.severity === "warning").length;

  return (
    <div className="h-full flex flex-col">
      <div className="flex items-center justify-between px-3 py-1 border-b">
        <div className="flex items-center gap-3 text-xs">
          <span className="flex items-center gap-1">
            <AlertCircle className="size-3.5 text-red-500" />
            {errorCount}
          </span>
          <span className="flex items-center gap-1">
            <AlertTriangle className="size-3.5 text-yellow-500" />
            {warningCount}
          </span>
        </div>
        <Button
          variant="ghost"
          size="icon"
          className="size-6"
          onClick={clearProblems}
          title="Clear problems"
        >
          <Trash2 className="size-3.5" />
        </Button>
      </div>
      <ScrollArea className="flex-1">
        <div className="divide-y">
          {problems.length === 0 ? (
            <p className="text-muted-foreground text-center py-4 text-xs">
              No problems detected.
            </p>
          ) : (
            problems.map((problem) => (
              <button
                key={problem.id}
                className="w-full flex items-start gap-2 px-3 py-2 text-left hover:bg-muted/50 text-xs"
              >
                <SeverityIcon severity={problem.severity} />
                <div className="flex-1 min-w-0">
                  <p className="truncate">{problem.message}</p>
                  {problem.file && (
                    <p className="text-muted-foreground flex items-center gap-1 mt-0.5">
                      <FileCode className="size-3" />
                      {problem.file}
                      {problem.line && `:${problem.line}`}
                      {problem.column && `:${problem.column}`}
                    </p>
                  )}
                </div>
              </button>
            ))
          )}
        </div>
      </ScrollArea>
    </div>
  );
}
