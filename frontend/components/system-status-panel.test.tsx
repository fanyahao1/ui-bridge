import React from 'react'
import { render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { SystemStatusPanel } from './system-status-panel'

describe('SystemStatusPanel', () => {
  const fetchMock = vi.fn()

  beforeEach(() => {
    fetchMock.mockReset()
    fetchMock
      .mockResolvedValueOnce(
        new Response(JSON.stringify({ status: 'ok' }), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        }),
      )
      .mockResolvedValueOnce(
        new Response(
          JSON.stringify({
            gpus: [
              {
                index: 0,
                name: 'RTX 4090',
                memory_used_mb: 1200,
                memory_total_mb: 24564,
                utilization_gpu_percent: 37,
              },
            ],
          }),
          {
            status: 200,
            headers: { 'Content-Type': 'application/json' },
          },
        ),
      )
    vi.stubGlobal('fetch', fetchMock)
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('shows live health and gpu telemetry with a 5s default refresh', async () => {
    render(<SystemStatusPanel />)

    expect(await screen.findByText(/health ok/i)).toBeInTheDocument()
    expect(screen.getByText(/rtx 4090/i)).toBeInTheDocument()
    expect(screen.getByText(/polling every 5s/i)).toBeInTheDocument()
  })
})
