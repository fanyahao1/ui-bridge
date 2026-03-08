'use client'

import React from 'react'

export function CloneJobButton({ jobId }: { jobId: string }) {
  async function handleClone() {
    await fetch(`/api/jobs/${jobId}/clone`, { method: 'POST' })
  }

  return (
    <button type="button" onClick={handleClone}>
      Clone Config
    </button>
  )
}
