import React from 'react'
import { act, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { JobList } from './job-list'

const { fetchJobsMock } = vi.hoisted(() => ({ fetchJobsMock: vi.fn() }))

vi.mock('../lib/api', async () => {
  const actual = await vi.importActual<typeof import('../lib/api')>('../lib/api')
  return {
    ...actual,
    fetchJobs: fetchJobsMock,
  }
})

const sampleJobs = [
  {
    job_id: 'job-123',
    task_id: 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
    status: 'running',
    session_name: 'ui-g1',
    runtime_dir: '/tmp/job-123',
    workdir: '/tmp',
    command: ['python', 'train.py'],
    env: {},
    override_file: null,
    source_job_id: null,
    created_at: '2026-03-18T10:00:00Z',
    started_at: null,
    ended_at: null,
    exit_code: null,
  },
]

async function flushMicrotasks() {
  await act(async () => {
    await Promise.resolve()
    await Promise.resolve()
  })
}

async function advance(ms: number) {
  await act(async () => {
    await vi.advanceTimersByTimeAsync(ms)
  })
}

describe('JobList', () => {
  beforeEach(() => {
    vi.useFakeTimers()
    fetchJobsMock.mockReset()
    fetchJobsMock.mockResolvedValue(sampleJobs)
    window.localStorage.clear()
  })

  afterEach(() => {
    vi.useRealTimers()
    vi.clearAllMocks()
  })

  it('polls every 5s by default and updates polling when refresh interval changes', async () => {
    render(<JobList jobs={sampleJobs} />)

    expect(screen.getByText(/polling every 5s/i)).toBeInTheDocument()

    await flushMicrotasks()
    expect(fetchJobsMock).toHaveBeenCalledTimes(1)

    await advance(4999)
    expect(fetchJobsMock).toHaveBeenCalledTimes(1)

    await advance(1)
    expect(fetchJobsMock).toHaveBeenCalledTimes(2)

    fireEvent.change(screen.getByLabelText(/^refresh$/i), { target: { value: '2000' } })

    expect(window.localStorage.getItem('ui-bridge.refresh-interval-ms')).toBe('2000')
    expect(screen.getByText(/polling every 2s/i)).toBeInTheDocument()

    await flushMicrotasks()
    expect(fetchJobsMock).toHaveBeenCalledTimes(3)

    await advance(1999)
    expect(fetchJobsMock).toHaveBeenCalledTimes(3)

    await advance(1)
    expect(fetchJobsMock).toHaveBeenCalledTimes(4)
  })

  it('loads saved refresh interval from localStorage', async () => {
    window.localStorage.setItem('ui-bridge.refresh-interval-ms', '10000')

    render(<JobList jobs={sampleJobs} />)

    expect(screen.getByText(/polling every 10s/i)).toBeInTheDocument()
    expect((screen.getByLabelText(/^refresh$/i) as HTMLSelectElement).value).toBe('10000')

    await flushMicrotasks()
    expect(fetchJobsMock).toHaveBeenCalledTimes(1)

    await advance(9999)
    expect(fetchJobsMock).toHaveBeenCalledTimes(1)

    await advance(1)
    expect(fetchJobsMock).toHaveBeenCalledTimes(2)
  })
})
