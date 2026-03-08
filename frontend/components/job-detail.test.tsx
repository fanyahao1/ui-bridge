import React from 'react'
import { render, screen } from '@testing-library/react'

import { JobDetail } from './job-detail'

const sampleJob = {
  job_id: 'job-123',
  task_id: 'Instinct-Shadowing-WholeBody-Plane-G1-Play-v0',
  status: 'running',
  session_name: 'ui-g1',
}

it('renders stop and force kill actions', () => {
  render(<JobDetail job={sampleJob} logs={['line1']} />)
  expect(screen.getByRole('button', { name: /stop training/i })).toBeInTheDocument()
  expect(screen.getByRole('button', { name: /force kill/i })).toBeInTheDocument()
})
