import React from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, vi } from 'vitest'

import { CloneJobButton } from './clone-job-button'

describe('CloneJobButton', () => {
  const fetchMock = vi.fn(() => Promise.resolve(new Response(null, { status: 201 })))
  const alertMock = vi.fn()

  beforeEach(() => {
    vi.stubGlobal('fetch', fetchMock)
    vi.stubGlobal('alert', alertMock)
    fetchMock.mockClear()
    alertMock.mockClear()
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('calls the clone endpoint', async () => {
    render(<CloneJobButton jobId="job-123" />)

    fireEvent.click(screen.getByRole('button', { name: /clone config/i }))

    await vi.waitFor(() => {
      expect(fetchMock).toHaveBeenCalledWith(
        'http://127.0.0.1:8000/api/jobs/job-123/clone',
        { method: 'POST' },
      )
    })
  })

  it('shows an alert when clone fails', async () => {
    fetchMock.mockResolvedValueOnce(new Response(null, { status: 500 }))

    render(<CloneJobButton jobId="job-123" />)
    fireEvent.click(screen.getByRole('button', { name: /clone config/i }))

    await vi.waitFor(() => {
      expect(alertMock).toHaveBeenCalledWith('Failed to clone job')
    })
  })
})
