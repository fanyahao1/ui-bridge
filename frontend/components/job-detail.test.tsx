import React from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, vi } from 'vitest'

import { JobDetail } from './job-detail'

const sampleJob = {
  job_id: 'job-123',
  task_id: 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
  status: 'running',
  session_name: 'ui-g1',
}

describe('JobDetail', () => {
  const fetchMock = vi.fn(() => Promise.resolve(new Response(null, { status: 200 })))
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

  it('renders stop and force kill actions', () => {
    render(<JobDetail job={sampleJob} logs={['line1']} />)
    expect(screen.getByRole('button', { name: /stop training/i })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /force kill/i })).toBeInTheDocument()
  })

  it('sends job actions to configured backend urls', async () => {
    render(<JobDetail job={sampleJob} logs={['line1']} />)

    fireEvent.click(screen.getByRole('button', { name: /stop training/i }))
    fireEvent.click(screen.getByRole('button', { name: /force kill/i }))
    fireEvent.click(screen.getByRole('button', { name: /clone config/i }))

    await vi.waitFor(() => {
      expect(fetchMock).toHaveBeenCalledTimes(3)
    })

    expect(fetchMock).toHaveBeenNthCalledWith(
      1,
      'http://127.0.0.1:8000/api/jobs/job-123/stop',
      { method: 'POST' },
    )
    expect(fetchMock).toHaveBeenNthCalledWith(
      2,
      'http://127.0.0.1:8000/api/jobs/job-123',
      { method: 'DELETE' },
    )
    expect(fetchMock).toHaveBeenNthCalledWith(
      3,
      'http://127.0.0.1:8000/api/jobs/job-123/clone',
      { method: 'POST' },
    )
  })

  it('shows an alert when stop fails', async () => {
    fetchMock.mockResolvedValueOnce(new Response(null, { status: 500 }))

    render(<JobDetail job={sampleJob} logs={['line1']} />)
    fireEvent.click(screen.getByRole('button', { name: /stop training/i }))

    await vi.waitFor(() => {
      expect(alertMock).toHaveBeenCalledWith('Failed to stop job')
    })
  })

  it('shows an alert when kill fails', async () => {
    fetchMock.mockResolvedValueOnce(new Response(null, { status: 500 }))

    render(<JobDetail job={sampleJob} logs={['line1']} />)
    fireEvent.click(screen.getByRole('button', { name: /force kill/i }))

    await vi.waitFor(() => {
      expect(alertMock).toHaveBeenCalledWith('Failed to kill job')
    })
  })
})
