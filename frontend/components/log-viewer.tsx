'use client'

import React, { useEffect, useState } from 'react'

import { fetchJobLogs } from '../lib/api'
import {
  DEFAULT_REFRESH_INTERVAL_MS,
  formatRefreshInterval,
  loadRefreshInterval,
  parseRefreshInterval,
  saveRefreshInterval,
} from '../lib/refresh-interval'

interface LogViewerProps {
  jobId: string
  initialLogs: string[]
}

export function LogViewer({ jobId, initialLogs }: LogViewerProps) {
  const [logs, setLogs] = useState(initialLogs)
  const [refreshIntervalMs, setRefreshIntervalMs] = useState(() => loadRefreshInterval())

  useEffect(() => {
    let isCancelled = false

    async function refreshLogs() {
      try {
        const nextLogs = await fetchJobLogs(jobId)
        if (!isCancelled) {
          setLogs(nextLogs)
        }
      } catch (err) {
        if (!isCancelled) {
          console.error(err)
        }
      }
    }

    void refreshLogs()
    const intervalId = window.setInterval(() => {
      void refreshLogs()
    }, refreshIntervalMs)

    return () => {
      isCancelled = true
      window.clearInterval(intervalId)
    }
  }, [jobId, refreshIntervalMs])

  function handleRefreshIntervalChange(nextValue: number) {
    saveRefreshInterval(nextValue)
    setRefreshIntervalMs(parseRefreshInterval(String(nextValue)))
  }

  return (
    <section>
      <h2>Logs</h2>
      <p>polling every {formatRefreshInterval(refreshIntervalMs)}</p>
      <button type="button" onClick={() => void handleRefreshIntervalChange(refreshIntervalMs)}>
        Refresh
      </button>
      <pre>{logs.join('\n')}</pre>
    </section>
  )
}
