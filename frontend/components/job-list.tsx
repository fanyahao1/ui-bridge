import React from 'react'

import type { JobMetadata } from '../lib/api'

export function JobList({ jobs }: { jobs: JobMetadata[] }) {
  return (
    <ul>
      {jobs.map((job) => (
        <li key={job.job_id}>
          <a href={`/jobs/${job.job_id}`}>{job.job_id}</a>
          <div>{job.task_id}</div>
          <div>{job.status}</div>
        </li>
      ))}
    </ul>
  )
}
