import React from 'react'

type RuntimeSummaryProps = {
  command: string
  statusMessage?: string | null
}

export function RuntimeSummary({ command, statusMessage }: RuntimeSummaryProps) {
  return (
    <section>
      <h2>Command Preview</h2>
      <pre>{command}</pre>
      {statusMessage ? <p>{statusMessage}</p> : null}
    </section>
  )
}
