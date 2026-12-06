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
  if (metric.kind === 'boolean') return 1
  return metric.goal ?? Math.max(1, ...entries.map((e) => e.value))
}

/**
 * Colour strength of a day, from 0 (no entry) to 4.
 *
 * @param value - The day's value, or `undefined` if it has no entry.
 * @param goal - The metric's goal, or `null`.
 * @param fullStrength - The value that gets level 4.
 */
export function levelFor(value: number | undefined, goal: number | null, fullStrength: number): number {
  if (value === undefined || value <= 0) return 0
  if (!isDone(value, goal)) return 1 // below the goal: never stronger than 1
  const ratio = Math.min(value / fullStrength, 1)
  return Math.max(2, Math.ceil(ratio * 4))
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
  const { metric, entries, end, weeks, today } = options
  const byDay = new Map(entries.map((e) => [e.day, e]))
  const fullStrength = fullStrengthFor(metric, entries)

  const endDate = fromISODate(end)
  const endRow = (endDate.getDay() + 6) % 7 // Monday = 0 … Sunday = 6
  const first = addDays(endDate, -((weeks - 1) * 7 + endRow))

  const cells: Cell[] = []
  for (let week = 0; week < weeks; week++) {
    for (let row = 0; row < 7; row++) {
      const date = addDays(first, week * 7 + row)
      if (date > endDate) break
      const day = toISODate(date)
      const entry = byDay.get(day)
      cells.push({
        day,
        week,
        row,
        level: levelFor(entry?.value, metric.goal, fullStrength),
        entry,
        isFuture: day > today,
      })
    }
  }
  return cells
}
