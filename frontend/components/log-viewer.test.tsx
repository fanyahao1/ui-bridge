import React from 'react'
import { render, screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'

import { LogViewer } from './log-viewer'

const sampleLogs = ['line one', 'line two']

describe('LogViewer', () => {
  it('renders log lines', () => {
    render(<LogViewer logs={sampleLogs} />)

    expect(screen.getByText('line one')).toBeInTheDocument()
    expect(screen.getByText('line two')).toBeInTheDocument()
    expect(screen.getByRole('heading', { level: 2, name: 'Logs' })).toBeInTheDocument()
  })
})
