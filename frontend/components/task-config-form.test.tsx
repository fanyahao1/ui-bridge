import React from 'react'
import { fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, vi } from 'vitest'
import { TaskConfigForm } from './task-config-form'

const sampleSchema = {
  version: 1,
  sections: [
    {
      id: 'runtime.execution',
      label: 'Runtime',
      fields: [
        { key: 'gpu_id', type: 'string', default: '0' },
        { key: 'seed', type: 'int', default: 42 },
      ],
    },
  ],
}
const sampleTaskId = 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0'

describe('TaskConfigForm', () => {
  let fetchMock: ReturnType<typeof vi.fn>
  let originalLocation: Location

  beforeEach(() => {
    fetchMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    originalLocation = window.location
    vi.stubGlobal('window', {
      ...window,
      location: { ...originalLocation, href: '' },
    })
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('renders runtime section and launch button', () => {
    render(<TaskConfigForm schema={sampleSchema} taskId={sampleTaskId} />)
    expect(screen.getByText('Runtime')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /start training/i })).toBeInTheDocument()
  })

  it('submits form data to create job on button click', async () => {
    fetchMock.mockResolvedValue(
      new Response(JSON.stringify({ job_id: 'job-123', status: 'running' }), { status: 201 })
    )

    render(<TaskConfigForm schema={sampleSchema} taskId={sampleTaskId} />)
    fireEvent.click(screen.getByRole('button', { name: /start training/i }))

    // Wait for the promise to resolve
    await new Promise((resolve) => setTimeout(resolve, 10))

    expect(fetchMock).toHaveBeenCalledWith(
      'http://127.0.0.1:8000/api/jobs',
      expect.objectContaining({
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
      })
    )
  })

  it('sends correct task_id and values in payload', async () => {
    fetchMock.mockResolvedValue(
      new Response(JSON.stringify({ job_id: 'job-123', status: 'running' }), { status: 201 })
    )

    render(<TaskConfigForm schema={sampleSchema} taskId={sampleTaskId} />)
    fireEvent.click(screen.getByRole('button', { name: /start training/i }))

    await new Promise((resolve) => setTimeout(resolve, 10))

    const call = fetchMock.mock.calls[0]
    const payload = JSON.parse(call[1].body)
    expect(payload.task_id).toBe(sampleTaskId)
    expect(payload.values).toBeDefined()
    expect(payload.values).toHaveProperty('runtime.execution.gpu_id', '0')
    expect(payload.values).toHaveProperty('runtime.execution.seed', '42')
  })

  it('handles fetch error gracefully', async () => {
    fetchMock.mockResolvedValue(new Response(null, { status: 500 }))

    render(<TaskConfigForm schema={sampleSchema} taskId={sampleTaskId} />)
    fireEvent.click(screen.getByRole('button', { name: /start training/i }))

    await new Promise((resolve) => setTimeout(resolve, 10))

    expect(fetchMock).toHaveBeenCalled()
  })
})
