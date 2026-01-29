import { render, screen, fireEvent } from "@testing-library/react"
import { describe, it, expect } from "vitest"
import { ProofView } from "./ProofView"
import type { ProofNode } from "./ProofView"

const mockProofTree: ProofNode = {
  type: "goal",
  text: "waiting_hours(w_mechaber, 6)",
  proved: true,
  children: [
    {
      type: "rule",
      text: "waiting_hours(W, 6) :- world(W, mechaber).",
      children: [
        {
          type: "goal",
          text: "world(w_mechaber, mechaber)",
          proved: true,
          children: [
            {
              type: "fact",
              text: "world(w_mechaber, mechaber).",
              proved: true,
            },
          ],
        },
      ],
    },
    {
      type: "source",
      text: "Shulchan Arukh YD 89:1",
      source: '"שש שעות" (six hours)',
    },
  ],
}

describe("ProofView", () => {
  it("renders proof tree", () => {
    render(<ProofView goal="waiting_hours(w_mechaber, 6)" />)
    // Use getAllByText since the goal appears in header and tree
    expect(screen.getAllByText(/waiting_hours/).length).toBeGreaterThan(0)
  })

  it("has expand/collapse buttons", () => {
    render(<ProofView goal="waiting_hours(w_mechaber, 6)" />)
    expect(screen.getByRole("button", { name: /expand/i })).toBeInTheDocument()
    expect(screen.getByRole("button", { name: /collapse/i })).toBeInTheDocument()
  })

  it("displays goal in header", () => {
    render(<ProofView goal="waiting_hours(w_mechaber, 6)" />)
    expect(
      screen.getByText(/Proof Explorer: waiting_hours\(w_mechaber, 6\)/)
    ).toBeInTheDocument()
  })

  it("shows goal node type", () => {
    render(<ProofView goal="test_goal" proofTree={mockProofTree} />)
    expect(screen.getByText(/waiting_hours\(w_mechaber, 6\)/)).toBeInTheDocument()
  })

  it("shows rule nodes", () => {
    render(<ProofView goal="test_goal" proofTree={mockProofTree} />)
    expect(
      screen.getByText(/waiting_hours\(W, 6\) :- world\(W, mechaber\)\./)
    ).toBeInTheDocument()
  })

  it("shows fact nodes", () => {
    render(<ProofView goal="test_goal" proofTree={mockProofTree} />)
    expect(screen.getByText(/world\(w_mechaber, mechaber\)\./)).toBeInTheDocument()
  })

  it("shows source nodes when Show Sources is enabled", () => {
    render(<ProofView goal="test_goal" proofTree={mockProofTree} />)
    expect(screen.getByText(/Shulchan Arukh YD 89:1/)).toBeInTheDocument()
  })

  it("has Show Sources checkbox", () => {
    render(<ProofView goal="waiting_hours(w_mechaber, 6)" />)
    expect(screen.getByRole("checkbox", { name: /show sources/i })).toBeInTheDocument()
  })

  it("Show Sources checkbox is checked by default", () => {
    render(<ProofView goal="waiting_hours(w_mechaber, 6)" />)
    const checkbox = screen.getByRole("checkbox", { name: /show sources/i })
    expect(checkbox).toHaveAttribute("data-state", "checked")
  })

  it("hides source nodes when Show Sources is unchecked", () => {
    render(<ProofView goal="test_goal" proofTree={mockProofTree} />)

    // Source should be visible initially
    expect(screen.getByText(/Shulchan Arukh YD 89:1/)).toBeInTheDocument()

    // Uncheck Show Sources
    const checkbox = screen.getByRole("checkbox", { name: /show sources/i })
    fireEvent.click(checkbox)

    // Source should now be hidden
    expect(screen.queryByText(/Shulchan Arukh YD 89:1/)).not.toBeInTheDocument()
  })

  it("collapses all nodes when Collapse All is clicked", () => {
    render(<ProofView goal="test_goal" proofTree={mockProofTree} />)

    // Initially the tree is expanded, so we should see the fact node
    expect(screen.getByText(/world\(w_mechaber, mechaber\)\./)).toBeInTheDocument()

    // Click Collapse All
    const collapseButton = screen.getByRole("button", { name: /collapse/i })
    fireEvent.click(collapseButton)

    // The nested fact node should no longer be visible
    expect(screen.queryByText(/world\(w_mechaber, mechaber\)\./)).not.toBeInTheDocument()
  })

  it("expands all nodes when Expand All is clicked", () => {
    render(<ProofView goal="test_goal" proofTree={mockProofTree} />)

    // First collapse all
    const collapseButton = screen.getByRole("button", { name: /collapse/i })
    fireEvent.click(collapseButton)

    // Verify collapsed
    expect(screen.queryByText(/world\(w_mechaber, mechaber\)\./)).not.toBeInTheDocument()

    // Now expand all
    const expandButton = screen.getByRole("button", { name: /expand/i })
    fireEvent.click(expandButton)

    // Should be visible again
    expect(screen.getByText(/world\(w_mechaber, mechaber\)\./)).toBeInTheDocument()
  })

  it("shows legend with node type labels", () => {
    render(<ProofView goal="waiting_hours(w_mechaber, 6)" />)
    expect(screen.getByText("Goal")).toBeInTheDocument()
    expect(screen.getByText("Rule")).toBeInTheDocument()
    expect(screen.getByText("Fact")).toBeInTheDocument()
    expect(screen.getByText("Source")).toBeInTheDocument()
  })

  it("renders with default mock data when no proofTree provided", () => {
    render(<ProofView goal="waiting_hours(w_mechaber, 6)" />)
    // The mock tree has a rule with world(W, mechaber)
    expect(screen.getByText(/world\(W, mechaber\)/)).toBeInTheDocument()
  })

  it("toggles node expansion when clicking on a node with children", () => {
    render(<ProofView goal="test_goal" proofTree={mockProofTree} />)

    // Find the rule node which has children - it should show the nested goal and fact
    // Use getAllByText since the goal and fact share similar text
    const worldNodes = screen.getAllByText(/world\(w_mechaber, mechaber\)/)
    expect(worldNodes.length).toBeGreaterThan(0)

    // Click on the rule to collapse it
    const ruleNode = screen.getByText(/waiting_hours\(W, 6\) :- world\(W, mechaber\)\./)
    fireEvent.click(ruleNode)

    // After collapsing, the nested goal and fact should not be visible
    expect(screen.queryByText("world(w_mechaber, mechaber).")).not.toBeInTheDocument()
  })
})
