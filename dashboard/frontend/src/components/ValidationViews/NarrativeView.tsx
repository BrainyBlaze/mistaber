/**
 * Narrative walkthrough view for encoding validation.
 *
 * Presents the encoding process as a step-by-step story, showing how
 * Hebrew source text is transformed into ASP rules with explanations.
 * Features collapsible cards, progress indicators, and navigation.
 */

import { useState, useCallback } from "react";
import {
  ChevronDown,
  ChevronRight,
  ArrowDown,
  ChevronLeft,
  ChevronRightIcon,
  AlertCircle,
  RefreshCw,
} from "lucide-react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import {
  Collapsible,
  CollapsibleContent,
  CollapsibleTrigger,
} from "@/components/ui/collapsible";
import { Skeleton } from "@/components/ui/skeleton";
import { cn } from "@/lib/utils";
import { useEncoding } from "@/hooks/useEngine";
import type { ExtractedRule } from "@/lib/api";

export interface NarrativeStep {
  title: string;
  source: string;
  translation: string;
  rule: string;
  explanation: string;
}

interface NarrativeViewProps {
  reference: string | null;
}

function LoadingSkeleton() {
  return (
    <div className="flex flex-col h-full">
      <div className="flex items-center justify-between p-3 border-b">
        <Skeleton className="h-6 w-48" data-testid="narrative-skeleton" />
        <Skeleton className="h-5 w-24" data-testid="narrative-skeleton" />
      </div>
      <div className="flex-1 overflow-auto p-4">
        <div className="space-y-4 max-w-3xl mx-auto">
          <Skeleton className="h-32 w-full" data-testid="narrative-skeleton" />
          <Skeleton
            className="h-8 w-8 mx-auto"
            data-testid="narrative-skeleton"
          />
          <Skeleton className="h-32 w-full" data-testid="narrative-skeleton" />
          <Skeleton
            className="h-8 w-8 mx-auto"
            data-testid="narrative-skeleton"
          />
          <Skeleton className="h-32 w-full" data-testid="narrative-skeleton" />
        </div>
      </div>
      <div className="flex items-center justify-center gap-4 p-3 border-t">
        <Skeleton className="h-9 w-24" data-testid="narrative-skeleton" />
        <Skeleton className="h-2 w-16" data-testid="narrative-skeleton" />
        <Skeleton className="h-9 w-24" data-testid="narrative-skeleton" />
      </div>
    </div>
  );
}

interface ErrorStateProps {
  onRetry: () => void;
}

function ErrorState({ onRetry }: ErrorStateProps) {
  return (
    <div className="flex flex-col items-center justify-center h-full gap-4 p-8 text-center">
      <AlertCircle className="size-12 text-destructive" />
      <div className="space-y-2">
        <h3 className="font-semibold text-lg">Failed to load encoding</h3>
        <p className="text-sm text-muted-foreground">
          Unable to fetch encoding rules. Please try again.
        </p>
      </div>
      <Button variant="outline" onClick={onRetry}>
        <RefreshCw className="size-4 mr-2" />
        Retry
      </Button>
    </div>
  );
}

function SelectReferenceState() {
  return (
    <div className="flex flex-col items-center justify-center h-full gap-4 p-8 text-center">
      <div className="text-muted-foreground">
        <h3 className="font-semibold text-lg">Select a Reference</h3>
        <p className="text-sm">
          Choose a reference from the file explorer to view the encoding
          narrative.
        </p>
      </div>
    </div>
  );
}

function EmptyRulesState() {
  return (
    <div className="flex flex-col items-center justify-center h-full gap-4 p-8 text-center">
      <div className="text-muted-foreground">
        <h3 className="font-semibold text-lg">No Rules Found</h3>
        <p className="text-sm">
          This encoding does not contain any rules to display.
        </p>
      </div>
    </div>
  );
}

/**
 * Transform ExtractedRule[] into NarrativeStep[] format.
 * Generates step titles and explanations based on rule structure.
 */
function transformRulesToSteps(rules: ExtractedRule[]): NarrativeStep[] {
  return rules.map((rule, index) => {
    // Extract predicate name from head for title
    const headMatch = rule.head.match(/^(\w+)/);
    const predicateName = headMatch ? headMatch[1] : `Rule ${index + 1}`;

    // Generate human-readable title
    const title = generateTitle(predicateName, index);

    // Generate explanation based on rule structure
    const explanation = generateExplanation(rule);

    return {
      title,
      source: "", // Source text would come from source API if needed
      translation: "", // Translation would come from source API if needed
      rule: rule.text,
      explanation,
    };
  });
}

/**
 * Generate a human-readable title from predicate name.
 */
function generateTitle(predicateName: string, index: number): string {
  // Convert snake_case to Title Case and add context
  const words = predicateName.split("_");
  const titleCased = words
    .map((w) => w.charAt(0).toUpperCase() + w.slice(1))
    .join(" ");

  // Common predicate patterns get descriptive names
  const patterns: Record<string, string> = {
    waiting_required: "Waiting Requirement",
    waiting_hours: "Waiting Duration",
    waiting_until: "Alternative Waiting Period",
    permitted: "Permission Rule",
    prohibited: "Prohibition Rule",
    holds: "Holding Condition",
    applies: "Application Rule",
    exception: "Exception Case",
    world: "World Definition",
  };

  for (const [pattern, name] of Object.entries(patterns)) {
    if (predicateName.startsWith(pattern)) {
      return name;
    }
  }

  return titleCased || `Step ${index + 1}`;
}

/**
 * Generate an explanation based on rule structure.
 */
function generateExplanation(rule: ExtractedRule): string {
  if (rule.type === "fact") {
    return `This is a base fact that establishes: ${rule.head}`;
  }

  if (!rule.body) {
    return `This rule defines ${rule.head} as an unconditional fact.`;
  }

  // Parse the body to describe conditions
  const conditions = rule.body.split(",").map((c) => c.trim());
  const conditionCount = conditions.length;

  if (conditionCount === 1) {
    return `This rule derives ${rule.head} when ${conditions[0]} holds.`;
  }

  return `This rule derives ${rule.head} when ${conditionCount} conditions are met: ${conditions.join(", ")}.`;
}

export function NarrativeView({ reference }: NarrativeViewProps) {
  const [currentStep, setCurrentStep] = useState(0);
  const [expandedSteps, setExpandedSteps] = useState<Set<number>>(new Set([0]));

  const { data, isLoading, isError, refetch } = useEncoding(reference);

  const handleRetry = useCallback(() => {
    refetch();
  }, [refetch]);

  // Show select reference state when no reference
  if (!reference) {
    return <SelectReferenceState />;
  }

  // Show loading state
  if (isLoading) {
    return <LoadingSkeleton />;
  }

  // Show error state
  if (isError) {
    return <ErrorState onRetry={handleRetry} />;
  }

  // Transform rules to narrative steps
  const narrativeSteps = data?.rules ? transformRulesToSteps(data.rules) : [];

  // Show empty state when no rules
  if (narrativeSteps.length === 0) {
    return <EmptyRulesState />;
  }

  const toggleStep = (index: number) => {
    setExpandedSteps((prev) => {
      const next = new Set(prev);
      if (next.has(index)) {
        next.delete(index);
      } else {
        next.add(index);
      }
      return next;
    });
    setCurrentStep(index);
  };

  const goToPrevious = () => {
    if (currentStep > 0) {
      const newStep = currentStep - 1;
      setCurrentStep(newStep);
      setExpandedSteps((prev) => new Set([...prev, newStep]));
    }
  };

  const goToNext = () => {
    if (currentStep < narrativeSteps.length - 1) {
      const newStep = currentStep + 1;
      setCurrentStep(newStep);
      setExpandedSteps((prev) => new Set([...prev, newStep]));
    }
  };

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between p-3 border-b">
        <h2 className="font-semibold">Encoding Narrative: {reference}</h2>
        <span className="text-sm text-muted-foreground">
          Step {currentStep + 1} of {narrativeSteps.length}
        </span>
      </div>

      {/* Main content area */}
      <div className="flex-1 overflow-auto p-4">
        <div className="space-y-2 max-w-3xl mx-auto">
          {narrativeSteps.map((step, index) => {
            const isExpanded = expandedSteps.has(index);
            const isCurrent = index === currentStep;

            return (
              <div key={index}>
                <Collapsible
                  open={isExpanded}
                  onOpenChange={() => toggleStep(index)}
                >
                  <Card
                    className={cn(
                      "transition-all",
                      isCurrent && "ring-2 ring-primary",
                    )}
                  >
                    <CollapsibleTrigger asChild>
                      <CardHeader className="cursor-pointer hover:bg-muted/50 transition-colors py-4">
                        <div className="flex items-center gap-2">
                          {isExpanded ? (
                            <ChevronDown className="h-4 w-4 text-muted-foreground" />
                          ) : (
                            <ChevronRight className="h-4 w-4 text-muted-foreground" />
                          )}
                          <CardTitle className="text-base">
                            Step {index + 1}: {step.title}
                          </CardTitle>
                        </div>
                      </CardHeader>
                    </CollapsibleTrigger>
                    <CollapsibleContent>
                      <CardContent className="pt-0 space-y-4">
                        {/* Source section - if available */}
                        {step.source && (
                          <div>
                            <div className="text-xs text-muted-foreground mb-1">
                              Source:
                            </div>
                            <div
                              className="text-lg font-serif text-right mb-1"
                              dir="rtl"
                            >
                              {step.source}
                            </div>
                            {step.translation && (
                              <div className="text-sm text-muted-foreground italic">
                                "{step.translation}"
                              </div>
                            )}
                          </div>
                        )}

                        {/* Encoded rule */}
                        <div>
                          <div className="text-xs text-muted-foreground mb-1">
                            Encoded as:
                          </div>
                          <pre className="bg-muted p-3 rounded-md font-mono text-sm overflow-x-auto">
                            {step.rule}
                          </pre>
                        </div>

                        {/* Explanation */}
                        <div className="text-sm text-muted-foreground">
                          {step.explanation}
                        </div>
                      </CardContent>
                    </CollapsibleContent>
                  </Card>
                </Collapsible>

                {/* Arrow between steps */}
                {index < narrativeSteps.length - 1 && (
                  <div className="flex justify-center py-2">
                    <ArrowDown className="h-5 w-5 text-muted-foreground/50" />
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Navigation footer */}
      <div className="flex items-center justify-center gap-4 p-3 border-t">
        <Button
          variant="outline"
          size="sm"
          onClick={goToPrevious}
          disabled={currentStep === 0}
        >
          <ChevronLeft className="h-4 w-4 mr-1" />
          Previous
        </Button>
        <span className="text-sm text-muted-foreground">
          {narrativeSteps.map((_, index) => (
            <button
              key={index}
              className={cn(
                "w-2 h-2 rounded-full mx-1 transition-colors",
                index === currentStep
                  ? "bg-primary"
                  : "bg-muted-foreground/30 hover:bg-muted-foreground/50",
              )}
              onClick={() => {
                setCurrentStep(index);
                setExpandedSteps((prev) => new Set([...prev, index]));
              }}
              aria-label={`Go to step ${index + 1}`}
            />
          ))}
        </span>
        <Button
          variant="outline"
          size="sm"
          onClick={goToNext}
          disabled={currentStep === narrativeSteps.length - 1}
        >
          Next
          <ChevronRightIcon className="h-4 w-4 ml-1" />
        </Button>
      </div>
    </div>
  );
}
