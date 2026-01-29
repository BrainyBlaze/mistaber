import { render, screen, fireEvent } from "@testing-library/react"
import { describe, it, expect } from "vitest"
import { NarrativeView } from "./NarrativeView"
import type { NarrativeStep } from "./NarrativeView"

const mockSteps: NarrativeStep[] = [
  {
    title: "Core Requirement",
    source: "אחר שאכל בשר",
    translation: "After eating meat",
    rule: "waiting_required(meat, dairy, W).",
    explanation: "This establishes the waiting requirement.",
  },
  {
    title: "Waiting Duration",
    source: "שש שעות",
    translation: "Six hours",
    rule: "waiting_hours(W, 6).",
    explanation: "The duration is six hours.",
  },
]

describe("NarrativeView", () => {
  it("renders narrative steps", () => {
    const steps: NarrativeStep[] = [
      {
        title: "Test Title",
        source: "text",
        translation: "eng",
        rule: "rule",
        explanation: "exp",
      },
    ]
    render(<NarrativeView seif="YD_89_1" steps={steps} />)
    expect(screen.getByText(/Step 1: Test Title/)).toBeInTheDocument()
  })

  it("shows progress indicator", () => {
    const steps: NarrativeStep[] = [
      { title: "Step 1", source: "", translation: "", rule: "", explanation: "" },
      { title: "Step 2", source: "", translation: "", rule: "", explanation: "" },
    ]
    render(<NarrativeView seif="YD_89_1" steps={steps} />)
    expect(screen.getByText(/1.*2/i)).toBeInTheDocument()
  })

  it("displays formatted seif in header", () => {
    render(<NarrativeView seif="YD_89_1" steps={mockSteps} />)
    expect(screen.getByText(/Encoding Narrative: YD 89:1/i)).toBeInTheDocument()
  })

  it("shows Hebrew source text", () => {
    render(<NarrativeView seif="YD_89_1" steps={mockSteps} />)
    expect(screen.getByText(/אחר שאכל בשר/)).toBeInTheDocument()
  })

  it("shows English translation", () => {
    render(<NarrativeView seif="YD_89_1" steps={mockSteps} />)
    expect(screen.getByText(/"After eating meat"/)).toBeInTheDocument()
  })

  it("shows ASP rule code", () => {
    render(<NarrativeView seif="YD_89_1" steps={mockSteps} />)
    expect(screen.getByText(/waiting_required/)).toBeInTheDocument()
  })

  it("shows explanation text", () => {
    render(<NarrativeView seif="YD_89_1" steps={mockSteps} />)
    expect(screen.getByText(/waiting requirement/)).toBeInTheDocument()
  })

  it("has Previous and Next navigation buttons", () => {
    render(<NarrativeView seif="YD_89_1" steps={mockSteps} />)
    expect(screen.getByRole("button", { name: /previous/i })).toBeInTheDocument()
    expect(screen.getByRole("button", { name: /next/i })).toBeInTheDocument()
  })

  it("disables Previous button on first step", () => {
    render(<NarrativeView seif="YD_89_1" steps={mockSteps} />)
    const prevButton = screen.getByRole("button", { name: /previous/i })
    expect(prevButton).toBeDisabled()
  })

  it("navigates to next step when Next button is clicked", () => {
    render(<NarrativeView seif="YD_89_1" steps={mockSteps} />)

    // Initially on step 1
    expect(screen.getByText("Step 1 of 2")).toBeInTheDocument()

    // Click Next
    const nextButton = screen.getByRole("button", { name: /next/i })
    fireEvent.click(nextButton)

    // Now on step 2
    expect(screen.getByText("Step 2 of 2")).toBeInTheDocument()
  })

  it("disables Next button on last step", () => {
    render(<NarrativeView seif="YD_89_1" steps={mockSteps} />)

    // Click Next to go to last step
    const nextButton = screen.getByRole("button", { name: /next/i })
    fireEvent.click(nextButton)

    // Next should now be disabled
    expect(nextButton).toBeDisabled()
  })

  it("expands step when clicked", () => {
    render(<NarrativeView seif="YD_89_1" steps={mockSteps} />)

    // Second step content should not be visible initially
    // (only first step is expanded by default)
    expect(screen.queryByText(/duration is six hours/)).not.toBeInTheDocument()

    // Click on second step header to expand it
    const secondStepHeader = screen.getByText(/Step 2: Waiting Duration/)
    fireEvent.click(secondStepHeader)

    // Now the content should be visible
    expect(screen.getByText(/duration is six hours/)).toBeInTheDocument()
  })

  it("shows step dots for navigation", () => {
    render(<NarrativeView seif="YD_89_1" steps={mockSteps} />)
    const dots = screen.getAllByRole("button", { name: /go to step/i })
    expect(dots).toHaveLength(2)
  })

  it("renders with default mock data when no steps provided", () => {
    render(<NarrativeView seif="YD_89_1" />)
    expect(screen.getByText(/Core Requirement/)).toBeInTheDocument()
  })
})
