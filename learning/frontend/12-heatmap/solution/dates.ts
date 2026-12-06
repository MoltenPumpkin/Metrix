/**
 * (From assignment 08.)
 * Helpers for calendar days, passed around as local `YYYY-MM-DD` strings.
 */

/** Format a `Date` as a local `YYYY-MM-DD` string. */
export function toISODate(date: Date): string {
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0') // getMonth() counts from 0
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

/** Parse a `YYYY-MM-DD` string as a local `Date` at midnight. */
export function fromISODate(text: string): Date {
  const [year = 0, month = 1, day = 1] = text.split('-').map(Number)
  return new Date(year, month - 1, day)
}

/** Return a new `Date` that is `days` days after `date` (negative for before). */
export function addDays(date: Date, days: number): Date {
  const result = new Date(date)
  result.setDate(result.getDate() + days)
  return result
}
