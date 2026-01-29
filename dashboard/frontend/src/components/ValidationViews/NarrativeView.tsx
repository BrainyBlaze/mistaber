/**
 * Narrative walkthrough view for encoding validation.
 *
 * Presents the encoding process as a step-by-step story, showing how
 * Hebrew source text is transformed into ASP rules with explanations.
 * Features collapsible cards, progress indicators, and navigation.
 */

import { useState } from "react"
import { ChevronDown, ChevronRight, ArrowDown, ChevronLeft, ChevronRightIcon } from "lucide-react"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible"
import { cn } from "@/lib/utils"

export interface NarrativeStep {
  title: string
  source: string       // Hebrew text
  translation: string  // English translation
  rule: string         // ASP code
  explanation: string  // Human-readable explanation
}

interface NarrativeViewProps {
  seif: string
  steps?: NarrativeStep[]
}

// Mock data for demonstration
const mockSteps: NarrativeStep[] = [
  {
    title: "Core Requirement",
    source: "אחר שאכל בשר צריך להמתין",
    translation: "After eating meat one must wait",
    rule: "waiting_required(meat, dairy, W) :- ate(meat, W).",
    explanation: "This rule establishes that eating meat triggers a waiting requirement before dairy consumption.",
  },
  {
    title: "Waiting Period Duration",
    source: "עד שישהה שש שעות",
    translation: "Until waiting six hours",
    rule: "waiting_hours(W, 6) :- world(W, mechaber).",
    explanation: "The Mechaber's ruling specifies a six-hour waiting period as the standard requirement.",
  },
  {
    title: "Alternative Opinion (Rama)",
    source: "ויש אומרים דאין צריך להמתין שש שעות רק מיד אחר ברכת המזון",
    translation: "Some say one need not wait six hours, but immediately after the blessing after meals",
    rule: `waiting_until_bentching(W) :-
    world(W, rama),
    follows_lenient_opinion(W).`,
    explanation: "The Rama records an alternative practice where waiting until after birkat hamazon suffices, without requiring six hours.",
  },
]

export function NarrativeView({ seif, steps }: NarrativeViewProps) {
  const narrativeSteps = steps ?? mockSteps
  const [currentStep, setCurrentStep] = useState(0)
  const [expandedSteps, setExpandedSteps] = useState<Set<number>>(new Set([0]))

  // Format seif for display (e.g., YD_89_1 -> YD 89:1)
  const formatSeif = (s: string) => {
    const parts = s.split("_")
    if (parts.length >= 3) {
      return `${parts[0]} ${parts[1]}:${parts[2]}`
    }
    return s
  }

  const toggleStep = (index: number) => {
    setExpandedSteps((prev) => {
      const next = new Set(prev)
      if (next.has(index)) {
        next.delete(index)
      } else {
        next.add(index)
      }
      return next
    })
    setCurrentStep(index)
  }

  const goToPrevious = () => {
    if (currentStep > 0) {
      const newStep = currentStep - 1
      setCurrentStep(newStep)
      setExpandedSteps((prev) => new Set([...prev, newStep]))
    }
  }

  const goToNext = () => {
    if (currentStep < narrativeSteps.length - 1) {
      const newStep = currentStep + 1
      setCurrentStep(newStep)
      setExpandedSteps((prev) => new Set([...prev, newStep]))
    }
  }

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between p-3 border-b">
        <h2 className="font-semibold">Encoding Narrative: {formatSeif(seif)}</h2>
        <span className="text-sm text-muted-foreground">
          Step {currentStep + 1} of {narrativeSteps.length}
        </span>
      </div>

      {/* Main content area */}
      <div className="flex-1 overflow-auto p-4">
        <div className="space-y-2 max-w-3xl mx-auto">
          {narrativeSteps.map((step, index) => {
            const isExpanded = expandedSteps.has(index)
            const isCurrent = index === currentStep

            return (
              <div key={index}>
                <Collapsible open={isExpanded} onOpenChange={() => toggleStep(index)}>
                  <Card
                    className={cn(
                      "transition-all",
                      isCurrent && "ring-2 ring-primary"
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
                        {/* Source section */}
                        <div>
                          <div className="text-xs text-muted-foreground mb-1">Source:</div>
                          <div
                            className="text-lg font-serif text-right mb-1"
                            dir="rtl"
                          >
                            {step.source}
                          </div>
                          <div className="text-sm text-muted-foreground italic">
                            "{step.translation}"
                          </div>
                        </div>

                        {/* Encoded rule */}
                        <div>
                          <div className="text-xs text-muted-foreground mb-1">Encoded as:</div>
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
            )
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
                  : "bg-muted-foreground/30 hover:bg-muted-foreground/50"
              )}
              onClick={() => {
                setCurrentStep(index)
                setExpandedSteps((prev) => new Set([...prev, index]))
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
  )
}
