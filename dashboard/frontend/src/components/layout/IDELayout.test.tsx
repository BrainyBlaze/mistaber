// dashboard/frontend/src/components/layout/IDELayout.test.tsx
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import { IDELayout } from './IDELayout'

// Mock the panel components
vi.mock('react-resizable-panels', () => ({
  Panel: ({ children }: { children: React.ReactNode }) => <div data-testid="panel">{children}</div>,
  PanelGroup: ({ children }: { children: React.ReactNode }) => <div data-testid="panel-group">{children}</div>,
  PanelResizeHandle: () => <div data-testid="resize-handle" />,
}))

describe('IDELayout', () => {
  it('renders activity bar', () => {
    render(
      <IDELayout
        sidebar={<div>Sidebar</div>}
        editor={<div>Editor</div>}
        terminal={<div>Terminal</div>}
      />
    )
    expect(screen.getByRole('button', { name: /explorer/i })).toBeInTheDocument()
  })

  it('renders all panels', () => {
    render(
      <IDELayout
        sidebar={<div>Sidebar Content</div>}
        editor={<div>Editor Content</div>}
        terminal={<div>Terminal Content</div>}
      />
    )
    expect(screen.getByText('Sidebar Content')).toBeInTheDocument()
    expect(screen.getByText('Editor Content')).toBeInTheDocument()
    expect(screen.getByText('Terminal Content')).toBeInTheDocument()
  })

  it('renders resize handles', () => {
    render(
      <IDELayout
        sidebar={<div>Sidebar</div>}
        editor={<div>Editor</div>}
        terminal={<div>Terminal</div>}
      />
    )
    const handles = screen.getAllByTestId('resize-handle')
    expect(handles.length).toBeGreaterThanOrEqual(2) // sidebar and terminal handles
  })

  it('toggles sidebar visibility when clicking same panel twice', () => {
    render(
      <IDELayout
        sidebar={<div>Sidebar Content</div>}
        editor={<div>Editor</div>}
        terminal={<div>Terminal</div>}
      />
    )
    // Sidebar should be visible initially
    expect(screen.getByText('Sidebar Content')).toBeInTheDocument()

    // Click explorer (same as active) to hide sidebar
    const explorerBtn = screen.getByRole('button', { name: /explorer/i })
    fireEvent.click(explorerBtn)

    // Sidebar should now be hidden
    expect(screen.queryByText('Sidebar Content')).not.toBeInTheDocument()

    // Click again to show sidebar
    fireEvent.click(explorerBtn)
    expect(screen.getByText('Sidebar Content')).toBeInTheDocument()
  })

  it('shows sidebar when clicking different panel', () => {
    render(
      <IDELayout
        sidebar={<div>Sidebar Content</div>}
        editor={<div>Editor</div>}
        terminal={<div>Terminal</div>}
      />
    )
    // Hide sidebar first
    const explorerBtn = screen.getByRole('button', { name: /explorer/i })
    fireEvent.click(explorerBtn)
    expect(screen.queryByText('Sidebar Content')).not.toBeInTheDocument()

    // Click different panel to show sidebar
    const searchBtn = screen.getByRole('button', { name: /search/i })
    fireEvent.click(searchBtn)
    expect(screen.getByText('Sidebar Content')).toBeInTheDocument()
  })
})
