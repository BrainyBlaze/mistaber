import { render, screen } from "@testing-library/react"
import { describe, it, expect } from "vitest"
import { SideBySideView } from "./SideBySideView"

describe("SideBySideView", () => {
  it("renders source and rules panels", () => {
    render(<SideBySideView seif="YD_89_1" />)
    expect(screen.getByText(/source text/i)).toBeInTheDocument()
    expect(screen.getByText(/encoded rules/i)).toBeInTheDocument()
  })

  it("has synchronized scroll toggle", () => {
    render(<SideBySideView seif="YD_89_1" />)
    expect(screen.getByRole("checkbox", { name: /sync scroll/i })).toBeInTheDocument()
  })

  it("displays formatted seif in header", () => {
    render(<SideBySideView seif="YD_89_1" />)
    expect(screen.getByText(/side-by-side view: yd 89:1/i)).toBeInTheDocument()
  })

  it("shows Hebrew source text", () => {
    render(<SideBySideView seif="YD_89_1" />)
    expect(screen.getByText(/שולחן ערוך/)).toBeInTheDocument()
  })

  it("shows English translation", () => {
    render(<SideBySideView seif="YD_89_1" />)
    expect(screen.getByText(/english translation/i)).toBeInTheDocument()
  })

  it("shows encoded ASP rules", () => {
    render(<SideBySideView seif="YD_89_1" />)
    expect(screen.getByText(/waiting_required/)).toBeInTheDocument()
  })

  it("sync scroll checkbox is checked by default", () => {
    render(<SideBySideView seif="YD_89_1" />)
    const checkbox = screen.getByRole("checkbox", { name: /sync scroll/i })
    expect(checkbox).toHaveAttribute("data-state", "checked")
  })
})
