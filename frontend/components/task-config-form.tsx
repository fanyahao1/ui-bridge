'use client'

import React, { useMemo, useState } from 'react'

import type { EditableSchema } from '../lib/api'
import { RuntimeSummary } from './runtime-summary'

export function TaskConfigForm({ schema }: { schema: EditableSchema }) {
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

  const commandPreview = useMemo(() => {
    const args = Object.entries(values)
      .filter(([, value]) => value !== '')
      .map(([key, value]) => `--${key.split('.').at(-1)}=${value}`)
      .join(' ')
    return `python scripts/instinct_rl/train.py ${args}`.trim()
  }, [values])

  return (
    <form>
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
      <button type="submit">Start Training</button>
    </form>
  )
}
