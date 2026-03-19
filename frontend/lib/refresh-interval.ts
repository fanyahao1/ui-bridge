export const DEFAULT_REFRESH_INTERVAL_MS = 5000
export const REFRESH_INTERVAL_OPTIONS = [2000, 5000, 10000] as const
export const REFRESH_INTERVAL_STORAGE_KEY = 'ui-bridge.refresh-interval-ms'

export type RefreshIntervalOption = (typeof REFRESH_INTERVAL_OPTIONS)[number]

export function parseRefreshInterval(value: string | null): RefreshIntervalOption {
  const parsed = Number(value)
  return REFRESH_INTERVAL_OPTIONS.includes(parsed as RefreshIntervalOption)
    ? (parsed as RefreshIntervalOption)
    : DEFAULT_REFRESH_INTERVAL_MS
}

export function loadRefreshInterval(storage: Storage | null = typeof window === 'undefined' ? null : window.localStorage): RefreshIntervalOption {
  return storage ? parseRefreshInterval(storage.getItem(REFRESH_INTERVAL_STORAGE_KEY)) : DEFAULT_REFRESH_INTERVAL_MS
}

export function saveRefreshInterval(value: number, storage: Storage | null = typeof window === 'undefined' ? null : window.localStorage) {
  if (!storage) return
  storage.setItem(REFRESH_INTERVAL_STORAGE_KEY, String(parseRefreshInterval(String(value))))
}

export function formatRefreshInterval(value: number) {
  return `${Math.round(value / 1000)}s`
}
