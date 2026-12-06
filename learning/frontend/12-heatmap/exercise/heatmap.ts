/**
 * Pure functions that lay out the heatmap. No Vue here, so they're easy to test.
 */
import { addDays, fromISODate, toISODate } from './dates'
import { isDone, type Metric } from './metrics'

/** The value of one metric on one day (from assignment 09). */
export interface Entry {
  day: string
  value: number
  note: string
}

/** One square of the heatmap. */
export interface Cell {
  /** `YYYY-MM-DD`. */
  day: string
  /** Column, 0 = oldest week. */
  week: number
  /** Row, 0 = Monday … 6 = Sunday. */
  row: number
  /** Colour strength, 0 (no entry) to 4. */
  level: number
  entry: Entry | undefined
  isFuture: boolean
}

/** Format a `YYYY-MM-DD` string for people, e.g. `"Tue, Mar 10, 2026"`. Provided. */
export function formatDay(text: string): string {
  return fromISODate(text).toLocaleDateString('en-US', {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

/**
 * The value that gets full colour strength: 1 for yes/no metrics, the goal
 * when there is one, otherwise the largest value (at least 1).
 */
export function fullStrengthFor(metric: Pick<Metric, 'kind' | 'goal'>, entries: Entry[]): number {
  // TODO: implement
  throw new Error('TODO')
}

/**
 * Colour strength of a day, from 0 (no entry) to 4.
 *
 * @param value - The day's value, or `undefined` if it has no entry.
 * @param goal - The metric's goal, or `null`.
 * @param fullStrength - The value that gets level 4.
 */
export function levelFor(value: number | undefined, goal: number | null, fullStrength: number): number {
  // TODO: implement
  throw new Error('TODO')
}

/** Lay out every day from the first column's Monday up to `end`. */
export function buildGrid(options: {
  metric: Pick<Metric, 'kind' | 'goal'>
  entries: Entry[]
  /** Last day shown, `YYYY-MM-DD`. */
  end: string
  /** Number of columns. */
  weeks: number
  /** Today, `YYYY-MM-DD`. Days after it are marked `isFuture`. */
  today: string
}): Cell[] {
  // TODO: implement
  throw new Error('TODO')
}
