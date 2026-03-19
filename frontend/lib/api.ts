export type TaskSummary = {
  task: {
    id: string
    label: string
    description?: string | null
  }
}

export type EditableSchema = {
  version: number
  sections: Array<{
    id: string
    label: string
    fields: Array<{
      key: string
      type: string
      default?: string | number | boolean | null
    }>
  }>
}

export type JobMetadata = {
  job_id: string
  task_id: string
  status: string
  session_name: string
  source_job_id?: string | null
}

export async function fetchJob(jobId: string): Promise<JobMetadata> {
  const response = await fetch(buildApiUrl(`/api/jobs/${jobId}`), { cache: 'no-store' })
  if (!response.ok) {
    throw new Error('Failed to load job')
  }
  return response.json()
}

export async function fetchJobLogs(jobId: string): Promise<string[]> {
  const response = await fetch(buildApiUrl(`/api/jobs/${jobId}/logs`), { cache: 'no-store' })
  if (!response.ok) {
    throw new Error('Failed to load job logs')
  }
  const body = await response.json()
  return body.lines
}

const DEFAULT_API_BASE_URL = 'http://127.0.0.1:8000'

export function getApiBaseUrl(): string {
  return process.env.NEXT_PUBLIC_API_BASE_URL ?? DEFAULT_API_BASE_URL
}

export function buildApiUrl(path: string, baseUrl = getApiBaseUrl()): string {
  return new URL(path, baseUrl).toString()
}

export async function fetchTasks(): Promise<TaskSummary[]> {
  const response = await fetch(buildApiUrl('/api/tasks'), { cache: 'no-store' })
  if (!response.ok) {
    throw new Error('Failed to load tasks')
  }
  const body = await response.json()
  return body.tasks
}

export async function fetchTaskSchema(taskId: string): Promise<EditableSchema> {
  const response = await fetch(buildApiUrl(`/api/tasks/${taskId}/schema`), { cache: 'no-store' })
  if (!response.ok) {
    throw new Error('Failed to load task schema')
  }
  return response.json()
}

export async function fetchJobs(): Promise<JobMetadata[]> {
  const response = await fetch(buildApiUrl('/api/jobs'), { cache: 'no-store' })
  if (!response.ok) {
    throw new Error('Failed to load jobs')
  }
  const body = await response.json()
  return body.jobs
}

export async function fetchDeleteJob(jobId: string): Promise<void> {
  const response = await fetch(buildApiUrl(`/api/jobs/${jobId}`), { method: 'DELETE' })
  if (!response.ok) {
    throw new Error('Failed to delete job')
  }
}
