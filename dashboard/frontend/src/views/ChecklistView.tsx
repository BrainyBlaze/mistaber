/**
 * Checklist View - Structured validation with sign-off tracking.
 *
 * Provides:
 * - Progress dashboard (overall %, category breakdown)
 * - Collapsible category sections (Halachic, Technical, Testing, Quality)
 * - Sign-off checkboxes with evidence fields
 * - Timestamps for when items were signed
 * - Final approval gate
 */

import { useState, useMemo, useCallback } from "react";
import { useQueryClient } from "@tanstack/react-query";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Checkbox } from "@/components/ui/checkbox";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Progress } from "@/components/ui/progress";
import { ScrollArea } from "@/components/ui/scroll-area";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { toast } from "sonner";
import { ClipboardCheck } from "lucide-react";
import { EmptyState } from "@/components/EmptyState";
import { CardSkeleton } from "@/components/skeletons/CardSkeleton";
import {
  useSessions,
  useSession,
  useCreateSessionMutation,
  useUpdateChecklistMutation,
  useApproveSessionMutation,
  useRejectSessionMutation,
  useArtifacts,
} from "@/hooks/useEngine";
import { useDashboardStore } from "@/stores/dashboardStore";
import type { ChecklistItem } from "@/lib/api";

// Category configuration with icons and colors
const CATEGORIES = {
  halachic: {
    label: "Halachic Accuracy",
    icon: "📜",
    color: "blue",
    description: "Verify ruling matches source text",
  },
  technical: {
    label: "Technical Accuracy",
    icon: "⚙️",
    color: "purple",
    description: "Verify encoding is correct",
  },
  testing: {
    label: "Testing",
    icon: "🧪",
    color: "green",
    description: "Verify tests pass",
  },
  quality: {
    label: "Quality",
    icon: "✨",
    color: "amber",
    description: "Verify documentation and regressions",
  },
};

export function ChecklistView() {
  const queryClient = useQueryClient();
  const { currentReference, setCurrentReference } = useDashboardStore();

  // State
  const [selectedSessionId, setSelectedSessionId] = useState<string | null>(
    null,
  );
  const [expandedCategories, setExpandedCategories] = useState<Set<string>>(
    new Set(Object.keys(CATEGORIES)),
  );
  const [editingEvidence, setEditingEvidence] = useState<string | null>(null);
  const [evidenceText, setEvidenceText] = useState("");
  const [approvalDialog, setApprovalDialog] = useState<
    "approve" | "reject" | null
  >(null);
  const [approvalNotes, setApprovalNotes] = useState("");

  // Data fetching
  const { data: artifacts } = useArtifacts();
  const { data: sessions } = useSessions(currentReference || undefined);
  const { data: currentSession, isLoading: sessionLoading } =
    useSession(selectedSessionId);

  // Mutations
  const createSessionMutation = useCreateSessionMutation();
  const updateChecklistMutation = useUpdateChecklistMutation();
  const approveSessionMutation = useApproveSessionMutation();
  const rejectSessionMutation = useRejectSessionMutation();

  // Group checklist items by category
  const itemsByCategory = useMemo(() => {
    if (!currentSession?.checklist) return {};
    const grouped: Record<string, ChecklistItem[]> = {};
    for (const item of currentSession.checklist) {
      if (!grouped[item.category]) grouped[item.category] = [];
      grouped[item.category].push(item);
    }
    return grouped;
  }, [currentSession]);

  // Calculate progress
  const progress = useMemo(() => {
    if (!currentSession?.checklist) return null;
    const total = currentSession.checklist.length;
    const signed = currentSession.checklist.filter((i) => i.signed).length;
    return {
      total,
      signed,
      percent: total > 0 ? Math.round((signed / total) * 100) : 0,
    };
  }, [currentSession]);

  // Calculate progress by category
  const categoryProgress = useMemo(() => {
    const result: Record<string, { total: number; signed: number }> = {};
    for (const [cat, items] of Object.entries(itemsByCategory)) {
      const total = items.length;
      const signed = items.filter((i) => i.signed).length;
      result[cat] = { total, signed };
    }
    return result;
  }, [itemsByCategory]);

  // Toggle category expansion
  const toggleCategory = (cat: string) => {
    setExpandedCategories((prev) => {
      const next = new Set(prev);
      if (next.has(cat)) {
        next.delete(cat);
      } else {
        next.add(cat);
      }
      return next;
    });
  };

  // Create new session
  const handleCreateSession = () => {
    if (!currentReference) return;
    createSessionMutation.mutate(currentReference, {
      onSuccess: (session) => {
        setSelectedSessionId(session.id);
        queryClient.invalidateQueries({ queryKey: ["sessions"] });
        toast.success(`Session created for ${currentReference}`);
      },
      onError: (error) => {
        toast.error("Failed to create session", { description: error.message });
      },
    });
  };

  // Update checklist item
  const handleUpdateItem = useCallback(
    (itemId: string, signed: boolean, evidence?: string) => {
      if (!selectedSessionId) return;
      updateChecklistMutation.mutate(
        { sessionId: selectedSessionId, itemId, signed, evidence },
        {
          onSuccess: () => {
            queryClient.invalidateQueries({
              queryKey: ["session", selectedSessionId],
            });
            toast.success("Checklist updated");
          },
          onError: (error) => {
            toast.error("Failed to update checklist", {
              description: error.message,
            });
          },
        },
      );
    },
    [selectedSessionId, updateChecklistMutation, queryClient],
  );

  // Save evidence
  const handleSaveEvidence = (itemId: string) => {
    handleUpdateItem(itemId, true, evidenceText);
    setEditingEvidence(null);
    setEvidenceText("");
  };

  // Approve session
  const handleApprove = () => {
    if (!selectedSessionId) return;
    approveSessionMutation.mutate(
      { sessionId: selectedSessionId, notes: approvalNotes || undefined },
      {
        onSuccess: () => {
          setApprovalDialog(null);
          setApprovalNotes("");
          queryClient.invalidateQueries({
            queryKey: ["session", selectedSessionId],
          });
          queryClient.invalidateQueries({ queryKey: ["sessions"] });
          toast.success("Session approved");
        },
        onError: (error) => {
          toast.error("Failed to approve session", {
            description: error.message,
          });
        },
      },
    );
  };

  // Reject session
  const handleReject = () => {
    if (!selectedSessionId) return;
    rejectSessionMutation.mutate(
      { sessionId: selectedSessionId, notes: approvalNotes || undefined },
      {
        onSuccess: () => {
          setApprovalDialog(null);
          setApprovalNotes("");
          queryClient.invalidateQueries({
            queryKey: ["session", selectedSessionId],
          });
          queryClient.invalidateQueries({ queryKey: ["sessions"] });
          toast.success("Session rejected");
        },
        onError: (error) => {
          toast.error("Failed to reject session", {
            description: error.message,
          });
        },
      },
    );
  };

  const isPending =
    updateChecklistMutation.isPending ||
    approveSessionMutation.isPending ||
    rejectSessionMutation.isPending;

  return (
    <div className="flex gap-4 h-full min-h-0">
      {/* Left Panel - Session Selection & Progress */}
      <div className="w-80 flex-shrink-0 flex flex-col gap-4">
        {/* Reference & Session Selection */}
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-semibold">Session</CardTitle>
          </CardHeader>
          <CardContent className="space-y-4">
            {/* Reference selector */}
            <div>
              <Label className="text-xs text-muted-foreground">Reference</Label>
              <Select
                value={currentReference || ""}
                onValueChange={(v) => {
                  setCurrentReference(v);
                  setSelectedSessionId(null);
                }}
              >
                <SelectTrigger className="mt-1">
                  <SelectValue placeholder="Select reference" />
                </SelectTrigger>
                <SelectContent>
                  {artifacts?.map((ref) => (
                    <SelectItem key={ref.directory} value={ref.reference}>
                      {ref.reference}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
            </div>

            {/* Session selector */}
            {currentReference && (
              <div>
                <Label className="text-xs text-muted-foreground">
                  Validation Session
                </Label>
                <Select
                  value={selectedSessionId || ""}
                  onValueChange={setSelectedSessionId}
                >
                  <SelectTrigger className="mt-1">
                    <SelectValue placeholder="Select or create session" />
                  </SelectTrigger>
                  <SelectContent>
                    {sessions?.map((session) => (
                      <SelectItem key={session.id} value={session.id}>
                        <div className="flex items-center gap-2">
                          <Badge
                            variant={
                              session.status === "approved"
                                ? "default"
                                : session.status === "rejected"
                                  ? "destructive"
                                  : "outline"
                            }
                            className="text-xs"
                          >
                            {session.status}
                          </Badge>
                          <span className="text-xs text-muted-foreground">
                            {new Date(session.created_at).toLocaleDateString()}
                          </span>
                        </div>
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
                <Button
                  variant="outline"
                  size="sm"
                  className="w-full mt-2"
                  onClick={handleCreateSession}
                  disabled={createSessionMutation.isPending}
                >
                  {createSessionMutation.isPending
                    ? "Creating..."
                    : "+ New Session"}
                </Button>
              </div>
            )}
          </CardContent>
        </Card>

        {/* Progress Dashboard */}
        {progress && currentSession && (
          <Card className="shadow-none bg-muted/30 border-transparent">
            <CardHeader className="pb-2">
              <CardTitle className="text-sm font-semibold flex items-center justify-between">
                Progress
                <Badge
                  variant={
                    currentSession.status === "approved"
                      ? "default"
                      : currentSession.status === "rejected"
                        ? "destructive"
                        : "secondary"
                  }
                >
                  {currentSession.status}
                </Badge>
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              {/* Overall progress */}
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span>Overall</span>
                  <span className="font-medium">
                    {progress.signed}/{progress.total} ({progress.percent}%)
                  </span>
                </div>
                <Progress value={progress.percent} className="h-3" />
              </div>

              {/* Category breakdown */}
              <div className="space-y-3 pt-2 border-t">
                {Object.entries(CATEGORIES).map(([cat, config]) => {
                  const catProg = categoryProgress[cat];
                  if (!catProg) return null;
                  const percent =
                    catProg.total > 0
                      ? Math.round((catProg.signed / catProg.total) * 100)
                      : 0;
                  const isComplete = catProg.signed === catProg.total;

                  return (
                    <div key={cat}>
                      <div className="flex items-center justify-between text-sm">
                        <span className="flex items-center gap-1">
                          {config.icon} {config.label}
                        </span>
                        <span
                          className={
                            isComplete
                              ? "text-status-success font-medium"
                              : "text-muted-foreground"
                          }
                        >
                          {catProg.signed}/{catProg.total}
                          {isComplete && " ✓"}
                        </span>
                      </div>
                      <Progress value={percent} className="h-1.5 mt-1" />
                    </div>
                  );
                })}
              </div>

              {/* Approval buttons */}
              {currentSession.status === "in_progress" && (
                <div className="flex gap-2 pt-4 border-t">
                  <Button
                    variant="outline"
                    className="flex-1"
                    onClick={() => setApprovalDialog("reject")}
                  >
                    Reject
                  </Button>
                  <Button
                    className="flex-1"
                    onClick={() => setApprovalDialog("approve")}
                    disabled={progress.percent < 100}
                  >
                    {progress.percent < 100 ? "Complete All" : "Approve"}
                  </Button>
                </div>
              )}
            </CardContent>
          </Card>
        )}
      </div>

      {/* Right Panel - Checklist Items */}
      <Card className="flex-1 flex flex-col min-h-0">
        <CardHeader className="pb-2 flex-shrink-0">
          <CardTitle className="text-lg">Validation Checklist</CardTitle>
        </CardHeader>
        <CardContent className="flex-1 overflow-hidden">
          {sessionLoading ? (
            <CardSkeleton count={5} lines={2} />
          ) : !currentSession ? (
            <EmptyState
              icon={ClipboardCheck}
              title="No session selected"
              description="Choose a reference and session to view the validation checklist."
            />
          ) : (
            <ScrollArea className="h-full pr-4">
              <div className="space-y-4">
                {Object.entries(CATEGORIES).map(([cat, config]) => {
                  const items = itemsByCategory[cat] || [];
                  if (items.length === 0) return null;

                  const allSigned = items.every((i) => i.signed);

                  return (
                    <Collapsible
                      key={cat}
                      open={expandedCategories.has(cat)}
                      onOpenChange={() => toggleCategory(cat)}
                    >
                      <CollapsibleTrigger asChild>
                        <div
                          className={`flex items-center justify-between p-3 rounded-lg cursor-pointer hover:bg-muted transition-colors ${
                            allSigned
                              ? "bg-status-success-soft border border-status-success-muted"
                              : "bg-muted/50"
                          }`}
                        >
                          <div className="flex items-center gap-2">
                            <span className="text-lg">{config.icon}</span>
                            <div>
                              <span className="font-medium">
                                {config.label}
                              </span>
                              <div className="text-xs text-muted-foreground">
                                {config.description}
                              </div>
                            </div>
                          </div>
                          <div className="flex items-center gap-2">
                            {allSigned && (
                              <Badge className="bg-status-success">
                                Complete
                              </Badge>
                            )}
                            <span className="text-muted-foreground">
                              {expandedCategories.has(cat) ? "▼" : "▶"}
                            </span>
                          </div>
                        </div>
                      </CollapsibleTrigger>
                      <CollapsibleContent>
                        <div className="ml-4 mt-2 space-y-2">
                          {items.map((item) => (
                            <div
                              key={item.id}
                              className={`p-4 border rounded-lg transition-colors ${
                                item.signed
                                  ? "bg-status-success-soft border-status-success-muted"
                                  : "bg-card"
                              }`}
                            >
                              <div className="flex items-start gap-3">
                                <Checkbox
                                  id={item.id}
                                  checked={item.signed}
                                  onCheckedChange={(checked) =>
                                    handleUpdateItem(item.id, !!checked)
                                  }
                                  disabled={
                                    isPending ||
                                    currentSession.status !== "in_progress"
                                  }
                                  className="mt-0.5"
                                />
                                <div className="flex-1 min-w-0">
                                  <Label
                                    htmlFor={item.id}
                                    className={`font-medium cursor-pointer ${
                                      item.signed ? "text-status-success" : ""
                                    }`}
                                  >
                                    {item.id}: {item.label}
                                  </Label>
                                  <p className="text-sm text-muted-foreground mt-1">
                                    {item.description}
                                  </p>

                                  {/* Signed timestamp */}
                                  {item.signed && item.signed_at && (
                                    <div className="text-xs text-muted-foreground mt-2">
                                      Signed:{" "}
                                      {new Date(
                                        item.signed_at,
                                      ).toLocaleString()}
                                    </div>
                                  )}

                                  {/* Evidence display/edit */}
                                  {item.evidence &&
                                    editingEvidence !== item.id && (
                                      <div className="mt-2 p-2 bg-muted/50 rounded text-sm">
                                        <span className="text-xs text-muted-foreground">
                                          Evidence:
                                        </span>
                                        <p>{item.evidence}</p>
                                      </div>
                                    )}

                                  {/* Evidence editing */}
                                  {editingEvidence === item.id ? (
                                    <div className="mt-2 space-y-2">
                                      <Textarea
                                        value={evidenceText}
                                        onChange={(e) =>
                                          setEvidenceText(e.target.value)
                                        }
                                        placeholder="Add evidence or notes..."
                                        className="h-20"
                                      />
                                      <div className="flex gap-2">
                                        <Button
                                          size="sm"
                                          onClick={() =>
                                            handleSaveEvidence(item.id)
                                          }
                                          disabled={isPending}
                                        >
                                          Save
                                        </Button>
                                        <Button
                                          size="sm"
                                          variant="outline"
                                          onClick={() => {
                                            setEditingEvidence(null);
                                            setEvidenceText("");
                                          }}
                                        >
                                          Cancel
                                        </Button>
                                      </div>
                                    </div>
                                  ) : (
                                    currentSession.status === "in_progress" && (
                                      <Button
                                        variant="ghost"
                                        size="sm"
                                        className="mt-2 h-7 text-xs"
                                        onClick={() => {
                                          setEditingEvidence(item.id);
                                          setEvidenceText(item.evidence || "");
                                        }}
                                      >
                                        {item.evidence
                                          ? "Edit Evidence"
                                          : "+ Add Evidence"}
                                      </Button>
                                    )
                                  )}
                                </div>
                              </div>
                            </div>
                          ))}
                        </div>
                      </CollapsibleContent>
                    </Collapsible>
                  );
                })}
              </div>
            </ScrollArea>
          )}
        </CardContent>
      </Card>

      {/* Approval Dialog */}
      <Dialog
        open={approvalDialog !== null}
        onOpenChange={() => setApprovalDialog(null)}
      >
        <DialogContent>
          <DialogHeader>
            <DialogTitle>
              {approvalDialog === "approve"
                ? "Approve Session"
                : "Reject Session"}
            </DialogTitle>
            <DialogDescription>
              {approvalDialog === "approve"
                ? "This will mark the encoding as approved. All checklist items are signed off."
                : "This will mark the session as rejected. You can add notes explaining the issues."}
            </DialogDescription>
          </DialogHeader>
          <Textarea
            value={approvalNotes}
            onChange={(e) => setApprovalNotes(e.target.value)}
            placeholder={
              approvalDialog === "approve"
                ? "Optional approval notes..."
                : "Rejection reason (recommended)..."
            }
            className="h-24"
          />
          <DialogFooter>
            <Button variant="outline" onClick={() => setApprovalDialog(null)}>
              Cancel
            </Button>
            <Button
              variant={approvalDialog === "reject" ? "destructive" : "default"}
              onClick={
                approvalDialog === "approve" ? handleApprove : handleReject
              }
              disabled={
                approveSessionMutation.isPending ||
                rejectSessionMutation.isPending
              }
            >
              {approvalDialog === "approve"
                ? approveSessionMutation.isPending
                  ? "Approving..."
                  : "Approve"
                : rejectSessionMutation.isPending
                  ? "Rejecting..."
                  : "Reject"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  );
}

export default ChecklistView;
