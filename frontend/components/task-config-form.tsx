'use client'

import React, { useMemo, useState } from 'react'

import { buildApiUrl, type EditableSchema } from '../lib/api'
import { RuntimeSummary } from './runtime-summary'

export function TaskConfigForm({ schema, taskId }: { schema: EditableSchema; taskId: string }) {
  const initialValues = useMemo(
    () =>
      Object.fromEntries(
        schema.sections.flatMap((section) =>
          section.fields.map((field) => [`${section.id}.${field.key}`, field.default?.toString() ?? '']),
        ),
      ),
    [schema],
  )
  const [values, setValues] = useState<Record<string, string>>(initialValues)
  const [isSubmitting, setIsSubmitting] = useState(false)

  const commandPreview = useMemo(() => {
    const args = Object.entries(values)
      .filter(([, value]) => value !== '')
      .map(([key, value]) => `--${key.split('.').at(-1)}=${value}`)
      .join(' ')
    return `python scripts/instinct_rl/train.py ${args}`.trim()
  }, [values])

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault()
    if (isSubmitting) return

    setIsSubmitting(true)
    try {
      const payload = {
        task_id: taskId,
        values,
      }
      const response = await fetch(buildApiUrl('/api/jobs'), {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      })
      if (!response.ok) {
        alert('Failed to start training')
        return
      }
      const job = await response.json()
      window.location.href = `/jobs/${job.job_id}`
    } catch {
      alert('Failed to start training')
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      {schema.sections.map((section) => (
        <section key={section.id} id={section.id}>
          <h2>{section.label}</h2>
          {section.fields.map((field) => {
            const fieldKey = `${section.id}.${field.key}`
            return (
              <label key={fieldKey}>
                <span>{field.key}</span>
                <input
                  defaultValue={field.default?.toString() ?? ''}
                  name={fieldKey}
                  onChange={(event) => {
                    const nextValue = event.target.value
                    setValues((current) => ({ ...current, [fieldKey]: nextValue }))
                  }}
                />
              </label>
            )
          })}
        </section>
      ))}
      <RuntimeSummary command={commandPreview} />
      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? 'Starting...' : 'Start Training'}
      </button>
    </form>
  )
}
