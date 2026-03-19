'use client'

import React from 'react'

export function LogViewer({ logs }: { logs: string[] }) {
  return (
    <section>
      <h2>Logs</h2>
      <pre>
        {logs.map((line, i) => (
          <span key={i}>
            {line}
            {i < logs.length - 1 ? '\n' : ''}
          </span>
        ))}
      </pre>
    </section>
  )
}
