import { render, screen } from "@testing-library/react"
import { describe, it, expect } from "vitest"
import { Sidebar } from "./Sidebar"

describe("Sidebar", () => {
  it("renders all panels", () => {
    render(<Sidebar />)
    expect(screen.getByText(/explorer/i)).toBeInTheDocument()
    expect(screen.getByText(/worlds/i)).toBeInTheDocument()
    expect(screen.getByText(/sessions/i)).toBeInTheDocument()
    expect(screen.getByText(/coverage/i)).toBeInTheDocument()
  })

  it("renders search input", () => {
    render(<Sidebar />)
    expect(screen.getByPlaceholderText(/search/i)).toBeInTheDocument()
  })

  it("renders file explorer items", () => {
    render(<Sidebar />)
    expect(screen.getByText(".mistaber-artifacts")).toBeInTheDocument()
    expect(screen.getByText("mistaber/ontology")).toBeInTheDocument()
  })

  it("renders world options", () => {
    render(<Sidebar />)
    expect(screen.getByText("w_mechaber")).toBeInTheDocument()
    expect(screen.getByText("w_rama")).toBeInTheDocument()
  })

  it("renders sessions", () => {
    render(<Sidebar />)
    expect(screen.getByText("YD 89:1")).toBeInTheDocument()
  })

  it("renders coverage metrics", () => {
    render(<Sidebar />)
    expect(screen.getByText("Code:")).toBeInTheDocument()
    expect(screen.getByText("Feature:")).toBeInTheDocument()
    expect(screen.getByText("API:")).toBeInTheDocument()
  })
})
