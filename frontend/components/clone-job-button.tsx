'use client'

import React from 'react'

import { buildApiUrl } from '../lib/api'

export function CloneJobButton({ jobId }: { jobId: string }) {
  async function handleClone() {
    const response = await fetch(buildApiUrl(`/api/jobs/${jobId}/clone`), { method: 'POST' })
    if (!response.ok) {
      alert('Failed to clone job')
    }
  }

  return (
    <button type="button" onClick={handleClone}>
      Clone Config
    </button>
  )
}
