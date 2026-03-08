'use client'

import React from 'react'

import { buildApiUrl } from '../lib/api'

export function CloneJobButton({ jobId }: { jobId: string }) {
  async function handleClone() {
    await fetch(buildApiUrl(`/api/jobs/${jobId}/clone`), { method: 'POST' })
  }

  return (
    <button type="button" onClick={handleClone}>
      Clone Config
    </button>
  )
}
