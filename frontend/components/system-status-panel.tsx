"use client"

import React, { useEffect, useState } from 'react'

import { buildApiUrl } from '../lib/api'
import {
  DEFAULT_REFRESH_INTERVAL_MS,
  formatRefreshInterval,
  loadRefreshInterval,
  parseRefreshInterval,
  saveRefreshInterval,
} from '../lib/refresh-interval'
import { RefreshIntervalControl } from './refresh-interval-control'

type GpuInfo = {
  index: number
  name: string
  memory_used_mb: number
  memory_total_mb: number
  utilization_gpu_percent: number
}

type BadgeTone = 'default' | 'muted' | 'danger'

function getBadgeClassName(tone: BadgeTone) {
  if (tone === 'danger') return 'cr-badge cr-badge-danger'
  if (tone === 'muted') return 'cr-badge cr-badge-muted'
  return 'cr-badge'
}

function parseGpuPayload(payload: unknown): GpuInfo[] {
  if (!payload || typeof payload !== 'object' || !Array.isArray((payload as { gpus?: unknown[] }).gpus)) {
    return []
  }

  return (payload as { gpus: unknown[] }).gpus.filter((gpu): gpu is GpuInfo => {
    if (!gpu || typeof gpu !== 'object') return false
    const candidate = gpu as Record<string, unknown>
    return (
      typeof candidate.index === 'number'
      && typeof candidate.name === 'string'
      && typeof candidate.memory_used_mb === 'number'
      && typeof candidate.memory_total_mb === 'number'
      && typeof candidate.utilization_gpu_percent === 'number'
    )
  })
}

export function SystemStatusPanel() {
  const [refreshIntervalMs, setRefreshIntervalMs] = useState<number>(() => loadRefreshInterval())
  const [healthLabel, setHealthLabel] = useState('Health pending')
  const [healthTone, setHealthTone] = useState<BadgeTone>('muted')
  const [gpuLabel, setGpuLabel] = useState('GPU pending')
  const [gpuTone, setGpuTone] = useState<BadgeTone>('muted')
  const [gpus, setGpus] = useState<GpuInfo[]>([])
  const [lastUpdatedAt, setLastUpdatedAt] = useState<number | null>(null)

  useEffect(() => {
    let active = true
    let timer: ReturnType<typeof setTimeout> | null = null

    const refresh = async () => {
      try {
        const [healthResponse, gpusResponse] = await Promise.all([
          fetch(buildApiUrl('/api/health')),
          fetch(buildApiUrl('/api/gpus')),
        ])

        const healthPayload = healthResponse.ok ? await healthResponse.json().catch(() => null) : null
        const nextHealthLabel = healthResponse.ok && healthPayload?.status === 'ok' ? 'Health ok' : 'Health degraded'
        const nextHealthTone: BadgeTone = nextHealthLabel === 'Health ok' ? 'default' : 'danger'

        let nextGpus: GpuInfo[] = []
        let nextGpuLabel = 'GPU unavailable'
        let nextGpuTone: BadgeTone = 'danger'

        if (gpusResponse.ok) {
          nextGpus = parseGpuPayload(await gpusResponse.json().catch(() => null))
          nextGpuLabel = nextGpus.length > 0 ? `${nextGpus.length} GPU online` : 'No GPU detected'
          nextGpuTone = nextGpus.length > 0 ? 'muted' : 'danger'
        }

        if (!active) return
        setHealthLabel(nextHealthLabel)
        setHealthTone(nextHealthTone)
        setGpuLabel(nextGpuLabel)
        setGpuTone(nextGpuTone)
        setGpus(nextGpus)
        setLastUpdatedAt(Date.now())
      } catch {
        if (!active) return
        setHealthLabel('Health offline')
        setHealthTone('danger')
        setGpuLabel('GPU offline')
        setGpuTone('danger')
        setGpus([])
      } finally {
        if (active) timer = setTimeout(refresh, refreshIntervalMs)
      }
    }

    void refresh()

    return () => {
      active = false
      if (timer) clearTimeout(timer)
    }
  }, [refreshIntervalMs])

  function handleRefreshIntervalChange(nextValue: number) {
    const normalized = parseRefreshInterval(String(nextValue))
    setRefreshIntervalMs(normalized)
    saveRefreshInterval(normalized)
  }

  return (
    <div className="cr-stack">
      <div className="cr-system-header">
        <div>
          <div className="cr-kicker">System</div>
          <p className="cr-muted" style={{ margin: '8px 0 0' }}>
            Health and GPU telemetry stay visible here while tasks and jobs pages update independently.
          </p>
        </div>
        <RefreshIntervalControl value={refreshIntervalMs} onChange={handleRefreshIntervalChange} />
      </div>

      <div className="cr-actions">
        <span className={getBadgeClassName(healthTone)}>{healthLabel}</span>
        <span className={getBadgeClassName(gpuTone)}>{gpuLabel}</span>
        <span className="cr-badge cr-badge-muted">Polling every {formatRefreshInterval(refreshIntervalMs)}</span>
      </div>

      <p className="cr-muted" style={{ margin: 0 }}>
        {lastUpdatedAt ? `Last updated ${new Date(lastUpdatedAt).toLocaleTimeString()}` : 'Last updated pending'}
      </p>

      {gpus.length > 0 ? (
        <div className="cr-system-gpu-list">
          {gpus.map((gpu) => (
            <div key={gpu.index} className="cr-system-gpu-row">
              <div className="cr-system-gpu-meta">
                <strong>{gpu.name}</strong>
                <span className="cr-muted">GPU {gpu.index}</span>
              </div>
              <div className="cr-system-gpu-stats">
                <span>{gpu.memory_used_mb}/{gpu.memory_total_mb} MB</span>
                <span>{gpu.utilization_gpu_percent}% util</span>
              </div>
            </div>
          ))}
        </div>
      ) : null}

      {gpus.length === 0 && gpuLabel === 'No GPU detected' ? <p className="cr-muted" style={{ margin: 0 }}>No GPU detected</p> : null}
    </div>
  )
}
