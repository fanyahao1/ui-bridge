'use client'

import React from 'react'

import { buildApiUrl, type JobMetadata } from '../lib/api'
import { CloneJobButton } from './clone-job-button'
import { LogViewer } from './log-viewer'

export function JobDetail({ job, logs }: { job: JobMetadata; logs: string[] }) {
  async function stopJob() {
    const response = await fetch(buildApiUrl(`/api/jobs/${job.job_id}/stop`), { method: 'POST' })
    if (!response.ok) {
      alert('Failed to stop job')
    }
  }

  async function killJob() {
    const response = await fetch(buildApiUrl(`/api/jobs/${job.job_id}`), { method: 'DELETE' })
    if (!response.ok) {
      alert('Failed to kill job')
    }
  }

  return (
    <section>
      <h1>{job.job_id}</h1>
      <p>Status: {job.status}</p>
      <p>Task: {job.task_id}</p>
      <p>tmux attach -t {job.session_name}</p>
      <button type="button" onClick={stopJob}>
        Stop Training
      </button>
      <button type="button" onClick={killJob}>
        Force Kill
      </button>
      <CloneJobButton jobId={job.job_id} />
      <LogViewer logs={logs} />
    </section>
  )
}
