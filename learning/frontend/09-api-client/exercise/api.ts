/**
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
  // TODO: implement
  throw new Error('TODO')
}

/** Build `?start=…&end=…` from the parts that are given; `''` when neither is. */
export function rangeQuery(start?: string, end?: string): string {
  // TODO: implement
  throw new Error('TODO')
}

/**
 * Every API call.
 *
 * | Function                       | Request                                   |
 * |--------------------------------|-------------------------------------------|
 * | listMetrics()                  | GET    /metrics                           |
 * | getMetric(id)                  | GET    /metrics/{id}                      |
 * | createMetric(input)            | POST   /metrics           (body: input)   |
 * | updateMetric(id, changes)      | PATCH  /metrics/{id}      (body: changes) |
 * | deleteMetric(id)               | DELETE /metrics/{id}                      |
 * | listEntries(id, start?, end?)  | GET    /metrics/{id}/entries{rangeQuery}  |
 * | setEntry(id, day, value, note) | PUT    /metrics/{id}/entries/{day}  (body: { value, note }); note defaults to '' |
 * | deleteEntry(id, day)           | DELETE /metrics/{id}/entries/{day}        |
 * | getStats(id, start?, end?)     | GET    /metrics/{id}/stats{rangeQuery}    |
 */
export const api = {
  listMetrics: (): Promise<Metric[]> => {
    throw new Error('TODO')
  },
  getMetric: (id: number): Promise<Metric> => {
    throw new Error('TODO')
  },
  createMetric: (input: MetricInput): Promise<Metric> => {
    throw new Error('TODO')
  },
  updateMetric: (id: number, changes: Partial<MetricInput>): Promise<Metric> => {
    throw new Error('TODO')
  },
  deleteMetric: (id: number): Promise<undefined> => {
    throw new Error('TODO')
  },
  listEntries: (id: number, start?: string, end?: string): Promise<Entry[]> => {
    throw new Error('TODO')
  },
  setEntry: (id: number, day: string, value: number, note = ''): Promise<Entry> => {
    throw new Error('TODO')
  },
  deleteEntry: (id: number, day: string): Promise<undefined> => {
    throw new Error('TODO')
  },
  getStats: (id: number, start?: string, end?: string): Promise<MetricStats> => {
    throw new Error('TODO')
  },
}
