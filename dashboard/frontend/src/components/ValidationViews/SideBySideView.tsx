/**
 * Side-by-side validation view for encoding workflow.
 *
 * Displays source text (Hebrew + English) alongside encoded ASP rules,
 * with synchronized scrolling to help validators compare original
 * halakhic texts with their logical encodings.
 */

import { useEffect, useRef, useState, useCallback } from "react"
import { Checkbox } from "@/components/ui/checkbox"
import { Label } from "@/components/ui/label"
import { ScrollArea } from "@/components/ui/scroll-area"

interface SideBySideViewProps {
  seif: string // e.g., "YD_89_1"
}

// Mock data for source text
const mockSourceText = {
  reference: "שולחן ערוך יורה דעה פט:א",
  hebrew: `מי שאכל בשר אפילו של חיה ועוף לא יאכל גבינה אחריו עד שישהה שש שעות.
הגה: ויש אומרים דאין צריך להמתין שש שעות רק מיד אחר ברכת המזון מותר לאכול גבינה.`,
  english: `One who ate meat, even of a wild animal or bird, may not eat cheese afterward until waiting six hours.
REMA: Some say one need not wait six hours, but immediately after the blessing after meals, one may eat cheese.`,
}

// Mock data for encoded rules
const mockEncodedRules = `% YD 89:1 - Waiting Period Between Meat and Dairy
% Source: Shulchan Arukh Yoreh De'ah 89:1

% Core rule: waiting is required after eating meat
waiting_required(meat, dairy, W) :-
    ate(meat, W),
    world(W, _).

% Mechaber's ruling: 6 hours required
waiting_hours(W, 6) :-
    world(W, mechaber).

% Rama's alternative: only until after birkat hamazon
waiting_until_bentching(W) :-
    world(W, rama),
    follows_lenient_opinion(W).

% The waiting requirement is satisfied
waiting_satisfied(meat, dairy, W) :-
    waiting_required(meat, dairy, W),
    waited_hours(W, H),
    waiting_hours(W, Required),
    H >= Required.

% Alternative satisfaction via bentching
waiting_satisfied(meat, dairy, W) :-
    waiting_until_bentching(W),
    said_birkat_hamazon(W).

% Permitted to eat dairy after waiting
permitted(eat, dairy, W) :-
    waiting_satisfied(meat, dairy, W).`

export function SideBySideView({ seif }: SideBySideViewProps) {
  const [syncScroll, setSyncScroll] = useState(true)
  const sourceRef = useRef<HTMLDivElement>(null)
  const rulesRef = useRef<HTMLDivElement>(null)
  const isScrollingRef = useRef(false)

  // Handle synchronized scrolling
  const handleScroll = useCallback(
    (source: "left" | "right") => {
      if (!syncScroll || isScrollingRef.current) return

      const sourcePanel = source === "left" ? sourceRef.current : rulesRef.current
      const targetPanel = source === "left" ? rulesRef.current : sourceRef.current

      if (!sourcePanel || !targetPanel) return

      isScrollingRef.current = true

      // Calculate scroll percentage
      const scrollPercentage =
        sourcePanel.scrollTop / (sourcePanel.scrollHeight - sourcePanel.clientHeight)

      // Apply to target panel
      targetPanel.scrollTop =
        scrollPercentage * (targetPanel.scrollHeight - targetPanel.clientHeight)

      // Reset the flag after a short delay
      requestAnimationFrame(() => {
        isScrollingRef.current = false
      })
    },
    [syncScroll]
  )

  // Set up scroll listeners
  useEffect(() => {
    const sourcePanel = sourceRef.current
    const rulesPanel = rulesRef.current

    if (!sourcePanel || !rulesPanel) return

    const handleSourceScroll = () => handleScroll("left")
    const handleRulesScroll = () => handleScroll("right")

    sourcePanel.addEventListener("scroll", handleSourceScroll)
    rulesPanel.addEventListener("scroll", handleRulesScroll)

    return () => {
      sourcePanel.removeEventListener("scroll", handleSourceScroll)
      rulesPanel.removeEventListener("scroll", handleRulesScroll)
    }
  }, [handleScroll])

  // Format seif for display (e.g., YD_89_1 -> YD 89:1)
  const formatSeif = (s: string) => {
    const parts = s.split("_")
    if (parts.length >= 3) {
      return `${parts[0]} ${parts[1]}:${parts[2]}`
    }
    return s
  }

  return (
    <div className="flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center gap-4 p-2 border-b">
        <h2 className="font-semibold">Side-by-Side View: {formatSeif(seif)}</h2>
        <div className="flex items-center gap-2">
          <Checkbox
            id="sync-scroll"
            checked={syncScroll}
            onCheckedChange={(checked) => setSyncScroll(checked === true)}
          />
          <Label htmlFor="sync-scroll">Sync scroll</Label>
        </div>
      </div>

      {/* Main content area */}
      <div className="flex-1 flex min-h-0">
        {/* Source panel */}
        <div className="flex-1 border-r flex flex-col min-w-0">
          <div className="p-2 bg-muted text-sm font-medium border-b">Source Text</div>
          <ScrollArea className="flex-1">
            <div ref={sourceRef} className="p-4 overflow-auto h-full">
              {/* Hebrew reference */}
              <div className="mb-4 text-lg font-semibold text-right" dir="rtl">
                {mockSourceText.reference}
              </div>

              {/* Hebrew text */}
              <div
                className="mb-6 text-lg leading-relaxed text-right"
                dir="rtl"
                style={{ fontFamily: "serif" }}
              >
                {mockSourceText.hebrew}
              </div>

              {/* English translation */}
              <div className="pt-4 border-t">
                <div className="text-xs text-muted-foreground mb-2">English Translation</div>
                <div className="text-sm leading-relaxed text-muted-foreground">
                  {mockSourceText.english}
                </div>
              </div>
            </div>
          </ScrollArea>
        </div>

        {/* Rules panel */}
        <div className="flex-1 flex flex-col min-w-0">
          <div className="p-2 bg-muted text-sm font-medium border-b">Encoded Rules</div>
          <ScrollArea className="flex-1">
            <div ref={rulesRef} className="p-4 overflow-auto h-full">
              <pre className="font-mono text-sm whitespace-pre-wrap break-words">
                {mockEncodedRules}
              </pre>
            </div>
          </ScrollArea>
        </div>
      </div>
    </div>
  )
}
