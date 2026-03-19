"use client"

import React from 'react'

import { formatRefreshInterval, REFRESH_INTERVAL_OPTIONS } from '../lib/refresh-interval'

export function RefreshIntervalControl({ value, onChange }: { value: number; onChange: (next: number) => void }) {
  return (
    <label className="cr-refresh-control">
      <span>Refresh</span>
      <select className="cr-select" value={value} onChange={(event) => onChange(Number(event.target.value))}>
        {REFRESH_INTERVAL_OPTIONS.map((option) => (
          <option key={option} value={option}>{formatRefreshInterval(option)}</option>
        ))}
      </select>
    </label>
  )
}
