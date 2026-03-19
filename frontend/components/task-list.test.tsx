import React from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { TaskList } from './task-list'

const tasks = [
  { task: { id: 'Task-A', label: 'Plane Run', description: 'Baseline run' }, schema_url: '/a' },
  { task: { id: 'Task-B', label: 'Stairs Run', description: 'Terrain run' }, schema_url: '/b' },
]

describe('TaskList', () => {
  it('filters tasks by search input and keeps retry affordances in error mode', () => {
    const { rerender } = render(<TaskList tasks={tasks} />)

    fireEvent.change(screen.getByPlaceholderText(/search tasks/i), { target: { value: 'stairs' } })

    expect(screen.getByText(/stairs run/i)).toBeInTheDocument()
    expect(screen.queryByText(/plane run/i)).toBeNull()

    rerender(<TaskList tasks={[]} error="Backend offline" />)

    expect(screen.getByText(/task registry unavailable/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /retry/i })).toBeInTheDocument()
  })

  it('shows registry totals and a guided empty-search state in the refreshed layout', () => {
    render(<TaskList tasks={tasks} />)

    expect(screen.getByText(/2 registered tasks/i)).toBeInTheDocument()

    fireEvent.change(screen.getByPlaceholderText(/search tasks/i), { target: { value: 'missing' } })

    expect(screen.getByText(/no tasks match the current search/i)).toBeInTheDocument()
    expect(screen.getByText(/clear the search or browse the full registry/i)).toBeInTheDocument()
  })
})
