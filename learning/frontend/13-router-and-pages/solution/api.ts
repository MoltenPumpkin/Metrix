/**
 * (From assignment 09.)
 * Typed client for the Metrix API. Every function returns a promise and
 * throws an `Error` with the server's message when a request fails.
 */

export type MetricKind = 'boolean' | 'number'

/** The editable fields of a metric (the body of POST /api/metrics). */
export interface MetricInput {
  name: string
  description: string
  kind: MetricKind
  unit: string
  goal: number | null
  color: string
  icon: string
}

/** A metric as stored by the server. */
export interface Metric extends MetricInput {
  id: number
}

/** The value of one metric on one day. */
export interface Entry {
  /** Local date as `YYYY-MM-DD`. */
  day: string
  value: number
  note: string
}

/** Streaks and totals for a metric (GET /api/metrics/{id}/stats). */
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

/**
 * Send a request to the API.
 *
 * @param method - HTTP method, e.g. `'GET'`.
 * @param path - Path after `/api`, e.g. `'/metrics/1'`.
 * @param body - Optional value to send as JSON.
 * @returns The parsed JSON response, or `undefined` for `204 No Content`.
 * @throws Error with the server's `detail` when the response isn't OK.
 */
export async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const response = await fetch(`/api${path}`, {
    method,
    headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  if (!response.ok) {
    // The body may not be JSON (e.g. a proxy error page), so fall back to {}.
    const error = (await response.json().catch(() => ({}))) as { detail?: unknown }
    const detail = error.detail ?? response.statusText
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail))
  }
  return (response.status === 204 ? undefined : await response.json()) as T
}

/** Build `?start=…&end=…` from the parts that are given; `''` when neither is. */
export function rangeQuery(start?: string, end?: string): string {
  const params = new URLSearchParams()
  if (start) params.set('start', start)
  if (end) params.set('end', end)
  const query = params.toString()
  return query ? `?${query}` : ''
}

/** Every API call. See the server endpoints in assignment 06. */
export const api = {
  listMetrics: () => request<Metric[]>('GET', '/metrics'),
  getMetric: (id: number) => request<Metric>('GET', `/metrics/${id}`),
  createMetric: (input: MetricInput) => request<Metric>('POST', '/metrics', input),
  updateMetric: (id: number, changes: Partial<MetricInput>) =>
    request<Metric>('PATCH', `/metrics/${id}`, changes),
  deleteMetric: (id: number) => request<undefined>('DELETE', `/metrics/${id}`),

  listEntries: (id: number, start?: string, end?: string) =>
    request<Entry[]>('GET', `/metrics/${id}/entries${rangeQuery(start, end)}`),
  setEntry: (id: number, day: string, value: number, note = '') =>
    request<Entry>('PUT', `/metrics/${id}/entries/${day}`, { value, note }),
  deleteEntry: (id: number, day: string) =>
    request<undefined>('DELETE', `/metrics/${id}/entries/${day}`),

  getStats: (id: number, start?: string, end?: string) =>
    request<MetricStats>('GET', `/metrics/${id}/stats${rangeQuery(start, end)}`),
}
