import React from 'react'
import { act, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { LogViewer } from './log-viewer'

const sampleLogs = ['line one', 'line two']

async function advance(ms: number) {
  await act(async () => {
    await vi.advanceTimersByTimeAsync(ms)
  })
}

describe('LogViewer', () => {
  const fetchMock = vi.fn()

  beforeEach(() => {
    vi.useFakeTimers()
    fetchMock.mockReset()
    fetchMock.mockResolvedValue(
      new Response(JSON.stringify({ lines: sampleLogs }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' },
      }),
    )
    vi.stubGlobal('fetch', fetchMock)
    window.localStorage.clear()
  })

  afterEach(() => {
    vi.useRealTimers()
    vi.unstubAllGlobals()
  })

  it('uses saved refresh interval for log polling', async () => {
    window.localStorage.setItem('ui-bridge.refresh-interval-ms', '10000')

    render(<LogViewer jobId="job-123" logs={sampleLogs} />)

    expect(screen.getByText(/polling every 10s/i)).toBeInTheDocument()

    await advance(9999)
    expect(fetchMock).toHaveBeenCalledTimes(0)

    await advance(1)
    expect(fetchMock).toHaveBeenCalledTimes(1)
  })
})
