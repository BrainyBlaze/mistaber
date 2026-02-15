/**
 * SessionView - Empty state view for sessions.
 *
 * Shown when the Sessions panel is active but no session is selected.
 * Prompts the user to select a session from the sidebar.
 */

import { FileText, ArrowLeft } from "lucide-react";

export function SessionView() {
  return (
    <div className="h-full flex flex-col">
      {/* Header */}
      <div className="p-4 border-b">
        <h2 className="text-lg font-semibold">Encoding Sessions</h2>
        <p className="text-sm text-muted-foreground">
          Track encoding workflow from corpus prep to commit
        </p>
      </div>

      {/* Empty state */}
      <div className="flex-1 flex items-center justify-center">
        <div className="text-center space-y-4 max-w-sm">
          <FileText className="size-16 mx-auto text-muted-foreground/50" />
          <div>
            <h3 className="font-medium mb-1">No session selected</h3>
            <p className="text-sm text-muted-foreground">
              Select a session from the sidebar to view its details, or create a
              new session to start encoding.
            </p>
          </div>
          <div className="flex items-center justify-center gap-2 text-sm text-muted-foreground">
            <ArrowLeft className="size-4" />
            <span>Select from sidebar</span>
          </div>
        </div>
      </div>
    </div>
  );
}
