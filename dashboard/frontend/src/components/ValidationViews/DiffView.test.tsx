import { render, screen, fireEvent } from "@testing-library/react"
import { describe, it, expect } from "vitest"
import { DiffView } from "./DiffView"
import type { AtomComparison } from "./DiffView"

const mockComparisons: AtomComparison[] = [
  {
    predicate: "waiting_hours",
    arguments: ["W", "H"],
    worlds: {
      w_mechaber: "H = 6",
      w_rama: "H = 6",
      w_consensus: "H = 6",
    },
    hasConflict: false,
  },
  {
    predicate: "dutch_custom_allowed",
    arguments: ["W"],
    worlds: {
      w_mechaber: false,
      w_rama: true,
      w_consensus: false,
    },
    hasConflict: true,
  },
]

describe("DiffView", () => {
  it("renders world comparison table", () => {
    render(<DiffView seif="YD_89_1" />)
    expect(screen.getByRole("table")).toBeInTheDocument()
  })

  it("shows world headers", () => {
    render(<DiffView seif="YD_89_1" />)
    expect(screen.getByText(/mechaber/i)).toBeInTheDocument()
    expect(screen.getByText(/rama/i)).toBeInTheDocument()
  })

  it("displays formatted seif in header", () => {
    render(<DiffView seif="YD_89_1" />)
    expect(screen.getByText(/Authority Differences: YD 89:1/i)).toBeInTheDocument()
  })

  it("shows predicate names", () => {
    render(<DiffView seif="YD_89_1" comparisons={mockComparisons} />)
    expect(screen.getByText(/waiting_hours/)).toBeInTheDocument()
    expect(screen.getByText(/dutch_custom_allowed/)).toBeInTheDocument()
  })

  it("shows match and conflict badges in status column", () => {
    render(<DiffView seif="YD_89_1" comparisons={mockComparisons} />)
    // Check for match checkmark
    expect(screen.getByTitle(/values match/i)).toBeInTheDocument()
    // Check for conflict indicator
    expect(screen.getByTitle(/values differ/i)).toBeInTheDocument()
  })

  it("shows summary badges with counts", () => {
    render(<DiffView seif="YD_89_1" comparisons={mockComparisons} />)
    expect(screen.getByText(/1 matches/i)).toBeInTheDocument()
    expect(screen.getByText(/1 conflicts/i)).toBeInTheDocument()
  })

  it("has filter dropdown", () => {
    render(<DiffView seif="YD_89_1" comparisons={mockComparisons} />)
    expect(screen.getByRole("combobox")).toBeInTheDocument()
  })

  it("filters to show only conflicts when selected", async () => {
    render(<DiffView seif="YD_89_1" comparisons={mockComparisons} />)

    // Initially both predicates are visible
    expect(screen.getByText(/waiting_hours/)).toBeInTheDocument()
    expect(screen.getByText(/dutch_custom_allowed/)).toBeInTheDocument()

    // Click the filter dropdown
    const trigger = screen.getByRole("combobox")
    fireEvent.click(trigger)

    // Select "Conflicts only"
    const conflictsOption = screen.getByRole("option", { name: /conflicts only/i })
    fireEvent.click(conflictsOption)

    // Now only the conflict predicate should be visible
    expect(screen.queryByText(/waiting_hours/)).not.toBeInTheDocument()
    expect(screen.getByText(/dutch_custom_allowed/)).toBeInTheDocument()
  })

  it("shows predicate column header", () => {
    render(<DiffView seif="YD_89_1" comparisons={mockComparisons} />)
    expect(screen.getByText("Predicate")).toBeInTheDocument()
  })

  it("shows status column header", () => {
    render(<DiffView seif="YD_89_1" comparisons={mockComparisons} />)
    expect(screen.getByText("Status")).toBeInTheDocument()
  })

  it("displays values from each world", () => {
    render(<DiffView seif="YD_89_1" comparisons={mockComparisons} />)
    // Check for mechaber's value
    expect(screen.getAllByText("H = 6").length).toBeGreaterThanOrEqual(1)
  })

  it("shows boolean values as true/false", () => {
    render(<DiffView seif="YD_89_1" comparisons={mockComparisons} />)
    expect(screen.getAllByText("true").length).toBeGreaterThanOrEqual(1)
    expect(screen.getAllByText("false").length).toBeGreaterThanOrEqual(1)
  })

  it("renders with default mock data when no comparisons provided", () => {
    render(<DiffView seif="YD_89_1" />)
    expect(screen.getByText(/waiting_hours/)).toBeInTheDocument()
  })

  it("shows empty state when no predicates match filter", () => {
    const noConflicts: AtomComparison[] = [
      {
        predicate: "test_predicate",
        arguments: ["X"],
        worlds: { w_mechaber: true, w_rama: true },
        hasConflict: false,
      },
    ]
    render(<DiffView seif="YD_89_1" comparisons={noConflicts} />)

    // Click the filter dropdown
    const trigger = screen.getByRole("combobox")
    fireEvent.click(trigger)

    // Select "Conflicts only"
    const conflictsOption = screen.getByRole("option", { name: /conflicts only/i })
    fireEvent.click(conflictsOption)

    // Should show empty state
    expect(screen.getByText(/no conflicts found/i)).toBeInTheDocument()
  })
})
