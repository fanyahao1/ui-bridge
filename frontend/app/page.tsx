import React from 'react'
import Link from 'next/link'

import { SystemStatusPanel } from '../components/system-status-panel'

export default function HomePage() {
  return (
    <main className="cr-card cr-stack">
      <div className="cr-stack">
        <div className="cr-kicker">Operations</div>
        <div className="cr-stack">
          <h1>Training Command Center</h1>
          <p className="cr-muted" style={{ margin: 0 }}>
            Launch Isaac Lab workloads, track active runs, and keep live system telemetry in view from one workspace.
          </p>
        </div>
      </div>

      <div className="cr-stack">
        <div className="cr-actions">
          <Link href="/tasks" className="cr-button">
            Browse Tasks
          </Link>
          <Link href="/jobs" className="cr-button">
            View Jobs
          </Link>
        </div>

        <div className="cr-stack">
          <div>
            <strong>Task registry</strong>
            <p className="cr-muted" style={{ margin: '4px 0 0' }}>
              Review available manifests and launch configurations before starting a run.
            </p>
          </div>
          <div>
            <strong>Job supervision</strong>
            <p className="cr-muted" style={{ margin: '4px 0 0' }}>
              Inspect active jobs, logs, and runtime artifacts from the jobs dashboard.
            </p>
          </div>
          <div>
            <strong>Live telemetry</strong>
            <p className="cr-muted" style={{ margin: '4px 0 0' }}>
              Keep backend health and GPU availability visible while navigating the bridge.
            </p>
          </div>
        </div>
      </div>

      <SystemStatusPanel />
    </main>
  )
}
