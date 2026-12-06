export type MetricKind = 'boolean' | 'count' | 'number' | 'duration'
export type MetricSource = 'manual' | 'activity'
export type Aggregation = 'count' | 'sum_distance_km' | 'sum_duration_min' | 'sum_elevation_m'

export interface ActivityFilter {
  provider?: string | null
  types?: string[]
  aggregation?: Aggregation
}

export interface MetricInput {
  name: string
  description: string
  kind: MetricKind
  unit: string
  goal: number | null
  color: string
  icon: string
  source: MetricSource
  activity_filter: ActivityFilter | null
  archived?: boolean
}

export interface Metric extends MetricInput {
  id: number
  created_at: string
  archived: boolean
}

export interface Entry {
  day: string
  value: number
  note: string
}

export interface MetricStats {
  current_streak: number
  longest_streak: number
  days_done: number
  days_in_range: number
  completion_rate: number
  total: number
  average: number
  start: string
  end: string
}

export interface IntegrationStatus {
  provider: string
  configured: boolean
  connected: boolean
  athlete_name: string
  last_synced_at: string | null
  activity_count: number
}

async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const res = await fetch(`/api${path}`, {
    method,
    headers: body !== undefined ? { 'Content-Type': 'application/json' } : undefined,
    body: body !== undefined ? JSON.stringify(body) : undefined,
  })
  if (!res.ok) {
    let detail = res.statusText
    try {
      detail = (await res.json()).detail ?? detail
    } catch {
      /* not json */
    }
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail))
  }
  return res.status === 204 ? (undefined as T) : res.json()
}

const range = (start?: string, end?: string) => {
  const q = new URLSearchParams()
  if (start) q.set('start', start)
  if (end) q.set('end', end)
  const s = q.toString()
  return s ? `?${s}` : ''
}

export const api = {
  listMetrics: () => request<Metric[]>('GET', '/metrics'),
  getMetric: (id: number) => request<Metric>('GET', `/metrics/${id}`),
  createMetric: (m: MetricInput) => request<Metric>('POST', '/metrics', m),
  updateMetric: (id: number, m: Partial<MetricInput>) =>
    request<Metric>('PATCH', `/metrics/${id}`, m),
  deleteMetric: (id: number) => request<void>('DELETE', `/metrics/${id}`),

  entries: (id: number, start?: string, end?: string) =>
    request<Entry[]>('GET', `/metrics/${id}/entries${range(start, end)}`),
  setEntry: (id: number, day: string, value: number, note = '') =>
    request<Entry>('PUT', `/metrics/${id}/entries/${day}`, { value, note }),
  deleteEntry: (id: number, day: string) =>
    request<void>('DELETE', `/metrics/${id}/entries/${day}`),
  stats: (id: number, start?: string, end?: string) =>
    request<MetricStats>('GET', `/metrics/${id}/stats${range(start, end)}`),

  integrations: () => request<IntegrationStatus[]>('GET', '/integrations'),
  authorizeUrl: (provider: string) =>
    request<{ url: string }>('GET', `/integrations/${provider}/authorize`),
  sync: (provider: string, full = false) =>
    request<{ synced: number }>('POST', `/integrations/${provider}/sync?full=${full}`),
  disconnect: (provider: string) => request<void>('DELETE', `/integrations/${provider}`),
  activityTypes: () => request<string[]>('GET', '/activities/types'),
}

/** A day counts as done when value >= goal (or > 0 when there is no goal). */
export const isDone = (value: number, goal: number | null) =>
  goal != null ? value >= goal : value > 0

export function formatValue(m: Pick<Metric, 'kind' | 'unit'>, v: number): string {
  if (m.kind === 'boolean') return v > 0 ? 'Done' : 'Not done'
  const n = Number.isInteger(v) ? String(v) : v.toFixed(1)
  return m.unit ? `${n} ${m.unit}` : n
}
