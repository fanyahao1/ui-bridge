import React from 'react'
import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import HomePage from './page'

describe('HomePage', () => {
  it('surfaces the premium operations overview and primary navigation', () => {
    render(<HomePage />)

    expect(screen.getByRole('heading', { level: 1, name: /training command center/i })).toBeInTheDocument()
    expect(screen.getByRole('link', { name: /browse tasks/i })).toHaveAttribute('href', '/tasks')
    expect(screen.getByRole('link', { name: /view jobs/i })).toHaveAttribute('href', '/jobs')
    expect(screen.getByText(/task registry/i)).toBeInTheDocument()
    expect(screen.getByText(/job supervision/i)).toBeInTheDocument()
    expect(screen.getByText(/live telemetry/i)).toBeInTheDocument()
  })
})
