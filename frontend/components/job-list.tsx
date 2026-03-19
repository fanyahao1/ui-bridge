'use client'

import Link from 'next/link'
import React, { useEffect, useState } from 'react'

import { RefreshIntervalControl } from './refresh-interval-control'
import { fetchDeleteJob, fetchJobs, type JobMetadata } from '../lib/api'
import {
  DEFAULT_REFRESH_INTERVAL_MS,
  formatRefreshInterval,
  loadRefreshInterval,
  parseRefreshInterval,
  saveRefreshInterval,
} from '../lib/refresh-interval'

export function JobList({ jobs }: { jobs: JobMetadata[] }) {
  const [liveJobs, setLiveJobs] = useState(jobs)
  const [refreshIntervalMs, setRefreshIntervalMs] = useState(() => loadRefreshInterval())
  const [deletingJobId, setDeletingJobId] = useState<string | null>(null)

  useEffect(() => {
    setLiveJobs(jobs)
  }, [jobs])

  useEffect(() => {
    let isCancelled = false

    async function refreshJobs() {
      try {
        const nextJobs = await fetchJobs()
        if (!isCancelled) {
          setLiveJobs(nextJobs)
        }
      } catch (pollError) {
        if (!isCancelled) {
          console.error(pollError)
        }
      }
    }

    void refreshJobs()
    const intervalId = window.setInterval(() => {
      void refreshJobs()
    }, refreshIntervalMs)

    return () => {
      isCancelled = true
      window.clearInterval(intervalId)
    }
  }, [refreshIntervalMs])

  function handleRefreshIntervalChange(nextValue: number) {
    saveRefreshInterval(nextValue)
    setRefreshIntervalMs(parseRefreshInterval(String(nextValue)))
  }

  async function handleDeleteJob(jobId: string) {
    const confirmed = window.confirm(`Delete job ${jobId}? This will remove the job from the runtime list.`)
    if (!confirmed) {
      return
    }

    setDeletingJobId(jobId)

    try {
      await fetchDeleteJob(jobId)
      const nextJobs = await fetchJobs()
      setLiveJobs(nextJobs)
    } catch (deleteError) {
      alert(deleteError instanceof Error ? deleteError.message : 'Failed to delete job')
    } finally {
      setDeletingJobId((currentJobId) => (currentJobId === jobId ? null : currentJobId))
    }
  }

  return (
    <section className="cr-stack">
      <div className="cr-stack">
        <RefreshIntervalControl value={refreshIntervalMs} onChange={handleRefreshIntervalChange} />
        <p>Polling every {formatRefreshInterval(refreshIntervalMs)}</p>
      </div>
      <ul>
        {liveJobs.map((job) => {
          const isDeleting = deletingJobId === job.job_id

          return (
            <li key={job.job_id}>
              <Link href={`/jobs/${encodeURIComponent(job.job_id)}`}>{job.job_id}</Link>
              <div>{job.task_id}</div>
              <div>{job.status}</div>
              <button
                type="button"
                className="cr-button cr-button-danger"
                disabled={isDeleting}
                onClick={() => void handleDeleteJob(job.job_id)}
              >
                {isDeleting ? 'Deleting…' : 'Delete'}
              </button>
            </li>
          )
        })}
      </ul>
    </section>
  )
}
