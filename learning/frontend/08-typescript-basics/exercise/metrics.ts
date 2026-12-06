/**
 * Metric types matching the server's JSON, and helpers for showing values.
 */

/** How a metric's value is entered. TODO: make this the union 'boolean' | 'number'. */
export type MetricKind = unknown

/** A metric as returned by the server. */
export interface Metric {
  id: number
  // TODO: the remaining fields (see the README)
}

/**
 * Whether a day's value counts as done.
 *
 * @param value - The day's value.
 * @param goal - The metric's daily goal, or `null`.
 * @returns `value >= goal` when there is a goal, otherwise `value > 0`.
 */
export function isDone(value: number, goal: number | null): boolean {
  // TODO: implement
  throw new Error('TODO')
}

/**
 * Format a value for display, e.g. `"Done"` or `"8 glasses"`.
 *
 * @param metric - Only `kind` and `unit` are used.
 * @param value - The value to format.
 */
export function formatValue(metric: Pick<Metric, 'kind' | 'unit'>, value: number): string {
  // TODO: implement
  throw new Error('TODO')
}
