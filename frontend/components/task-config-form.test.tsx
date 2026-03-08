import React from 'react'
import { render, screen } from '@testing-library/react'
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

it('renders runtime section and launch button', () => {
  render(<TaskConfigForm schema={sampleSchema} />)
  expect(screen.getByText('Runtime')).toBeInTheDocument()
  expect(screen.getByRole('button', { name: /start training/i })).toBeInTheDocument()
})
