/**
 * Session View - Validation session management and history.
 *
 * Per design doc:
 * - Track validation session with activity log
 * - Resume interrupted sessions
 * - Session history with status tracking
 */

import { useState } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ScrollArea } from "@/components/ui/scroll-area";
import { Progress } from "@/components/ui/progress";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { toast } from "sonner";
import { FileCheck, Play, Download, Copy } from "lucide-react";
import { ViewContextMenu } from "@/components/ViewContextMenu";
import type { ContextAction } from "@/components/ViewContextMenu";
import { EmptyState } from "@/components/EmptyState";
import { ListSkeleton } from "@/components/skeletons/ListSkeleton";
import { CardSkeleton } from "@/components/skeletons/CardSkeleton";
import {
  useSessions,
  useSession,
  useArtifacts,
  useCreateSessionMutation,
} from "@/hooks/useEngine";
import { useDashboardStore } from "@/stores/dashboardStore";
import { downloadJson, downloadFromApi } from "@/lib/download";
import { exportSessionPDF } from "@/lib/pdf-export";
import { exportAsYAML } from "@/lib/yaml-export";

type StatusFilter = "all" | "in_progress" | "approved" | "rejected";

export function SessionView() {
  const { currentReference, setCurrentReference } = useDashboardStore();
  const [statusFilter, setStatusFilter] = useState<StatusFilter>("all");
  const [selectedSessionId, setSelectedSessionId] = useState<string | null>(
    null,
  );

  const { data: sessions, isLoading: sessionsLoading } = useSessions();
  const { data: selectedSession, isLoading: sessionLoading } =
    useSession(selectedSessionId);
  useArtifacts();
  const createSession = useCreateSessionMutation();

  // Filter sessions
  const filteredSessions = (sessions ?? []).filter((s) => {
    if (statusFilter !== "all" && s.status !== statusFilter) return false;
    return true;
  });

  // Sort by most recent
  const sortedSessions = [...filteredSessions].sort(
    (a, b) =>
      new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime(),
  );

  const handleCreateSession = () => {
    if (currentReference) {
      createSession.mutate(currentReference, {
        onSuccess: (session) => {
          setSelectedSessionId(session.id);
          toast.success(`Session created for ${currentReference}`);
        },
        onError: (error) => {
          toast.error("Failed to create session", {
            description: error.message,
          });
        },
      });
    }
  };

  const handleResumeSession = (sessionId: string, reference: string) => {
    setSelectedSessionId(sessionId);
    setCurrentReference(reference);
    toast.info(`Resumed session for ${reference}`);
  };

  const handleExportJson = () => {
    if (!selectedSession) return;
    const exportData = {
      export_type: "session",
      export_version: "1.0",
      exported_at: new Date().toISOString(),
      session: selectedSession,
      progress: {
        total: selectedSession.checklist.length,
        signed: selectedSession.checklist.filter((item) => item.signed).length,
        percent: getChecklistProgress(selectedSession.checklist),
      },
    };
    const ref = selectedSession.reference
      .replace(/\s+/g, "_")
      .replace(/:/g, "-");
    const shortId = selectedSession.id.slice(0, 8);
    downloadJson(exportData, `session_${ref}_${shortId}.json`);
  };

  const handleExportZip = async () => {
    if (!selectedSession) return;
    const ref = selectedSession.reference
      .replace(/\s+/g, "_")
      .replace(/:/g, "-");
    const shortId = selectedSession.id.slice(0, 8);
    try {
      await downloadFromApi(
        `/export/session/${selectedSession.id}/zip`,
        `session_${ref}_${shortId}.zip`,
      );
    } catch (err) {
      // Log error; user sees no download if it fails
      console.error("ZIP export failed:", err);
    }
  };

  const getStatusBadge = (status: string) => {
    switch (status) {
      case "approved":
        return <Badge className="bg-status-success text-white">Approved</Badge>;
      case "rejected":
        return <Badge className="bg-status-error text-white">Rejected</Badge>;
      case "in_progress":
        return <Badge className="bg-status-info text-white">In Progress</Badge>;
      default:
        return <Badge variant="secondary">{status}</Badge>;
    }
  };

  const formatDate = (dateStr: string) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const getChecklistProgress = (
    checklist: Array<{ signed: boolean }> | undefined,
  ) => {
    if (!checklist || checklist.length === 0) return 0;
    const signed = checklist.filter((item) => item.signed).length;
    return Math.round((signed / checklist.length) * 100);
  };

  return (
    <div className="flex gap-4 h-full">
      {/* Left: Session List */}
      <Card className="w-96 flex-shrink-0 flex flex-col">
        <CardHeader className="pb-2">
          <div className="flex items-center justify-between">
            <CardTitle className="text-lg">Sessions</CardTitle>
            <Button
              size="sm"
              onClick={handleCreateSession}
              disabled={!currentReference || createSession.isPending}
            >
              {createSession.isPending ? "Creating..." : "New Session"}
            </Button>
          </div>
          <div className="flex gap-2 mt-2">
            <Select
              value={statusFilter}
              onValueChange={(v) => setStatusFilter(v as StatusFilter)}
            >
              <SelectTrigger className="w-36">
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="all">All Status</SelectItem>
                <SelectItem value="in_progress">In Progress</SelectItem>
                <SelectItem value="approved">Approved</SelectItem>
                <SelectItem value="rejected">Rejected</SelectItem>
              </SelectContent>
            </Select>
            <div className="text-xs text-muted-foreground self-center ml-auto">
              {sortedSessions.length} session
              {sortedSessions.length !== 1 ? "s" : ""}
            </div>
          </div>
        </CardHeader>
        <CardContent className="flex-1 overflow-hidden p-0">
          <ScrollArea className="h-full px-4 pb-4">
            {sessionsLoading ? (
              <ListSkeleton rows={4} showBadge />
            ) : sortedSessions.length > 0 ? (
              <div className="space-y-2">
                {sortedSessions.map((session) => {
                  const progress = getChecklistProgress(session.checklist);
                  const isSelected = selectedSessionId === session.id;
                  const sessionActions: ContextAction[] = [
                    {
                      label: "Resume Session",
                      icon: Play,
                      onClick: () =>
                        handleResumeSession(session.id, session.reference),
                      disabled: session.status !== "in_progress",
                    },
                    {
                      label: "Export JSON",
                      icon: Download,
                      onClick: () => {
                        const exportData = {
                          export_type: "session",
                          export_version: "1.0",
                          exported_at: new Date().toISOString(),
                          session,
                        };
                        const ref = session.reference
                          .replace(/\s+/g, "_")
                          .replace(/:/g, "-");
                        const shortId = session.id.slice(0, 8);
                        downloadJson(
                          exportData,
                          `session_${ref}_${shortId}.json`,
                        );
                      },
                    },
                    {
                      label: "Copy Session ID",
                      icon: Copy,
                      onClick: () => navigator.clipboard.writeText(session.id),
                      separator: true,
                    },
                  ];
                  return (
                    <ViewContextMenu key={session.id} actions={sessionActions}>
                      <button
                        className={`w-full text-left p-3 rounded-lg border transition-colors ${
                          isSelected
                            ? "ring-2 ring-primary border-primary"
                            : "hover:bg-muted/50"
                        }`}
                        onClick={() => setSelectedSessionId(session.id)}
                      >
                        <div className="flex items-center justify-between mb-1">
                          <span className="font-medium text-sm">
                            {session.reference}
                          </span>
                          {getStatusBadge(session.status)}
                        </div>
                        <Progress value={progress} className="h-1.5 mb-1" />
                        <div className="flex items-center justify-between text-xs text-muted-foreground">
                          <span>{progress}% complete</span>
                          <span>{formatDate(session.updated_at)}</span>
                        </div>
                      </button>
                    </ViewContextMenu>
                  );
                })}
              </div>
            ) : (
              <EmptyState
                icon={FileCheck}
                title="No sessions found"
                description="Create a new session to begin validation."
                hint="Click 'New Session' to begin validation"
              />
            )}
          </ScrollArea>
        </CardContent>
      </Card>

      {/* Right: Session Detail */}
      <div className="flex-1 flex flex-col gap-4 min-w-0">
        {selectedSessionId && selectedSession ? (
          <>
            {/* Session header */}
            <Card className="shadow-none bg-muted/30 border-transparent">
              <CardContent className="py-4">
                <div className="flex items-center justify-between mb-3">
                  <div>
                    <h2 className="text-xl font-bold">
                      {selectedSession.reference}
                    </h2>
                    <p className="text-sm text-muted-foreground">
                      Session {selectedSession.id.slice(0, 8)}... · Created{" "}
                      {formatDate(selectedSession.created_at)}
                    </p>
                  </div>
                  <div className="flex items-center gap-3">
                    {getStatusBadge(selectedSession.status)}
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={handleExportJson}
                    >
                      Export JSON
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={handleExportZip}
                    >
                      Export ZIP
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        if (!selectedSession) return;
                        exportSessionPDF({
                          id: selectedSession.id,
                          reference: selectedSession.reference,
                          status: selectedSession.status,
                          created_at: selectedSession.created_at,
                          checklist: selectedSession.checklist,
                          notes: selectedSession.notes ?? null,
                        });
                      }}
                    >
                      Export PDF
                    </Button>
                    <Button
                      variant="outline"
                      size="sm"
                      onClick={() => {
                        if (!selectedSession) return;
                        exportAsYAML(
                          {
                            export_type: "session",
                            export_version: "1.0",
                            exported_at: new Date().toISOString(),
                            session: selectedSession,
                          },
                          `session-${selectedSession.reference.replace(/[^a-zA-Z0-9]/g, "-")}.yaml`,
                        );
                      }}
                    >
                      Export YAML
                    </Button>
                    {selectedSession.status === "in_progress" && (
                      <Button
                        size="sm"
                        onClick={() =>
                          handleResumeSession(
                            selectedSession.id,
                            selectedSession.reference,
                          )
                        }
                      >
                        Resume in Checklist
                      </Button>
                    )}
                  </div>
                </div>

                {/* Progress bar */}
                <div className="mb-2">
                  <div className="flex justify-between text-sm mb-1">
                    <span className="text-muted-foreground">
                      Checklist Progress
                    </span>
                    <span className="font-medium">
                      {getChecklistProgress(selectedSession.checklist)}%
                    </span>
                  </div>
                  <Progress
                    value={getChecklistProgress(selectedSession.checklist)}
                    className="h-2"
                  />
                </div>
              </CardContent>
            </Card>

            {/* Checklist detail */}
            <Card className="flex-1">
              <CardHeader className="pb-2">
                <CardTitle className="text-sm font-semibold">
                  Checklist Items
                </CardTitle>
              </CardHeader>
              <CardContent className="p-0">
                <ScrollArea className="h-[calc(100%-3rem)]">
                  <div className="px-4 pb-4 space-y-1">
                    {sessionLoading ? (
                      <CardSkeleton count={3} lines={3} />
                    ) : selectedSession.checklist.length > 0 ? (
                      selectedSession.checklist.map((item) => (
                        <div
                          key={item.id}
                          className={`flex items-start gap-3 p-3 rounded-lg border ${
                            item.signed
                              ? "bg-status-success-soft border-status-success-muted"
                              : "bg-background"
                          }`}
                        >
                          <div
                            className={`w-5 h-5 rounded-full flex-shrink-0 mt-0.5 flex items-center justify-center text-xs ${
                              item.signed
                                ? "bg-status-success text-white"
                                : "border-2 border-muted-foreground/30"
                            }`}
                          >
                            {item.signed ? "✓" : ""}
                          </div>
                          <div className="flex-1 min-w-0">
                            <div className="flex items-center gap-2">
                              <span className="font-medium text-sm">
                                {item.id}: {item.label}
                              </span>
                              <Badge variant="outline" className="text-[10px]">
                                {item.category}
                              </Badge>
                            </div>
                            <p className="text-xs text-muted-foreground mt-0.5">
                              {item.description}
                            </p>
                            {item.evidence && (
                              <p className="text-xs mt-1 p-2 bg-muted rounded">
                                Evidence: {item.evidence}
                              </p>
                            )}
                            {item.signed_at && (
                              <p className="text-xs text-muted-foreground mt-1">
                                Signed: {formatDate(item.signed_at)}
                              </p>
                            )}
                          </div>
                        </div>
                      ))
                    ) : (
                      <EmptyState
                        icon={FileCheck}
                        title="No checklist items"
                        description="This session does not have any checklist items."
                      />
                    )}
                  </div>
                </ScrollArea>
              </CardContent>
            </Card>

            {/* Session notes */}
            {selectedSession.notes && (
              <Card>
                <CardHeader className="pb-2">
                  <CardTitle className="text-sm font-semibold">
                    {selectedSession.status === "approved"
                      ? "Approval Notes"
                      : selectedSession.status === "rejected"
                        ? "Rejection Notes"
                        : "Notes"}
                  </CardTitle>
                </CardHeader>
                <CardContent>
                  <p className="text-sm">{selectedSession.notes}</p>
                </CardContent>
              </Card>
            )}
          </>
        ) : (
          <div className="flex-1 flex items-center justify-center">
            <EmptyState
              icon={FileCheck}
              title="Select a session"
              description="Choose a session from the list or create a new one for the current reference."
            />
          </div>
        )}
      </div>
    </div>
  );
}

export default SessionView;
