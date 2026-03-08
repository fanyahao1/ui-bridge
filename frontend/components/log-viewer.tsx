import React from 'react'

export function LogViewer({ logs }: { logs: string[] }) {
  return (
    <section>
      <h2>Logs</h2>
      <pre>{logs.join('\n')}</pre>
    </section>
  )
}
