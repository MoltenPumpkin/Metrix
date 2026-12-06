/**
 * Typed client for the Metrix API (`server/app/routes.py`).
 *
 * Every function returns a promise and throws an `Error` whose message is the
 * server's `detail` text when a request fails. In development, Vite forwards
 * `/api` requests to the Python server (see `vite.config.ts`).
 *
 * @module
 */

/** How a metric's value is entered: a yes/no habit or a number. */
export type MetricKind = 'boolean' | 'number'

/** The editable fields of a metric. Mirrors `MetricBase` in `server/app/models.py`. */
export interface MetricInput {
  name: string
  description: string
  kind: MetricKind
  /** Label shown after values, e.g. `"km"`. Only used by number metrics. */
  unit: string
  /** Daily target. `null` means any value above zero counts as done. */
  goal: number | null
  /** Hex colour used for the metric's charts. */
  color: string
  /** Material Design Icons name, e.g. `"mdi-run"`. */
  icon: string
}

/** A metric as stored by the server. */
export interface Metric extends MetricInput {
  id: number
  /** ISO timestamp. */
  created_at: string
}

/** The value of one metric on one day. */
export interface Entry {
  /** Local date as `YYYY-MM-DD`. */
  day: string
  value: number
  note: string
}

/** Streaks and totals for a metric. Mirrors `MetricStats` in `server/app/schemas.py`. */
export interface MetricStats {
  current_streak: number
  longest_streak: number
  days_done: number
  days_in_range: number
  /** Between 0 and 1. */
  completion_rate: number
  total: number
  average: number
  start: string
  end: string
}

/**
 * Send a JSON request to the API.
 *
 * @param method - HTTP method.
 * @param path - Path after `/api`, e.g. `/metrics/1`.
 * @param body - Optional value sent as the JSON body.
 * @returns The parsed JSON response, or `undefined` for `204 No Content`.
 * @throws Error with the server's error detail when the response isn't OK.
 */
async function request<T>(method: string, path: string, body?: unknown): Promise<T> {
  const response = await fetch(`/api${path}`, {
    method,
    headers: body === undefined ? undefined : { 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  })
  if (!response.ok) {
    const error = (await response.json().catch(() => ({}))) as { detail?: unknown }
    const detail = error.detail ?? response.statusText
    throw new Error(typeof detail === 'string' ? detail : JSON.stringify(detail))
  }
  return (response.status === 204 ? undefined : await response.json()) as T
}

/** Build the `?start=…` query string for a date range. Both ends are optional. */
function rangeQuery(start?: string, end?: string): string {
  const params = new URLSearchParams()
  if (start) params.set('start', start)
  if (end) params.set('end', end)
  const query = params.toString()
  return query ? `?${query}` : ''
}

/** All API calls, grouped in one object: `api.listMetrics()`, `api.setEntry(...)`, … */
export const api = {
  /** List all metrics, oldest first. */
  listMetrics: () => request<Metric[]>('GET', '/metrics'),
  /** Get one metric by id. */
  getMetric: (id: number) => request<Metric>('GET', `/metrics/${id}`),
  /** Create a metric. */
  createMetric: (input: MetricInput) => request<Metric>('POST', '/metrics', input),
  /** Change some fields of a metric. */
  updateMetric: (id: number, changes: Partial<MetricInput>) =>
    request<Metric>('PATCH', `/metrics/${id}`, changes),
  /** Delete a metric and all its entries. */
  deleteMetric: (id: number) => request<undefined>('DELETE', `/metrics/${id}`),

  /** List entries in a date range (defaults to the last 365 days). */
  listEntries: (id: number, start?: string, end?: string) =>
    request<Entry[]>('GET', `/metrics/${id}/entries${rangeQuery(start, end)}`),
  /** Create or replace the entry for a day. */
  setEntry: (id: number, day: string, value: number, note = '') =>
    request<Entry>('PUT', `/metrics/${id}/entries/${day}`, { value, note }),
  /** Remove the entry for a day. */
  deleteEntry: (id: number, day: string) =>
    request<undefined>('DELETE', `/metrics/${id}/entries/${day}`),

  /** Streaks and totals for a date range (defaults to the last 365 days). */
  getStats: (id: number, start?: string, end?: string) =>
    request<MetricStats>('GET', `/metrics/${id}/stats${rangeQuery(start, end)}`),
}

/**
 * Whether a day's value counts as done. Matches `is_done` in `server/app/stats.py`.
 *
 * @param value - The day's value.
 * @param goal - The metric's daily goal, or `null`.
 * @returns `value >= goal` when there is a goal, otherwise `value > 0`.
 */
export function isDone(value: number, goal: number | null): boolean {
  return goal === null ? value > 0 : value >= goal
}

/**
 * Format a value for display, e.g. `"Done"` or `"8 glasses"`.
 *
 * @param metric - The metric the value belongs to (only `kind` and `unit` are used).
 * @param value - The value to format.
 */
export function formatValue(metric: Pick<Metric, 'kind' | 'unit'>, value: number): string {
  if (metric.kind === 'boolean') return value > 0 ? 'Done' : 'Not done'
  const text = Number.isInteger(value) ? String(value) : value.toFixed(1)
  return metric.unit ? `${text} ${metric.unit}` : text
}
