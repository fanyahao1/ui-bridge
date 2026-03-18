import React from 'react'
import { act, fireEvent, render, screen } from '@testing-library/react'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

import { TaskConfigForm } from './task-config-form'

const sampleSchema = {
  version: 1,
  sections: [
    {
      id: 'runtime.execution',
      label: 'Runtime',
      fields: [
        { key: 'gpu_id', type: 'string', default: '0', override: null },
        { key: 'seed', type: 'int', default: 42, override: null },
      ],
    },
  ],
}
const sampleTaskId = 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0'
const sampleTrainingPython = '/opt/instinct/bin/python'

async function flushMicrotasks() {
  await act(async () => {
    await Promise.resolve()
    await Promise.resolve()
  })
}

describe('TaskConfigForm', () => {
  let fetchMock: ReturnType<typeof vi.fn>
  let alertMock: ReturnType<typeof vi.fn>
  let originalLocation: Location

  beforeEach(() => {
    fetchMock = vi.fn()
    alertMock = vi.fn()
    vi.stubGlobal('fetch', fetchMock)
    vi.stubGlobal('alert', alertMock)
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
    render(<TaskConfigForm schema={sampleSchema} taskId={sampleTaskId} trainingPython={sampleTrainingPython} />)
    expect(screen.getByRole('heading', { level: 2, name: 'Runtime' })).toBeInTheDocument()
    expect(screen.getByText(sampleTrainingPython)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /start training/i })).toBeInTheDocument()
  })

  it('submits form data to create job on button click', async () => {
    fetchMock.mockResolvedValue(new Response(JSON.stringify({ job_id: 'job-123', status: 'running' }), { status: 201 }))

    render(<TaskConfigForm schema={sampleSchema} taskId={sampleTaskId} trainingPython={sampleTrainingPython} />)
    fireEvent.click(screen.getByRole('button', { name: /start training/i }))

    await flushMicrotasks()

    expect(fetchMock).toHaveBeenCalledWith(
      'http://127.0.0.1:8000/api/jobs',
      expect.objectContaining({
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
      }),
    )
  })

  it('sends correct task_id and values in payload', async () => {
    fetchMock.mockResolvedValue(new Response(JSON.stringify({ job_id: 'job-123', status: 'running' }), { status: 201 }))

    render(<TaskConfigForm schema={sampleSchema} taskId={sampleTaskId} trainingPython={sampleTrainingPython} />)
    fireEvent.click(screen.getByRole('button', { name: /start training/i }))

    await flushMicrotasks()

    const call = fetchMock.mock.calls[0]
    const payload = JSON.parse(call[1].body)
    expect(payload.task_id).toBe(sampleTaskId)
    expect(payload.values).toBeDefined()
    expect(payload.values).toHaveProperty('runtime.execution.gpu_id', '0')
    expect(payload.values).toHaveProperty('runtime.execution.seed', '42')
  })

  it('handles fetch error gracefully', async () => {
    fetchMock.mockResolvedValue(new Response(null, { status: 500 }))

    render(<TaskConfigForm schema={sampleSchema} taskId={sampleTaskId} trainingPython={sampleTrainingPython} />)
    fireEvent.click(screen.getByRole('button', { name: /start training/i }))

    await flushMicrotasks()

    expect(fetchMock).toHaveBeenCalled()
    expect(alertMock).toHaveBeenCalledWith('Failed to start training')
  })
})
