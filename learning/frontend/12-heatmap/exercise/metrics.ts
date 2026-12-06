/**
 * (From assignment 08.)
 * Metric types matching the server's JSON, and helpers for showing values.
 */

/** How a metric's value is entered. */
export type MetricKind = 'boolean' | 'number'

/** A metric as returned by the server. */
export interface Metric {
  id: number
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

/**
 * Whether a day's value counts as done.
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
 * @param metric - Only `kind` and `unit` are used.
 * @param value - The value to format.
 */
export function formatValue(metric: Pick<Metric, 'kind' | 'unit'>, value: number): string {
  if (metric.kind === 'boolean') return value > 0 ? 'Done' : 'Not done'
  const text = Number.isInteger(value) ? String(value) : value.toFixed(1)
  return metric.unit ? `${text} ${metric.unit}` : text
}
